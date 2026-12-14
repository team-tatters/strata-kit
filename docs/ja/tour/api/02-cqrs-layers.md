---
title: "2. CQRS のレイヤー"
sidebar: { order: 2 }
status: ready   # draft | ready — ready のページだけが公開されます
translated_from: 91e7168404e8
---

# 2. CQRS のレイヤー

## このレッスンですること

1 レッスンでガイダンスに書かれたレイヤーの順序（L1 → LM1 → L2 → LM2 → L3 → Route）は、まだ文章にすぎません。このレッスンでは、
注文の作成（コマンド）と注文の照会（クエリ）という二つのユースケースを、その六つの層に実際に分けて置きます。終えると、新しいクラスを
どの層・どのパッケージに置くかを決められるようになり、二つのドメインを一緒に使う必要があるときにどこでまとめるかが分かります。

**CQRS** は、コマンド（書き込み）とクエリ（読み取り）を別々の経路に分ける設計です。Kotlin では **パッケージ名の一区切り**
（`component`、`inherite`、`data`、`coordinate`、`composite`、`controller`）が層を決めます。最後に、フックがファイルパスから
層を見分けるのに使うレイヤーマップを書き、命名規則の警告に従ってファイル一つの置き場所を正します。

## やってみる

### 六つの層

| 層 | パッケージ | 役目 | `shop-api` では |
|---|---|---|---|
| 依存なし部品レイヤー (L1) | `..component..` | フレームワークに依存しない純粋な関数・定数・型、上の層が頼る小さなポート | `OrderStatusType`、`MoneyUtil`（金額の検査）、`TransactionPort` |
| 共通基盤レイヤー (LM1) | `..inherite..` | L2 が受け継ぐ共通部分: 基底エンティティ、DB 設定、ポートの実装 | `BaseEntity`、`TransactionConfig` |
| データアクセスレイヤー (L2) | `..data.<ドメイン>..` | 単純なデータ制御。自分の名前をそのまま使うエンティティ、下段（Repository）と上段（Command/QueryService） | `Order`、`OrderRepository`、`OrderCommandService`、`OrderQueryService`、`Refund`、`RefundRepository`、`RefundQueryService` |
| ドメイン調整レイヤー (LM2) | `..coordinate.<ドメイン>..` | 複数の L3 が再利用する業務のまとまり | `OrderQueryCoordinator`（注文 + 返金合計） |
| ユースケース組み立てレイヤー (L3) | `..composite.<ドメイン>..` | ユースケース一つ — まとめ、計算し、応答の形に整え、トランザクションを開く | `OrderCommandCompositeService`、`OrderQueryCompositeService` |
| リクエスト入口レイヤー (Route) | `..controller..` | HTTP を受けて L3 に渡す | `OrderController` |

コードは、層がどうつながるかが分かる部分だけを載せます。コマンド側は、コントローラー → L3 → L2 の CommandService → Repository
の順に下っていきます。トランザクションはユースケースを持つ L3 が開きます。L2 はトランザクションを自分では開かず、開かれたトランザクションの中でだけ
動きます。

L3 が Spring のトランザクション実装に直接縛られないよう、トランザクションを開く仕事はフレームワークの型を持たない小さなポートで
包みます。インターフェースは L1 に、実装は LM1 に置きます。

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

（コード中のコメントは原文のままです。順に「L3 がトランザクションを開くポート（フレームワークの型なし）」「ポートの実装。Spring の TransactionTemplate で開く」「注文の作成」「開かれたトランザクションの中でだけ動く」という意味です。）

`MANDATORY` は「開かれたトランザクションがなければ例外」という意味です。誰かが L3 を飛ばしてこのメソッドを呼べば、実行したときすぐに
分かります。保存したエンティティは L2 の外に出さず、上の層に必要な値だけを DTO（`OrderCreated`）に変えて返します。

クエリ側もエンティティの代わりに DTO を返します。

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

クエリ側では、注文とその注文の返金合計を一緒に読む必要があります。二つのドメイン（`order`、`refund`）の L2 をまとめる仕事は同じ層どうしでは
できないので、一つ上の層の LM2 が受け持ちます。ほかのドメインから見えるのは L2 の上段（`RefundQueryService`）だけです。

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

コントローラーが知っているのは二つの L3 だけです。リクエスト DTO（`PlaceOrderRequest`）はコントローラーにとどまり、下の層には降りていきません。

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

### レイヤーマップ

3 レッスンで組み込む ArchUnit はパッケージ名から層を見分けるので、マップは要りません。マップは、エージェントがファイルを書くときに動く
フック（命名規則、マップの点検）がファイルパスから層を見分けるのに使います。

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

### 命名規則で置き場所を見つける

最初、注文と返金合計をまとめる `OrderQueryCoordinator.kt` を、注文の照会サービスの隣（`data/order/`）に置いたとしましょう。エージェントがファイルを
書こうとするときに動く命名フックを、すべての Kotlin ファイルに手で実行してみます。

```sh
$ for f in $(find src -name "*.kt" | sort); do "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" validate-naming $f; done
```

```text
⚠ Strata 네이밍 컨벤션 경고 — OrderQueryCoordinator.kt
  레이어: L2_DataLayer
  → 레이어 'L2_DataLayer'에 다른 레이어의 역할 이름 'Coordinator'. 이 레이어의 이름: UserCommandService.ts, OrderQueryService.ts, OrderRepository.ts
```

