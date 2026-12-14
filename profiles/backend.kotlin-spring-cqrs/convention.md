### What this structure is for

The code is laid out so that its shape is predictable: the same kind of thing is always in the same place under the same kind of name. Three ideas decide where a thing goes.

- **One concern per layer.** Each layer answers one question: what do we compute with, what does stored state look like and how is it read and written, what counts as one piece of work, and how does a request get in.
- **One way in for each kind of dependency.** An outside library, the database, the tables of one domain, another domain and an incoming request each enter the code at exactly one place. When one of them changes, there is one place to change.
- **One owner for stored state.** The stored state of a domain belongs to that domain's data layer and changes only through it. The other layers hold no stored state: they give it a common form, or decide which changes belong together.

### Layers

The layer of a class is its **package segment** under the project's root package: this holds in every project, with one Gradle module or many. A layer references only the layers listed for it. When the build is split into Gradle modules, a layer is a module as well, and the compiler holds the direction (see *Modules* below).

| Layer | Package segment | Module, when the build has them | May reference | Same layer |
|---|---|---|---|---|
| L1 Component | `..component..` | `:component` | nothing | allowed |
| LM1 Inherite | `..inherite..` | `:inherite` | L1 | allowed |
| L2 Data | `..data.<domain>..` | `:data:<domain>` | L1, LM1 | see L2 below |
| LM2 Coordinate | `..coordinate.<domain>..` | in `:service:<app>` | L2 and below | forbidden |
| L3 Composite | `..composite.<domain>..` | in `:service:<app>` | LM2, L2, L1 | forbidden |
| Route | `..controller..` | in `:service:<app>` | L3 | allowed |

**L1 Component — parts that do not know this system.** A component knows nothing of this system's domains, tables or other layers, so it can be lifted out and used in another service unchanged. There are two kinds.

- *Calculation parts and contract types*: functions that compute a result from their arguments, constants, value types, and the types and small interfaces that domains show each other. They use no framework, keep nothing between calls, and do not reach a store, a file, the network or the clock. Write a calculation as an `object` or a top-level function.
- *Technology parts*: a wrapper around one outside technology — token signing, mail, file storage, a spreadsheet library. It is the one place that technology's library is used. It may talk to that technology; it still knows nothing of the domains.

