### What this structure is for

The code is laid out so that its shape is predictable: the same kind of thing is always in the same place under the same kind of name. Three ideas decide where a thing goes.

- **One concern per layer.** Each layer answers one question: what do we compute with, what does stored state look like and how is it read and written, what counts as one piece of work, and how does a request get in.
- **One way in for each kind of dependency.** An outside library, the database, the tables of one domain, another domain and an incoming request each enter the code at exactly one place. When one of them changes, there is one place to change.
- **One owner for stored state.** The stored state of a domain belongs to that domain's data access and changes only through it. The other parts hold no stored state: they give it a common form, or decide which changes belong together.

### Layers

The layers show as **folders and file suffixes** under `src/<domain>/`, one folder per domain. This holds in every TypeScript project, with Nest or without. In a Nest project the domain is also a Nest module and the classes below are its providers; then a provider that the module does not export cannot be injected elsewhere, so `exports` is the boundary and Nest holds it at start-up.

| Layer | Where | May reference |
|---|---|---|
| L1 Component | `src/kit`; pure functions of a domain folder; one module per outside technology | nothing of this application (`kit` imports no Nest and no domain) |
| LM1 Platform | `src/platform` (`PlatformModule`) | L1 |
| L2 Data | `src/<domain>/data/` | L1, LM1 |
| LM2 Coordinate | `src/<domain>/coordinate/` | L2 and below |
| L3 Use case | `*.composite-service.ts`, `*.listener.ts`, `*.task.ts` | LM2, L2, L1; another domain only through what its module exports |
| Route | `*.controller.ts` | L3 |

**Providers come from the container.** In a Nest project every repository, service, coordinator and composite service is an `@Injectable()` provider declared in its domain's module (`<domain>.module.ts`), and it gets what it needs through its constructor. Do not build one with `new` outside a module's provider definition, and do not wire by hand what the container can wire: a class wired by hand is invisible to `exports`, so nothing holds the boundary. What arrives from outside when the application starts — a connection, a clock, configuration, a channel — enters as a provider too (a dynamic module that provides and exports it). An entry point that hands parts to callers outside Nest — a bridge, a factory, a script, a test harness — does not build them either: it starts the domain's module with `NestFactory.createApplicationContext(<Module>)` and takes the part with `context.get(<Provider>)`. Write it that way from the first part, even when the first part needs nothing injected: the first part sets the pattern every later one follows.

**Without Nest.** Only when `package.json` names no `@nestjs/core`: keep the same folders and file suffixes as plain classes, wire them by hand in one place (`main.ts` or the entry file), and treat file imports as the boundary: a file imports only from the layers the table allows.

**L1 Component — parts that do not know this system.** A component knows nothing of this application's domains or tables, so it could be moved to a package of its own unchanged. There are two kinds.

- *Calculation parts and contract types*: functions that return a result from their arguments, constants, error codes, and the types domains show each other. They import no Nest, keep no module-level state, and do not reach a store, a file, the network or the clock.
- *Technology parts*: a module that wraps one outside technology — token signing, mail, object storage — and exports one service. It is the one place that technology's package is imported. It imports no domain module.

**LM1 Platform — the common base.** `PrismaService` (or the `DataSource`), the transaction helper, the configuration module. It belongs to no domain.

**L2 Data — the one owner of a domain's stored state.** In `data/`, three kinds of provider, and **one set of them per entity**: every table has its own repository, its own command service and its own query service, named after that entity. Data is the base shape the rest stands on, so this is never broken — not for a small table, and not because two tables are always used together.

- `*.repository.ts` and `*.template.ts` read and write the store: the repository wraps the ORM calls, the template holds complex reads. They do not know the services and do not use each other. The entity type carries the entity's own name (`Item`, in `item.entity.ts` when the ORM needs a class) with no `Entity` suffix on the type; when the specification already gives the type of that table's rows, that type is the entity: store it as it is and write no second one. The services work on the entity and may hand it to what calls them; it stops before the way in (see Route). Types of the domain that are not entities — a read model, a state or result type a service hands upward — are `*.model.ts` in `data/`.
- `*-command.service.ts` creates, updates and deletes. It does not open a transaction; it runs on the transaction client it is handed.
- `*-query.service.ts` only reads and may return a joined result as a model directly.

A service is never injected into another service.

