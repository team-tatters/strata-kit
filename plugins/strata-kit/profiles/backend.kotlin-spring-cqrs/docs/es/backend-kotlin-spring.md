# Convention de backend Kotlin/Spring

> Fuente canónica: strata-kit `profiles/backend.kotlin-spring-cqrs/docs/es/backend-kotlin-spring.md` — migrado desde strata `docs/05-conventions/backend-kotlin-spring.md` (orden 2026.10.29-06, 2026-10-29). El YAML de reglas está en `core/rules/`.

> Fronteras de Core: `core/docs/es/architecture/backend-cqrs.md`, `core/rules/layer-rules.yaml`
> El principio de prepago y las tres fronteras (propiedad de los datos, escritura entre dominios, lectura entre dominios): `core/docs/es/architecture/prepaid-structure.md`

Este documento describe las convenciones con las que un proyecto Kotlin + Spring implementa las capas CQRS de Core.
Kotlin/Spring no es un requisito previo de Core.

## Mapeo capa ↔ paquete

En la JVM, la clave principal para identificar una capa es el **segmento de paquete**, no el directorio
(`language_patterns.kotlin.package_identifier` de `core/rules/layer-rules.yaml`). Esto vale en cualquier proyecto, tenga un módulo de Gradle
o varios. Si el build está dividido en módulos de Gradle, la capa es además un módulo, y entonces el compilador hace cumplir la dirección (véase Fronteras de módulo más abajo).

| Capa | Segmento de paquete | Módulo (cuando el build está dividido) | Ejemplo |
|---|---|---|---|
| L1_Component | `..component..` | `:component` | `com.example.order.component.MoneyUtil` |
| LM1_Inherite | `..inherite..` | `:inherite` | `com.example.order.inherite.BaseEntity` |
| L2_DataLayer | `..data.{domain}..` | `:data:{domain}` | `com.example.order.data.payment.PaymentQueryService` |
| LM2_Coordinate | `..coordinate.{domain}..` | dentro de `:service:{app}` | `com.example.order.coordinate.payment.PaymentQueryCoordinator` |
| L3_Composite | `..composite.{domain}..` | dentro de `:service:{app}` | `com.example.order.composite.checkout.CheckoutCommandCompositeService` |
| Route_Controller | `..controller..` | dentro de `:service:{app}` | `com.example.order.controller.CheckoutController` |

Los nombres de archivo siguen tal cual el patrón PascalCase por defecto de Core (`{Domain}QueryService.kt`, etc.). El sufijo de L3 es `CompositeService` (`{Domain}CommandCompositeService`, o `{Domain}{Action}CompositeService` cuando debe verse el comportamiento — DEC-2026-10-29-05).

Un proyecto real puede usar paquetes distintos de los segmentos anteriores. Por ejemplo, shop-api coloca L3 en `rest/<domain>/services/` y LM2 en `rest/<domain>/coordinator/`. La capa no se determina por el nombre del paquete sino por el mapeo de rutas del `layer-map.yaml` del proyecto, así que basta con que el mapeo sea correcto. Un proyecto que ya contiene, en paquetes o módulos propios, lo que lee y escribe el almacenamiento y lo que lo llama para llevar a cabo un trabajo conserva esa disposición, y el código nuevo se coloca donde está el código existente de esa capa, con la misma forma. Un proyecto que solo tiene la clase de aplicación, los tipos de contrato recibidos, configuración y herramientas de prueba, o en el que todo está plano en un solo paquete, no tiene disposición y se coloca según los segmentos de arriba. Cuál de los dos casos es se anota en `.strata/layer-map.yaml` antes de la primera modificación.

## Los dos escalones de L2 y la referencia dentro del mismo escalón

| Escalón | Elemento de Kotlin | Referencias |
|---|---|---|
| Escalón inferior | `*Repository` (interfaz de Spring Data JPA), `*Template` (DSL de jOOQ · QueryDSL) | No conoce el escalón superior. Repository ↔ Template está prohibido. Los Repository tampoco se referencian entre sí |
| Escalón superior | `*CommandService` (participa en la transacción externa, `MANDATORY`), `*QueryService` (`readOnly`) | Usa el escalón inferior mediante inyección por constructor. La inyección servicio ↔ servicio está prohibida |

- L2 es **un juego por entidad**: cada entidad (tabla) tiene su propio tipo de entidad, su propio `<Entity>Repository` y sus propios `<Entity>CommandService` y `<Entity>QueryService`. Esta regla no se rompe porque una tabla sea pequeña ni porque dos tablas se usen siempre juntas. Un servicio no toca el Repository de otra entidad.
- El trabajo que necesita dos entidades a la vez no es cosa de L2, sino del servicio de composición (L3). Los servicios de composición no se referencian entre sí, y si un segundo servicio de composición necesita la misma combinación, esta se baja a un `*Coordinator` de LM2. El criterio para agrupar es si pertenecen a la misma preocupación del dominio.
- Los tipos del dominio que no son entidades (modelos de lectura que el servicio de consultas rellena directamente desde la consulta, tipos de estado y de resultado que el servicio pasa hacia arriba) se colocan en `data.{domain}.models`.
- Los cálculos que no necesitan inyección, como la conversión de unidades o las fórmulas, se sacan a un `object` y quedan fuera de los escalones (por ejemplo, `UnitConversions.convert(...)`).
- `internal` de Kotlin es una visibilidad a nivel de módulo de Gradle. Solo se usa como marca de capa cuando hay módulos: en `:data:{domain}`, los servicios, las entidades y los modelos son public y el Repository es `internal`, de modo que un servicio de composición que llega a un Repository no compila. En un solo módulo, `internal` no oculta nada entre paquetes, así que no se usa como marca de capa.

