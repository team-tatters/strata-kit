---
title: Go 服务约定
status: ready   # draft | ready — 只有 ready 页面会公开
translated_from: 417944c3b16f
---

# Go 服务约定

## 摘要

这是为用 Go 编写后端服务的人准备的查阅页：如何用包来体现层，用什么来守住边界。配置文件（profile）是 `backend.go-service`，目前仍是 draft，意思是文档、规则和 import 检查模板已经有了，但还没有在真实项目中运行过的记录。命令行工具和守护进程使用另一个配置文件（`cli.go`），单独写在 [Go CLI · 守护进程约定](cli-go.md)中。

Go 的封装单位是包。因此层通过 `internal/` 下的**包路径**体现。每一层有一个目录（`kit`、`platform`、`dataservice`、`coordinate`、`usecase`、`handler`），一个关注点（领域或其一部分）就是其中的一个包。因为层就是包，方向由编译器和 import 检查来守。不为每个结构体预先定义接口（[模块布局](https://go.dev/doc/modules/layout)）。

每个领域设一个包、层通过包内的**角色文件**（`store.go`、`command.go`、`query.go`、`usecase.go`、`http.go`）体现的布局不是默认布局。已经按这种布局承载存储和用例的项目，原样保留该布局和自己的 import 规则。是否已有布局，按代码已经承载的内容来判断；只有入口文件和配置的项目，或者所有东西都平铺在一个包里的项目，视为没有布局，按下表放置。属于哪一种，要在第一次修改之前写进 `.strata/layer-map.yaml`。

职责划分与其他语言相同。数据访问层（L2）只做简单的数据控制，不自己开启事务。用例组合层（L3）把多个调用组合起来、做计算、整理成响应形状，并为需要一次保存的那一组开启事务。

边界由编译器（禁止循环 import）、`internal/` 目录和小写标识符，以及检查层包之间 import 的 `depguard` 规则来守住。同一包内的两个服务互相使用，任何 linter 都无法区分，因此靠评审来守。完整规则见 [Go 配置文件文档](../../../../profiles/backend.go-service/docs/zh/backend-go.md)。

## 表

各层的体现方式如下。

| 层 | 在 Go 中 | 命名示例 |
|---|---|---|
| 无依赖组件层 (L1) | `internal/kit` 包，每种外部技术各有一个包装它的包 | `PageRequest`, `func Convert(...)` |
| 共享基础层 (LM1) | `internal/platform`——数据库连接池、事务辅助、配置 | `NewPool`, `WithTx` |
| 数据访问层 (L2) 下段 | `internal/dataservice/<关注点>` 的 store——包装 sqlc 生成的查询函数的存储 | `type store struct{ q *db.Queries }` |
| 数据访问层 (L2) 上段 | 同一个包中的服务类型 | `order.CommandService`, `order.QueryService` |
| 领域协调层 (LM2) | `internal/coordinate/<关注点>` | `PaymentCoordinator` |
| 用例组合层 (L3) | `internal/usecase/<关注点>` | `CommandCompositeService` |
| 请求入口层 (Route) | `internal/handler`, `cmd/<app>` | `func (h *Handler) CreateOrder(w, r)` |

各条边界由以下工具守住。

| 什么 | 工具 | 当前状态 |
|---|---|---|
| 循环依赖 | 编译器 | 生效 |
| 包外暴露 | 小写标识符、`internal/` | 生效 |
| 层的方向、`dataservice`·`coordinate`·`usecase` 各自的包之间的 import、只应 import `usecase` 的 `handler`、不应 import 本模块任何东西的 `kit` | `depguard`（golangci-lint） | 有工具包模板——用 `"$STRATA_PYTHON" "$STRATA_KIT/tools/install_checks.py" . --set MODULE=<模块路径> --apply` 安装。保留角色文件布局的项目使用 `--choice depguard-rolefiles` |
| 同一包内两个服务之间的引用 | 无 | 评审 |
| 格式与静态检查、测试 | `gofmt`, `go vet`, `staticcheck`, `go test ./...` | 生效 |

## 补充

**命名。** 包名已经提供了上下文，所以不在名字里重复。不是 `order.OrderService`，而是 `order.CommandService`（[包名](https://go.dev/blog/package-names)）。层已经在路径里，所以也不在包名中重复（不是 `dataservice/orderdata`，而是 `dataservice/order`）。下段（`store`）用小写类型，让用例和处理器不能直接使用。其他包使用的只有服务类型以及实体、模型类型。`internal/kit` 只放内聚的组件，不要让它变成什么都往里装的 `util` 包。

**表的所有者。** 数据服务包以关注点命名，而不是以表命名，支撑同一个关注点的多张表可以放在同一个包里。每张表有且只有一个所有者，其他包既不读也不写这张表。无论代码中如何归组，schema 都按每张表一个文件（`<table>.sql` 或 `<table>.hcl`）存放。

**sqlc 生成的代码。** sqlc 总是把 `Queries` 和模型类型以大写导出，没有改成小写的设置。要让其他包不能直接使用生成的代码，就把它放在数据服务包下的 `internal/` 中，比如 `internal/dataservice/order/internal/db`。这样 Go 的 `internal` 规则会在编译阶段拦截来自该包之外的 import。

**接口在使用方定义，保持小巧。** “接受接口，返回结构体”这条 Go 惯例（[Code Review Comments](https://go.dev/wiki/CodeReviewComments#interfaces)）本身就是端口的归属原则。实现由 `cmd/<app>/main.go` 一处创建并传下去。接口只在需要换成测试替身或其他实现的边界上才定义。所以 `store` 是结构体而不是接口。工具包规则文件中的“Repository 是接口实现”是 JVM 的绑定，不适用于 Go。

**其他关注点。** `dataservice` 包之间、`coordinate` 包之间、`usecase` 包之间互不 import。用例只能向下触及其他关注点。要么调用该关注点的数据服务，要么经过两个用例共同调用的组合（`coordinate/<关注点>` 的 `<Concern>Coordinator`）。不为了绕开这条禁令而把一个用例作为接口传给另一个用例，而是把共用的部分下沉为组合。

**创建类型。** 在自身的包之外，类型通过构造函数（`New<Type>(...)`）创建，而不是用结构体字面量。给一个已经在使用的类型增加依赖时，要让现有的装配不经修改就能继续运行。由构造函数提供默认值，或者从该类型已经持有的东西中取得。这是因为缺少字段的结构体字面量在 Go 中可以通过编译，到运行时才失败。

**事务。** L2 的 `CommandService` 方法不自己开启事务，而是在传入的事务中执行。用例（`usecase/<关注点>`）通过 `platform.WithTx` 开启这一组，并在其中调用多个 L2。读取时，`QueryService` 可以把 sqlc 的查询结果直接返回，不必经过实体类型。处理器接收和输出的是为此目的定义的类型，而不是实体。

**错误与 context。** 遵循把失败作为值返回的 Go 惯例。附上上下文进行包装（`fmt.Errorf("place order: %w", err)`），调用方需要分辨的错误要能用 `errors.Is`·`errors.As` 检查（[Go 1.13 错误](https://go.dev/blog/go1.13-errors)）。`context.Context` 作为第一个参数接收，不放进结构体（[Code Review Comments](https://go.dev/wiki/CodeReviewComments#contexts)）。

**记录检查结果。** 把安装好的 linter 像 `"$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family layers -- golangci-lint run ./...` 这样包装后，每次运行的结果都会留在 vault 中。详见[包装已有检查器](../../guides/wrap-an-existing-checker.md)。本页的工具包命令写作 `"$STRATA_PYTHON" "$STRATA_KIT/…"`。在 Claude Code 会话中，这两个值由插件设置；在会话之外，`sh <plugin>/hooks/run.sh where` 会显示它们（[安装](../../getting-started/01-install.md)）。

**配置文件默认开启的卡片。** 因为这是带存储的服务，“删除只做软删除”卡片会在采纳提问中以开启状态被提议。

**标记。** Go 把标记放在 godoc 注释中，不带 `@`。文件的层写作 `// strata:layer L2`，连服务名一起写时写作 `// strata:port L2-QueryService`。标记是什么，见[层与命名](../../concepts/layers-and-naming.md)。
