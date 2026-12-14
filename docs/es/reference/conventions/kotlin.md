---
title: Convenciones de Kotlin · Spring
status: ready   # draft | ready — solo se publican las páginas ready
translated_from: db26104fb029
---

# Convenciones de Kotlin · Spring

## Resumen

Esta página es para quien construye un backend con Kotlin y Spring y quiere saber en qué capa poner el código, qué nombre darle y con qué proteger la dirección de las capas. El perfil es `backend.kotlin-spring-cqrs` y está active. Eso significa que hay registro de haber ejecutado los verificadores de este perfil en un proyecto real.

El código se divide en seis capas que separan comandos (escritura) y consultas (lectura). De abajo arriba son la Capa de componentes sin dependencias (L1), la Capa de base compartida (LM1), la Capa de acceso a datos (L2), la Capa de coordinación de dominio (LM2), la Capa de composición de casos de uso (L3) y la Capa de entrada de peticiones (Route). El número que sigue a la L es la altura en la pila, y LM es una capa intermedia que, entre dos capas, ayuda a la que tiene justo encima. En la JVM la capa no se reconoce por el directorio, sino por **un fragmento del nombre del paquete**. Esto vale en cualquier proyecto, tenga un módulo de Gradle o varios, y los módulos son una frontera más fuerte que se pone encima.

Los roles se reparten así. L2 solo hace control de datos simple: una función maneja una entidad y no abre transacciones por su cuenta. L3 agrupa varias llamadas a L2 y LM2, llama a cálculos puros para obtener valores y da al resultado la forma de la respuesta del caso de uso. Si varias entidades deben guardarse de una vez, también es L3 quien abre esa transacción.

La dirección de las capas se protege en tres niveles. Si el build está dividido en módulos de Gradle, las fronteras de módulo las impone el compilador; la dirección de las capas vista por el fragmento de paquete la imponen las pruebas de ArchUnit; y los avisos rápidos mientras editas corren a cargo de un hook. Las pruebas de ArchUnit leen tal cual el archivo de reglas de capas del kit al ejecutarse, así que las reglas no se copian en el código de prueba.

Las reglas completas están en la [documentación del perfil](../../../../profiles/backend.kotlin-spring-cqrs/docs/es/backend-kotlin-spring.md) y en la [explicación de las capas CQRS](../../../../core/docs/es/architecture/backend-cqrs.md).

## Tabla

Esto es lo que hace cada capa, su fragmento de paquete y sus nombres.

| Capa | Qué hace | Fragmento de paquete | Ejemplo de nombre |
|---|---|---|---|
| Capa de componentes sin dependencias (L1) | funciones puras, constantes y tipos independientes del framework | `..component..` | `MoneyUtil` |
| Capa de base compartida (LM1) | base común que L2 recibe por inyección, como la entidad base, la configuración de la base de datos o el registro de auditoría | `..inherite..` | `BaseEntity` |
| Capa de acceso a datos (L2) | almacenamiento y consulta de una entidad | `..data.{domain}..` | `PaymentQueryService` |
| Capa de coordinación de dominio (LM2) | agrupa llamadas a L2 de un mismo asunto de dominio para que L3 las reutilice | `..coordinate.{domain}..` | `PaymentQueryCoordinator` |
| Capa de composición de casos de uso (L3) | un caso de uso: agrupa, calcula y da forma de respuesta | `..composite.{domain}..` | `CheckoutCommandCompositeService` |
| Capa de entrada de peticiones (Route) | validación de la petición, contexto de autenticación, conversión de la respuesta | `..controller..` | `CheckoutController` |

El fragmento de paquete `inherite` viene del ID de capa (`LM1_Inherite`), así que su ortografía no se cambia.

Estas son las herramientas que protegen la dirección de las capas y lo que cada una impide hoy realmente.

