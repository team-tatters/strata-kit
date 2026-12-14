### What this structure is for

The code is laid out so that its shape is predictable: the same kind of thing is always in the same place under the same kind of name. Three ideas decide where a thing goes.

- **One concern per layer.** Each layer answers one question: what values do we draw with, what does data look like, who holds state and talks to the outside, what does a control look like, what does a thing of the domain look like, what is one piece of screen work, how does a person get in, and what surrounds every screen.
- **One way in for each kind of dependency.** A design value, the server, a UI library, another domain's screen and the address a person arrives at each enter the code at exactly one place. When one of them changes, there is one place to change.
- **One owner for every value and every state.** A colour, a space or a type size is owned by one token. What the server holds is owned by one data-state part. The state of one piece of screen work is owned by one feature block. Everything else is handed the value and draws it.

### Layers

The layer of a file is its **folder, and the suffix of the file or type it holds**. This holds in every project, with one package or many. A layer references only the layers listed for it. Where the project has a stronger vessel — workspace packages on the web, Swift packages in an app — a layer is a package as well and the import boundary or the compiler holds the direction (see the platform section); a project without one keeps every rule below by folder and name, and the check holds what a package boundary would.

| Layer | Holds | May reference | Same layer |
|---|---|---|---|
| Foundation | tokens, pure functions, constants, basic types | nothing | allowed |
| Contract | the types of the data, and the small interfaces to the outside | Foundation | allowed |
| DataState | state owners and the one place that talks to the server, disk or device | Foundation, Contract | another domain's: forbidden |
| Primitive UI | controls that know no domain | Foundation | allowed |
| Semantic Component | views of the domain that are handed everything they draw | Foundation, Contract, Primitive UI | forbidden |
| Feature Block | one piece of screen work: it owns that work's state | every layer above this row | own domain, downward only |
| Route Surface | the way in: address, parameters, permission, which feature block | Foundation, Contract, Feature Block, App Shell | forbidden |
| App Shell | what surrounds every screen: global providers, navigation, app layout | every layer down to Semantic Component — never a Feature Block | forbidden |

**Foundation — values and parts that know nothing of this app.** Tokens come first and everything visible rests on them. A token is either a *primitive value* (a palette step, a spacing step) or an *alias* that names an intent (`color.text.muted`, `color.action.primary.bg.hover`) and points at a primitive value. Components use **alias names only**: outside Foundation there is no hex, no pixel number, no palette name and no system font. The token file is the one source; what the code reads (CSS variables, constants, a token type) is generated from it and never edited by hand. Adding an alias is a decision and is recorded as one. A value computed or measured while running (a scroll offset, a measured width) is not a design value: mark it `@strata:computed <reason>`. Foundation also holds pure functions and constants; nothing in it renders, keeps state, or reaches the server.

**Contract — what data looks like.** The types of what the server sends and takes, the *model* a view is handed, validation schemas, the interfaces of what DataState talks to, and the keys that name cached server state. Values only: nothing here renders, calls out, or carries a colour or an icon.

**DataState — the one owner of state that outlives a view.** One folder per domain. It has two parts, and only the second is seen from above.

- *Transport* talks to the server, disk or device and returns what it got. It is the only code that imports the HTTP client, the storage API or a device SDK.
- *State owners* hold server state and shared client state and offer it upward by name. Only a state owner calls transport. What must be refreshed after a change is decided here, next to the change, not in a view.

A DataState part never renders and never references another domain's DataState: a feature block brings two domains together.

**Primitive UI — controls that know no domain.** A button, a field, a row. Its look is decided by its axes — `variant` (form), `intent` (meaning), `size`, `state` — and by alias tokens, nothing else. Axis values say what a thing means, never what colour it is. It is handed everything it shows and knows no model of the domain.

**Semantic Component — a thing of the domain, drawn.** A view that carries a domain meaning in its name and draws from what it is handed: a model, plain values and callbacks. It never reaches DataState, and it keeps only state that is purely about display (open, hovered). The data states — loading, empty, error — are handed to it too. Its look is built only from primitive controls' axis values and alias tokens.

**Feature Block — one piece of screen work.** A feature block is where state and views come together: it calls the state owners of DataState, keeps the local state of its own work, decides what is saved together, and hands everything down to views. It is the owner of that work's state; views below it only draw. What comes from the server stops here: a feature block shapes it into the model or the plain values a view takes, so **a type the server sends never appears in what a view is handed**. Several inputs that are submitted and cancelled together have one owner — the block that submits — and saving them is one command, not several changes patched up afterwards.

**Route Surface — the way in.** It reads the address and its parameters, checks permission, and places feature blocks. It holds no work of its own and is never reused as a component.

**App Shell — what surrounds every screen.** Global providers, navigation chrome and the app's layout. State owners that live for the whole app are created and provided here, once. It knows no feature block and holds no domain work.

### Other domains

A domain is one folder directly under the features folder, and one folder under DataState. A feature block references feature blocks only **downward in its own domain** — a parent places its child — never a sibling domain's and never its parent's. What two domains both need goes down: the drawing part becomes a semantic component that each wraps with its own state, a shared calculation becomes a Foundation function. A screen that shows two domains side by side is put together by the route surface, which places each domain's block and connects them through what it hands them. Do not import across domains to save a file: move the shared part down.

### Code that is already there

The folder-and-name rule needs nothing from the project, so in an empty project it holds from the first file. Whether a project is empty is decided by what its code already holds, not by whether files exist.

