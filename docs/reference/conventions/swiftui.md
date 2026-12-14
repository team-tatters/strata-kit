---
title: SwiftUI conventions
status: ready   # draft | ready — only ready pages are published
translated_from: be4d97bc2115
---

# SwiftUI conventions

## Summary

This page is for anyone building an app with SwiftUI who wants to look up which layer a type goes in and where state lives. SwiftUI apps use the profile `frontend.swiftui`. The profile is active: it has documents, rules and checker templates, and there is a record of its checker being run on a real project.

There are the same eight layers as on the web (Foundation → … → App Shell), with the same reference direction. What differs is how a layer is decided. In Swift a layer is set by **the role of the type a file holds**, not by the directory, and files are classified by role in `.strata/layer-map.yaml` without being moved. The compiler is the source of truth for enforcement. The more layers you lift into local SPM packages one by one, the more boundaries show up as `import`s that the compiler blocks; the type-reference checker (`check-swift-layers.py`) handles only the direction between files inside one module.

The Feature Block owns state. Creating Stores and putting them into the environment happens in one place only, the App Shell. Names follow the Swift API Design Guidelines, and where they clash with the kit's default rules, Swift's conventions win. The full rules are in the [SwiftUI profile document](../../../profiles/frontend.swiftui/docs/en/frontend-swiftui.md) and the [explanation of the mobile layers](../../../core/docs/en/architecture/frontend-mobile.md).

## Table

What each layer is in Swift:

| Layer | In Swift | Marks | Forbidden |
|---|---|---|---|
| Foundation | Token enums, pure `Shape`s, constants | `enum {Name}Tokens`, `static let` only | Observable models, I/O, views |
| Contract | `Codable` models, screen state values, pure calculation rules, port protocols | Value types, `import Foundation` only | Importing SwiftUI, the name `ViewModel` |
| DataState | Main-actor state owners and I/O | `@MainActor @Observable final class {Name}Store`, `{Name}Repository` | Rendering views, referring to another domain's Store |
| Primitive UI | Design-system views that know nothing of the domain | `public struct {Name}: View` in a separate package | Domain models, Stores |
| Semantic Component | Views that only receive props and render | `struct {Domain}{Purpose}View`, no environment objects | Accessing a Store, creating a Store |
| Feature Block | State owner for a piece of a screen | `struct {UseCase}View` that holds a Store | Referring to a sibling domain's Feature |
| Route Surface | `TabView` and `NavigationStack` entry points, deep-link resolution | `MainTabView`, `{Flow}Flow` | Creating or referring to Stores |
| App Shell | `@main`, creating global Stores and injecting them into the environment | `{Name}App`, `{Name}Shell` | Domain use-case logic |

The ladder that guards the boundaries:

| Rung | What it covers | Strength |
|---|---|---|
| Local SPM packages | Separates Foundation, Contract, DataState and Primitive UI from the app. Between packages, only the direction declared in `dependencies:` | Compiler — source of truth |
| Targets (app, widget, watch, tests) | Boundaries between targets. Sharing means adding a file to a target | Compiler |
| `check-swift-layers.py` | Direction between files inside one module, domain isolation, Feature assembly direction, target sharing | Fails in CI |
| `--style` or SwiftLint rules | New uses of `Color(hex:)` in views, hex colour literals and system fonts (the template's three rules) | Fails in CI; checking new lines only is recommended |
| Edit hook | Files changed in the git working tree (`--changed`) | Tells the agent with exit code 2 |

## Notes

**The SPM package ladder.** An existing app starts with one package for the design system (Foundation + Primitive UI), then lifts Contract and DataState into packages in that order. Each step makes that boundary visible in `import`s, and the checker's share shrinks to the inside of the app target (Semantic → Feature → Route → Shell). Manage packages with SPM alone, and generate the project file from XcodeGen's `project.yml` (or Tuist) instead of editing it by hand. The target graph has to be reviewable as text for decisions about layers and targets to show up in pull requests.

**Owning state.** Environment injection is a reference too. A file with `@Environment(TodoStore.self) var store` (or `@EnvironmentObject var store: TodoStore`) refers to `TodoStore`, so a Semantic Component must have no environment objects. Creating a Store with `@State` (or `@StateObject`) is ownership. Global Stores are created only in the App Shell, and state scoped to a screen only in a Feature Block. A Route Surface that creates a Store is a violation. Features are assembled only from parent to child within the same domain tree (`today` → `today/mood`), and pieces that siblings share are moved down into Semantic Components.

**Observable models.** If the deployment target is iOS 17, macOS 14, watchOS 10 or later, `@MainActor` + `@Observable` is the default ([Apple's migration guide](https://developer.apple.com/documentation/swiftui/migrating-from-the-observable-object-protocol-to-the-observable-macro)). If you support older targets, use `ObservableObject` + `@Published`. The two models differ in property wrappers and in what triggers an update, so use only one per project; if the project has chosen the other one, record that decision as a project constraint so it takes precedence over the kit's default. For example, an app that has decided to stay on `ObservableObject` until it raises its target OS treats that decision as the standard.

**Concurrency.** Every Store a view touches is `@MainActor`. The goal is to isolate I/O in an `actor {Name}Repository`, return the results to the main-actor Store, and make model structs `Sendable`. This does not mean that apps using this profile already work that way. Do not turn on Swift 6's strict concurrency checking all at once; go `SWIFT_STRICT_CONCURRENCY = targeted` → `complete` → language mode 6 ([Adopting Swift 6](https://developer.apple.com/documentation/swift/adoptingswift6)).

**Names.** Follow the [Swift API Design Guidelines](https://www.swift.org/documentation/api-design-guidelines/), which differ from the kit's default in places. Enum cases and constants are lowerCamelCase (`static let graceDays`), not `UPPER_SNAKE`. Screen state values are `{Name}UiState` and state owners are `{Name}Store`; on mobile, ViewModel means a state owner, so do not use that name for value types. Do not use the suffixes `Manager`, `Helper` or `Impl`. A file is named after the top-level type it holds.

**Tokens.** The source of truth for tokens is the repository's `tokens.json`, and the Swift token files are generated from it. Views use only alias names, never hex colours, system fonts or raw numbers. A temporary value gets a deadline with `/// @strata:token-exception {reason} until YYYY-MM-DD`.

**Order of adoption.** Create `.strata/layer-map.yaml` from the profile's `layer-map.yaml.template` (`variant: mobile`), use `check-swift-layers.py --summary` to bring unclassified files to zero, then look at violations with `--all`. Sort violations into ones to fix now, ones to keep as exceptions along with a decision, and ones to freeze with `--write-baseline` so only new ones are blocked. In CI, run `--all --style --ignore-known`. The list of templates is in the [enforcement template guide](../../../profiles/frontend.swiftui/enforcement/README.md).

**Cards the profile turns on by default.** Two cards come in as should cards: "Frontend layers from foundation to app shell" and "Design values come from tokens and variants".

**Markers.** They go in `///` doc comments: `/// @strata:layer Contract`. What markers are is explained in [Layers and names](../../concepts/layers-and-naming.md).
