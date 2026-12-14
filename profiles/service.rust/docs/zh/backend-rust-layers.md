# 后端 Rust — 概念模型的投影

> 正本: strata-kit `profiles/service.rust/docs/zh/backend-rust-layers.md` (2026-10-29, DEC-2026-10-29-06 — 布局的基础于 2026-12-11 改为模块路径, DEC-2026-12-11-09)
> 概念模型: `core/docs/zh/architecture/backend-cqrs.md` · 代码风格与标记: `profiles/service.rust/docs/zh/backend-rust.md` (以 Google Rust Style Guide 为基础, DEC-2026-10-22-01)

## 摘要

- 层以**模块路径**(`kit`、`domain`、`infra`、`app`、`api`)体现。这在任何项目中都成立: 在单一 crate 中是 crate 的顶层模块(`src/kit`、`src/domain`、`src/infra`、`src/app`、`src/api`),在 Cargo 工作区中是同名的 crate。
- 工作区是叠加在其上的更强的载体。如果没有在 `Cargo.toml` 中声明依赖,import 本身就是编译错误,因此层的方向在**编译期**由编译器来守。单一 crate 就保持为单一 crate — 只有当改成工作区本身就是任务时才改。
- 基准技术栈: `axum`(HTTP)、`tokio`(运行时)、`sqlx`(编译期校验的 SQL)、`serde`、`thiserror`(库错误)/`anyhow`(二进制错误)、`tracing`。
- 模块(在工作区中是 crate)名称采用 Rust 阵营常见的词汇(domain、app、infra、api),各自对应概念层的哪一层由下表规定。标记(`@strata:layer`)使用概念层名称。
- trait 只放在需要替换的边界(仓储端口、外部系统)。不要为了归拢代码而创建(backend-rust.md)。

## 布局

在单一 crate 中,五个层是 `src/` 下的模块。在工作区中,同样的五个是 `crates/` 下的 crate(`[workspace] members = ["crates/*"]`),下面的"依赖"写在各 crate 的 `Cargo.toml` 中。

```
src/
  main.rs (或 lib.rs)     五个模块按需要逐个声明。创建 infra 的实现并传给 app 的装配
  kit/          L1      纯函数、错误码、分页类型。依赖: 无(至多 serde)
  domain/       L1(领域)、端口  实体、值对象、不变式检查、纯计算、仓储 trait(端口)。依赖: kit
  infra/        LM1、L2 下层  sqlx PgPool、事务、端口实现(Repository、查询)。依赖: kit, domain
  app/          L2 上层、LM2、L3  CommandService、QueryService、Coordinator、UseCase。依赖: kit, domain (不知道 infra)
  api/          Route   axum Router、处理器、提取器、响应转换。依赖: app, infra, kit
```

| 概念层 | 模块(在工作区中是同名的 crate) | 名称示例 |
|---|---|---|
| L1 | `kit`、`domain::<领域>` 的类型与自由函数 | `PageRequest`, `fn convert_unit(...)` |
| LM1 | `infra::db` | `PgPool` 配置, `with_tx` |
| L2 下层 | `infra::<领域>` — 端口实现 | `PgOrderRepository`, `order_queries.rs` |
| L2 上层 | `app::<领域>::{command, query}` | `OrderCommandService`, `OrderQueryService` |
| LM2 | `app::<关注点>::coordinator` | `PaymentCoordinator` |
| L3 | `app::<领域>::usecase` | `OrderCommandUseCase` |
| Route | `api::<领域>`、`main` | `async fn create_order(State(app): State<AppState>, Json(body): Json<CreateOrder>)` |

- 关键在于 `app` 不依赖 `infra`。`app` 只看 `domain` 的端口 trait,实现由唯一的装配点(`main`,如果是库则为 crate 的入口函数)创建并注入。在工作区中,这个方向由 `Cargo.toml` 强制。在单一 crate 中,编译器守不住这个方向,由 `cargo test` 运行的层检查(见下面的强制执行表)来守。不在 `src/app` 下写 `use crate::infra`,不在 `src/domain` 和 `src/kit` 下写 `use crate::app`、`use crate::infra`。
- 只导出下一层需要的东西,其余的边界用**可见性**表达。在工作区中,只有要导出给其他 crate 的才用 `pub`,只在 crate 内使用的用 `pub(crate)`,模块内的保持私有。例如 `app` 中以实体为单位的写入辅助函数用 `pub(crate)`,使 `api` 无法直接调用。在单一 crate 中,只有 crate 自身的接口是 `pub`,层向下一层展示的东西用 `pub(crate)`,只有自己模块使用的保持私有或用 `pub(super)` — Repository 结构体在 `infra::<领域>` 中保持私有,通过端口触达。
- 实体是 `domain::<领域>` 的类型,使用实体自身的名称(`Item` — 不加 `Entity`、`Model` 后缀)。`app` 处理实体,并可以把它传给调用自己的一方,实体在入口(Route)之前止步。只搬运列的行结构体在 `infra::<领域>` 中保持私有。
- **已有代码。** 如果读写存储的部分,以及调用它来完成一件事的部分,已经放在各自的模块或 crate 中,就遵循该布局,不重新铺设。如果只有入口文件、收到的契约类型、配置和测试工具,或者所有文件都平铺在 `src/` 中,那就是没有布局,按上面的模块放置。属于哪一种,要在第一次修改之前写进 `.strata/layer-map.yaml`。
- L2 是**每个实体一套**: 每张表有自己的端口和 `infra` 中的 Repository,有自己的 `<Entity>CommandService` 和 `<Entity>QueryService`。
- 同层引用禁令(服务 ↔ 服务、用例之间)属于 `app` 内部的模块边界,编译器无法拦截。单一 crate 的层检查会报告引用另一个领域的用例的用例,但不看同一模块的两个服务互相使用。后者靠可见性和评审来保证。两个用例共用的东西,不互相调用,而是下沉为 `app::<关注点>::coordinator` 的组合。

