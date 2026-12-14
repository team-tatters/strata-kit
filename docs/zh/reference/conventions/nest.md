---
title: NestJS 约定
status: ready   # draft | ready — 只有 ready 页面会公开
translated_from: 19275591889e
---

# NestJS 约定

## 摘要

这是为用 NestJS 编写后端的人准备的查阅页：如何把文件夹和文件、模块和 provider 对应到层，用什么来守住边界。配置文件（profile）是 `backend.typescript-nest`，目前仍是 draft，意思是文档和规则已经有了，但这个配置文件还没有检查器模板，也没有在真实项目中运行过的记录。

层通过 `src/<domain>/` 下的**文件夹和文件后缀**体现。无论有没有 Nest，这在任何 TypeScript 项目中都成立。在 Nest 项目中，领域同时也是 **Nest 模块**，下表中的类就是该模块的 provider。NestJS 的模块·DI·provider 结构与 JVM 相似，是层能最原样搬过来的技术栈，最强的边界是 Nest DI。没有放进模块 `exports` 的 provider，其他模块无法注入，因此对其他领域只公开**契约**（门面或用例）。

已经把存储和用例放在各自的文件夹或文件种类中的项目，保留该布局。只有入口文件、空的应用模块和配置的项目，或者所有文件都放在一个文件夹里的项目，视为没有布局，按下面的文件夹和后缀放置。属于哪一种，要在第一次修改之前写进 `.strata/layer-map.yaml`。

职责划分与其他语言相同。数据访问层（L2）只做简单的数据控制，不自己开启事务。用例组合层（L3）把多个调用组合起来、做计算、整理成响应形状，并为需要一次保存的那一组开启事务。

完整规则见 [NestJS 配置文件文档](../../../../profiles/backend.typescript-nest/docs/zh/backend-nest.md)。

## 表

各层的体现方式如下。

| 层 | 在 Nest 中 | 命名示例 |
|---|---|---|
| 无依赖组件层 (L1) | `src/kit`、领域文件夹中的纯函数（不 import Nest） | `convertUnit()` |
| 共享基础层 (LM1) | `PlatformModule`——ORM 客户端、事务端口、配置 | `PrismaService` |
| 数据访问层 (L2) 下段 | `data/` 中的 `@Injectable()` Repository·Template | `OrderRepository`, `OrderTemplate` |
| 数据访问层 (L2) 上段 | `data/` 中的 `@Injectable()` 服务 | `OrderCommandService`, `OrderQueryService` |
| 领域协调层 (LM2) | `coordinate/` 中的 `@Injectable()` Coordinator | `PaymentCoordinator` |
| 用例组合层 (L3) | `*.composite-service.ts`、`*.listener.ts`、`*.task.ts` 中的 `@Injectable()` CompositeService、事件监听器、定时任务 | `OrderCommandCompositeService` |
| 请求入口层 (Route) | `*.controller.ts` 中的 `@Controller()` | `OrderController` |

各条边界由以下工具守住。

| 什么 | 工具 | 当前状态 |
|---|---|---|
| 注入其他模块未导出的 provider | 模块 `exports`——启动时报 DI 错误 | 生效——只对容器创建的 provider。用 `new` 创建的类不会被看到 |
| 文件 import 方向（从控制器到 Repository、领域文件夹之间、从 `kit` 向外） | dependency-cruiser | 无工具包模板——以 Next.js 模板为基础由项目编写 |
| 同一模块内服务之间的注入 | 构造函数参数类型检查 | 尚无——评审 |
| 格式、lint、类型 | `biome` 或 `eslint`+`prettier`，`tsc --noEmit` | 生效 |

## 补充

**部件从容器获取。** 在 Nest 项目中，Repository、服务、Coordinator、CompositeService 都是在自己的领域模块中声明的 `@Injectable()` provider，需要的东西通过构造函数接收。不在模块的 provider 定义之外用 `new` 创建，也不手工装配容器能够装配的东西。因为手工装配的类在 `exports` 中不可见，没有东西能守住边界。启动时从外部进来的连接、时钟、配置、通道也作为 provider 进入。没有 Nest 的项目，同样的文件夹和后缀以普通的类存在，在入口文件一处手工装配，并以文件 import 作为边界。

**模块边界与契约。** `exports` 中不放 L2 服务和 Repository。模块只导出契约（门面或用例），其他领域只能注入这些。不把 CompositeService 注入另一个 CompositeService，两者共用的东西下沉为 `coordinate/` 中的 Coordinator。如果模块之间需要循环（`forwardRef`），就把它看作设计上的信号（[循环依赖](https://docs.nestjs.com/fundamentals/circular-dependency)）：把其中一方改为事件，或把关注点提升到 LM2。

**契约要在运行时保留。** TypeScript 接口在编译后就消失了，不能作为 DI 令牌。契约用抽象类，或使用 `Symbol` 之类的令牌配合 `@Inject()`（[custom providers](https://docs.nestjs.com/fundamentals/custom-providers)）。

**事务。** L2 的 `OrderCommandService` 不自己开启事务，而是用从外部传入的事务客户端执行。事务由 L3 通过事务端口开启。如果使用 `@nestjs-cls/transactional` 的 `TransactionHost` 这类在多个服务之间传递事务的工具，就把开启事务的位置定在 L3。

**命令与查询。** `data/` 中的 Repository 和命令、查询服务是每个实体一套。读操作由 `OrderQueryService` 把查询结果直接装进模型（`*.model.ts`）。服务可以把实体传给调用自己的一方，实体在控制器之前止步。控制器接收和输出的是为此目的定义的类型。CQRS 总线（[`@nestjs/cqrs`](https://docs.nestjs.com/recipes/cqrs)）是可选的：要分离命令和查询，拆分服务就够了；事件处理很多时再选用总线。

**dependency-cruiser。** 这个配置文件还没有自己的执行模板。文件 import 方向的规则，以 [Next.js 执行模板](../../../../profiles/frontend.next-web/enforcement/README.md)为基础由项目编写。

**记录检查结果。** 像 `"$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family layers -- npx depcruise --config .dependency-cruiser.cjs src` 这样包装后，每次运行的结果都会留在 vault 中。详见[包装已有检查器](../../guides/wrap-an-existing-checker.md)。本页的工具包命令写作 `"$STRATA_PYTHON" "$STRATA_KIT/…"`。在 Claude Code 会话中，这两个值由插件设置；在会话之外，`sh <plugin>/hooks/run.sh where` 会显示它们（[安装](../../getting-started/01-install.md)）。

**配置文件默认开启的卡片。** 因为这是带存储的服务，“删除只做软删除”卡片会在采纳提问中以开启状态被提议。

**标记。** 角色写在 JSDoc 中。文件的层写作 `/** @strata:layer L2 */`，连服务名一起写时写作 `/** @strata:port L2-OrderQueryService */`。标记是什么，见[层与命名](../../concepts/layers-and-naming.md)。
