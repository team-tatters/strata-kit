---
title: "2. CQRS 分层"
sidebar: { order: 2 }
status: ready   # draft | ready — 只有 ready 页面会公开
translated_from: 91e7168404e8
---

# 2. CQRS 分层

## 本课要做的事

第 1 课中写进指引的层顺序（L1 → LM1 → L2 → LM2 → L3 → Route）目前还只是文字。本课把订单创建（命令）和订单查询（查询）两个用例真正分到这六个层里。学完后，你就能决定新类该放在哪一层、哪个包，也会知道两个领域需要一起使用时在哪里组合。

**CQRS** 是把命令（写）和查询（读）分到不同路径上的设计。在 Kotlin 中，由**包名中的一段**（`component`、`inherite`、`data`、`coordinate`、`composite`、`controller`）决定层。最后会编写层映射——钩子靠它根据文件路径识别层——并按照命名规则的警告纠正一个文件的位置。

## 动手试试

### 六个层

| 层 | 包 | 职责 | 在 `shop-api` 中 |
|---|---|---|---|
| 无依赖组件层 (L1) | `..component..` | 不依赖框架的纯函数、常量、类型，以及上层所依赖的小端口 | `OrderStatusType`、`MoneyUtil`（金额校验）、`TransactionPort` |
| 共享基础层 (LM1) | `..inherite..` | L2 继承的公共部分：基础实体、DB 配置、端口的实现 | `BaseEntity`、`TransactionConfig` |
| 数据访问层 (L2) | `..data.<领域>..` | 简单的数据控制。直接使用自身名字的实体、下级（Repository）与上级（Command/QueryService） | `Order`、`OrderRepository`、`OrderCommandService`、`OrderQueryService`、`Refund`、`RefundRepository`、`RefundQueryService` |
| 领域协调层 (LM2) | `..coordinate.<领域>..` | 供多个 L3 复用的业务组合 | `OrderQueryCoordinator`（订单 + 退款合计） |
| 用例组合层 (L3) | `..composite.<领域>..` | 一个用例——组合、计算、整理成响应的形状，并开启事务 | `OrderCommandCompositeService`、`OrderQueryCompositeService` |
| 请求入口层 (Route) | `..controller..` | 接收 HTTP 并交给 L3 | `OrderController` |

代码只列出能体现层如何衔接的部分。命令一侧按控制器 → L3 → L2 的 CommandService → Repository 的顺序向下。事务由拥有用例的 L3 开启。L2 不自己开启事务，只在已开启的事务中运行。

为了不让 L3 直接绑定到 Spring 的事务实现，开启事务这件事用一个不含框架类型的小端口包起来。接口放在 L1，实现放在 LM1。

```kotlin
// component/TransactionPort.kt — L3 가 트랜잭션을 여는 포트(프레임워크 타입 없음)
fun interface TransactionPort {
    fun <T> inTransaction(block: () -> T): T
}
```

```kotlin
// inherite/TransactionConfig.kt — 포트의 구현. Spring 의 TransactionTemplate 으로 연다
@Configuration
class TransactionConfig {
    @Bean
    fun transactionPort(template: TransactionTemplate): TransactionPort = object : TransactionPort {
        @Suppress("UNCHECKED_CAST")
        override fun <T> inTransaction(block: () -> T): T = template.execute { block() } as T
    }
}
```

```kotlin
// composite/order/OrderCommandCompositeService.kt — 주문 생성
@Service
class OrderCommandCompositeService(
    private val tx: TransactionPort,
    private val orders: OrderCommandService,
) {
    fun place(customer: String, amount: Long): Long = tx.inTransaction {
        orders.create(customer, MoneyUtil.requirePositive(amount)).id
    }
}
```

```kotlin
// data/order/OrderCommandService.kt — 열린 트랜잭션 안에서만 돈다
data class OrderCreated(val id: Long)

@Service
class OrderCommandService(private val repository: OrderRepository) {
    @Transactional(propagation = Propagation.MANDATORY)
    fun create(customer: String, amount: Long): OrderCreated =
        OrderCreated(repository.save(Order(customer, amount)).id!!)
}
```

`MANDATORY` 的意思是“没有已开启的事务就抛出异常”。如果有人跳过 L3 直接调用这个方法，运行时马上就会暴露出来。保存的实体不会传出 L2，只把上层需要的值转换成 DTO（`OrderCreated`）返回。

