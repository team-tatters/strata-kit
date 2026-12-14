---
title: Rust 约定
status: ready   # draft | ready — 只有 ready 页面会公开
translated_from: 551b84e31376
---

# Rust 约定

## 摘要

这是为用 Rust 编写服务、原生外壳（Tauri）或小工具的人准备的查阅页：如何把层放到模块和 crate 中，如何守住层的方向。配置文件（profile）是 `service.rust`，目前仍是 draft，意思是文档和规则已经有了，工具包里也有面向单一 crate 的层检查，但还没有在真实项目中运行这项检查的记录。2026-12-12，这项检查在按本约定布局的五棵代码树上没有报出任何违规，手工加入的违规则全部报出。

层通过五个**模块路径**（`kit`·`domain`·`infra`·`app`·`api`）体现。这在任何项目中都成立。在单一 crate 中是 crate 的顶层模块，在 Cargo workspace 中是同名的 crate。在 workspace 中，import 未在 `Cargo.toml` 中声明的依赖会导致编译错误，因此层的方向由编译器来守。单一 crate 就保持为单一 crate，只有当改成 workspace 本身就是任务时才改。无论哪一种，关键都在于让 `app` 不知道 `infra`。不是命令与查询形状的小工具和 Tauri 外壳，在一个 crate 内用模块和可见性来划分入口、核心、适配器的职责。

已经把存储和用例放在各自的模块或 crate 中的项目，保留该布局。只有入口文件和配置的项目，或者所有文件都平铺在 `src/` 中的项目，视为没有布局，按上面的模块放置。属于哪一种，要在第一次修改之前写进 `.strata/layer-map.yaml`。

职责划分与其他语言相同。数据访问层（L2）只做简单的数据控制，不自己开启事务。用例组合层（L3）把多个调用组合起来、做计算、整理成响应形状，并为需要一次保存的那一组开启事务。

完整规则见[层文档](../../../../profiles/service.rust/docs/zh/backend-rust-layers.md)和[代码风格文档](../../../../profiles/service.rust/docs/zh/backend-rust.md)。

## 表

服务的模块与层的对应关系如下。在 workspace 中是同名的 crate。

| 模块 | 层 | 内容 | 可引用的模块 |
|---|---|---|---|
| `kit` | 无依赖组件层 (L1) | 纯函数、错误码、分页类型 | 无（serde 之类） |
| `domain` | L1（领域）与端口 | 实体、值对象、不变式检查、存储 trait | `kit` |
| `infra` | 共享基础层 (LM1)、数据访问层 (L2) 下段 | DB 连接池与事务、端口实现 | `kit`, `domain` |
| `app` | L2 上段、领域协调层 (LM2)、用例组合层 (L3) | CommandService、QueryService、Coordinator、UseCase | `kit`, `domain` |
| `api`、`main` | 请求入口层 (Route) | axum 路由与处理器，把实现注入 `app` 的组装 | `app`, `infra`, `kit` |

不是命令与查询形状的小工具和 Tauri 外壳，把一个 crate 这样划分。

| 模块 | 负责 |
|---|---|
| `main.rs`·`lib.rs` 的组装部分 | 配置、创建适配器、向 Tauri `Builder` 注册状态和命令 |
| `commands`（Tauri）或 `cli` | 请求入口层。`#[tauri::command]` 函数只做输入校验和响应转换，然后调用核心 |
| 核心模块 | 工作本身。所需的外部功能用 trait 定义 |
| 适配器模块 | 文件·网络·进程·存储。用 `pub(crate)` 对 crate 外隐藏 |

各条边界由以下工具守住。

| 什么 | 工具 |
|---|---|
| workspace 的层方向（从 `app` 到 `infra` 的依赖等） | 各 crate 的 `Cargo.toml` 依赖声明——编译时 |
| 单一 crate 中层模块之间的方向、引用另一个领域的用例的用例 | 工具包的层检查——用 `"$STRATA_PYTHON" "$STRATA_KIT/tools/install_checks.py" . --apply` 安装 `tools/strata/check_rust_layers.py` 和 `tests/strata_layers.rs` 后，`cargo test` 会运行这项检查。通过 `super::` 写的路径、重新导出、宏生成的路径不检查——评审 |
| crate 外暴露 | `pub(crate)`、私有模块 |
| 同一 crate 内模块之间的其他引用（例如同一模块的两个服务互相使用） | 编译器和层检查都管不住——可见性和评审 |
| 格式、lint、测试 | `cargo fmt --check`, `cargo clippy --no-deps -- -D warnings`, `cargo test` |

