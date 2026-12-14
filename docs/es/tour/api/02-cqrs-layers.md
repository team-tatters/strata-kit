---
title: "2. Capas CQRS"
sidebar: { order: 2 }
status: ready   # draft | ready — solo se publican las páginas ready
translated_from: 91e7168404e8
---

# 2. Capas CQRS

## Qué harás en esta lección

El orden de capas que quedó escrito en la guía en la lección 1 (L1 → LM1 → L2 → LM2 → L3 → Route) todavía es solo texto.
En esta lección repartes de verdad dos casos de uso, crear un pedido (un comando) y consultar un pedido (una consulta),
entre esas seis capas. Al terminar sabrás decidir en qué capa y en qué paquete va una clase nueva, y sabrás dónde se
juntan dos dominios cuando hay que usarlos a la vez.

**CQRS** es un diseño que separa los comandos (escrituras) y las consultas (lecturas) en caminos distintos. En Kotlin,
**un segmento del nombre del paquete** (`component`, `inherite`, `data`, `coordinate`, `composite`, `controller`) decide
la capa. Al final escribes el mapa de capas que los hooks usan para reconocer la capa a partir de la ruta de un archivo,
y sigues un aviso de las reglas de nombres para poner un archivo en su sitio.

## Pruébalo

### Las seis capas

| Capa | Paquete | Qué hace | En `shop-api` |
|---|---|---|---|
| Capa de componentes sin dependencias (L1) | `..component..` | Funciones puras, constantes y tipos sin framework, y pequeños puertos en los que se apoyan las capas superiores | `OrderStatusType`, `MoneyUtil` (comprobación de importes), `TransactionPort` |
| Capa de base compartida (LM1) | `..inherite..` | Lo común que hereda L2: la entidad base, configuración de la BD, implementaciones de los puertos | `BaseEntity`, `TransactionConfig` |
| Capa de acceso a datos (L2) | `..data.<dominio>..` | Control simple de los datos. Las entidades con su propio nombre, un nivel inferior (Repository) y uno superior (Command/QueryService) | `Order`, `OrderRepository`, `OrderCommandService`, `OrderQueryService`, `Refund`, `RefundRepository`, `RefundQueryService` |
| Capa de coordinación de dominio (LM2) | `..coordinate.<dominio>..` | Conjuntos de lógica de negocio que reutilizan las L3 | `OrderQueryCoordinator` (pedido + total reembolsado) |
| Capa de composición de casos de uso (L3) | `..composite.<dominio>..` | Un caso de uso: junta, calcula, da forma de respuesta y abre la transacción | `OrderCommandCompositeService`, `OrderQueryCompositeService` |
| Capa de entrada de peticiones (Route) | `..controller..` | Recibe HTTP y lo pasa a L3 | `OrderController` |

Solo se incluye el código que muestra cómo se conectan las capas. El lado de los comandos baja así: controlador → L3 →
CommandService de L2 → Repository. La transacción la abre L3, que tiene el caso de uso. L2 no abre transacciones por su
cuenta: solo se ejecuta dentro de una transacción ya abierta.

Para que L3 no quede atada directamente a la implementación de transacciones de Spring, abrir la transacción se envuelve
en un pequeño puerto sin tipos del framework. La interfaz va en L1 y la implementación en LM1.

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

(En español, los comentarios dicen «el puerto con el que L3 abre transacciones (sin tipos del framework)» y «la
implementación del puerto; abre con el `TransactionTemplate` de Spring».)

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

(Los comentarios dicen «crear un pedido» y «solo se ejecuta dentro de una transacción abierta».) `MANDATORY` significa
«si no hay una transacción abierta, excepción». Si alguien se salta L3 y llama a este método, se nota en cuanto se
ejecuta. La entidad guardada no sale de L2: solo se devuelven, convertidos en un DTO (`OrderCreated`), los valores que
necesita la capa superior.

El lado de las consultas también devuelve DTO en lugar de entidades.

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

El lado de las consultas tiene que leer un pedido junto con el total reembolsado de ese pedido. Juntar las L2 de dos
dominios (`order`, `refund`) no se puede hacer dentro de la misma capa, así que se encarga LM2, una capa por encima. Lo
único que se ve desde otro dominio es el nivel superior de L2 (`RefundQueryService`).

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

El controlador solo conoce las dos L3. El DTO de la petición (`PlaceOrderRequest`) se queda en el controlador y no baja a
las capas inferiores.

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

### El mapa de capas

ArchUnit, que añadirás en la lección 3, reconoce las capas por el nombre del paquete y no necesita mapa. El mapa lo usan
los hooks que se ejecutan cuando el agente escribe un archivo (reglas de nombres, revisión del mapa) para reconocer la
capa a partir de la ruta del archivo.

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

### Encontrar el sitio con las reglas de nombres

Supón que al principio pusiste `OrderQueryCoordinator.kt`, que junta un pedido con su total reembolsado, al lado del
servicio de consulta de pedidos (`data/order/`). Ejecuta a mano sobre todos los archivos Kotlin el hook de nombres, el que se ejecuta cuando el agente va a
escribir un archivo.

```sh
$ for f in $(find src -name "*.kt" | sort); do "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" validate-naming $f; done
```