查询一侧也返回 DTO 而不是实体。

```kotlin
// data/order/OrderQueryService.kt
data class OrderSummary(val id: Long, val customer: String, val amount: Long, val status: OrderStatusType)

@Service
@Transactional(readOnly = true)
class OrderQueryService(private val repository: OrderRepository) {
    fun get(id: Long): OrderSummary? = repository.findByIdOrNull(id)?.let {
        OrderSummary(it.id!!, it.customer, it.amount, it.status)
    }
}
```

查询一侧需要同时读取订单和该订单的退款合计。组合两个领域（`order`、`refund`）的 L2 不能在同层之间进行，所以交给上一层的 LM2。其他领域能看到的只有 L2 的上级（`RefundQueryService`）。

```kotlin
// coordinate/order/OrderQueryCoordinator.kt
@Component
class OrderQueryCoordinator(
    private val orders: OrderQueryService,
    private val refunds: RefundQueryService,
) {
    fun withRefunded(id: Long): Pair<OrderSummary, Long>? =
        orders.get(id)?.let { it to refunds.refundedAmount(id) }
}
```

```kotlin
// composite/order/OrderQueryCompositeService.kt — 주문 조회
data class OrderView(val id: Long, val customer: String, val amount: Long, val refunded: Long, val status: String)

@Service
class OrderQueryCompositeService(private val coordinator: OrderQueryCoordinator) {
    fun find(id: Long): OrderView? = coordinator.withRefunded(id)?.let { (o, refunded) ->
        OrderView(o.id, o.customer, o.amount, refunded, o.status.name)
    }
}
```

控制器只知道两个 L3。请求 DTO（`PlaceOrderRequest`）留在控制器中，不会传到下层。

```kotlin
// controller/OrderController.kt
@RestController
@RequestMapping("/orders")
class OrderController(
    private val command: OrderCommandCompositeService,
    private val query: OrderQueryCompositeService,
) {
    @PostMapping
    fun place(@RequestBody req: PlaceOrderRequest): Map<String, Long> = mapOf("id" to command.place(req.customer, req.amount))

    @GetMapping("/{id}")
    fun get(@PathVariable id: Long): ResponseEntity<OrderView> =
        query.find(id)?.let { ResponseEntity.ok(it) } ?: ResponseEntity.notFound().build()
}
```

### 层映射

第 3 课要接入的 ArchUnit 通过包名识别层，所以不需要映射。映射供智能体写文件时运行的钩子（命名规则、映射检查）根据文件路径识别层。

```yaml
# .strata/layer-map.yaml
project_type: backend

mappings:
  - { path: "com/example/shop/component/",  layer: "L1_Component" }
  - { path: "com/example/shop/inherite/",   layer: "LM1_Inherite" }
  - { path: "com/example/shop/data/",       layer: "L2_DataLayer" }
  - { path: "com/example/shop/coordinate/", layer: "LM2_Coordinate" }
  - { path: "com/example/shop/composite/",  layer: "L3_Composite" }
  - { path: "com/example/shop/controller/", layer: "Route_Controller" }
  - { path: "ShopApiApplication.kt",        layer: "_app" }

exceptions: []
```

### 用命名规则找到位置

假设一开始把组合订单与退款合计的 `OrderQueryCoordinator.kt` 放在了订单查询服务旁边（`data/order/`）。对所有 Kotlin 文件手动运行一遍智能体写文件时会运行的命名钩子。

```sh
$ for f in $(find src -name "*.kt" | sort); do "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" validate-naming $f; done
```

```text
⚠ Strata 네이밍 컨벤션 경고 — OrderQueryCoordinator.kt
  레이어: L2_DataLayer
  → 레이어 'L2_DataLayer'에 다른 레이어의 역할 이름 'Coordinator'. 이 레이어의 이름: UserCommandService.ts, OrderQueryService.ts, OrderRepository.ts
```

