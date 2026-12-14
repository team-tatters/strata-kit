---
title: "2. CQRS 레이어"
sidebar: { order: 2 }
status: ready   # draft | ready — ready 만 공개된다
---

# 2. CQRS 레이어

## 이 레슨에서 할 일

1 레슨에서 지침에 적힌 레이어 순서(L1 → LM1 → L2 → LM2 → L3 → Route)는 아직 글일 뿐입니다. 이 레슨에서는 주문
생성(명령)과 주문 조회(조회) 두 쓰임새를 그 여섯 층에 실제로 나눠 놓습니다. 마치면 새 클래스를 어느 층, 어느
패키지에 둘지 정할 수 있고, 두 도메인을 함께 써야 할 때 어디서 묶는지 알게 됩니다.

**CQRS** 는 명령(쓰기)과 조회(읽기)를 서로 다른 경로로 나누는 설계입니다. Kotlin 에서는 **패키지 이름의 한 마디**
(`component`, `inherite`, `data`, `coordinate`, `composite`, `controller`)가 층을 정합니다. 끝에서는 훅이 파일 경로로
층을 알아보는 데 쓰는 레이어 맵을 쓰고, 이름 규칙 경고를 따라 파일 하나의 자리를 바로잡습니다.

## 해 보기

### 여섯 층

| 층 | 패키지 | 하는 일 | `shop-api` 에서 |
|---|---|---|---|
| 의존 없는 부품 레이어 (L1) | `..component..` | 프레임워크 없는 순수 함수·상수·타입, 위 층이 기대는 작은 포트 | `OrderStatusType`, `MoneyUtil`(금액 검사), `TransactionPort` |
| 공통 기반 레이어 (LM1) | `..inherite..` | L2 가 물려받는 공통: 기반 엔티티, DB 설정, 포트의 구현 | `BaseEntity`, `TransactionConfig` |
| 데이터 접근 레이어 (L2) | `..data.<도메인>..` | 단순한 데이터 제어. 자기 이름을 그대로 쓰는 엔티티, 아래 단(Repository)과 위 단(Command/QueryService) | `Order`, `OrderRepository`, `OrderCommandService`, `OrderQueryService`, `Refund`, `RefundRepository`, `RefundQueryService` |
| 도메인 조정 레이어 (LM2) | `..coordinate.<도메인>..` | L3 들이 다시 쓰는 업무 묶음 | `OrderQueryCoordinator`(주문 + 환불 합계) |
| 유스케이스 조합 레이어 (L3) | `..composite.<도메인>..` | 쓰임새 하나 — 묶고, 계산하고, 응답 모양으로 정리하고, 트랜잭션을 엶 | `OrderCommandCompositeService`, `OrderQueryCompositeService` |
| 요청 진입 레이어 (Route) | `..controller..` | HTTP 를 받아 L3 에 넘김 | `OrderController` |

코드는 층이 어떻게 이어지는지 드러나는 부분만 싣습니다. 명령 쪽은 컨트롤러 → L3 → L2 의 CommandService → Repository
순으로 내려갑니다. 트랜잭션은 유스케이스를 가진 L3 가 엽니다. L2 는 트랜잭션을 직접 열지 않고, 열린 트랜잭션 안에서만
돕니다.

L3 가 Spring 의 트랜잭션 구현에 바로 묶이지 않도록, 트랜잭션을 여는 일은 프레임워크 타입이 없는 작은 포트로
감쌉니다. 인터페이스는 L1 에, 구현은 LM1 에 둡니다.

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

`MANDATORY` 는 "열린 트랜잭션이 없으면 예외" 라는 뜻입니다. 누군가 L3 를 건너뛰고 이 메서드를 부르면 실행할 때 바로
드러납니다. 저장한 엔티티는 L2 밖으로 내보내지 않고, 위 층에 필요한 값만 DTO(`OrderCreated`)로 바꿔 돌려줍니다.

조회 쪽도 엔티티 대신 DTO 를 돌려줍니다.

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

조회 쪽은 주문과 그 주문의 환불 합계를 함께 읽어야 합니다. 두 도메인(`order`, `refund`)의 L2 를 묶는 일은 같은 층끼리
할 수 없으니, 한 층 위의 LM2 가 맡습니다. 다른 도메인에서 보이는 것은 L2 의 위 단(`RefundQueryService`)뿐입니다.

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

컨트롤러는 L3 두 개만 압니다. 요청 DTO(`PlaceOrderRequest`)는 컨트롤러에 머물고 아래 층으로 내려가지 않습니다.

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

### 레이어 맵

3 레슨에서 붙일 ArchUnit 은 패키지 이름으로 층을 알아보므로 맵이 필요 없습니다. 맵은 에이전트가 파일을 쓸 때 도는
훅(이름 규칙, 맵 점검)이 파일 경로로 층을 알아보는 데 씁니다.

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

### 이름 규칙으로 자리 찾기

처음에는 주문과 환불 합계를 묶는 `OrderQueryCoordinator.kt` 를 주문 조회 서비스 옆(`data/order/`)에 두었다고 합시다. 에이전트가 파일을 쓰려 할 때 도는 이름 훅을 모든
Kotlin 파일에 손으로 돌려 봅니다.

```sh
$ for f in $(find src -name "*.kt" | sort); do "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" validate-naming $f; done
```

```text
⚠ Strata 네이밍 컨벤션 경고 — OrderQueryCoordinator.kt
  레이어: L2_DataLayer
  → 레이어 'L2_DataLayer'에 다른 레이어의 역할 이름 'Coordinator'. 이 레이어의 이름: UserCommandService.ts, OrderQueryService.ts, OrderRepository.ts
```

