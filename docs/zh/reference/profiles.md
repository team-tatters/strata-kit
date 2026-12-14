---
title: 配置文件
status: ready
generated: true
---

# 配置文件

> 本页由源文件生成 — 不要手工编辑。

按技术栈划分的组合。active 表示该配置文件规则的检查器已在真实项目上运行并留下记录。

| 配置文件 | 名称 | 状态 | 层 | 检查器 |
|---|---|---|---|---|
| `backend.go-service` | Go 后端服务 | draft | layer directories under internal/ with one package per concern — kit (L1), platform (LM1), dataservice/<concern> (L2), coordinate/<concern> (LM2), usecase/<concern> (L3), handler (Route) | depguard, go vet, staticcheck, go test ./... |
| `backend.kotlin-spring-cqrs` | 后端：Kotlin、Spring、CQRS | active | L1 → LM1 → L2 → LM2 → L3 → Route | archunit |
| `backend.typescript-nest` | TypeScript 后端服务 (NestJS) | draft | folders and file suffixes under src/<domain>/, with Nest or without — data/ (L2 repository·template·command·query services), coordinate/ (LM2), *.composite-service.ts·listener·task (L3), *.controller.ts (Route); in a Nest project the domain is also a Nest module, its providers come from the container and its exports publish only its contract | structcheck (tools/strata/nestcheck.py, run by npm test — enforcement/install.yaml), tsc --noEmit |
| `cli.go` | Go CLI 或守护进程 | active | cmd → internal (ports/adapters by package) | depguard, go vet |
| `core.generic` | 仅核心（无技术栈配置） | active | none declared; rec.architecture.no-layer-violation is explained and marked not applicable | - |
| `frontend.next-web` | 前端：Next.js Web 分层 | active | Foundation → Contract → DataState → Primitive UI → Semantic Component → Feature Block → Route Surface → App Shell | dependency-cruiser |
| `frontend.swiftui` | 前端：SwiftUI 应用 | active | Foundation → Contract → DataState → Primitive UI → Semantic Component → Feature Block → Route Surface → App Shell | swift-format, swiftlint, check-swift-layers |
| `service.rust` | Rust 服务或原生外壳 | draft | module path, in a single crate or a workspace — kit (L1), domain (L1 domain + ports), infra (LM1 + L2 data access), app (L2 services, LM2, L3), api (Route); top-level modules of a single crate, crates of the same names in a Cargo workspace; app must not use infra | cargo fmt --check, cargo clippy --no-deps -- -D warnings, cargo test |