警告（韩语，意思是“命名约定警告”）指出这个文件的名字带有其他层的角色名（`Coordinator`），并列出本层的名字（示例以 `.ts` 结尾，是因为命名规则的示例是各语言通用的）。放在 L2 的是直接使用自身名字的实体、Repository、Template、CommandService、QueryService，以及服务返回的简单结果类型。所以实体文件 `data/order/Order.kt` 没有警告。组合两个领域的 Coordinator 属于 LM2，把文件移到 `coordinate/order/` 再运行，就没有警告了。像 L1 的 `TransactionPort` 这样上层所依赖的小端口，`{Name}Port` 正是 L1 的命名模式，所以不会出现警告。最后检查映射是否覆盖了仓库中的所有代码文件。映射遗漏的文件无法确定层，也就不在钩子的检查范围内。

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" check-layer --audit
```

## 看到这些就对了

```text
check-layer audit — ~/workspace/shop-api/.strata/layer-map.yaml
  코드 파일 17 · 맵에 걸림 17 · 제외 범위 0 · 미대응 0
[strata] coverage: 레이어 맵이 덮는 비율 100% (미대응 0파일, 대상 17파일 = 코드 17 − 제외 범위 0)
       3  com/example/shop/component/  → L1_Component
       2  com/example/shop/inherite/  → LM1_Inherite
       7  com/example/shop/data/  → L2_DataLayer
       1  com/example/shop/coordinate/  → LM2_Coordinate
       2  com/example/shop/composite/  → L3_Composite
       1  com/example/shop/controller/  → Route_Controller
       1  ShopApiApplication.kt  → _app
```

命名钩子什么也不输出，映射覆盖 100%（`미대응 0` 意为“未映射 0”），就完成了。提交这个状态。

## 发生了什么

- **方向**：每个层可以使用哪些层，写在工具包的层规则文件（`core/rules/layer-rules.yaml`）中。Route 只用 L3 和 L1，L3 只用 LM2、L2、L1，LM2 只用 L2、LM1、L1。控制器直接调用 L2 就会绕过用例（L3），出现两条做同一件事的路径。
- **L3 不知道 LM1。** 所以事务不是通过 LM1 的实现、而是通过 L1 的 `TransactionPort` 开启。实现（`TransactionConfig`）由 Spring 在启动应用时按类型查找并注入。第 3 课的 ArchUnit 测试按这张表检查层之间的调用和字段访问，所以 L3 直接使用 LM1 的实现就会失败。实体（`Order`）留在 L2 内部，L3 只处理 L2 返回的 DTO。这是约定中的规则，不是 ArchUnit 测试检查的内容——因为 L3 可以使用 L2。像约定的示例那样把实体类声明为 `internal`，公开的服务函数返回实体的代码就会被 Kotlin 编译器拒绝。
- **同层之间原则上不互相调用。** L2、LM2、L3 中的不同领域不互相调用（`cross_reference: false`）。这就是订单查询需要退款合计时，`OrderQueryService` 不去调用 `RefundQueryService`，而由 LM2 把两者组合起来的原因。L1 是例外，公共工具之间可以互相使用。
- **命令与查询分流。** 创建走 L3 开启的事务中的 CommandService，查询走 QueryService（只读）。即使同属订单领域，两条路径也经过不同的类，因此可以修改读取优化或缓存而不影响写入路径。
- **名字说明层。** 像 `OrderService`、`OrderManager` 这样看不出层的名字，钩子会发出警告。

  ```text
  ⚠ Strata 네이밍 컨벤션 경고 — OrderManager.kt
    레이어: L3_Composite
    → 파일명에 금지 패턴 'Manager' 포함. 대안: Manager→Coordinator/Service, Helper→Util, Impl→(인터페이스명 그대로)
    → 레이어 'L3_Composite'의 네이밍 패턴과 불일치. 예시: OrderCommandCompositeService.kt, OrderQueryCompositeService.kt, PaymentRefundCompositeService.kt
  ```

## 遇到问题时

| 看到的现象 | 怎么做 |
|---|---|
| 命名钩子什么也没说，但名字似乎不对 | 钩子通过映射找层。没有映射就不做判定——放置 `.strata/layer-map.yaml` |
| `== 판정 불가 — 선언이 코드와 맞지 않음` | （意思是“无法判定——声明与代码不符”）没有映射，或映射中的路径不匹配任何文件 |
| 需要同时使用两个领域 | 不要在同层调用，而是在上一层（LM2 或 L3）组合。LM2 最多组合两个领域 |
| 多个层共用一个计算函数 | 不需要注入的纯计算放在 L1 的 `object` 中（`MoneyUtil`）。不要为了规避同层引用禁令而硬造 Coordinator |

## 下一课

[3. ArchUnit 检查](03-archunit.md)——现在控制器直接调用 L2 也没有任何东西拦住。下一课把层方向绑定到测试上，让构建来抓违规。
