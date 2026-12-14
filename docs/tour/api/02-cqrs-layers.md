---
title: "2. CQRS layers"
sidebar: { order: 2 }
status: ready   # draft | ready — only ready pages are published
translated_from: 91e7168404e8
---

# 2. CQRS layers

## What you will do in this lesson

The layer order written into the guidance in lesson 1 (L1 → LM1 → L2 → LM2 → L3 → Route) is still only text. In this
lesson you divide two use cases, creating an order (a command) and looking one up (a query), into those six layers. By
the end you can decide which layer and package a new class belongs in, and you know where to tie two domains together
when you need both.

**CQRS** is a design that sends commands (writes) and queries (reads) down separate paths. In Kotlin, **one segment of
the package name** (`component`, `inherite`, `data`, `coordinate`, `composite`, `controller`) decides the layer. At the
end you write the layer map that hooks use to recognise a layer from a file path, and follow a naming warning to put one
file in its right place.

## Try it

### Six layers

| Layer | Package | What it does | In `shop-api` |
|---|---|---|---|
| No-Dependency Component Layer (L1) | `..component..` | Framework-free pure functions, constants, types, and small ports the upper layers rely on | `OrderStatusType`, `MoneyUtil` (amount checks), `TransactionPort` |
| Shared Base Layer (LM1) | `..inherite..` | What L2 inherits in common: the base entity, DB settings, port implementations | `BaseEntity`, `TransactionConfig` |
| Data Access Layer (L2) | `..data.<domain>..` | Simple data control. Entities under their own names, a lower tier (Repository) and an upper tier (Command/QueryService) | `Order`, `OrderRepository`, `OrderCommandService`, `OrderQueryService`, `Refund`, `RefundRepository`, `RefundQueryService` |
| Domain Coordination Layer (LM2) | `..coordinate.<domain>..` | Business bundles that L3s reuse | `OrderQueryCoordinator` (order + refund total) |
| Use-Case Composition Layer (L3) | `..composite.<domain>..` | One use case — combines, calculates, shapes the response, and opens the transaction | `OrderCommandCompositeService`, `OrderQueryCompositeService` |
| Request Entry Layer (Route) | `..controller..` | Receives HTTP and passes it to L3 | `OrderController` |

Only the code that shows how the layers connect is included. The command side goes down controller → L3 → L2's
CommandService → Repository. The transaction is opened by L3, which owns the use case. L2 does not open transactions
itself; it runs only inside one that is already open.

So that L3 is not tied directly to Spring's transaction implementation, opening a transaction is wrapped in a small port
with no framework types. The interface goes in L1, the implementation in LM1.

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

(The comments read "the port through which L3 opens a transaction (no framework types)", "the port's implementation,
opened with Spring's TransactionTemplate", "create an order" and "runs only inside an open transaction".)

`MANDATORY` means "throw if no transaction is open". If someone skips L3 and calls this method, it shows up the moment it
runs. The saved entity is not sent out of L2; only the values the upper layer needs are turned into a DTO
(`OrderCreated`) and returned.

The query side also returns DTOs instead of entities.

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

The query side has to read an order together with that order's refund total. Tying the L2s of two domains (`order`,
`refund`) together cannot be done within the same layer, so LM2, one layer up, takes it on. All another domain sees is L2's upper tier (`RefundQueryService`).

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

The controller knows only the two L3s. The request DTO (`PlaceOrderRequest`) stays in the controller and does not travel
down to lower layers.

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

### The layer map

ArchUnit, which you attach in lesson 3, recognises layers by package name and needs no map. The map is used by the hooks
that run when the agent writes a file (naming rules, map audit) to recognise a layer from a file path.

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

### Find a place through naming rules

Suppose that at first you put `OrderQueryCoordinator.kt`, which ties an order to its refund total, next to the order
query service (`data/order/`). Run the naming hook, which runs when the agent is about to write a file, over every Kotlin file by hand.

```sh
$ for f in $(find src -name "*.kt" | sort); do "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" validate-naming $f; done
```