## 补充

**用可见性区分段。** 只导出下一层需要的东西，其余的边界用可见性来表示。在 workspace 中，只有要导出给其他 crate 的才用 `pub`，只在 crate 内使用的用 `pub(crate)`，模块内部的保持私有。在单一 crate 中，只有 crate 自身的接口是 `pub`，层向下一层展示的东西用 `pub(crate)`，只有自己模块使用的保持私有或用 `pub(super)`。例如在 workspace 中把 `app` 中按实体划分的写入辅助函数设为 `pub(crate)`，`api` 就无法直接调用。在服务中，`infra` 同时装着公共基础和 L2 下段，两者之间不靠编译器，而靠模块可见性和评审来守。

**用例之间互不使用。** 两个用例共用的东西下沉为 `app::<关注点>::coordinator` 的组合，由各个用例调用它。组合不持有状态，也不开启事务。

**端口与异步。** 端口是由使用方（`domain` 或核心模块）拥有的 trait。在公开 trait 中直接写 `async fn`，就无法保证返回的 future 是 `Send`，编译器会发出 `async_fn_in_trait` 警告，在 `-D warnings` 门禁下变成错误。要在 tokio 多线程中使用的端口，在返回类型上写明 `Send`（[Rust 博客](https://blog.rust-lang.org/2023/12/21/async-fn-rpit-in-traits.html)）。

```rust
pub trait OrderStore {
    fn insert(&self, order: NewOrder) -> impl Future<Output = Result<OrderId, StoreError>> + Send;
}
```

只有在需要运行时替换实现、因而需要 `Arc<dyn Trait>` 时才用 `async-trait` crate。接口用的 trait 只在需要替换的边界上定义，不为了把代码归拢而定义。

**事务。** L2 的 `OrderCommandService` 不自己开启事务，而是在传入的事务（比如 `&mut sqlx::Transaction`）中执行。存储只接收事务，不提交。用例（L3）开启事务、调用多个 L2 之后提交。读取时，`OrderQueryService` 用 `sqlx::query_as!` 把查询结果直接装进 DTO，可以不经过领域实体。

**Tauri 命令的错误。** `#[tauri::command]` 的错误会被序列化后传给界面。不要用 `Result<_, String>` 把它揉成一团，而是给用 `thiserror` 定义的错误类型实现 `serde::Serialize`，让界面能区分错误种类。

**命名、错误与工具。** 命名遵循 [Rust API Guidelines](https://rust-lang.github.io/api-guidelines/naming.html)（`as_`·`to_`·`into_`、不带 `get_` 的 getter、`new`·`try_new`、`Ext` 后缀）。单纯的缺失用 `Option`，调用方需要知道原因时用 `Result`，bug 和不变式被破坏用 `panic!`；库的错误用 `thiserror`，二进制的错误用 `anyhow`。用 `?` 或写明原因的 `expect("...")` 代替 `unwrap()`。格式采用 [rustfmt](https://rust-lang.github.io/rustfmt/) 默认值，`cargo clippy` 零警告是 CI 门槛，每个 `unsafe` 块都要用 `// SAFETY:` 写明原因。workspace 共用的 lint 在 `[workspace.lints]` 中写一次，支持的最低 Rust 版本用 `rust-version` 写明。

**记录检查结果。** 把安装在单一 crate 中的层检查像 `"$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family layers -- python3 tools/strata/check_rust_layers.py .` 这样包装后，每次运行的结果都会留在 vault 中。工作区不需要这项检查，方向由各 crate 的 `Cargo.toml` 守住。详见[包装已有检查器](../../guides/wrap-an-existing-checker.md)。本页的工具包命令写作 `"$STRATA_PYTHON" "$STRATA_KIT/…"`。在 Claude Code 会话中，这两个值由插件设置；在会话之外，`sh <plugin>/hooks/run.sh where` 会显示它们（[安装](../../getting-started/01-install.md)）。

**标记。** 写在文档注释中。文件的层写作 `/// @strata:layer L2`，连服务名一起写时写作 `/// @strata:port L2-OrderQueryService`。标记是什么，见[层与命名](../../concepts/layers-and-naming.md)。
