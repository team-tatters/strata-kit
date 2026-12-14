# 后端 Kotlin/Spring Convention

> 正本：strata-kit `profiles/backend.kotlin-spring-cqrs/docs/zh/backend-kotlin-spring.md` — 从 strata `docs/05-conventions/backend-kotlin-spring.md` 迁移而来（订单 2026.10.29-06，2026-10-29）。规则 YAML 在 `core/rules/`。

> Core 边界：`core/docs/zh/architecture/backend-cqrs.md`, `core/rules/layer-rules.yaml`
> 预付原则与三条边界（数据所有权、跨领域写入、跨领域读取）：`core/docs/zh/architecture/prepaid-structure.md`

本文档说明 Kotlin + Spring 项目实现 Core CQRS 层时的惯例。
Kotlin/Spring 不是 Core 的必要前提。

## 层 ↔ 包映射

在 JVM 上，识别层的首要键是**包段**，而不是目录
（`core/rules/layer-rules.yaml` 的 `language_patterns.kotlin.package_identifier`）。无论 Gradle 模块是一个还是多个，
这在任何项目中都成立。如果构建拆分成了 Gradle 模块，层同时也是模块，这时由编译器守住方向（见下面的模块边界）。

| 层 | 包段 | 模块（构建已拆分时） | 示例 |
|---|---|---|---|
| L1_Component | `..component..` | `:component` | `com.example.order.component.MoneyUtil` |
| LM1_Inherite | `..inherite..` | `:inherite` | `com.example.order.inherite.BaseEntity` |
| L2_DataLayer | `..data.{domain}..` | `:data:{domain}` | `com.example.order.data.payment.PaymentQueryService` |
| LM2_Coordinate | `..coordinate.{domain}..` | `:service:{app}` 内 | `com.example.order.coordinate.payment.PaymentQueryCoordinator` |
| L3_Composite | `..composite.{domain}..` | `:service:{app}` 内 | `com.example.order.composite.checkout.CheckoutCommandCompositeService` |
| Route_Controller | `..controller..` | `:service:{app}` 内 | `com.example.order.controller.CheckoutController` |

文件名原样遵循 Core 默认的 PascalCase 模式（`{Domain}QueryService.kt` 等）。L3 的后缀是 `CompositeService`（`{Domain}CommandCompositeService`，需要体现行为时用 `{Domain}{Action}CompositeService` — DEC-2026-10-29-05）。

实际项目可以使用与上述包段不同的包。例如 shop-api 把 L3 放在 `rest/<domain>/services/`，把 LM2 放在 `rest/<domain>/coordinator/`。层不是由包名判定的，而是由项目 `layer-map.yaml` 中的路径映射判定的，所以只要映射正确即可。已经把读写存储的部分，以及调用它来完成一件事的部分，放在各自的包或模块中的项目，保留该布局，新代码按同样的形状放在该层已有代码所在的位置。只有应用类、收到的契约类型、配置和测试工具的项目，或者所有东西都平铺在一个包里的项目，就是没有布局，按上面的包段放置。属于哪一种，要在第一次修改之前写进 `.strata/layer-map.yaml`。

## L2 的两段与同段引用

| 段 | Kotlin 元素 | 引用 |
|---|---|---|
| 下段 | `*Repository`（Spring Data JPA 接口）、`*Template`（jOOQ · QueryDSL 的 DSL） | 不了解上段。禁止 Repository ↔ Template。Repository 之间也不互相引用 |
| 上段 | `*CommandService`（参与外部事务，`MANDATORY`）、`*QueryService`（`readOnly`） | 通过构造器注入使用下段。禁止服务 ↔ 服务注入 |

- L2 是**每个实体一套**：每个实体（表）有自己的实体类型、自己的 `<Entity>Repository`、自己的 `<Entity>CommandService` 和 `<Entity>QueryService`。不因为表很小，或者两张表总是一起使用，就打破这条规则。服务不触碰其他实体的 Repository。
- 需要两个实体一起参与的工作不是 L2 的事，而是组合服务（L3）的事。组合服务之间不互相引用，当第二个组合服务需要同一种组合时，就下沉为 LM2 的 `*Coordinator`。归并的标准是它们是否属于同一个领域关注点。
- 不是实体的领域类型（查询服务直接从查询结果填充的读模型、服务向上传递的状态与结果类型）放在 `data.{domain}.models` 中。
- 单位换算、公式这类不需要注入的计算，拆成 `object` 放在段外（例如 `UnitConversions.convert(...)`）。
- Kotlin 的 `internal` 是以 Gradle 模块为单位的可见性。只有在有模块时才把它用作层的标示：在 `:data:{domain}` 中，服务、实体、模型是 public，Repository 是 `internal`，因此触及 Repository 的组合服务无法通过编译。在单模块中，`internal` 在包之间隐藏不了任何东西，所以不把它用作层的标示。