- **The project already has a layout** when it already holds at least one of: token or theme files with components that use them, components shared by several screens, code that fetches or stores data for screens. Then that layout stands. Before the first edit, write down which existing folder or package is which layer (`.strata/layer-map.yaml`, classified by what the files do — files stay where they are) and put new code where that says, in the form the existing code of that layer has.
- **The project has no layout** when it holds only what a generator or a task gives: the entry file, the framework's starting files, configuration, contract types, test tooling. Then use the folders of the platform section, and write the same file so the next session reads the same answer.
- Do not move or re-lay existing files unless that is the task.
- The rules that do not depend on the layout hold from the first edit in both cases: alias tokens only, no transport outside DataState, a view is handed what it draws, no sideways reference between domains.

### Placing code

Before writing a file, decide its layer by asking in this order, and take the first yes.

1. Is it reached by an address or by navigation, or does it decide which screen shows? → Route Surface.
2. Is it around every screen, or does it create something that lives for the whole app? → App Shell.
3. Does it talk to the server, disk or a device, or hold state that outlives one view? → DataState, in its domain.
4. Does it call DataState, or own the state of one piece of screen work? → Feature Block, in its domain.
5. Does it draw something of the domain from what it is handed? → Semantic Component.
6. Does it draw a control that would fit any app? → Primitive UI.
7. Is it a type of the data, a model, a schema, an interface or a cache key? → Contract.
8. Is it a value, a constant or a function that is handed nothing and keeps nothing? → Foundation.

One screen feature normally lands in four places: its types in Contract, its state in DataState, its work in a feature block, its drawing in semantic components.

### Names

- One exported component or type per file, the file named after it.
- A name says what the thing does, not how big it is: no `Atom`, `Molecule`, `Organism`, and no `Container`, `Block`, `Partial`, `Manager`, `Helper`, `util` or `common`.
- What a view is handed says who owns it and which way it flows: a plain noun for a value the parent owns (`filter`), `on<State>Change` for a request to change it, `on<Event>` for something that happened, `is`/`has`/`can` for a boolean. Never hand a setter down.

### Check

- The reference rules run as a check with the build's own checks; on a save, the same check runs on the changed files.
- Values that bypass tokens are checked on new lines.
- When a check blocks a reference, change the design, not the check. Write no new violation; report one you find.

### Web (React, with Next or without)

**Folders and names.** Under `src/`:

| Layer | Folder | File or type |
|---|---|---|
| Foundation | `foundation/`, tokens in `foundation/tokens/` | `<name>.token.ts`, `<name>.const.ts`, `<name>.util.ts` |
| Contract | `contracts/`; a domain's cache keys next to the domain | `<Name>DTO`, `<Name>Model`, `<name>.schema.ts`, `<domain>.keys.ts` |
| DataState | `data-state/<domain>/` | transport `<name>.service.ts`; state owners `use<Entity>Query`, `use<Entity><Action>Mutation`, `use<Name>State` |
| Primitive UI | `ui/primitives/` | `<Name>.tsx`, with its story |
| Semantic Component | `ui/semantic/` | `<Domain><Purpose>View` |
| Feature Block | `features/<domain>/` | `<UseCase>Section`; by form `Panel`, `Dialog`, `Table` |
| Route Surface | `app/` with Next; `routes/` without | `page.tsx`; `<Route>Page` |
| App Shell | `app-shell/`; `layout.tsx` with Next | `<Name>Shell`, `<Name>Provider`, `<Name>Layout` |

- **Tokens.** The source is one token file in Foundation (DTCG JSON). CSS variables, the utility-class theme and the constants are generated from it. A utility class mirrors an alias name (`bg-surface-default`, `text-muted`); a palette class (`bg-blue-80`) and an arbitrary value (`bg-[#fff]`, `text-[13px]`) are raw values.
- **DataState.** Only a `use…Query` / `use…Mutation` hook imports a `.service.ts`. Hooks are named in the domain's words, never an HTTP verb (`useFetch…`, `useGet…`, `usePost…`). Cache keys are built only by the domain's key factory (`<domain>.keys.ts`: `all → lists → list(params)`, `all → details → detail(id)`, the first element names the app); no key literal elsewhere. A mutation hook names the keys it invalidates; a component never calls `invalidateQueries`.
- **Feature Block.** A Section calls the hooks and keeps its `useState` / `useEffect` in itself; moving that into a `use<UseCase>Section` hook is for when a second Section reuses it, not a duty. A Section takes no router hook: the route hands it what it needs. Hand a View the slice it draws (`orders`, `isOrdersLoading`, `ordersError`), never the query object. A value and its change handed to several children go as one `<state>Control` object.
- **Route Surface.** A route file reads params, guards, sets metadata and renders one Section; with two or more it renders one `<Route>Page` that places them, and that page is route surface wherever its file sits. It calls no client hook of DataState and changes nothing.
- **Other domains.** `features/<a>` never imports `features/<b>`. In a multi-zone setup another zone is reached only by a link.

**With a workspace.** When the repository has workspace packages, Foundation and Primitive UI are the design-system package, and Contract and DataState may be packages too; then an import the package does not declare does not resolve. Do not add a dependency to make an import work; move the code. A single-package project stays single unless that is the task.

**With Next.** Next adds how the way in is built, not new rules. `page.tsx` is route surface and `layout.tsx` and providers are app shell. A server component may prefetch — `queryClient.prefetchQuery` with the key factory and the DataState query options, handed on through `HydrationBoundary` — and that is the only use of DataState in a route file. Where code runs (server or client) does not change its layer. Without Next, the router's configuration and the screen entry components are the route surface, and everything else is the same.

**Check.** `dependency-cruiser` holds the reference rules from the layer map; the diff rules hold raw values, key literals, `invalidateQueries` in a component and client DataState hooks in a route file, on new lines. The templates and how to set them up are in `$STRATA_KIT/profiles/frontend.next-web/enforcement/`.