## 端口与命令、查询

```rust
// src/domain/order/port.rs (在工作区中是 crates/domain/src/order/port.rs) — 端口(由使用方拥有)
pub trait OrderStore: Send + Sync {
    // 公开 trait 中的 async fn 会产生 async_fn_in_trait 警告(在 -D warnings 下成为错误),因此写成标明 Send 的形式
    fn insert(&self, tx: &mut Tx, new: NewOrder) -> impl Future<Output = Result<OrderId, StoreError>> + Send;
}

// src/app/order/usecase.rs — L3
pub struct OrderCommandUseCase<S: OrderStore, P: PaymentAuthorizer> {
    cmd: OrderCommandService<S>,
    payments: P,
}
```

- 写: `OrderCommandService` 不自己开启事务,而是在传入的事务(`domain` 中的抽象,或由 `infra` 传入的句柄)中执行。存储只接收事务,不提交。事务由用例(L3)开启并提交(DEC-2026-12-09-11)。
- 读: `OrderQueryService` 用 `sqlx::query_as!` 把连接结果直接放入 DTO。读取模型不必经过领域实体。
- 端口默认如上例所示,用 `-> impl Future<Output = …> + Send` 返回(Rust 1.75+)加泛型来写。原生 `async fn` trait 不能作为 `dyn` 使用,所以如果因为需要在运行时替换实现而必须用 `Arc<dyn Trait>`,就使用 `async-trait` crate。

## 只有一个 crate 的工具与 Tauri 外壳

不是命令与查询形状的小工具和 Tauri 外壳,在一个 crate 内用模块和可见性划分入口、核心、适配器的职责(DEC-2026-12-09-12)。带有存储状态的服务,即使只有一个 crate,也按上面的五个模块放置。

| 模块 | 职责 |
|---|---|
| `main.rs`·`lib.rs` 的组装部分 | 配置、创建适配器、向 Tauri `Builder` 注册状态和命令 |
| `commands`(Tauri) 或 `cli` | 请求入口层 — `#[tauri::command]` 函数只做输入校验和响应转换,然后调用核心 |
| 核心模块 | 工作本身。外部功能用 trait(端口)定义 |
| 适配器模块 | 文件·网络·进程·存储。用 `pub(crate)` 隐藏 |

- Tauri 命令的错误会被序列化后传给界面。不用 `Result<_, String>`,而是给 `thiserror` 错误类型实现 `serde::Serialize`,让界面能区分错误种类。
- 在一个 crate 内,编译器无法阻止模块之间的方向。适配器设为 `pub(crate)`,核心是否直接调用适配器靠评审来看。

## 强制执行

| 对象 | 工具 |
|---|---|
| 层的方向(禁止 `app` → `infra` 等) | 工作区: 各 crate `Cargo.toml` 中的依赖声明 — 编译期。不为了让 import 通过编译而添加依赖,而是移动代码 |
| 单一 crate 中层模块之间的方向、引用另一个领域的用例的用例 | 编译器守不住 — 由 `cargo test` 运行的层检查来守。`python3 $STRATA_KIT/tools/install_checks.py . --apply` 安装 `tools/strata/check_rust_layers.py` 和 `tests/strata_layers.rs`。表中不允许的 `crate::<层>` 路径就是违规,要移动代码。不检查: 通过 `super::` 写的路径、重新导出、宏生成的路径、同一模块的两个服务互相使用 — 可见性和评审。工作区不需要这项检查 |
| 对 crate、模块外暴露 | `pub(crate)`、`pub(super)`、私有模块 |
| 格式、lint | `cargo fmt --check`, `cargo clippy --no-deps -- -D warnings` |
| 测试 | `cargo test`,借助 `sqlx` 离线元数据(`cargo sqlx prepare`)在 CI 中也校验查询 |

## 标记

在文档注释中使用概念层名称书写(`backend-rust.md` §Strata 标记):

```rust
/// @strata:port L2-OrderQueryService
pub struct OrderQueryService { … }
```
