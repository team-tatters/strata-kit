---
title: "4. Regla opcional: borrado lógico"
sidebar: { order: 4 }
status: ready   # draft | ready — solo se publican las páginas ready
translated_from: edda84c5230c
---

# 4. Regla opcional: borrado lógico

## Qué harás en esta lección

Las dos lecciones anteriores trataban de una regla que protege un verificador (las capas). Esta lección trata de una
regla cuya adopción elige el proyecto. El **borrado lógico** (soft delete) consiste en no borrar la fila, sino dejar solo
una marca de «borrado» y excluirla de las consultas por defecto. Al terminar sabrás cómo dejar tu propia respuesta sobre
el valor por defecto que fijó el perfil, y cómo comprobar antes de la revisión una regla que no tiene verificador propio.

Primero **respondes explícitamente** a la tarjeta «solo borrado lógico», que el perfil dejó adoptada por defecto en la
lección 1. Después, mientras construyes la cancelación de reembolsos, verás cómo encontrar el código que borra filas y
cómo cambiarlo por código que deja una marca de borrado y la excluye de las consultas por defecto.

## Pruébalo

### Responder a la tarjeta

Esta tarjeta es una **tarjeta adoptable**, es decir, una tarjeta que pasa a ser must cuando el proyecto la adopta
([glosario](../../glossary.md)). No encaja en todos los proyectos (un servicio que solo tiene caché, una CLI sin base de
datos), así que la elige el proyecto; pero una vez elegida, no se puede desactivar, como cualquier otra must. `shop-api`
es un servicio que guarda él mismo los pedidos y los reembolsos, así que respondes que la adoptas.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" recommend . \
    --profile backend.kotlin-spring-cqrs --uses-vault yes --domain personal --harness claude --locale ko \
    --adopt rec.data.soft-delete-only --apply
```

```text
proposal: 21 cards (13 must), 0 waived, 0 problems → .strata/kit/proposal.next.yaml — .strata/kit/proposal.yaml is approved and kept; review proposal.next.yaml, then replace it and set approved: true
…
  ? rec.data.soft-delete-only: adopted — “삭제는 소프트 삭제만” 카드를 이 프로젝트의 must 로 채택합니까? 도메인 데이터는 물리 삭제하지 않고 삭제 표시로 남겨 기본 조회에서 뺀다.
…
```

(En español, la pregunta dice: «¿Adoptas la tarjeta "solo borrado lógico" como must de este proyecto? Los datos del
dominio no se borran físicamente: se dejan con una marca de borrado y se excluyen de las consultas por defecto».)

La propuesta ya aprobada se queda como está y ha aparecido `proposal.next.yaml`. Mira qué ha cambiado.

```sh
$ diff .strata/kit/proposal.yaml .strata/kit/proposal.next.yaml
```

```text
275c275
<   answered: false
---
>   answered: true
```

(Se ha recortado la diferencia de `approved` del final.) El número de tarjetas es el mismo: lo único que cambia es
`answered`, el registro de que la elección pasó de «un valor por defecto que fijó el perfil» a «lo que eligió este
proyecto». Cuando la siguiente persona lea la propuesta, quedará constancia de quién lo decidió. Ponla en su lugar,
apruébala y vuelve a generar.

```sh
$ mv .strata/kit/proposal.next.yaml .strata/kit/proposal.yaml   # y luego approved: true
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" generate . --apply
```

### Una cancelación de reembolsos que borra la fila

Cancelar un reembolso es un único caso de uso, así que pones el caso de uso en L3 y, como en la creación de pedidos de la
lección 2, L3 abre la transacción con `TransactionPort`.

```kotlin
// composite/refund/RefundCommandCompositeService.kt — 환불 취소
@Service
class RefundCommandCompositeService(
    private val tx: TransactionPort,
    private val refunds: RefundCommandService,
) {
    fun cancel(refundId: Long) = tx.inTransaction { refunds.cancel(refundId) }
}
```

(El comentario dice «cancelar reembolso».) En L2 añades el comando que se ejecuta dentro de esa transacción. Al principio,
escríbelo de la forma más fácil.

```kotlin
// data/refund/RefundCommandService.kt (package·import 줄은 줄임)
@Service
class RefundCommandService(private val repository: RefundRepository) {
    @Transactional(propagation = Propagation.MANDATORY)
    fun cancel(refundId: Long) = repository.deleteById(refundId)
}
```

(El comentario de la primera línea dice que se han omitido las líneas de package e import.) Esta tarjeta no tiene verificador propio. La comprobación escrita en la tarjeta es «no hay borrados de tablas de
entidades en repositorios ni migraciones», un elemento de la lista de revisión. Antes de la revisión puedes buscar en
una sola línea las llamadas que borran filas.

```sh
$ grep -rnE "\.delete(ById|All|AllInBatch)?\(|DELETE FROM|@Modifying" src/main || echo "(없음)"
```

```text
src/main/kotlin/com/example/shop/data/refund/RefundCommandService.kt:10:    fun cancel(refundId: Long) = repository.deleteById(refundId)
```

Aparece el `deleteById` que acabas de escribir. Cambia este código para que deje una marca de borrado.

### Cambiar a una marca de borrado

Todas las entidades comparten la marca de borrado, así que ponla en `BaseEntity` de LM1, donde vive el padre común de
las entidades.

```kotlin
// inherite/BaseEntity.kt
@MappedSuperclass
abstract class BaseEntity {
    @Column(nullable = false, updatable = false)
    var createdAt: Instant = Instant.now()