## Fronteras de módulo (Gradle multimódulo)

- El segmento de paquete es la base y el módulo es la imposición que se pone encima. Un proyecto puede tener un módulo de Gradle o varios,
  y dividirlo o no es decisión del proyecto. Un proyecto que ya tiene módulos los conserva, y un proyecto de un solo módulo se deja como un solo módulo
  (solo se divide en módulos cuando esa es la tarea).
- Al dividir se siguen las capas. `:component` e `:inherite` son un módulo cada uno. L2 es **un módulo por dominio**
  (`:data:{domain}` — la entidad, el Repository, los servicios y los modelos del paquete `data.{domain}`, juntos), y L3 y Route son
  **un módulo por unidad de despliegue** (`:service:{app}` — los paquetes `composite.{domain}`, `coordinate.{domain}` y `controller` de lo que esa aplicación sirve).
  Solo los módulos `:service` tienen clase de aplicación y configuración.
- Si la dependencia entre módulos no está declarada en `build.gradle.kts`, el import se convierte en un error de compilación, así que reglas como «prohibida la referencia mutua entre L2»
  se imponen a nivel de compilador sin ninguna herramienta. Un módulo `:data` no depende de otro módulo `:data`, ni un módulo `:service` de otro módulo `:service`.
  No se añade una dependencia para que una referencia compile: se mueve el código. Los tipos de contrato que dos dominios se muestran entre sí
  se colocan en `:component`.
- Las dependencias entre módulos usan `implementation(project(...))` por defecto. `api(project(...))` solo se usa cuando la firma pública del módulo
  transporta tipos de un módulo inferior — la fuga de dependencias transitivas se convierte en una vía para saltarse las capas.
- Un dominio nuevo tiene su propio módulo `:data:{domain}` y lo registra en `settings.gradle.kts`. Un Coordinator o un servicio de composición que necesitan
  varias aplicaciones puede tener su propio módulo (`:coordinate:{domain}`, `:composite:{domain}`), pero no se crea antes de que lo necesite
  una segunda aplicación.
- Lo que los módulos no pueden hacer cumplir lo verifican de forma canónica los tests de ArchUnit (véase la estructura de aplicación más abajo): una entidad en la firma
  de un controlador (el controlador y el servicio de composición están en el mismo módulo) y un servicio que referencia a otro servicio dentro de un mismo módulo `:data`. Cuando hay módulos,
  estos tests se colocan en `:service:{app}`, que ve todas las clases de lo que sirve.

## Convenciones de enlace con Spring

- **Para la inyección de dependencias se usa solo la inyección por constructor.** Está prohibida la inyección con `@Autowired` en campos y con `lateinit var`.
  La inyección por constructor deja la referencia de tipo en el bytecode, que es la premisa para que funcione la verificación estática de capas.
- **Prohibida la búsqueda de beans por cadena**: patrones que ocultan la referencia de tipo, como
  `applicationContext.getBean("...")` o el abuso de `@Qualifier`, se saltan la verificación de capas y están prohibidos (ArchUnit los bloquea).
- **La transacción la abre L3**: el CommandService de L2 no abre transacciones por su cuenta y se ejecuta dentro de una
  transacción abierta desde fuera (`@Transactional(propagation = Propagation.MANDATORY)`). El caso de uso (L3) abre el conjunto
  con un puerto de transacciones (una pequeña interfaz que envuelve `TransactionTemplate`) (DEC-2026-12-09-11). El QueryService es de solo lectura —
  `@Transactional(readOnly = true)` u omitido.
- **Una Entity de JPA se detiene antes de la entrada**: la entidad está en el L2 de su dominio (`..data.{domain}..`)
  con el nombre propio de la entidad (`Order`, sin sufijo `Entity`), y los servicios de L2 manejan la entidad y pueden pasarla a la capa que los llama.
  El servicio de composición (L3) no devuelve la entidad que ha manejado, sino un modelo o un tipo de resultado, y la conversión termina antes de que la respuesta llegue al controlador.
  LM1 solo contiene las bases de las que heredan las entidades (`BaseEntity`). Que un Controller referencie un tipo de entidad es una referencia Route → L2, una infracción de la dirección de capas.
- **Controller delgado**: solo definición de URI, validación de parámetros (`@Valid`), inyección del contexto de autenticación
  y conversión a Response DTO. Las bifurcaciones de negocio van a L3.
- L1_Component prohíbe el propio import de Spring (regla de Core «prohibido importar frameworks externos»).

## Estructura de aplicación (3 niveles)

| Nivel | Responsable | Fuerza |
|---|---|---|
| Módulos de Gradle (cuando el build está dividido) | Fronteras de módulo — `:data:{domain}` por dominio, `:service:{app}` por unidad de despliegue | Impuesto por el compilador |
| ArchUnit | Dirección de capas + aislamiento de slices de dominio + bloqueo de getBean | CI blocking (canónico) |
| Hook | Retroalimentación en tiempo real al editar | Heurística (warning) |

Los tests de ArchUnit leen directamente `core/rules/layer-rules.yaml` en tiempo de ejecución, por lo que las reglas no
se duplican en el código de test. Plantilla y modo de aplicación: `profiles/backend.kotlin-spring-cqrs/enforcement/README.md`

## Marcadores

Se usa el formato KDoc (`core/docs/es/conventions/strata-markers.md`):

```kotlin
/** @strata:port L2-PaymentQueryService */
```
