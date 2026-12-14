---
title: Kotlin · Spring 约定
status: ready   # draft | ready — 只有 ready 页面会公开
translated_from: db26104fb029
---

# Kotlin · Spring 约定

## 摘要

这是为用 Kotlin·Spring 编写后端的人准备的查阅页：代码放在哪一层、取什么名字、用什么来守住层的方向。配置文件（profile）是 `backend.kotlin-spring-cqrs`，状态为 active，意思是有在真实项目中运行过这个配置文件检查器的记录。

代码按命令（写）与查询（读）分离的六层划分。自下而上依次是无依赖组件层（L1）、共享基础层（LM1）、数据访问层（L2）、领域协调层（LM2）、用例组合层（L3）、请求入口层（Route）。L 后面的数字是堆叠的高度，LM 是夹在两层之间、辅助紧邻上层的中间层。在 JVM 上，层不是靠目录，而是靠**包名中的一段**来识别。无论 Gradle 模块是一个还是多个，这在任何项目中都成立，模块是叠加在其上的更强的边界。

职责这样划分。L2 只做简单的数据控制：一个函数处理一个实体，不自己开启事务。L3 把多个 L2·LM2 调用组合起来，调用纯计算得出值，再把结果整理成用例的响应形状。多个实体需要一次保存时，那个事务也由 L3 开启。

层的方向由三重机制守住。如果构建拆分成了 Gradle 模块，模块边界由编译器把关，按包名片段判断的层方向由 ArchUnit 测试把关，编辑时的快速提醒由钩子负责。ArchUnit 测试在运行时直接读取工具包的层规则文件，因此不必把规则抄进测试代码。

完整规则见[配置文件文档](../../../../profiles/backend.kotlin-spring-cqrs/docs/zh/backend-kotlin-spring.md)和 [CQRS 分层说明](../../../../core/docs/zh/architecture/backend-cqrs.md)。

## 表

各层负责的工作、包名片段和命名如下。

| 层 | 负责 | 包名片段 | 命名示例 |
|---|---|---|---|
| 无依赖组件层 (L1) | 与框架无关的纯函数、常量、类型 | `..component..` | `MoneyUtil` |
| 共享基础层 (LM1) | 基础实体、数据库配置、审计记录之类由 L2 注入的公共基础 | `..inherite..` | `BaseEntity` |
| 数据访问层 (L2) | 单个实体的存储与查询 | `..data.{domain}..` | `PaymentQueryService` |
| 领域协调层 (LM2) | 组合同一领域关注点下的 L2 调用，供 L3 复用 | `..coordinate.{domain}..` | `PaymentQueryCoordinator` |
| 用例组合层 (L3) | 一个用例——组合、计算、整理成响应形状 | `..composite.{domain}..` | `CheckoutCommandCompositeService` |
| 请求入口层 (Route) | 请求校验、认证上下文、响应转换 | `..controller..` | `CheckoutController` |

包名片段 `inherite` 来自层 ID（`LM1_Inherite`），因此不改拼写。

守住层方向的工具，以及每个工具现在实际守住的内容如下。

| 层次 | 守住什么 | 强度 |
|---|---|---|
| Gradle 模块（构建已拆分时） | 模块边界——每个领域 `:data:<domain>`，每个部署单元 `:service:<app>`。未声明的模块依赖会导致编译错误 | 编译器 |
| ArchUnit，新项目用模板 | 按包名片段判断的层方向、领域之间的隔离、字符串 bean 查找 | 测试失败 |
| ArchUnit，已有项目用模板 | 按层映射判断的层方向。不检查领域隔离和字符串 bean 查找 | 测试失败，或警告模式 |
| 钩子（`kb check-layer`） | 编辑时的快速提醒 | 警告级别的推测 |

## 补充

**L2 的两段。** 下段是 Spring Data JPA 接口（`*Repository`）和 jOOQ·QueryDSL 查询（`*Template`），不知道上段。上段是 `*CommandService` 和 `*QueryService`，通过构造函数注入下段。规则里写着同一段之间不互相调用，但目前还没有任何模板检查这条规则，靠评审来看。L2 是每个实体一套。每个实体（表）有自己的实体类型、Repository、命令服务、查询服务。需要两个实体一起参与的工作是 L3 组合服务的事，组合服务之间不互相引用。当第二个组合服务需要同一种组合时，就下沉为 LM2 的 `*Coordinator`。不需要注入的计算则抽成 `object`，不放进任何一段。

**事务。** L2 的 `*CommandService` 不自己开启事务，而是在外部已开启的事务中执行（例如 `@Transactional(propagation = Propagation.MANDATORY)`）。事务由拥有用例的 L3 开启，需要一次保存多个实体的用例尤其如此。L3 通过事务端口（比如包装 `TransactionTemplate` 的小接口）来开启，不直接绑定到 Spring 的事务实现。查询使用 `@Transactional(readOnly = true)`。事务端口的接口放在 L3 自身或无依赖组件层 (L1) 中，实现放在共享基础层 (LM1) 中。这样 L3 无需直接引用 LM1，可以原样通过 ArchUnit 的层方向检查。如果已有代码中 L3 直接调用 LM1 的事务执行器，这个调用会被报告为层违规。在中间放上端口，它就会消失。