| Nivel | Qué impide | Fuerza |
|---|---|---|
| Módulos de Gradle (cuando el build está dividido) | fronteras de módulo — `:data:<domain>` por dominio, `:service:<app>` por unidad de despliegue. Una dependencia de módulo no declarada es un error de compilación | compilador |
| ArchUnit, plantilla para proyectos nuevos | dirección de las capas vista por el fragmento de paquete, aislamiento entre dominios, búsqueda de beans por cadena | falla de prueba |
| ArchUnit, plantilla para proyectos existentes | dirección de las capas vista por el mapa de capas. No mira el aislamiento entre dominios ni la búsqueda de beans por cadena | falla de prueba, o modo de advertencia |
| Hook (`kb check-layer`) | avisos rápidos mientras editas | estimación a nivel de advertencia |

## Notas

**Los dos niveles de L2.** El nivel inferior son las interfaces de Spring Data JPA (`*Repository`) y las consultas de jOOQ o QueryDSL (`*Template`), y no conoce el nivel superior. El nivel superior son `*CommandService` y `*QueryService`, que reciben el nivel inferior por inyección en el constructor. Las reglas dicen que los componentes de un mismo nivel no se llaman entre sí, pero ninguna plantilla comprueba todavía esta regla; se mira en la revisión. L2 es un juego por entidad. Cada entidad (tabla) tiene su propio tipo de entidad, su Repository, su servicio de comandos y su servicio de consultas. El trabajo que necesita dos entidades a la vez es cosa del servicio de composición de L3, y los servicios de composición no se referencian entre sí. Si un segundo servicio de composición necesita la misma combinación, esta se baja a un `*Coordinator` de LM2. Los cálculos que no necesitan inyección se sacan a un `object` que no pertenece a ningún nivel.

**Transacciones.** El `*CommandService` de L2 no abre transacciones por su cuenta: se ejecuta dentro de una transacción abierta desde fuera (por ejemplo, `@Transactional(propagation = Propagation.MANDATORY)`). La transacción la abre L3, que es quien tiene el caso de uso, sobre todo cuando el caso de uso debe guardar varias entidades de una vez. L3 la abre a través de un puerto de transacciones (algo como una pequeña interfaz que envuelve `TransactionTemplate`), para no atarse directamente a la implementación de transacciones de Spring. Las consultas usan `@Transactional(readOnly = true)`. La interfaz del puerto de transacciones se coloca en el propio L3 o en la Capa de componentes sin dependencias (L1), y la implementación en la Capa de base compartida (LM1). Así L3 no necesita referenciar LM1 directamente y pasa sin cambios la comprobación de dirección de capas de ArchUnit. Si en el código existente L3 llama directamente al ejecutor de transacciones de LM1, esa llamada se informa como infracción de capas. Con el puerto de por medio, desaparece.

**Las entidades no llegan a la entrada.** Lo que un controlador recibe y devuelve son tipos definidos para ese fin, nunca una entidad JPA; la conversión termina antes de que la respuesta llegue al controlador. Un tipo que se usa desde el dominio hacia arriba es un modelo de ese dominio (`data.<domain>.models`); un tipo que solo se usa en la entrada lleva un sufijo que distingue lo que entra de lo que sale (`Req` y `Res`, o `Params` y `Result`). L3 agrupa, calcula y da la forma de la respuesta, y Route solo los traslada a la respuesta HTTP.