**LM1 Inherite — structures made to be inherited.** Abstract classes and base types that carry a dependency on a framework or a technology (JPA, Spring's test support) and that the domains attach to by extending or implementing them — the structures every domain has to build on or uses often: the base entity with the audit columns, common repository interfaces, the transaction runner, data source and connection settings, the base of the integration tests. Unlike L1 it has such a dependency; unlike L2 it belongs to no domain. A concrete entity is not LM1: it extends an LM1 base and sits in its domain's L2.

**L2 Data — the one owner of a domain's stored state.** One package per domain. Inside it, **one set per entity**: every entity (every table) has its own entity type, its own repository, its own command service and its own query service, all named after that entity. Data is the base shape the other layers stand on; naming each stored thing and giving it its own access and its own operations is the first step of the design, so this rule is never broken — not for a small table, and not because two tables are always used together.

- The *entity* (`<Entity>`) says what one stored thing looks like. Its class carries the entity's own name and nothing else — no `Entity` suffix. When the specification already gives the type of that table's rows, that type is the entity: store it as it is and write no second class for it. Otherwise write the class `<Entity>` in the data package. The services work on the entity and may hand it to the layers that call them; it stops before the way in (see Route).
- The *repository* (`<Entity>Repository`) reads and writes that one entity's store. It does not know the services, and repositories do not reference each other.
- The *services* offer one operation on that one entity: `<Entity>CommandService` creates, updates and deletes, and `<Entity>QueryService` only reads. A command service does not read for its callers and a query service changes nothing, so the read side can later move to another store without touching the layers above. A service never references another service, and never touches another entity's repository.
- The *models* (`data.<domain>.models`) are the domain's types that are not entities: a read model a query service fills straight from a query without going through the entity, and a state or result type a service hands to its callers. A type of this kind goes here — not into another layer, and not into a package the project was given.

Whatever needs two entities together is not L2: it is a coordinator or a use case.

**LM2 Coordinate — what composite services share.** When one composite service needs what another does, or several need the same combination of L2 operations of one concern, that part is not a composite service: give it a name, `*Coordinator`, and let each of them call it. Group by concern, not by "called together". It owns no state, opens no transaction and opens no new way in. Write one only when a second composite service needs it.

**L3 Composite — one piece of work.** A composite service is where entities come together: it combines L2 and LM2 operations, computes with L1, and shapes the answer — it returns a model or a result type, not the entity it worked on. It owns no stored state, but it decides which changes belong together: the composite service opens the transaction, and the L2 services run inside it. A transaction never spans two domains. A composite service does not call or reference another composite service: what two of them share goes down into a coordinator.

How much one composite service holds is a judgement, not a fixed unit: decide by the size and the meaning of the work. A small domain may have one composite service; split it when the pieces of work are large or mean different things. Splitting it into a command and a query composite service pays in advance for separating the two paths later — do it when the size of the domain warrants it.

**Route — the way in for requests.** A controller receives a request, validates it, calls one use case, converts the answer and maps errors. What comes in and what goes out at the way in are types defined for that purpose, never an entity: an entity does not appear in a controller's signature and is not serialized as an answer. The conversion from the entity is finished before the answer reaches the controller. A type used from the domain upward is a model of that domain and goes in `data.<domain>.models`. A type used only at the way in stays there and carries a suffix that tells what comes in from what goes out — `Req` and `Res`, or `Params` and `Result`. No package name and no further naming is required for them: prefer plain words (`models`, `data`, `req`, `res`, `params`) to invented ones. Listeners and scheduled jobs are entry points of the same kind: they call a use case too.

**Wiring.** Which implementation stands behind an interface is chosen in one place, the application's entry point (the application class or its configuration). No other class picks an implementation or looks one up by name.

### Modules

A project may be one Gradle module or many. Splitting it is the project's decision, not this convention's; when it is split, the split follows the layers, and then a reference that the build does not declare does not compile.

- `:component` and `:inherite` are one module each.
- L2 is **one module per domain**, `:data:<domain>`, holding the package `data.<domain>`: its entities, repositories, services and models together.
- L3 and Route are **one module per deployable application**, `:service:<app>`, holding the packages `composite.<domain>`, `coordinate.<domain>` and `controller` of what that application serves. It is the only kind of module that holds an application class and the configuration.
- A `:data` module never depends on another `:data` module, and a `:service` module never depends on another `:service` module. Do not add a dependency to make a reference compile; move the code.
- A module is one layer of one domain, so there `internal` means "this layer of this domain only". In `:data:<domain>` the services, the entities and the models are public; the repositories are `internal`, so a composite service that reaches a repository does not compile. (In a single module `internal` hides nothing between packages: do not use it to mark a layer.)
- Declare a dependency as `implementation(project(...))`. Use `api(project(...))` only where a module's public signatures carry the lower module's types.
- A new domain gets its own `:data:<domain>` module, registered in `settings.gradle.kts`. A coordinator or a composite service that several applications need may get a module of its own (`:coordinate:<domain>`, `:composite:<domain>`); not before a second application needs it.

What modules cannot hold stays with the check: an entity in a controller's signature (the controller and the composite service are in one module), and a service that references another service inside one `:data` module.

### Other domains

A domain reaches another domain only through what that domain shows on purpose — its contract: an interface, the request and result types, an event. Contract types sit at L1 height, so that both domains depend on the contract and neither on the other. Never use another domain's entity, repository or service. With modules, contract types live in `:component`, so two domains' modules never depend on each other. Declare an interface only where two implementations are really possible, for example an in-process call and a remote one.

### Code that is already there

The package rule needs nothing from the project, so in a project with no layout it holds from the first file. Whether a project has a layout is decided by what its code already holds, not by whether files exist.

- **The project already has a layout** when its code already holds, in packages or modules of its own, something that reads or writes a store and something that carries out a piece of work by calling it. Then that layout stands: new code goes where the existing code of that layer is, in the form it has. A project that already has modules keeps them; a single-module project stays single. Do not re-lay existing packages or modules, and do not split a project into modules, unless that is the task.
- **The project has no layout** when it holds only an application class, the contract types it was given, configuration and test tooling — or when everything sits flat in one package. Then lay new code out by the package segments above, and let the check hold what a module boundary would.
- Either way, before the first edit write which of the two it is in `.strata/layer-map.yaml`: for a layout, which existing module and package is which layer and what the project's own documents say about who may import whom; for none, one line saying so. Later sessions read that file and do not decide again.
- The rules that do not depend on the layout hold from the first edit in both cases: one set per entity, no reference between composite services, and an entity that stops before the way in.

### Placing a class

Before writing a class, decide its layer by asking in this order, and take the first yes.

1. Does it receive a request or start work from an event or a schedule? → Route (`controller`).
2. Does it read or write a store? → L2 (`data.<domain>`), in the set of the entity it stores: `<Entity>`, `<Entity>Repository`, `<Entity>CommandService`, `<Entity>QueryService`. A new stored thing gets a new set.
3. Does it need two entities together, or call a channel, a clock or another domain's contract to carry out a piece of work? → L3 (`composite.<domain>`). A combination that several composite services reuse → LM2 (`coordinate.<domain>`).
4. Does it wrap one outside technology and know nothing of the domains? → L1 (`component`), a technology part.
5. Is it handed nothing and does it keep nothing between calls? → L1 (`component`), as an `object`, a function or a type.

A class that is handed a store, a channel, a clock or a service is never L1. One feature normally lands in three places: its rules in L1, its state in L2, its flow in L3.

### Names

- Files and classes are PascalCase with the role as suffix. In L2 the name is the entity's: `<Entity>` itself for the entity class, then `<Entity>Repository`, `<Entity>CommandService`, `<Entity>QueryService`. Above L2 the name is the domain's or the work's: `<Concern>Coordinator`, `<Domain>CompositeService`, `<Domain>CommandCompositeService` and `<Domain>QueryCompositeService` when split, `<Domain><Action>CompositeService` when the action must show, `<Domain>Controller`.
- One public class per file, the file named after the class.
- No `util`, `common`, `helper` or `manager` packages or classes: name a thing after what it does.

### Check

- With modules, the module graph is checked by the compiler, and the test below lives in `:service:<app>`, the module that sees every class of what it serves.
- The same rules run as a test in `./gradlew test`. Install it once: `python3 $STRATA_KIT/tools/install_checks.py . --set BASE_PACKAGE=<root package> --apply` (ArchUnit; `--choice structcheck` needs no dependency).
- When the check blocks a reference, change the design, not the check. Write no new violation; report one you find.