**实体不到达入口。** 控制器接收和返回的是为此定义的类型，而不是 JPA 实体；转换在应答到达控制器之前完成。从领域往上使用的类型是该领域的模型（`data.<domain>.models`）；只在入口使用的类型带上区分进与出的后缀（`Req` 与 `Res`，或 `Params` 与 `Result`）。L3 做组合与计算并整理成响应形状，Route 只负责把它转成 HTTP 响应。

**Spring 方面的惯例。** 依赖使用构造函数注入（[Spring 文档](https://docs.spring.io/spring-framework/reference/core/beans/dependencies/factory-collaborators.html)）。工具包强烈推荐这样做还有一个理由：字段注入和 `applicationContext.getBean("...")` 这类字符串 bean 查找会隐藏类型引用，让静态层检查失效。控制器保持轻薄，业务分支交给 L3。L1 不 import Spring。命名和格式遵循 [Kotlin 编码约定](https://kotlinlang.org/docs/coding-conventions.html)。

**模块与可见性。** 项目可以是一个 Gradle 模块，也可以是多个，是否拆分由项目决定。已经有模块就保留，单模块就保持单模块。拆分时遵循层。`:component` 和 `:inherite` 各是一个模块，L2 是每个领域一个 `:data:<domain>`，L3 和 Route 是每个部署单元一个 `:service:<app>`。`:data` 模块之间、`:service` 模块之间互不依赖。模块依赖默认用 `implementation`，只有当模块的公开签名携带下层模块的类型时才用 `api`（[Gradle java-library](https://docs.gradle.org/current/userguide/java_library_plugin.html#sec:java_library_separation)）。Kotlin 的 `internal` 是以模块为单位的可见性，所以只有在有模块时才把它用作层的标示。在 `:data:<domain>` 中，服务·实体·模型是 public，Repository 是 `internal`，因此触及 Repository 的组合服务无法通过编译。在单模块中，`internal` 在包之间隐藏不了任何东西，所以不把它用作层的标示。对其他领域只公开契约（接口、请求与结果类型、事件），有模块时契约类型放在 `:component` 中。

如果是不拆分模块的单模块应用，[Spring Modulith](https://docs.spring.io/spring-modulith/reference/verification.html) 的验证可以代为守住领域边界。Spring Modulith 会拦截模块之间的循环和对内部包的访问，但不检查六层的方向，因此要与 ArchUnit 模板一起使用。

**沿用已有包结构时。** 如果包结构与上面的片段不同，就在 `.strata/layer-map.yaml` 中写下路径与层的对应关系，并使用 `StrataLayerMapTest` 模板。如果从一开始就采用上面的包结构，则使用 `StrataLayerRulesTest`。已有违规很多的项目大多从警告模式（`-Dstrata.warningMode=true`）起步：按同样的规则把违规写进文件，只有超过固定下来的基线时才失败。警告模式只存在于已有项目用模板和边界规则中。模板和应用顺序见[执行模板说明](../../../../profiles/backend.kotlin-spring-cqrs/enforcement/README.md)。

**工具包的基线与 ArchUnit 的冻结。** ArchUnit 有 [FreezingArchRule](https://www.archunit.org/userguide/html/000_Index.html#_freezing_arch_rules)，它把已有违规逐行记录下来，只让新违规失败。工具包警告模式的基线按规则统计违规的**数量**。因此修掉一个违规、又新增一个违规时，数量不变，就不会暴露出来。作为交换，工具包这边会汇总各模块的数量和检查范围，并以 `kb enforce` 能读取的格式留下结果。需要逐行拦截违规时，可以把规则包进 `FreezingArchRule.freeze(...)` 一起使用。

**记录检查结果。** 把 ArchUnit 的运行像 `"$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family layers -- ./gradlew test` 这样包装后，每次运行的结果都会留在 vault 中，并按项目设定的等级决定是只警告还是拦截。详见[包装已有检查器](../../guides/wrap-an-existing-checker.md)。本页的工具包命令写作 `"$STRATA_PYTHON" "$STRATA_KIT/…"`。在 Claude Code 会话中，这两个值由插件设置；在会话之外，`sh <plugin>/hooks/run.sh where` 会显示它们（[安装](../../getting-started/01-install.md)）。

**配置文件默认开启的卡片。** 因为这是带存储的服务，“删除只做软删除”卡片会在采纳提问中以开启状态被提议，“命令与查询分离的后端分层”卡片则以 should 加入。

**标记。** 角色写在 KDoc 中。文件的层写作 `/** @strata:layer L2 */`，连服务名一起写时写作 `/** @strata:port L2-PaymentQueryService */`。标记是什么，见[层与命名](../../concepts/layers-and-naming.md)。