## 模块边界（Gradle 多模块）

- 包段是基础，模块是其上的强制手段。项目可以是一个 Gradle 模块，也可以是多个，
  是否拆分由项目决定。已经有模块的项目保留模块，单模块项目保持单模块
  （只有当拆分成模块本身就是任务时才拆分）。
- 拆分时遵循层。`:component` 和 `:inherite` 各是一个模块。L2 是**每个领域一个模块**
  （`:data:{domain}` — 包 `data.{domain}` 的实体、Repository、服务、模型放在一起），L3 和 Route 是
  **每个部署单元一个模块**（`:service:{app}` — 该应用对外提供的内容的 `composite.{domain}`、`coordinate.{domain}`、`controller` 包）。
  只有 `:service` 模块拥有应用类和配置。
- 如果模块依赖没有在 `build.gradle.kts` 中声明，import 就会变成编译错误，因此“禁止 L2 之间相互引用”这类规则，
  无需工具就能在编译器层面强制执行。`:data` 模块不依赖其他 `:data` 模块，`:service` 模块不依赖其他 `:service` 模块。
  不为了让引用通过编译而添加依赖，而是移动代码。两个领域互相展示的契约类型
  放在 `:component` 中。
- 模块依赖默认使用 `implementation(project(...))`。只有当模块的公开签名携带下层模块的
  类型时，才使用 `api(project(...))` — 传递依赖的泄漏会成为绕过层的通道。
- 新领域拥有自己的 `:data:{domain}` 模块，并在 `settings.gradle.kts` 中注册。多个应用都需要的
  Coordinator 或组合服务可以拥有自己的模块（`:coordinate:{domain}`、`:composite:{domain}`），但在第二个应用
  需要之前不创建。
- 模块守不住的东西，以 ArchUnit 测试作为正本来验证（见下面的执行结构）：控制器签名中的实体
  （控制器和组合服务在同一个模块里）、同一个 `:data` 模块内一个服务引用另一个服务。有模块时，
  这个测试放在能看到自己对外提供的内容的所有类的 `:service:{app}` 中。

## Spring 绑定惯例

- **依赖注入只使用构造器注入。** 禁止字段上的 `@Autowired` 和 `lateinit var` 注入。
  构造器注入会在字节码中留下类型引用，这是静态层验证能够工作的前提。
- **禁止基于字符串的 Bean 查找**：`applicationContext.getBean("...")`、滥用 `@Qualifier` 等
  隐藏类型引用的模式会绕过层验证，因此禁止（由 ArchUnit 拦截）。
- **事务由 L3 开启**：L2 CommandService 不自己开启事务，而是在外部已开启的事务中
  执行（`@Transactional(propagation = Propagation.MANDATORY)`）。由用例（L3）通过事务端口
  （包装 `TransactionTemplate` 的小接口）开启这一组（DEC-2026-12-09-11）。QueryService 只读 —
  使用 `@Transactional(readOnly = true)` 或省略。
- **JPA Entity 在入口端之前止步**：实体放在所属领域的 L2（`..data.{domain}..`）中，
  使用实体自身的名字（`Order`——不带 `Entity` 后缀），L2 服务处理实体，并可以把它传给调用自己的层。
  组合服务（L3）返回的不是自己处理过的实体，而是模型或结果类型，转换在应答到达控制器之前完成。
  LM1 只放实体继承的基类（`BaseEntity`）。如果 Controller 引用了实体类型，就是 Route → L2 的引用，属于层方向违规。
- **Controller 要薄**：只做 URI 定义、参数验证（`@Valid`）、认证上下文注入，
  以及 Response DTO 转换。业务分支交给 L3。
- L1_Component 禁止任何 Spring import（Core 规则“禁止外部框架 import”）。

## 执行结构（3 层）

| 层级 | 负责 | 强度 |
|---|---|---|
| Gradle 模块（构建已拆分时） | 模块边界 — 每个领域 `:data:{domain}`，每个部署单元 `:service:{app}` | 编译器强制 |
| ArchUnit | 层方向 + 领域切片隔离 + 拦截 getBean | CI blocking（正本） |
| Hook | 编辑时的实时反馈 | 启发式（warning） |

ArchUnit 测试在运行时直接读取 `core/rules/layer-rules.yaml`，因此不会把规则
复制到测试代码里。模板与应用方法：`profiles/backend.kotlin-spring-cqrs/enforcement/README.md`

## 标记

使用 KDoc 形式（`core/docs/zh/conventions/strata-markers.md`）：

```kotlin
/** @strata:port L2-PaymentQueryService */
```
