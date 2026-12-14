---
title: Kotlin · Spring conventions
status: ready   # draft | ready — only ready pages are published
translated_from: db26104fb029
---

# Kotlin · Spring conventions

## Summary

This page is for anyone building a backend with Kotlin and Spring who wants to look up which layer code goes in, what to name it, and what keeps the layers pointing the right way. The profile is `backend.kotlin-spring-cqrs`, and it is active: there is a record of its checker being run on a real project.

Code is split into six layers that separate commands (writes) from queries (reads). From the bottom up they are the No-Dependency Component Layer (L1), the Shared Base Layer (LM1), the Data Access Layer (L2), the Domain Coordination Layer (LM2), the Use-Case Composition Layer (L3) and the Request Entry Layer (Route). The number after L is the height in the stack, and LM marks an in-between layer that sits between two layers and supports the one directly above it. On the JVM a layer is recognised by **one segment of the package name**, not by the directory. This holds in every project, whether it has one Gradle module or several, and modules are a stronger boundary laid on top of it.

The roles divide like this. L2 does plain data handling only: one function deals with one entity, and it does not open transactions itself. L3 combines several L2 and LM2 calls, calls pure calculations to produce values, and shapes the result into the use case's response. When several entities must be saved together, L3 also opens that transaction.

Layer direction is guarded in three tiers. When the build is split into Gradle modules the compiler holds the module boundaries, ArchUnit tests hold the layer direction by package segment, and a hook gives quick feedback while editing. The ArchUnit tests read the kit's layer rules file as they run, so the rules are never copied into test code.

The full rules are in the [profile document](../../../profiles/backend.kotlin-spring-cqrs/docs/en/backend-kotlin-spring.md) and the [explanation of the CQRS layers](../../../core/docs/en/architecture/backend-cqrs.md).

## Table

What each layer does, its package segment and its names:

| Layer | What it does | Package segment | Example name |
|---|---|---|---|
| No-Dependency Component Layer (L1) | Framework-free pure functions, constants and types | `..component..` | `MoneyUtil` |
| Shared Base Layer (LM1) | Shared groundwork that L2 has injected, such as base entities, database configuration and audit records | `..inherite..` | `BaseEntity` |
| Data Access Layer (L2) | Saving and querying one entity | `..data.{domain}..` | `PaymentQueryService` |
| Domain Coordination Layer (LM2) | Groups L2 calls for the same domain concern so L3 can reuse them | `..coordinate.{domain}..` | `PaymentQueryCoordinator` |
| Use-Case Composition Layer (L3) | One use case: combine, calculate and shape the response | `..composite.{domain}..` | `CheckoutCommandCompositeService` |
| Request Entry Layer (Route) | Request validation, authentication context, response mapping | `..controller..` | `CheckoutController` |

The package segment `inherite` comes from the layer ID (`LM1_Inherite`), so its spelling is not changed.

The tools that guard layer direction, and what each one actually blocks today:

| Tier | What it blocks | Strength |
|---|---|---|
| Gradle modules (when the build is split) | Module boundaries — `:data:<domain>` per domain, `:service:<app>` per deployment unit. An undeclared module dependency is a compile error | Compiler |
| ArchUnit, template for new projects | Layer direction by package segment, isolation between domains, bean lookup by string | Test failure |
| ArchUnit, template for existing projects | Layer direction by layer map. Does not check domain isolation or bean lookup by string | Test failure, or warning mode |
| Hook (`kb check-layer`) | Quick feedback while editing | Warning-level heuristic |

## Notes

**The two tiers of L2.** The lower tier is Spring Data JPA interfaces (`*Repository`) and jOOQ or QueryDSL queries (`*Template`); it does not know the upper tier. The upper tier is `*CommandService` and `*QueryService`, which receive the lower tier through their constructors. The rules say that classes in the same tier do not call each other, but no template checks this yet; it is caught in review. L2 is one set per entity. Every entity (table) has its own entity type, Repository, command service and query service. Work that needs two entities together belongs to an L3 composite service, and composite services do not reference each other. When a second composite service needs the same combination, move it down into an LM2 `*Coordinator`. A calculation that needs no injection goes into an `object`, outside both tiers.

**Transactions.** An L2 `*CommandService` does not open a transaction itself; it runs inside one opened outside it (for example, `@Transactional(propagation = Propagation.MANDATORY)`). The L3 that owns the use case opens the transaction, especially when the use case must save several entities at once. L3 opens it through a transaction port (such as a small interface wrapping `TransactionTemplate`), so it is not tied directly to Spring's transaction implementation. Queries use `@Transactional(readOnly = true)`. The transaction port's interface goes in L3 itself or in the No-Dependency Component Layer (L1), and its implementation goes in the Shared Base Layer (LM1). That way L3 need not reference LM1 directly and passes ArchUnit's layer direction check as is. If existing code has L3 calling LM1's transaction executor directly, that call is reported as a layer violation. Putting the port in between makes it go away.