```text
⚠ Strata 네이밍 컨벤션 경고 — OrderQueryCoordinator.kt
  레이어: L2_DataLayer
  → 레이어 'L2_DataLayer'에 다른 레이어의 역할 이름 'Coordinator'. 이 레이어의 이름: UserCommandService.ts, OrderQueryService.ts, OrderRepository.ts
```

El aviso (en español: «aviso de convenciones de nombres») dice que el nombre de este archivo lleva el nombre de rol de
otra capa (`Coordinator`), y enumera los nombres de esta capa (terminan en `.ts` porque los ejemplos de las reglas de nombres son comunes a todos los
lenguajes). Lo que va en L2 es la entidad con su propio nombre, Repository, Template, CommandService y QueryService, y los
tipos de resultado simples que devuelven los servicios. Por eso el archivo de la entidad `data/order/Order.kt` no recibe aviso. Un Coordinator que junta
dos dominios es cosa de LM2, así que mueve el archivo a `coordinate/order/` y vuelve a ejecutarlo: ya no hay avisos. Un puerto pequeño en el que se apoyan las capas superiores, como `TransactionPort` de L1, no
recibe aviso, porque `{Name}Port` es una forma de nombre de L1. Por último, comprueba que el mapa cubre todos los
archivos de código del repositorio. Un archivo que el mapa no cubre no tiene capa conocida, así que también se queda
fuera de las comprobaciones de los hooks.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" check-layer --audit
```

## Qué deberías ver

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

Si el hook de nombres no imprime nada y el mapa cubre el 100 % (`미대응 0` significa «sin mapear 0»), está hecho. Haz
commit de este estado.

## Qué ha pasado

- **Dirección**: las capas que cada capa puede usar están en el archivo de reglas de capas del kit
  (`core/rules/layer-rules.yaml`). Route usa solo L3 y L1; L3, solo LM2, L2 y L1; LM2, solo L2, LM1 y L1. Si el
  controlador llama directamente a L2, se salta el caso de uso (L3) y aparecen dos caminos que hacen lo mismo.
- **L3 no conoce LM1.** Por eso abre las transacciones con el `TransactionPort` de L1, no con la implementación de LM1.
  La implementación (`TransactionConfig`) la busca por tipo e inyecta Spring al arrancar la aplicación. La prueba de
  ArchUnit de la lección 3 mira las llamadas y los accesos a campos entre capas según esta tabla, así que falla si L3 usa
  directamente la implementación de LM1. Las entidades (`Order`) se quedan dentro de L2, y L3 solo maneja los DTO que
  devuelve L2. Esa es la regla de la convención, no algo que compruebe la prueba de ArchUnit: L3 puede usar L2. Si
  declaras la clase de la entidad como `internal`, como hace el ejemplo de la convención, el compilador de Kotlin rechaza
  una función pública de un servicio que devuelva la entidad.
- **Por norma, una capa no se llama a sí misma.** En L2, LM2 y L3 los dominios no se llaman entre sí
  (`cross_reference: false`). Por eso, cuando la consulta del pedido necesitó el total reembolsado, `OrderQueryService` no
  llamó a `RefundQueryService`, sino que LM2 juntó los dos. L1 es la excepción: las utilidades comunes pueden usarse
  entre sí.
- **Comandos y consultas se separan.** La creación pasa por CommandService dentro de la transacción que abrió L3, y la consulta
  por QueryService (solo lectura). Aunque sea el mismo dominio de pedidos, los dos caminos atraviesan clases distintas,
  así que puedes cambiar optimizaciones de lectura o cachés sin afectar al camino de escritura.
- **El nombre dice la capa.** Los nombres que no revelan la capa, como `OrderService` u `OrderManager`, reciben un aviso
  del hook; aquí, que el nombre del archivo contiene el patrón prohibido `Manager` (alternativas: Coordinator o Service)
  y que no encaja con la forma de los nombres de L3.

  ```text
  ⚠ Strata 네이밍 컨벤션 경고 — OrderManager.kt
    레이어: L3_Composite
    → 파일명에 금지 패턴 'Manager' 포함. 대안: Manager→Coordinator/Service, Helper→Util, Impl→(인터페이스명 그대로)
    → 레이어 'L3_Composite'의 네이밍 패턴과 불일치. 예시: OrderCommandCompositeService.kt, OrderQueryCompositeService.kt, PaymentRefundCompositeService.kt
  ```

## Si te atascas

| Lo que ves | Qué hacer |
|---|---|
| El hook de nombres no dice nada, pero un nombre parece incorrecto | El hook encuentra la capa a través del mapa. Sin mapa no juzga: pon uno en `.strata/layer-map.yaml` |
| `== 판정 불가 — 선언이 코드와 맞지 않음` («no se puede juzgar: la declaración no coincide con el código») | No hay mapa, o las rutas del mapa no corresponden a ningún archivo |
| Hay que usar dos dominios juntos | No los llames dentro de la misma capa; júntalos una capa por encima (LM2, o L3). LM2 junta como mucho dos dominios |
| Varias capas comparten una función de cálculo | Pon los cálculos puros que no necesitan inyección en L1 como un `object` (`MoneyUtil`). No crees un Coordinator forzado solo para esquivar la prohibición de referencias dentro de la misma capa |

## Siguiente lección

[3. Comprobación con ArchUnit](03-archunit.md): ahora mismo nada impide que el controlador llame directamente a L2. En la
siguiente lección atas la dirección de las capas a unas pruebas para que la compilación detecte las infracciones.
