---
title: Profiles
status: ready
generated: true
---

# Profiles

> This page is generated from the sources — do not edit it by hand.

Per-stack bundles. Active means a checker for the profile's rules has run on a real project and left a record.

| Profile | Title | Status | Layers | Checkers |
|---|---|---|---|---|
| `backend.go-service` | Backend service in Go | draft | layer directories under internal/ with one package per concern — kit (L1), platform (LM1), dataservice/<concern> (L2), coordinate/<concern> (LM2), usecase/<concern> (L3), handler (Route) | depguard, go vet, staticcheck, go test ./... |
| `backend.kotlin-spring-cqrs` | Backend: Kotlin, Spring, CQRS layers | active | L1 → LM1 → L2 → LM2 → L3 → Route | archunit |
| `backend.typescript-nest` | Backend service in TypeScript (NestJS) | draft | folders and file suffixes under src/<domain>/, with Nest or without — data/ (L2 repository·template·command·query services), coordinate/ (LM2), *.composite-service.ts·listener·task (L3), *.controller.ts (Route); in a Nest project the domain is also a Nest module, its providers come from the container and its exports publish only its contract | structcheck (tools/strata/nestcheck.py, run by npm test — enforcement/install.yaml), tsc --noEmit |
| `cli.go` | CLI or daemon in Go | active | cmd → internal (ports/adapters by package) | depguard, go vet |
| `core.generic` | Core only (no stack profile) | active | none declared; rec.architecture.no-layer-violation is explained and marked not applicable | - |
| `frontend.next-web` | Frontend: Next.js web layers | active | Foundation → Contract → DataState → Primitive UI → Semantic Component → Feature Block → Route Surface → App Shell | dependency-cruiser |
| `frontend.swiftui` | Frontend: SwiftUI app | active | Foundation → Contract → DataState → Primitive UI → Semantic Component → Feature Block → Route Surface → App Shell | swift-format, swiftlint, check-swift-layers |
| `service.rust` | Service or native shell in Rust | draft | module path, in a single crate or a workspace — kit (L1), domain (L1 domain + ports), infra (LM1 + L2 data access), app (L2 services, LM2, L3), api (Route); top-level modules of a single crate, crates of the same names in a Cargo workspace; app must not use infra | cargo fmt --check, cargo clippy --no-deps -- -D warnings, cargo test |
