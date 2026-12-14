# 后端 Go — 概念模型的投影

> 正本: strata-kit `profiles/backend.go-service/docs/zh/backend-go.md` (2026-10-29, DEC-2026-10-29-06 — 布局于 2026-12-11 改为层包, DEC-2026-12-11-09)
> 概念模型: `core/docs/zh/architecture/backend-cqrs.md` — 层的含义、依赖方向、同层引用禁令以该文档为正本。本文档只规定在 Go 中如何体现这些内容。

## 摘要

- Go 的封装单位是**包**。因此层以 `internal/` 下的**包路径**体现: 每一层有一个目录(`kit`、`platform`、`dataservice`、`coordinate`、`usecase`、`handler`),一个关注点(领域或其一部分)就是其中的一个包。因为层就是包,方向由编译器和 import 检查来守,而不是靠评审。
- 每个领域设一个功能包、层以其中的**角色文件**(`store.go`、`command.go`、`query.go`、`usecase.go`、`http.go`)体现的布局不是默认布局。它只作为已经按这种布局承载存储和用例的项目原样保留的布局而存在(见下文布局一节的"已有代码")。
- 基准技术栈: 标准库 `net/http`(Go 1.22 模式路由)、`pgx`、`sqlc`(从 SQL 生成带类型的查询函数)、`log/slog`。框架(gin、echo)可选,投影相同。
- 接口由**使用方**定义,并保持小("accept interfaces, return structs")。这与六边形架构中端口归使用方所有的原则相同。不为每个结构体预先创建接口。
- 边界由编译器(禁止循环 import)、`internal/` 目录、小写标识符和 `depguard`(golangci-lint)来拦截。

## 布局

```
cmd/api/main.go                 Route 装配 — 启动服务器、连接依赖(手写 DI)。唯一选择实现的地方
internal/
  kit/                          L1 — 纯函数、错误码、值类型、关注点之间互相展示的小类型 (不 import 框架)
  platform/                     LM1 — db 连接池、事务辅助(WithTx)、配置、日志配置 (pgxpool, slog)
  dataservice/
    order/                      L2 — 拥有一个关注点的表的包: 小写 store、CommandService、QueryService、实体类型
      models.go                 不是实体的类型 — 读模型、服务向上传递的状态与结果类型
      internal/db/              sqlc 生成物
    ledger/ …
  coordinate/
    payment/                    LM2 — 多个用例共用的组合 (仅在第二个用例需要时)
  usecase/
    order/                      L3 — 用例: 组合数据服务、做计算、整理结果、开启事务
  handler/                      Route — 处理器: 校验、响应转换、错误映射,只 import usecase
```

| 概念层 | 在 Go 中 | 名称 | 可以引用的对象 |
|---|---|---|---|
| L1 | `internal/kit`,每种外部技术(令牌签名、邮件、对象存储)各有一个封装它的包 | `PageRequest`, `func Convert(...)` | 不引用本模块的任何东西 |
| LM1 | `internal/platform` | `NewPool`, `WithTx` | L1 |
| L2 下层 | `internal/dataservice/<关注点>` 的 store — sqlc `Queries` 的封装 | `type store struct{ q *db.Queries }` (小写: 对包外隐藏) | L1、LM1 — 不能引用其他 `dataservice` 包 |
| L2 上层 | 同一个包中的服务类型 | `order.CommandService`, `order.QueryService` (一个包里有多张表时为 `ItemCommandService`、`ItemQueryService`) | 同上 |
| LM2 | `internal/coordinate/<关注点>` | `PaymentCoordinator` | L2 及以下 — 不能引用其他 `coordinate` 包 |
| L3 | `internal/usecase/<关注点>` | `type CommandCompositeService struct` | LM2、L2、L1 — 不能引用其他 `usecase` 包 |
| Route | `internal/handler`, `cmd/<app>` | `func (h *Handler) CreateOrder(w, r)` | L3 |

- 数据服务包以**关注点**命名,而不是以表命名(`dataservice/order`、`dataservice/ledger`)。支撑同一个关注点的多张表可以放在同一个包里,但每张表**有且只有一个所有者**,其他包既不读也不写这张表。无论代码中如何归组,schema 都按**每张表一个文件**(`<table>.sql` 或 `<table>.hcl`)存放,并在每个文件中写明作为所有者的数据服务。
- store 是**小写类型**,其他包无法使用。用例触及 store 的代码无法通过编译。sqlc 生成的代码总是以大写导出,因此放在 `internal/dataservice/<关注点>/internal/db` 中,用 Go 的 `internal` 规则隐藏起来。
- 描述一条已存储的行的形状的类型,使用实体自身的名称(`Order` — 不加 `Row`、`Entity`、`Model` 后缀)。如果规格已经给出了该表的行的类型,那个类型就是实体。实体可以上行到调用服务的层,在入口(Route)之前止步。
- 同一个包内的两个服务互相使用,编译器和 import 检查都看不到。**同层引用禁令靠评审和包的测试来保证**: L2 上层的类型不互相作为字段持有,`store` 不知道服务类型。
- 避免名称重复(stutter): 用 `order.CommandService`,而不是 `order.OrderService`。层已经在路径里,所以不在包名中重复(用 `dataservice/order`,而不是 `dataservice/orderdata`)。不创建 `util`、`common`、`helper`、`manager` 包。
- **已有代码。** 是否已有布局,不看文件是否存在,而看代码已经承载了什么。如果读写存储的部分,以及调用它来完成一件事的部分,已经放在各自的包或角色文件中,那就是已有布局。这时遵循该布局和项目自己的 import 规则,不重新铺设已有的包,也不把数据服务按表拆开(只有当这本身就是任务时才做)。如果只有入口文件、收到的契约类型、配置和测试工具,或者所有东西都平铺在一个包里,那就是没有布局,按上表放置。属于哪一种,要在第一次修改之前写进 `.strata/layer-map.yaml`,之后的会话读取该文件。每张表一个所有者、禁止横向 import、下文的构造函数规则,无论哪一种情况都从第一次修改起遵守。

