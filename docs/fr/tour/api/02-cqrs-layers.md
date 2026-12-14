---
title: "2. Couches CQRS"
sidebar: { order: 2 }
status: ready   # draft | ready — seules les pages ready sont publiées
translated_from: 91e7168404e8
---

# 2. Couches CQRS

## Ce que vous allez faire

L'ordre des couches inscrit dans les consignes à la leçon 1 (L1 → LM1 → L2 → LM2 → L3 → Route) n'est encore que du
texte. Dans cette leçon, vous répartissez réellement deux cas d'utilisation, la création d'une commande client (côté
commande) et sa consultation (côté requête), dans ces six couches. À la fin, vous saurez décider dans quelle couche et
quel package placer une nouvelle classe, et vous saurez où relier deux domaines quand vous avez besoin des deux.

**CQRS** est une conception qui fait passer les commandes (écritures) et les requêtes (lectures) par des chemins
distincts. En Kotlin, c'est **un segment du nom de package** (`component`, `inherite`, `data`, `coordinate`,
`composite`, `controller`) qui détermine la couche. Pour finir, vous écrivez la layer map dont se servent les hooks pour
reconnaître une couche à partir d'un chemin de fichier, et vous suivez un avertissement de nommage pour remettre un
fichier à sa place.

## À vous de jouer

### Six couches

| Couche | Package | Rôle | Dans `shop-api` |
|---|---|---|---|
| Couche de composants sans dépendance (L1) | `..component..` | Fonctions pures, constantes et types sans framework, petits ports sur lesquels s'appuient les couches supérieures | `OrderStatusType`, `MoneyUtil` (contrôle des montants), `TransactionPort` |
| Couche de base partagée (LM1) | `..inherite..` | Ce dont L2 hérite en commun : l'entité de base, réglages de base de données, implémentations des ports | `BaseEntity`, `TransactionConfig` |
| Couche d'accès aux données (L2) | `..data.<domaine>..` | Contrôle simple des données. Les entités sous leur propre nom, un étage bas (Repository) et un étage haut (Command/QueryService) | `Order`, `OrderRepository`, `OrderCommandService`, `OrderQueryService`, `Refund`, `RefundRepository`, `RefundQueryService` |
| Couche de coordination du domaine (LM2) | `..coordinate.<domaine>..` | Regroupements métier que les L3 réutilisent | `OrderQueryCoordinator` (commande + total des remboursements) |
| Couche de composition des cas d'usage (L3) | `..composite.<domaine>..` | Un cas d'utilisation — regrouper, calculer, mettre en forme la réponse, ouvrir la transaction | `OrderCommandCompositeService`, `OrderQueryCompositeService` |
| Couche d'entrée des requêtes (Route) | `..controller..` | Reçoit le HTTP et le transmet à L3 | `OrderController` |

Seul le code qui montre comment les couches s'enchaînent est reproduit. Côté commande, on descend dans l'ordre
contrôleur → L3 → CommandService de L2 → Repository. C'est L3, qui porte le cas d'utilisation, qui ouvre la
transaction. L2 n'ouvre pas de transaction lui-même : il ne s'exécute qu'à l'intérieur d'une transaction déjà ouverte.

Pour que L3 ne soit pas lié directement à l'implémentation des transactions de Spring, l'ouverture d'une transaction est
enveloppée dans un petit port sans type de framework. L'interface va dans L1, l'implémentation dans LM1.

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