この警告（キットのメッセージは韓国語で出ます）は、「Strata 命名規約の警告 — レイヤー 'L2_DataLayer' にほかのレイヤーの役割名 'Coordinator'」と、
このファイルの名前にほかの層の役割（`Coordinator`）が付いていることを伝えています（名前の例が `.ts` で表示されるのは、命名規則の例が言語共通だからです）。
L2 に置かれるのは、自分の名前をそのまま使うエンティティ、Repository・Template・CommandService・QueryService、そしてサービスが返す単純な結果型です。
そのため、エンティティのファイル `data/order/Order.kt` には警告が出ません。二つのドメインをまとめる Coordinator は LM2 の受け持ちなので、ファイルを `coordinate/order/` に移してもう一度実行すると、警告は
出ません。L1 の `TransactionPort` のように上の層が頼る小さなポートは、`{Name}Port` が L1 の名前の形なので警告が出ません。最後に、マップがリポジトリのすべてのコードファイルを覆っているかを点検します。マップから漏れたファイルは層が分からないため、
フックの検査からも漏れます。

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" check-layer --audit
```

## こう表示されれば成功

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

出力の韓国語は「コードファイル 17・マップに該当 17・除外範囲 0・未対応 0」「レイヤーマップが覆う割合 100%」という意味です。
命名フックが何も出力せず、マップが 100% を覆っていれば成功です。この状態をコミットします。

## 何が起きたか

- **方向**: 各層が使える層は、キットのレイヤールールファイル（`core/rules/layer-rules.yaml`）に書かれています。Route は L3・L1 だけを、
  L3 は LM2・L2・L1 だけを、LM2 は L2・LM1・L1 だけを使います。コントローラーが L2 を直接呼ぶとユースケース（L3）を飛ばすことになり、
  同じ仕事をする経路が二つできてしまいます。
- **L3 は LM1 を知りません。** そのためトランザクションを LM1 の実装ではなく L1 の `TransactionPort` で開きます。実装（`TransactionConfig`）は、
  Spring がアプリを起動するときに型で探して注入します。レッスン 3 の ArchUnit テストは層のあいだの呼び出しとフィールドアクセスをこの表どおりに
  見るので、L3 が LM1 の実装を直接使うと失敗します。エンティティ（`Order`）は L2 の中にとどまり、L3 は L2 が返した DTO だけを扱います。
  これはコンベンションのルールであり、ArchUnit テストが見るものではありません — L3 は L2 を使えるからです。コンベンションの例のように
  エンティティのクラスを `internal` で宣言しておけば、公開のサービス関数がエンティティを返すコードは Kotlin コンパイラーが拒否します。
- **同じ層どうしは原則として呼び合いません。** L2・LM2・L3 は、ドメインどうしで互いを呼びません（`cross_reference: false`）。
  注文の照会に返金合計が必要なときに、`OrderQueryService` が `RefundQueryService` を呼ばず、LM2 が二つをまとめたのはこのためです。
  L1 は例外で、共通ユーティリティどうしは互いに使えます。
- **コマンドとクエリが分かれます。** 作成は L3 が開いたトランザクションの中の CommandService を、照会は QueryService（読み取り専用）を通ります。
  同じ注文ドメインでも二つの経路は別々のクラスを通るので、読み取りの最適化やキャッシュを、書き込みの経路に影響を与えずに変えられます。
- **名前が層を語ります。** `OrderService` や `OrderManager` のように層が分からない名前には、フックが警告を出します。

  ```text
  ⚠ Strata 네이밍 컨벤션 경고 — OrderManager.kt
    레이어: L3_Composite
    → 파일명에 금지 패턴 'Manager' 포함. 대안: Manager→Coordinator/Service, Helper→Util, Impl→(인터페이스명 그대로)
    → 레이어 'L3_Composite'의 네이밍 패턴과 불일치. 예시: OrderCommandCompositeService.kt, OrderQueryCompositeService.kt, PaymentRefundCompositeService.kt
  ```

  ファイル名に禁止パターン 'Manager' が含まれていることと、その代わりの名前（Manager→Coordinator/Service など）を示しています。

## 詰まったら

| 表示されるもの | すること |
|---|---|
| 名前が間違っていそうなのに命名フックが何も言わない | フックはマップから層を探します。マップがなければ判定しません。`.strata/layer-map.yaml` を置きます |
| `== 판정 불가 — 선언이 코드와 맞지 않음`（判定不可 — 宣言がコードと合わない） | マップがないか、マップのパスがどのファイルにも該当していません |
| 二つのドメインを一緒に使う必要がある | 同じ層から呼ばず、一つ上の層（LM2、または L3）でまとめます。LM2 がまとめるのはドメイン二つまでです |
| 計算関数を複数の層が共有する | 注入の要らない純粋な計算は L1 の `object` に置きます（`MoneyUtil`）。同じ層の参照禁止を避けるために、無理に Coordinator を作ることはしません |

## 次のレッスン

[3. ArchUnit の検査](03-archunit.md) — 今は、コントローラーが L2 を直接呼んでも何も止めません。次のレッスンでレイヤーの方向を
テストで縛り、違反をビルドが捕まえるようにします。