**LM2 Coordinate — what use cases share.** A composite service is never injected into another composite service. When one needs what another does, or several need the same combination of one concern, that part is not a use case: give it a name, `*Coordinator` in `coordinate/`, and let each of them use it. It owns no state and opens no transaction. Write one only when a second use case needs it.

**L3 Use case — one piece of work.** A composite service is where entities come together: it combines L2 and LM2 providers, computes with pure functions, and shapes the response. How much one composite service holds is a judgement by the size and meaning of the work, not a fixed unit; splitting it into a command and a query composite service pays in advance for separating the two paths later. It decides which changes belong together: the use case opens the transaction and passes the client down. A transaction never spans two domains. Listeners (`@OnEvent`) and tasks (`@Cron`) are use cases started by an event or a schedule.

**Route — the way in for requests.** A controller validates the request, applies the guards, calls one use case and converts the response. What comes in and what goes out are types defined for that purpose, never an entity; a type used only here carries a suffix that tells what comes in from what goes out (`Req` and `Res`, or `Params` and `Result`). It never injects an L2 provider. A project with no request coming in still has a way in — the functions or the facade its callers use: the same rule holds there.

**Wiring.** The module file says what the domain provides and what it exports. The root module chooses which modules run together.

### Other domains

A module exports only its contract — a facade or a use case — never an L2 service or a repository. Another domain injects that and nothing else. When two modules need each other (`forwardRef`), that is a design signal: turn one direction into an event, or lift the shared concern into a coordinator.

### Code that is already there

The folder-and-suffix rule needs nothing from the project, so in a project with no layout it holds from the first file. Whether a project has a layout is decided by what its code already holds, not by whether files exist.

- **The project already has a layout** when its code already holds, in folders or file kinds of its own, something that reads or writes a store and something that carries out a piece of work by calling it. Then that layout stands: new code goes where the existing code of that layer is, in the form it has. Do not re-lay existing folders or modules unless that is the task.
- **The project has no layout** when it holds only an entry file, an empty application module, the contract types it was given, configuration and test tooling — or when every file sits in one folder. Then lay new code out by the folders and suffixes above; one flat folder is not a layout to follow.
- Either way, before the first edit write which of the two it is in `.strata/layer-map.yaml`: for a layout, which existing folder and file kind is which layer and what the project's own documents say about who may import whom; for none, one line saying so. Later sessions read that file and do not decide again.
- The rules that do not depend on the layout hold from the first edit in both cases: one owner per table, no reference between composite services, and an entity that stops before the way in.

### Placing code

Before writing a class or function, decide where it goes by asking in this order, and take the first yes.

1. Does it receive a request? → `*.controller.ts`. Is it started by an event or a schedule? → `*.listener.ts` or `*.task.ts`.
2. Does it read or write a store? → `data/`, in the set of the entity it stores: its repository (or template), its command service or its query service. A new table gets a new set.
3. Does it carry out one use case by calling services, a clock or another domain's export? → `*.composite-service.ts`. A flow several use cases reuse → `coordinate/`.
4. Does it wrap one outside technology and know nothing of the domains? → a module of its own.
5. Is it handed nothing and does it keep no state? → a function in the domain folder, or `src/kit` when it is not about one domain.

### Names

- Files are kebab-case with the role: `order.repository.ts`, `order-command.service.ts`, `order-query.service.ts`, `order-command.composite-service.ts`, `order.controller.ts`. Classes are PascalCase with the same role: `OrderRepository`, `OrderCommandService`, `OrderCommandCompositeService`, `OrderController`.
- One exported class per file.
- No `util`, `common`, `helper` or `manager` folders or classes: name a thing after what it does.

### Check

- Nest refuses to inject a provider that a module does not export, at start-up — for providers the container builds. A class built with `new` passes unseen, which is why none is.
- `python3 tools/strata/nestcheck.py .` reports a provider without `@Injectable()`, a provider built with `new` outside a module file, a domain importing another domain's `data/`, a controller importing `data/`, and `kit` importing the application. `npm test` runs it (`test/strata-structure.spec.ts`), so the tests do not pass while a violation is left.
- Two services of one module can still be injected into each other; keep that by a lint rule on constructor parameters or by review.
- When a check blocks an import, change the design, not the check. Write no new violation; report one you find.