(Les commentaires signifient « le port par lequel L3 ouvre une transaction (sans type de framework) » et
« l'implémentation du port, qui ouvre la transaction avec le TransactionTemplate de Spring ».)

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

(Les commentaires signifient « création de commande » et « ne s'exécute qu'à l'intérieur d'une transaction ouverte ».)

`MANDATORY` signifie « exception s'il n'y a pas de transaction ouverte ». Si quelqu'un appelle cette méthode en
court-circuitant L3, cela se voit dès l'exécution. L'entité enregistrée ne sort pas de L2 : seules les valeurs dont la
couche supérieure a besoin sont renvoyées, converties en DTO (`OrderCreated`).

Côté requête aussi, on renvoie un DTO plutôt qu'une entité.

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

Côté requête, il faut lire une commande avec le total de ses remboursements. Relier les L2 de deux domaines (`order`,
`refund`) ne peut pas se faire au sein d'une même couche ; c'est donc LM2, une couche au-dessus, qui s'en charge. D'un
autre domaine, seul l'étage haut de L2 (`RefundQueryService`) est visible.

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

Le contrôleur ne connaît que les deux L3. Le DTO de requête HTTP (`PlaceOrderRequest`) reste dans le contrôleur et ne
descend pas dans les couches inférieures.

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

### La layer map

ArchUnit, que vous mettrez en place à la leçon 3, reconnaît les couches par le nom de package et n'a pas besoin de map.
La map sert aux hooks qui s'exécutent quand l'agent écrit un fichier (règles de nommage, contrôle de la map) pour
reconnaître une couche à partir d'un chemin de fichier.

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

### Trouver la bonne place grâce aux règles de nommage

Supposons qu'au départ vous ayez placé `OrderQueryCoordinator.kt`, qui relie une commande au total de ses remboursements,
à côté du service de consultation des commandes (`data/order/`). Lancez à la main, sur tous les fichiers Kotlin, le hook de nommage qui s'exécute quand l'agent
s'apprête à écrire un fichier.

```sh
$ for f in $(find src -name "*.kt" | sort); do "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" validate-naming $f; done
```

```text
⚠ Strata 네이밍 컨벤션 경고 — OrderQueryCoordinator.kt
  레이어: L2_DataLayer
  → 레이어 'L2_DataLayer'에 다른 레이어의 역할 이름 'Coordinator'. 이 레이어의 이름: UserCommandService.ts, OrderQueryService.ts, OrderRepository.ts
```

L'avertissement (en coréen : « avertissement de convention de nommage ») indique que le nom de ce fichier porte le nom de rôle
d'une autre couche (`Coordinator`), et énumère les noms de cette couche (ils se terminent par `.ts` parce que les exemples des règles de
nommage sont communs à tous les langages). Ce qui a sa place dans L2, ce sont l'entité sous son propre nom, les Repository, Template, CommandService
et QueryService, et les types de résultat simples que renvoient les services. C'est pourquoi le fichier d'entité `data/order/Order.kt` ne déclenche aucun avertissement.
Un Coordinator qui relie deux domaines relève de LM2 : déplacez le fichier vers `coordinate/order/`, relancez : plus aucun
avertissement. Un petit port sur lequel s'appuient les couches supérieures, comme `TransactionPort` dans L1,
n'en déclenche pas non plus, car `{Name}Port` est une forme de nom de L1. Enfin, vérifiez que la map couvre tous les fichiers de code du dépôt. Un fichier absent de la map n'a pas
de couche connue, et il échappe donc aussi aux contrôles des hooks.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" check-layer --audit
```

## Ce que vous devez voir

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

C'est terminé quand le hook de nommage n'affiche rien et que la map couvre 100 % (`미대응 0` signifie « 0 non
couvert »). Commitez cet état.

## Ce qui s'est passé

- **Le sens** : les couches que chaque couche peut utiliser figurent dans le fichier de règles de couches du kit
  (`core/rules/layer-rules.yaml`). Route n'utilise que L3 et L1 ; L3 que LM2, L2 et L1 ; LM2 que L2, LM1 et L1. Si le
  contrôleur appelle L2 directement, il court-circuite le cas d'utilisation (L3), et deux chemins qui font le même
  travail apparaissent.
- **L3 ne connaît pas LM1.** C'est pourquoi il ouvre la transaction non pas avec l'implémentation de LM1 mais avec le
  `TransactionPort` de L1. L'implémentation (`TransactionConfig`) est trouvée par son type et injectée par Spring au
  démarrage de l'application. Le test ArchUnit de la leçon 3 examine les appels et les accès aux champs entre couches
  d'après ce tableau : il échoue si L3 utilise directement l'implémentation de LM1. Les entités (`Order`) restent dans
  L2, et L3 ne manipule que les DTO renvoyés par L2. C'est la règle de la convention, et non une chose que vérifie le
  test ArchUnit : L3 a le droit d'utiliser L2. Si vous déclarez la classe d'entité `internal`, comme le fait l'exemple
  de la convention, le compilateur Kotlin refuse une fonction publique de service qui renvoie l'entité.
- **En principe, une couche ne s'appelle pas elle-même.** Dans L2, LM2 et L3, les domaines ne s'appellent pas entre eux
  (`cross_reference: false`). C'est pourquoi, lorsque la consultation de commande a eu besoin du total des
  remboursements, `OrderQueryService` n'a pas appelé `RefundQueryService` : c'est LM2 qui a relié les deux. L1 fait
  exception : les utilitaires partagés peuvent s'utiliser entre eux.
- **Commandes et requêtes se séparent.** La création passe par le CommandService, à l'intérieur de la transaction ouverte par L3, la
  consultation par QueryService (lecture seule). Même au sein du domaine des commandes client, les deux chemins
  traversent des classes différentes : on peut donc modifier les optimisations de lecture ou le cache sans toucher au
  chemin d'écriture.
- **Le nom dit la couche.** Les noms qui ne révèlent pas de couche, comme `OrderService` ou `OrderManager`, déclenchent
  un avertissement du hook — ici, que le nom de fichier contient le motif interdit `Manager` (alternatives : Coordinator
  ou Service) et qu'il ne correspond pas au modèle de nom de L3.

  ```text
  ⚠ Strata 네이밍 컨벤션 경고 — OrderManager.kt
    레이어: L3_Composite
    → 파일명에 금지 패턴 'Manager' 포함. 대안: Manager→Coordinator/Service, Helper→Util, Impl→(인터페이스명 그대로)
    → 레이어 'L3_Composite'의 네이밍 패턴과 불일치. 예시: OrderCommandCompositeService.kt, OrderQueryCompositeService.kt, PaymentRefundCompositeService.kt
  ```

## En cas de blocage

| Ce que vous voyez | Que faire |
|---|---|
| Le hook de nommage ne dit rien, mais un nom semble faux | Le hook trouve la couche grâce à la map. Sans map, il ne juge pas — placez-en une dans `.strata/layer-map.yaml` |
| `== 판정 불가 — 선언이 코드와 맞지 않음` (« jugement impossible — la déclaration ne correspond pas au code ») | Il n'y a pas de map, ou ses chemins ne correspondent à aucun fichier |
| Deux domaines doivent être utilisés ensemble | Ne les appelez pas au sein d'une même couche ; reliez-les une couche au-dessus (LM2, ou L3). LM2 relie au plus deux domaines |
| Plusieurs couches partagent une fonction de calcul | Placez les calculs purs qui n'ont besoin d'aucune injection dans L1, sous forme d'`object` (`MoneyUtil`). Ne créez pas de Coordinator artificiel juste pour contourner l'interdiction de référence au sein d'une même couche |

## Leçon suivante

[3. Contrôle ArchUnit](03-archunit.md) — pour l'instant, rien n'empêche le contrôleur d'appeler L2 directement. Dans la
leçon suivante, vous liez le sens des couches à des tests, pour que le build détecte les violations.
