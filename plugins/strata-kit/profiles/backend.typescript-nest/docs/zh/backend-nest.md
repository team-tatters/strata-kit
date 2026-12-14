# 后端 TypeScript(NestJS) — 概念模型的投影

> 正本: strata-kit `profiles/backend.typescript-nest/docs/zh/backend-nest.md` (2026-10-29, DEC-2026-10-29-06 — 布局的基础于 2026-12-11 改为文件夹与文件后缀, DEC-2026-12-11-09)
> 概念模型: `core/docs/zh/architecture/backend-cqrs.md`

## 摘要

- 层以 `src/<domain>/` 下的**文件夹和文件后缀**体现(每个领域一个文件夹)。无论有没有 Nest,这在任何 TypeScript 项目中都成立。
- Nest 是叠加在其上的更强的载体。在 Nest 项目中,领域同时也是 **Nest 模块**,下面的类就是它的 provider。NestJS 的模块、DI、provider 结构与 JVM 的形态几乎相同,是概念模型最能原样迁移的阵营。
- 基准技术栈: NestJS、ORM 用 Prisma(带类型的客户端)或 TypeORM、`class-validator`(请求校验)、测试用 Jest。CQRS 总线(`@nestjs/cqrs`)是可选项 — 概念模型中的命令/查询分离只靠拆分服务就足够,事件处理较多时再选用总线。
- Nest 项目的边界由 Nest DI 拦截: **没有放进模块 `exports` 的 provider,其他模块无法注入。** 因此**部件从容器获取** — 手工装配的类在 `exports` 中不可见,没有任何东西能守住边界。文件的 import 边界由 `dependency-cruiser` 拦截,在没有 Nest 的项目中这就是边界。

## 布局

```
src/
  kit/                          L1 — 纯函数、错误码、类型 (不 import Nest)
  platform/                     LM1 — PrismaService(或 DataSource)、事务辅助、配置模块
  order/
    order.module.ts             模块: providers 与 exports(只公开该公开的)
    data/
      order.repository.ts       L2 下层 — 封装 Prisma 调用的 Repository
      order.template.ts         L2 下层 — 复杂查询(raw SQL、连接)
      order-command.service.ts  L2 上层 — 写,用传入的事务客户端执行
      order-query.service.ts    L2 上层 — 只读,把连接结果直接作为模型返回
      order.model.ts            不是实体的类型 — 读模型、服务向上传递的状态与结果类型
    coordinate/                 LM2 — 同一关注点的 L2 组合 (仅在需要时)
    order-command.composite-service.ts   L3 — 用例
    order.listener.ts           L3 — 事件处理 (@OnEvent)
    order.task.ts               L3 — 调度 (@Cron)
    order.controller.ts         Route — DTO 校验、认证守卫、响应转换,只调用 composite
    dto/                        只在入口使用的请求与响应类型 (class-validator)
  payment/ …
```

| 概念层 | 在 Nest 中 | 名称 |
|---|---|---|
| L1 | `src/kit`、领域文件夹中的纯函数 | `convertUnit()` |
| LM1 | `PlatformModule` | `PrismaService`, `TransactionHost` |
| L2 下层 | `@Injectable()` 的 Repository、Template | `OrderRepository`, `OrderTemplate` |
| L2 上层 | `@Injectable()` 服务 | `OrderCommandService`, `OrderQueryService` |
| LM2 | `@Injectable()` 的 Coordinator | `PaymentCoordinator` |
| L3 | `@Injectable()` 的 CompositeService、Listener、Task | `OrderCommandCompositeService` |
| Route | `@Controller()` | `OrderController` |