    /** 삭제 표시. null 이면 살아 있는 행이다 — 행을 지우지 않는다(rec.data.soft-delete-only) */
    var deletedAt: Instant? = null

    fun markDeleted(at: Instant = Instant.now()) {
        if (deletedAt == null) deletedAt = at
    }
}
```

(En español, el comentario de documentación dice «marca de borrado; null significa que la fila está viva — las filas no
se borran».) Excluir de las consultas por defecto las filas marcadas es tarea de la entidad. `@SQLRestriction` de
Hibernate añade la condición a todas las consultas que leen esta entidad.

```kotlin
// data/refund/Refund.kt
@Entity
@SQLRestriction("deleted_at IS NULL")   // 기본 조회에서 삭제 표시된 행을 뺀다
class Refund(
    var orderId: Long,
    var amount: Long,
    @Id @GeneratedValue var id: Long? = null,
) : BaseEntity()
```

(El comentario dice «excluye de las consultas por defecto las filas con marca de borrado».) La cancelación solo deja la
marca. Como se modificó la entidad leída dentro de la transacción que abrió L3, el guardado ocurre cuando se hace commit
de la transacción de L3. En el código de L3 no hay nada que cambiar.

```kotlin
// data/refund/RefundCommandService.kt
@Service
class RefundCommandService(private val repository: RefundRepository) {
    /** 환불 취소 — 행을 지우지 않고 삭제 표시만 남긴다 */
    @Transactional(propagation = Propagation.MANDATORY)
    fun cancel(refundId: Long) {
        val refund = repository.findById(refundId).orElseThrow { NoSuchElementException("환불 없음: $refundId") }
        refund.markDeleted()
    }
}
```

(Los textos dicen «cancelar reembolso — no borra la fila, solo deja la marca de borrado» y «reembolso no encontrado».)
Después de corregirlo, vuelve a ejecutar la misma búsqueda.

```sh
$ grep -rnE "\.delete(ById|All|AllInBatch)?\(|DELETE FROM|@Modifying" src/main || echo "(없음)"
```

## Qué deberías ver

```text
(없음)
```

(`없음` significa «ninguno».) El hook de nombres y el hook de edición tampoco dicen nada sobre los cuatro archivos
modificados.

> En el entorno donde se escribió este tour no había Gradle, así que este código no se compiló ni se probó. En tu
> entorno, compruébalo con una prueba de repositorio: crea un reembolso y cancélalo con `RefundCommandCompositeService.cancel` (si llamas directamente a L2, por `MANDATORY`
> salta una excepción de que no hay transacción abierta); `RefundRepository.findByOrderId`
> no debe devolver ese reembolso, y en la base de datos debe seguir la fila con `deleted_at` relleno.

## Qué ha pasado

- **Las consultas se ajustan solas.** `RefundQueryService.refundedAmount`, de la lección 2, suma los reembolsos con
  `findByOrderId`. Gracias a `@SQLRestriction`, los reembolsos cancelados salen del total, y el valor `refunded` de la
  consulta del pedido (`OrderQueryCompositeService`) queda correcto sin tocar nada. Si cada llamante tuviera que excluir
  por su cuenta las filas marcadas, algún sitio se olvidaría seguro.
- **Por qué no borrar**: que un reembolso se canceló también es un registro para la liquidación y la atención al cliente.
  Una fila borrada no se puede recuperar, y tampoco queda quién la canceló ni cuándo. Ese registro vale más que el
  espacio de almacenamiento.
- **La diferencia entre must y should**: la tarjeta de capas (should) se puede desactivar dando un motivo, pero una must
  adoptada no. Para cambiarla, hay que volver a decidir la propia adopción de la tarjeta (abajo).
- Las demás entidades (`Order`) llevan `@SQLRestriction` del mismo modo. Si hay una pantalla de administración que
  necesita ver también las filas borradas, dale a esa consulta su propio camino.

## Si te atascas

| Lo que ves | Qué hacer |
|---|---|
| No encaja en este servicio | Recházala dando un motivo. Rechazarla también es un registro: mira la salida de abajo |
| Hay datos que de verdad hay que borrar, como los datos personales | El borrado por obligación legal no es un camino cotidiano del código de la aplicación. Déjalo como un procedimiento aparte y regístralo como decisión |
| Una clave única choca con filas borradas | Incluye `deleted_at` en la restricción de unicidad, o usa un índice parcial que solo se aplique a las filas vivas |

Así se ve un rechazo. Para no tocar la propuesta actual, se escribió con `--out` una copia de revisión en otra carpeta
(en español, el motivo dice «la fuente de verdad de los datos de pedidos es el sistema de pagos externo; este servicio
solo guarda una copia»).

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" recommend . \
    --profile backend.kotlin-spring-cqrs --uses-vault yes --domain personal --harness claude --locale ko \
    --decline "rec.data.soft-delete-only=주문 데이터는 외부 결제 시스템이 정본이고 이 서비스는 사본만 둔다" \
    --out /tmp/review
```

