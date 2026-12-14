---
title: Layers and names
status: ready   # draft | ready — only ready pages are published
translated_from: ff469a6ad49a
---

# Layers and names

> For anyone applying the kit's layer rules to their own language and stack. After reading, you can explain why layers are set by role rather than by folder, how that role shows up in Kotlin or Go, and which tools block violations.

## Summary

strata-kit sets layers by the **role** code plays. Roles such as "a service that handles commands", "a use case that combines several services" and "an entry point that receives requests" are the conceptual layers, and which layer may refer to which is the rule. How that role shows up in code, as folders and names, is decided by the **language's conventions**. In Kotlin it shows up as packages and suffixes; in Go, as layer directories under `internal/` and the concern packages inside them.

Which layer a file belongs to can be recorded with a comment **marker**. As far as possible, violations are blocked by tools rather than people: first the compiler and the language's visibility rules, then each language's architecture-check tool, with the kit's hooks as a fast path, and review looks only at what the tools cannot block.

## Why it is needed

If layers are defined by folder names, the rules drift every time you move to another language. For example, what tells you the layer is a package segment in Kotlin, but a module path in Rust, and folders and file suffixes in TypeScript. Forcing one language's folder names, or its habit of an interface per struct, onto another language makes the code unidiomatic, and the team looks for ways around the rules instead of keeping them.

Defining layers by role keeps the meaning the same across languages and adapts only the expression. "A CommandService does not refer directly to another service on the same layer (the same tier)" means the same in Kotlin and Go, but the means of blocking it differ. In Kotlin the services are separate classes, so a tool such as ArchUnit can see them; in Go they are types inside one data service package, which a linter that looks at imports cannot tell apart, so review keeps the rule.

## How it works

### Conceptual layers

`core/rules/layer-rules.yaml` sets what each layer means and which way dependencies go. The backend separates commands (writes) from queries (reads), and the table lists the layers from bottom to top. Upper layers call lower ones, never the other way round.

Layers are written with both a full name and an abbreviation. The number after L is the height in the stack, and LM marks an in-between layer (height 1.5 or 2.5) that sits between two layers and supports the one directly above it. Documents write the full name and the abbreviation together on first mention, as in "No-Dependency Component Layer (L1)", and may use only the abbreviation after that. The abbreviations come from the identifiers that checkers and layer maps read, so they do not change.

| Layer | Role |
|---|---|
| No-Dependency Component Layer (L1) | Parts that know neither a framework nor any other layer, such as pure functions, constants and types |
| Shared Base Layer (LM1) | Shared groundwork that L2 has injected, such as base entities, database configuration and audit records |
| Data Access Layer (L2) | Storage and queries for one domain: command services and query services |
| Domain Coordination Layer (LM2) | Coordination that groups L2 services of the same concern so L3 can reuse them |
| Use-Case Composition Layer (L3) | Composite services that carry one use case all the way through |
| Request Entry Layer (Route) | Entry points that receive and validate requests and call only L3 |

The web frontend uses the layers Foundation → Contract → DataState → Primitive UI → Semantic Component → Feature Block → Route Surface → App Shell. The same file records which layers each layer may refer to and whether layers on the same tier may refer to each other.

### Carrying it into a language

Three principles apply when carrying the layers into a language:

- **The vessel every project has is the base.** The layer layout is stated in something every project of that language has: package segments in Kotlin, the package path under `internal/` in Go, the module path in Rust, folders and file suffixes in TypeScript.
- **A stronger vessel is laid on top.** Where there are Gradle modules, a Cargo workspace or Nest modules, the compiler or the container holds the direction. The layout is not skipped because there are none.
- **Boundaries are blocked by that language's compiler, package system and linter.**

Names follow the same principles. The common rules (`core/rules/naming-convention.yaml`) set little more than letter case and words to avoid. For example, use `Coordinator` or `Service` instead of the vague `Manager`, `Util` instead of `Helper`, and do not add `Impl` to an implementing class. Everything else follows the language's conventions. How each language expresses this is in the [conventions](../reference/conventions/kotlin.md) under Reference.

### Recording the role with a marker

A file's layer and domain can be written in a comment marker:

```kotlin
/**
 * @strata:layer L2
 * @strata:domain order
 */
class OrderCommandService(/* … */)
```

Go follows the godoc convention and writes `strata:layer L2` without the `@`. Markers are, for now, for people to read and to find with `grep`. The kit's hooks do not read markers; they judge layers by the project's layer map (`.strata/layer-map.yaml`, which assigns a layer to each path) and by the file's path.

### The order in which tools block

The means of blocking violations are used from the strongest down:

1. **The compiler and visibility.** If it does not compile, the violation cannot get in. Go's `internal/` and its ban on import cycles, the module dependencies and `internal` of a Kotlin project split into Gradle modules, and the crate dependency direction and `pub(crate)` of a Rust workspace belong here.
2. **Each language's architecture-check tool, in CI.** Tools such as ArchUnit, dependency-cruiser and depguard read the layer rules and check them. The kit wraps these with [`kb enforce run`](grades-and-checks.md) to add a grade and a record.
3. **The kit's hooks, as a fast path.** A hook is a command the app runs automatically at a set moment, such as when it writes a file. `kb check-layer` and `kb validate-naming` are hook commands that can run each time a file is written. A project registers them in its app's hook settings; they report at once, without waiting for CI.
4. **Review.** Only what the tools cannot block is left, such as references between files inside the same package.

A new rule starts at the bottom of this order (review, warnings) and moves up once the numbers are checked. How to raise a grade is explained in [Checks and grades](grades-and-checks.md).

## Example

Let us check "same meaning, different expression" with one service. The order domain's "command service" is the L2 layer in every language, but where it sits and what it is called differ:

| Language | Where | Name |
|---|---|---|
| Kotlin · Spring | Package `com.example.shop.data.order` — the package segment `data` means L2 | `OrderCommandService` |
| Go | Package `internal/dataservice/order` — `dataservice` in the path means L2 | `order.CommandService` — the package already is the concern, so it does not repeat itself as `order.OrderService` |

In both cases this service does not hold another service of the same tier as a field, and Route does not call it directly but calls the L3 use case. The meaning is the same; only the expression differs.

## Common misunderstandings

- **"Layers are the folder structure."** A layer is a role, and folders are one way to show that role. Some languages show layers by module path, like Rust, or by file suffixes together with folders, like TypeScript.
- **"Adding markers makes the hooks check the layers."** The hooks do not read markers today. Layers are judged by the layer map and paths.
- **"Layers are too much for a small project."** The kit's should card recommends having layers from the start when the expected lifetime is a year or more, or when two or more domains write data. One-off tools and scripts are the exception.
- **"One set of common naming rules applies to every language."** The common rules are minimal; the language's conventions decide the rest.

## Related pages

How hard to block the layer rules with tools continues in [Checks and grades](grades-and-checks.md). To see how layers and names look in your stack, look up the conventions for your language.

- Conventions by language: [Kotlin · Spring](../reference/conventions/kotlin.md) · [Next.js · React](../reference/conventions/next-web.md) · [Go](../reference/conventions/go.md) · [NestJS](../reference/conventions/nest.md) · [Rust](../reference/conventions/rust.md) · [SwiftUI](../reference/conventions/swiftui.md) · [Python (proposal)](../reference/conventions/python.md)
- The source of the layer rules: [layer-rules.yaml](../../core/rules/layer-rules.yaml)
