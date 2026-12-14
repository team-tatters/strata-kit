---
title: 프로필
status: ready
generated: true
---

# 프로필

> 이 문서는 원천에서 생성된다 — 손으로 고치지 않는다.

스택별 묶음. active 는 실제 프로젝트에서 검사기가 돈 기록이 있는 프로필이다.

| 프로필 | 이름 | 상태 | 레이어 | 검사기 |
|---|---|---|---|---|
| `backend.go-service` | Go 백엔드 서비스 | draft | layer directories under internal/ with one package per concern — kit (L1), platform (LM1), dataservice/<concern> (L2), coordinate/<concern> (LM2), usecase/<concern> (L3), handler (Route) | depguard, go vet, staticcheck, go test ./... |
| `backend.kotlin-spring-cqrs` | 백엔드: Kotlin·Spring·CQRS 레이어 | active | L1 → LM1 → L2 → LM2 → L3 → Route | archunit |
| `backend.typescript-nest` | TypeScript 백엔드 서비스 (NestJS) | draft | folders and file suffixes under src/<domain>/, with Nest or without — data/ (L2 repository·template·command·query services), coordinate/ (LM2), *.composite-service.ts·listener·task (L3), *.controller.ts (Route); in a Nest project the domain is also a Nest module, its providers come from the container and its exports publish only its contract | structcheck (tools/strata/nestcheck.py, run by npm test — enforcement/install.yaml), tsc --noEmit |
| `cli.go` | Go CLI·데몬 | active | cmd → internal (ports/adapters by package) | depguard, go vet |
| `core.generic` | 코어만 (스택 프로필 없음) | active | none declared; rec.architecture.no-layer-violation is explained and marked not applicable | - |
| `frontend.next-web` | 프론트엔드: Next.js 웹 레이어 | active | Foundation → Contract → DataState → Primitive UI → Semantic Component → Feature Block → Route Surface → App Shell | dependency-cruiser |
| `frontend.swiftui` | 프론트엔드: SwiftUI 앱 | active | Foundation → Contract → DataState → Primitive UI → Semantic Component → Feature Block → Route Surface → App Shell | swift-format, swiftlint, check-swift-layers |
| `service.rust` | Rust 서비스·네이티브 셸 | draft | module path, in a single crate or a workspace — kit (L1), domain (L1 domain + ports), infra (LM1 + L2 data access), app (L2 services, LM2, L3), api (Route); top-level modules of a single crate, crates of the same names in a Cargo workspace; app must not use infra | cargo fmt --check, cargo clippy --no-deps -- -D warnings, cargo test |