```text
⚠ Strata 네이밍 컨벤션 경고 — OrderQueryCoordinator.kt
  레이어: L2_DataLayer
  → 레이어 'L2_DataLayer'에 다른 레이어의 역할 이름 'Coordinator'. 이 레이어의 이름: UserCommandService.ts, OrderQueryService.ts, OrderRepository.ts
```

The warning (in Korean: "naming convention warning") says the file's name carries another layer's role name (`Coordinator`), and
lists this layer's names (they end in `.ts` because the naming rules' examples are shared across languages). What belongs
in L2 is the entity under its own name, Repository, Template, CommandService and QueryService, and the plain result
types the services return. That is why the entity file `data/order/Order.kt` gets no warning. A Coordinator that ties
two domains together is LM2's job, so move the file to `coordinate/order/` and run again: no
warnings. A small port the upper layers rely on, like L1's `TransactionPort`, gets no warning, because `{Name}Port` is
one of L1's name patterns. Finally, check that the map covers every code file in the repository. A file the map misses has no known
layer, so it also drops out of the hooks' checks.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" check-layer --audit
```

## What you should see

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

When the naming hook prints nothing and the map covers 100% (`미대응 0` is "unmapped 0"), you are done. Commit this
state.

## What happened

- **Direction**: the layers each layer may use are in the kit's layer rules file (`core/rules/layer-rules.yaml`). Route
  uses only L3 and L1; L3 only LM2, L2 and L1; LM2 only L2, LM1 and L1. If the controller calls L2 directly, it skips the
  use case (L3), and two paths doing the same job appear.
- **L3 does not know LM1.** So it opens transactions through L1's `TransactionPort`, not LM1's implementation. Spring
  finds the implementation (`TransactionConfig`) by type and injects it when the app starts. Lesson 3's ArchUnit test
  checks calls and field access between layers against this table, so it fails if L3 uses LM1's implementation directly.
  Entities (`Order`) stay inside L2, and L3 handles only the DTOs L2 returns. That is the convention's rule, not
  something the ArchUnit test checks — L3 is allowed to use L2. If you declare the entity class `internal`, as the
  convention's example does, the Kotlin compiler rejects a public service function that returns the entity.
- **The same layer does not, as a rule, call itself.** In L2, LM2 and L3, domains do not call each other
  (`cross_reference: false`). That is why, when the order lookup needed the refund total, `OrderQueryService` did not
  call `RefundQueryService`; LM2 tied the two together instead. L1 is the exception: shared utilities may use each other.
- **Commands and queries part ways.** Creation goes through CommandService inside the transaction L3 opened, lookup through
  QueryService (read-only). Even within the same order domain the two paths pass through different classes, so read
  optimisations or caching can change without affecting the write path.
- **Names state the layer.** Names that do not reveal a layer, such as `OrderService` or `OrderManager`, get a warning
  from the hook — here, that the file name contains the forbidden pattern `Manager` (alternatives: Coordinator or
  Service), and that it does not match L3's name pattern.

  ```text
  ⚠ Strata 네이밍 컨벤션 경고 — OrderManager.kt
    레이어: L3_Composite
    → 파일명에 금지 패턴 'Manager' 포함. 대안: Manager→Coordinator/Service, Helper→Util, Impl→(인터페이스명 그대로)
    → 레이어 'L3_Composite'의 네이밍 패턴과 불일치. 예시: OrderCommandCompositeService.kt, OrderQueryCompositeService.kt, PaymentRefundCompositeService.kt
  ```

## If you get stuck

| What you see | What to do |
|---|---|
| The naming hook says nothing, but a name looks wrong | The hook finds the layer through the map. Without a map it does not judge — put one at `.strata/layer-map.yaml` |
| `== 판정 불가 — 선언이 코드와 맞지 않음` ("cannot judge — the declaration does not match the code") | There is no map, or the map's paths catch no file |
| Two domains must be used together | Do not call within the same layer; tie them together one layer up (LM2, or L3). LM2 ties together at most two domains |
| Several layers share a calculation function | Put pure calculations that need no injection in L1 as an `object` (`MoneyUtil`). Do not create a forced Coordinator just to dodge the same-layer rule |

## Next lesson

[3. ArchUnit check](03-archunit.md) — right now nothing stops the controller from calling L2 directly. In the next lesson
you tie the layer direction into tests so the build catches violations.