- `data/` 中的三类(Repository 与 Template、命令服务、查询服务)是**每个实体一套**。每张表有自己的 Repository 和自己的命令、查询服务,并以该实体命名。
- **已有代码。** 如果读写存储的部分,以及调用它来完成一件事的部分,已经放在各自的文件夹或文件种类中,就遵循该布局,不重新铺设。如果只有入口文件、空的应用模块、收到的契约类型、配置和测试工具,或者所有文件都放在一个文件夹里,那就是没有布局,按上面的文件夹和后缀放置。属于哪一种,要在第一次修改之前写进 `.strata/layer-map.yaml`。
- 表中的 `@Injectable()` 是针对 Nest 项目而言。**如果没有 Nest**,同样的文件夹和文件后缀以普通的类存在,在一处(`main.ts` 或入口文件)手工装配,并以文件 import 作为边界。

## 模块边界

```ts
// order.module.ts
@Module({
  imports: [PlatformModule, PaymentModule],
  providers: [OrderRepository, OrderTemplate, OrderCommandService, OrderQueryService, OrderCommandCompositeService, OrderFacade],
  controllers: [OrderController],
  exports: [OrderFacade],     // 对其他领域只公开契约(门面) — 禁止 L3 之间的引用(DEC-2026-12-09-11)
})
export class OrderModule {}
```

- Repository、服务、Coordinator、CompositeService 都是在自己的领域模块(`<domain>.module.ts`)中声明的 `@Injectable()` provider,需要的东西通过构造函数接收。不在模块的 provider 定义之外用 `new` 创建,也不手工装配容器能够装配的东西。应用启动时从外部进来的东西(连接、时钟、配置、通道)也作为 provider 进入 — 通过提供并导出它们的动态模块。
- 不要把 L2 服务或 Repository 放进 `exports`。其他领域只能注入本模块的用例(或契约接口) — 跳过 L2 的路径在 DI 阶段就被拦截。
- 如果模块之间需要循环(`forwardRef`),这是设计信号。把其中一方改为事件,或把该关注点提升到 LM2。
- 同层引用禁令(服务 ↔ 服务)发生在同一模块内,DI 无法拦截。通过检查构造函数注入对象来保证(见下文"强制执行")。也不把 CompositeService 注入另一个 CompositeService — 两者共用的东西下沉为 `coordinate/` 中的 `*Coordinator`。

## 命令与查询

- 写: `OrderCommandService` 不自己开启事务,而是用从外部传入的事务客户端执行。事务(`prisma.$transaction(...)`、TypeORM 的 `DataSource.transaction`、`TransactionHost`)由用例(L3)通过事务端口开启(DEC-2026-12-09-11)。
- 读: `OrderQueryService` 把 `select`、连接的结果直接放入模型(`*.model.ts`)。不必经过实体。
- 实体类型使用实体自身的名称(`Item` — 类型不加 `Entity` 后缀。如果 ORM 要求用类,则为 `item.entity.ts`)。服务处理实体,并可以把它传给调用自己的一方,实体在入口(Route)之前止步。控制器接收和输出的是为此目的定义的类型,只在那里使用的类型,加上区分输入与输出的后缀(`Req`、`Res`,或 `Params`、`Result`)。

## 强制执行

| 对象 | 工具 |
|---|---|
| 阻止注入其他模块的 L2 | Nest 模块 `exports` (启动时 DI 错误) — 只对容器创建的 provider 起作用。用 `new` 创建的类不会被看到,直接通过 |
| 文件 import 方向(禁止控制器 → repository,`kit` 不 import 任何东西,禁止领域文件夹之间互相 import) | `dependency-cruiser` 规则(与 `profiles/frontend.next-web/enforcement/` 中的 depcruise 模板方式相同) |
| 禁止注入同层服务 | 构造函数参数类型检查 — eslint 自定义规则或 dependency-cruiser 的文件级规则 |
| 格式、lint、类型 | `biome` 或 `eslint`+`prettier`, `tsc --noEmit` |

## 标记

放在 JSDoc 中(`core/docs/zh/conventions/strata-markers.md`):

```ts
/** @strata:port L2-OrderQueryService */
@Injectable()
export class OrderQueryService { … }
```
