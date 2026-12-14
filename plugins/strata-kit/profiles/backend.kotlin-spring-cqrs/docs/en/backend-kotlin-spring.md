# Backend Kotlin/Spring Convention

> Canonical source: strata-kit `profiles/backend.kotlin-spring-cqrs/docs/en/backend-kotlin-spring.md` — migrated from strata `docs/05-conventions/backend-kotlin-spring.md` (order 2026.10.29-06, 2026-10-29). Rule YAML is in `core/rules/`.

> Core boundaries: `core/docs/en/architecture/backend-cqrs.md`, `core/rules/layer-rules.yaml`
> The prepaid principle and the three boundaries (data ownership, cross-domain writes, cross-domain reads): `core/docs/en/architecture/prepaid-structure.md`

This document describes the conventions for a Kotlin + Spring project to implement the Core CQRS layers.
Kotlin/Spring is not a required premise of Core.

## Layer ↔ package mapping

On the JVM, the primary key for identifying a layer is the **package segment**, not the directory
(`language_patterns.kotlin.package_identifier` in `core/rules/layer-rules.yaml`). This holds in every project,
whether it has one Gradle module or several. When the build is split into Gradle modules a layer is also a module, and then the compiler holds the direction (see Module boundaries below).

| Layer | Package segment | Module (when the build is split) | Example |
|---|---|---|---|
| L1_Component | `..component..` | `:component` | `com.example.order.component.MoneyUtil` |
| LM1_Inherite | `..inherite..` | `:inherite` | `com.example.order.inherite.BaseEntity` |
| L2_DataLayer | `..data.{domain}..` | `:data:{domain}` | `com.example.order.data.payment.PaymentQueryService` |
| LM2_Coordinate | `..coordinate.{domain}..` | inside `:service:{app}` | `com.example.order.coordinate.payment.PaymentQueryCoordinator` |
| L3_Composite | `..composite.{domain}..` | inside `:service:{app}` | `com.example.order.composite.checkout.CheckoutCommandCompositeService` |
| Route_Controller | `..controller..` | inside `:service:{app}` | `com.example.order.controller.CheckoutController` |

File names follow the Core default PascalCase pattern (`{Domain}QueryService.kt` and so on) as is. The L3 suffix is `CompositeService` (`{Domain}CommandCompositeService`, or `{Domain}{Action}CompositeService` when the behavior must show — DEC-2026-10-29-05).

A real project may use packages different from the segments above. For example, shop-api puts L3 in `rest/<domain>/services/` and LM2 in `rest/<domain>/coordinator/`. A layer is determined not by the package name but by the path mapping in the project's `layer-map.yaml`, so it is enough for the mapping to be correct. A project that already holds, in packages or modules of its own, something that reads or writes a store and something that carries out a piece of work by calling it keeps that layout, and new code goes where the existing code of that layer is, in the same form. A project that holds only an application class, the contract types it was given, configuration and test tooling, or where everything sits flat in one package, has no layout and is laid out by the segments above. Write which of the two it is in `.strata/layer-map.yaml` before the first edit.

## Two tiers of L2 and same-tier references

| Tier | Kotlin element | References |
|---|---|---|
| Lower tier | `*Repository` (Spring Data JPA interface), `*Template` (jOOQ · QueryDSL DSL) | Does not know the upper tier. Repository ↔ Template is forbidden. Repositories do not reference each other either |
| Upper tier | `*CommandService` (joins an outer transaction, `MANDATORY`), `*QueryService` (`readOnly`) | Uses the lower tier through constructor injection. Service ↔ service injection is forbidden |

- L2 is **one set per entity**: every entity (table) has its own entity type, its own `<Entity>Repository`, and its own `<Entity>CommandService` and `<Entity>QueryService`. This rule is not broken because a table is small, or because two tables are always used together. A service does not touch another entity's Repository.
- Work that needs two entities together belongs to a composite service (L3), not to L2. Composite services do not reference each other; when a second composite service needs the same combination, move it down into an LM2 `*Coordinator`. The criterion for grouping is whether it is the same domain concern.
- Types of the domain that are not entities (a read model a query service fills directly from a query, a state or result type a service hands upward) go in `data.{domain}.models`.
- Calculations that need no injection, such as unit conversion or formulas, are pulled out into an `object` and kept outside the tiers (for example `UnitConversions.convert(...)`).
- Kotlin `internal` is visibility at the level of a Gradle module. Use it as a layer marking only when there are modules: in `:data:{domain}` the services, entities and models are public and the Repository is `internal`, so a composite service that reaches a Repository does not compile. In a single module `internal` hides nothing between packages, so do not use it as a layer marking.