경고는 이 파일의 이름에 다른 층의 역할(`Coordinator`)이 붙어 있다고 말합니다(이름 예시가 `.ts` 로 나오는 것은 이름 규칙의
예시가 언어 공용이기 때문입니다). L2 에 놓이는 것은 자기 이름을 그대로 쓰는 엔티티, Repository·Template·CommandService·QueryService,
그리고 서비스가 돌려주는 단순한 결과 타입입니다. 그래서 엔티티 파일 `data/order/Order.kt` 에는 경고가 없습니다. 두 도메인을 묶는 Coordinator 는 LM2 의 몫이므로, 파일을 `coordinate/order/` 로 옮기고 다시 돌리면 경고가
없습니다. L1 의 `TransactionPort` 처럼 위 층이 기대는 작은 포트는 `{Name}Port` 가 L1 의 이름 모양이라 경고가 나지 않습니다. 마지막으로 맵이 저장소의 모든 코드 파일을 덮는지 점검합니다. 맵에 빠진 파일은 층을 알 수 없어 훅의 검사에서도
빠집니다.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" check-layer --audit
```

## 이렇게 보이면 된 것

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

이름 훅이 아무것도 출력하지 않고, 맵이 100% 를 덮으면 된 것입니다. 이 상태를 커밋합니다.

## 무슨 일이 일어났나

- **방향**: 각 층이 쓸 수 있는 층은 키트의 레이어 규칙 파일(`core/rules/layer-rules.yaml`)에 있습니다. Route 는 L3·L1 만, L3 는 LM2·L2·L1 만, LM2 는
  L2·LM1·L1 만 씁니다. 컨트롤러가 L2 를 바로 부르면 쓰임새(L3)를 건너뛰게 되고, 같은 일을 하는 경로가 둘 생깁니다.
- **L3 는 LM1 을 모릅니다.** 그래서 트랜잭션을 LM1 의 구현이 아니라 L1 의 `TransactionPort` 로 엽니다. 구현(`TransactionConfig`)은
  Spring 이 앱을 띄울 때 타입으로 찾아 넣어 줍니다. 3 레슨의 ArchUnit 테스트는 층 사이의 호출과 필드 접근을 이 표대로
  보므로, L3 가 LM1 의 구현을 직접 쓰면 실패합니다. 엔티티(`Order`)는 L2 안에 머물고, L3 는 L2 가 돌려준 DTO 만 다룹니다.
  이것은 컨벤션의 규칙이고 ArchUnit 테스트가 보는 것이 아닙니다 — L3 는 L2 를 쓸 수 있기 때문입니다. 컨벤션의 예시처럼
  엔티티 클래스를 `internal` 로 선언해 두면, 공개 서비스 함수가 엔티티를 돌려주는 코드는 Kotlin 컴파일러가 거절합니다.
- **같은 층끼리는 원칙적으로 부르지 않습니다.** L2·LM2·L3 는 도메인끼리 서로 부르지 않습니다(`cross_reference: false`).
  주문 조회에 환불 합계가 필요할 때 `OrderQueryService` 가 `RefundQueryService` 를 부르지 않고 LM2 가 둘을 묶은 이유입니다.
  L1 은 예외로, 공용 유틸리티끼리 서로 쓸 수 있습니다.
- **명령과 조회가 갈립니다.** 생성은 L3 가 연 트랜잭션 안의 CommandService 로, 조회는 QueryService(읽기 전용)로 갑니다. 같은 주문
  도메인이라도 두 경로가 다른 클래스를 지나므로, 읽기 최적화나 캐시를 쓰기 경로에 영향 없이 바꿀 수 있습니다.
- **이름이 층을 말합니다.** `OrderService` 나 `OrderManager` 처럼 층을 알 수 없는 이름은 훅이 경고합니다.

  ```text
  ⚠ Strata 네이밍 컨벤션 경고 — OrderManager.kt
    레이어: L3_Composite
    → 파일명에 금지 패턴 'Manager' 포함. 대안: Manager→Coordinator/Service, Helper→Util, Impl→(인터페이스명 그대로)
    → 레이어 'L3_Composite'의 네이밍 패턴과 불일치. 예시: OrderCommandCompositeService.kt, OrderQueryCompositeService.kt, PaymentRefundCompositeService.kt
  ```

## 막히면

| 보이는 것 | 할 일 |
|---|---|
| 이름 훅이 아무 말도 안 하는데 이름이 틀린 것 같다 | 훅은 맵으로 층을 찾습니다. 맵이 없으면 판정하지 않습니다 — `.strata/layer-map.yaml` 을 둡니다 |
| `== 판정 불가 — 선언이 코드와 맞지 않음` | 맵이 없거나, 맵의 경로가 어떤 파일에도 걸리지 않습니다 |
| 두 도메인을 함께 써야 한다 | 같은 층에서 부르지 말고 한 층 위(LM2, 또는 L3)에서 묶습니다. LM2 는 도메인 둘까지 묶습니다 |
| 계산 함수를 여러 층이 함께 쓴다 | 주입이 필요 없는 순수 계산은 L1 의 `object` 로 둡니다(`MoneyUtil`). 같은 층 참조 금지를 피하려고 억지 Coordinator 를 만들지 않습니다 |

## 다음 레슨

[3. ArchUnit 검사](03-archunit.md) — 지금은 컨트롤러가 L2 를 바로 불러도 아무것도 막지 않습니다. 다음 레슨에서 레이어
방향을 테스트로 묶어, 위반을 빌드가 잡게 합니다.