**Entities do not reach the way in.** What a controller takes and returns are types defined for that purpose, never a JPA entity; the conversion is finished before the answer reaches the controller. A type used from the domain upward is a model of that domain (`data.<domain>.models`); a type used only at the end carries a suffix that tells what comes in from what goes out (`Req` and `Res`, or `Params` and `Result`). L3 combines, calculates and shapes the response, and Route only turns that into an HTTP response.

**Spring practice.** Use constructor injection for dependencies ([Spring documentation](https://docs.spring.io/spring-framework/reference/core/beans/dependencies/factory-collaborators.html)). The kit has one more reason to insist on it: field injection and bean lookup by string, such as `applicationContext.getBean("...")`, hide type references and defeat static layer checks. Keep controllers thin and send business branching to L3. L1 does not import Spring. Names and formatting follow the [Kotlin coding conventions](https://kotlinlang.org/docs/coding-conventions.html).

**Modules and visibility.** A project may have one Gradle module or several, and whether to split is for the project to decide. If it already has modules, keep them; if it is a single module, leave it a single module. When you split, follow the layers. `:component` and `:inherite` are one module each, L2 is `:data:<domain>` per domain, and L3 and Route are `:service:<app>` per deployment unit. `:data` modules do not depend on each other, and neither do `:service` modules. Module dependencies are `implementation` by default; use `api` only when the module's public signatures carry types of a lower module ([Gradle java-library](https://docs.gradle.org/current/userguide/java_library_plugin.html#sec:java_library_separation)). Kotlin `internal` is visibility at the level of a module, so use it as a layer marking only when there are modules. In `:data:<domain>` the services, entities and models are public and the Repository is `internal`, so a composite service that reaches a Repository does not compile. In a single module `internal` hides nothing between packages, so do not use it as a layer marking. Other domains see only a contract (interfaces, request and result types, events), and with modules the contract types go in `:component`.

For a single-module app that is not split into modules, [Spring Modulith](https://docs.spring.io/spring-modulith/reference/verification.html) verification can guard the domain boundaries instead. Spring Modulith blocks cycles between modules and access to internal packages, but it does not check the direction of the six layers, so use it together with the ArchUnit templates.

**Keeping an existing package structure.** If your packages differ from the segments above, write the mapping from paths to layers in `.strata/layer-map.yaml` and use the `StrataLayerMapTest` template. If you start with the package structure above, use `StrataLayerRulesTest`. Most projects with many existing violations start in warning mode (`-Dstrata.warningMode=true`): the same rules write their violations to a file and fail only when a count rises above a frozen baseline. Warning mode exists only in the template for existing projects and in the boundary rules. The templates and the order of steps are in the [enforcement template guide](../../../profiles/backend.kotlin-spring-cqrs/enforcement/README.md).

**The kit's baseline and ArchUnit's freezing.** ArchUnit has [FreezingArchRule](https://www.archunit.org/userguide/html/000_Index.html#_freezing_arch_rules), which records existing violations line by line and fails only on new ones. The kit's warning-mode baseline counts the **number** of violations per rule. So if you fix one violation and introduce another, the count stays the same and nothing shows. In return, the kit summarises counts per module and the scope of the check, and leaves the result in the format `kb enforce` reads. If you need to block violations line by line, you can wrap a rule in `FreezingArchRule.freeze(...)` and use both.

**Recording the checker's results.** Wrap the ArchUnit run, as in `"$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family layers -- ./gradlew test`, and every run leaves its result in the vault; the grade the project has chosen decides whether a violation only warns or blocks. See [Wrap an existing checker](../../guides/wrap-an-existing-checker.md). Kit commands on this page are written `"$STRATA_PYTHON" "$STRATA_KIT/…"`. In a Claude Code session the plugin sets both values; outside a session, `sh <plugin>/hooks/run.sh where` shows them ([Install](../../getting-started/01-install.md)).

**Cards the profile turns on by default.** Because this is a service with a store, the "Soft delete only" card is proposed already switched on in the adoption question, and the "Backend layers with command and query separation" card comes in as a should card.

**Markers.** Record the role in KDoc. A file's layer is `/** @strata:layer L2 */`; to name the service as well, use `/** @strata:port L2-PaymentQueryService */`. What markers are is explained in [Layers and names](../../concepts/layers-and-naming.md).