## Module boundaries (Gradle multi-module)

- The package segment is the base, and modules are enforcement on top of it. A project may have one Gradle module or several,
  and whether to split is the project's decision. A project that already has modules keeps them, and a single-module project stays a single module
  (split it into modules only when that is the task).
- When you split, follow the layers. `:component` and `:inherite` are one module each. L2 is **one module per domain**
  (`:data:{domain}` — the entities, Repositories, services and models of package `data.{domain}` together), and L3 and Route are
  **one module per deployment unit** (`:service:{app}` — the `composite.{domain}`, `coordinate.{domain}` and `controller` packages of what that application serves).
  Only a `:service` module has an application class and configuration.
- If a module dependency is not declared in `build.gradle.kts`, an import becomes a compile error, so rules like "no cross-reference between L2s"
  are enforced at the compiler level without any tool. A `:data` module does not depend on another `:data` module, and a `:service` module does not depend on another `:service` module.
  Do not add a dependency to make a reference compile; move the code. Contract types that two domains show each other go in
  `:component`.
- Module dependencies default to `implementation(project(...))`. Use `api(project(...))` only when the module's public signatures carry
  types of a lower module — leaking transitive dependencies becomes a path for bypassing layers.
- A new domain gets its own `:data:{domain}` module and is registered in `settings.gradle.kts`. A Coordinator or composite service that several applications need
  may have a module of its own (`:coordinate:{domain}`, `:composite:{domain}`), but do not create one before a second application
  needs it.
- What modules cannot hold is verified canonically by ArchUnit tests (see the enforcement structure below): an entity in a controller signature
  (the controller and the composite service are in one module), and a service referencing another service inside one `:data` module. With modules,
  put these tests in `:service:{app}`, which sees every class of what it serves.

## Spring binding conventions

- **Use constructor injection only for dependency injection.** Field `@Autowired` and `lateinit var` injection are forbidden.
  Constructor injection leaves the type reference in the bytecode, which is the premise for static layer verification to work.
- **No string-based bean lookup**: patterns that hide type references, such as
  `applicationContext.getBean("...")` or abuse of `@Qualifier`, bypass layer verification and are forbidden (ArchUnit blocks them).
- **L3 opens transactions**: the L2 CommandService does not open a transaction itself; it runs inside a transaction
  opened outside it (`@Transactional(propagation = Propagation.MANDATORY)`). The use case (L3) opens the unit of work
  through a transaction port (a small interface wrapping `TransactionTemplate`) (DEC-2026-12-09-11). The QueryService is read-only —
  `@Transactional(readOnly = true)` or omitted.
- **A JPA Entity stops before the way in**: an entity sits in its domain's L2 (`..data.{domain}..`) under
  the entity's own name (`Order` — no `Entity` suffix); an L2 service works on the entity and may hand it to the layer that calls it.
  A composite service (L3) returns a model or a result type, not the entity it worked on, and the conversion is finished before the answer reaches the controller.
  LM1 holds only the bases entities inherit (`BaseEntity`). A Controller that references an entity type references L2 from Route, which is a layer direction violation.
- **Keep the Controller thin**: only URI definition, parameter validation (`@Valid`), authentication context injection,
  and Response DTO conversion. Business branching goes to L3.
- L1_Component forbids Spring imports altogether (Core rule "no external framework imports").

## Enforcement structure (3 tiers)

| Tier | Owner | Strength |
|---|---|---|
| Gradle modules (when the build is split) | Module boundaries — `:data:{domain}` per domain, `:service:{app}` per deployment unit | Compiler-enforced |
| ArchUnit | Layer direction + domain slice isolation + getBean blocking | CI blocking (canonical) |
| Hook | Real-time feedback while editing | Heuristic (warning) |

ArchUnit tests read `core/rules/layer-rules.yaml` directly at runtime, so rules are not
duplicated in test code. Template and how to apply it: `profiles/backend.kotlin-spring-cqrs/enforcement/README.md`

## Markers

Use the KDoc form (`core/docs/en/conventions/strata-markers.md`):

```kotlin
/** @strata:port L2-PaymentQueryService */
```