## 依赖与接口

```go
// internal/usecase/order/place.go — L3
type CommandCompositeService struct {
    pool     *pgxpool.Pool
    orders   *orderdata.CommandService          // internal/dataservice/order
    payments *paymentcoord.PaymentCoordinator   // internal/coordinate/payment — 其他用例也使用的组合
}

func NewCommandCompositeService(pool *pgxpool.Pool, orders *orderdata.CommandService, payments *paymentcoord.PaymentCoordinator) *CommandCompositeService {
    return &CommandCompositeService{pool: pool, orders: orders, payments: payments}
}

func (s *CommandCompositeService) PlaceOrder(ctx context.Context, in PlaceOrderInput) (PlaceOrderResult, error) {
    var out PlaceOrderResult
    err := platform.WithTx(ctx, s.pool, func(tx pgx.Tx) error {
        o, err := s.orders.Create(ctx, tx, in.toNew())
        if err != nil { return err }
        out = resultOf(o)
        return s.payments.Authorize(ctx, tx, o.ID, in.Total)
    })
    return out, err
}
```

- `dataservice` 包之间、`coordinate` 包之间、`usecase` 包之间互不 import(禁止 L3 ↔ L3)。Go 禁止循环 import,因此加上这些规则,依赖只会向下。用例只能向下触及其他关注点: 调用该关注点的数据服务,或者经过两个用例共同调用的组合(`<Concern>Coordinator`)。不要为了绕开这条禁令而把一个用例作为接口传给另一个用例 — 应把共用的部分下沉为组合。
- 组合不持有状态,也不开启事务。它在调用方开启的事务内执行。
- 不要为每个结构体预先创建接口。接口只放在需要替换(测试替身、其他实现)的边界上。
- 由 `cmd/<app>/main.go` 创建所有东西并把实现传下去。其他地方不选择实现。
- 在自身的包之外,类型通过构造函数(`New<Type>(...)`)创建,而不是用结构体字面量。给一个已经在别处被创建和使用的类型增加依赖时,现有的装配必须不经修改就能继续运行: 由构造函数提供默认值,或者从该类型已经持有的东西中取得。新增的字段在未被填充时不得 panic(缺少字段的结构体字面量在 Go 中可以通过编译,到运行时才失败)。

## 命令与查询

- 写: `CommandService` 的方法不自己开启事务,而是在传入的事务内执行(把自己包的 sqlc `Queries` 绑定到该事务上使用)。由用例(L3)用 `platform.WithTx` 开启这一组并向下传递(DEC-2026-12-09-11)。
- 读: `QueryService` 可以直接返回 sqlc 生成的查询函数(含连接)的结果。不必经过实体类型,这样的读模型放在 `models.go` 中。
- 入口: 处理器接收和输出的是为此目的定义的类型,而不是实体。只在那里使用的类型,加上区分输入与输出的后缀(`Req`、`Res`,或 `Params`、`Result`)。

## 强制执行

| 对象 | 工具 |
|---|---|
| 层的方向,`dataservice`、`coordinate`、`usecase` 各自的包之间禁止 import,`handler` 只 import `usecase`,`kit` 不 import 本模块的任何东西 | `golangci-lint` 的 `depguard` 规则(按包路径)。安装一次: `python3 $STRATA_KIT/tools/install_checks.py . --set MODULE=<模块路径> --apply`。使用 `go-arch-lint` 的项目把同样的规则写在那一边 |
| 保留角色文件布局的项目的 import 规则 | 在同一条安装命令上加 `--choice depguard-rolefiles` |
| 阻止对包外暴露 | 小写标识符、`internal/` — 无需另行检查 |
| 循环依赖 | 编译器 |
| 同一个包内两个服务之间的引用 | 无工具 — 评审和包的测试 |
| 格式与静态检查 | `gofmt`, `go vet`, `staticcheck` |
| 测试 | `go test ./...` (store 使用 testcontainers 的真实 PG) |

检查拦下某个 import 时,要改的是设计,而不是检查。模板和验证记录在 `profiles/backend.go-service/enforcement/README.md` 中。

## 标记

Go 把标记放在 godoc 注释中,不带 `@`(`core/rules/naming-convention.yaml` markers.language_format.go,`core/docs/zh/conventions/strata-markers.md`):

```go
// strata:port L2-QueryService
type QueryService struct{ … }
```