```text
proposal: 20 cards (12 must), 0 waived, 0 problems → /tmp/review/proposal.yaml
  ? rec.data.soft-delete-only: not adopted — “삭제는 소프트 삭제만” 카드를 이 프로젝트의 must 로 채택합니까? 도메인 데이터는 물리 삭제하지 않고 삭제 표시로 남겨 기본 조회에서 뺀다.
```

La propuesta guarda `adopted: false` y `answered: true`, junto con el motivo que escribiste en `declined_reason`.

## Siguiente lección

Aquí termina el curso de API. Has recorrido una vez todo el flujo: elegir un perfil, repartir comandos y consultas entre
seis capas, atar la dirección de las capas a pruebas, y responder a una regla opcional y cumplirla.

- Si también construyes pantallas, ve al [curso web](../web/01-profile.md). Hace el mismo recorrido en un repositorio de
  Next.js.
- La fuerza de las tarjetas (must, should, may) y por qué existen las tarjetas adoptables se explican en
  [Tarjetas y reglas base](../../concepts/cards-and-constitution.md); el procedimiento para subir el grado de una
  comprobación en un proyecto real está en [Ascender de grado](../../guides/promote-a-grade.md).
- Cómo dejar registrado un juicio como el de esta lección, «el borrado legal va por un procedimiento aparte», está en
  [Registrar una decisión](../../guides/record-a-decision.md).