**Convenciones del lado de Spring.** Para las dependencias se usa la inyección por constructor ([documentación de Spring](https://docs.spring.io/spring-framework/reference/core/beans/dependencies/factory-collaborators.html)). El kit la recomienda con fuerza por una razón más: la inyección por campo y la búsqueda de beans por cadena como `applicationContext.getBean("...")` ocultan las referencias de tipo y dejan sin efecto la comprobación estática de capas. Los controladores se mantienen delgados y las bifurcaciones de negocio se envían a L3. L1 no importa Spring. Los nombres y el formato siguen las [convenciones de código de Kotlin](https://kotlinlang.org/docs/coding-conventions.html).

**Módulos y visibilidad.** Un proyecto puede tener un módulo de Gradle o varios, y dividirlo o no lo decide el proyecto. Si ya hay módulos, se conservan; si es un solo módulo, se deja como un solo módulo. Al dividir se siguen las capas. `:component` e `:inherite` son un módulo cada uno, L2 es `:data:<domain>` por dominio, y L3 y Route son `:service:<app>` por unidad de despliegue. Los módulos `:data` no dependen entre sí, ni los módulos `:service`. Las dependencias entre módulos usan `implementation` por defecto, y `api` solo cuando la firma pública del módulo transporta tipos de un módulo inferior ([Gradle java-library](https://docs.gradle.org/current/userguide/java_library_plugin.html#sec:java_library_separation)). `internal` de Kotlin es una visibilidad a nivel de módulo, así que solo se usa como marca de capa cuando hay módulos. En `:data:<domain>`, los servicios, las entidades y los modelos son public y el Repository es `internal`, de modo que un servicio de composición que llega a un Repository no compila. En un solo módulo, `internal` no oculta nada entre paquetes, así que no se usa como marca de capa. A los demás dominios solo se les expone el contrato (interfaces, tipos de petición y de resultado, eventos), y cuando hay módulos los tipos de contrato se colocan en `:component`.

Si es una aplicación de un solo módulo, sin módulos separados, la verificación de [Spring Modulith](https://docs.spring.io/spring-modulith/reference/verification.html) puede proteger en su lugar las fronteras de dominio. Spring Modulith impide los ciclos entre módulos y el acceso a paquetes internos, pero no mira la dirección de las seis capas, así que se usa junto con la plantilla de ArchUnit.

**Cuando conservas la estructura de paquetes existente.** Si los paquetes no coinciden con los fragmentos de arriba, escribe en `.strata/layer-map.yaml` la correspondencia entre rutas y capas, y usa la plantilla `StrataLayerMapTest`. Si empiezas desde cero con la estructura de paquetes de arriba, usa `StrataLayerRulesTest`. La mayoría de los proyectos con muchas infracciones existentes empiezan en modo de advertencia (`-Dstrata.warningMode=true`). Con las mismas reglas, las infracciones se escriben en un archivo y solo falla cuando aumentan respecto a una línea base fijada. El modo de advertencia solo existe en la plantilla para proyectos existentes y en las reglas de frontera. Las plantillas y el orden de aplicación están en la [guía de plantillas de aplicación](../../../../profiles/backend.kotlin-spring-cqrs/enforcement/README.md).

**La línea base del kit y la congelación de ArchUnit.** ArchUnit tiene [FreezingArchRule](https://www.archunit.org/userguide/html/000_Index.html#_freezing_arch_rules), que registra las infracciones existentes línea por línea y solo hace fallar las nuevas. La línea base del modo de advertencia del kit cuenta el **número** de infracciones por regla. Por eso, si corriges una infracción y creas otra nueva, el número sigue igual y no se nota. A cambio, el kit resume el número por módulo y el alcance de la comprobación, y deja el resultado en el formato que lee `kb enforce`. Si necesitas bloquear las infracciones línea por línea, puedes envolver la regla con `FreezingArchRule.freeze(...)` y usar las dos cosas a la vez.

**Registrar los resultados de las comprobaciones.** Si envuelves la ejecución de ArchUnit así, `"$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family layers -- ./gradlew test`, el resultado de cada ejecución queda en el vault, y el grado que fije el proyecto decide si se deja como advertencia o se bloquea. Los detalles están en [Envolver un verificador existente](../../guides/wrap-an-existing-checker.md). Los comandos del kit de esta página se escriben `"$STRATA_PYTHON" "$STRATA_KIT/…"`. En una sesión de Claude Code, el plugin define ambos valores; fuera de una sesión, `sh <plugin>/hooks/run.sh where` los muestra ([Instalación](../../getting-started/01-install.md)).

**Tarjetas que el perfil activa por defecto.** Como es un servicio con almacenamiento, la tarjeta «Solo borrado lógico» se propone ya activada en la pregunta de adopción, y la tarjeta «Capas de backend con separación de comandos y consultas» entra como should.

**Marcadores.** El rol se deja en el KDoc. La capa del archivo es `/** @strata:layer L2 */`, y cuando también se anota el nombre del servicio, `/** @strata:port L2-PaymentQueryService */`. Qué es un marcador se explica en [Capas y nombres](../../concepts/layers-and-naming.md).
