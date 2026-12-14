---
title: Capas y nombres
status: ready   # draft | ready — solo se publican las páginas ready
translated_from: ff469a6ad49a
---

# Capas y nombres

> Para quien quiere aplicar las reglas de capas del kit a su propio lenguaje y stack. Al terminar podrás explicar por qué las capas se definen por roles y no por carpetas, cómo se manifiestan esos roles en Kotlin o en Go, y con qué herramientas se bloquean las infracciones.

## Resumen

En strata-kit, las capas se definen por el **rol que cumple** el código. Roles como "el servicio que procesa comandos", "el caso de uso que agrupa varios servicios" o "el punto de entrada que recibe peticiones" son las capas conceptuales, y la regla es qué capa puede referenciar a qué capa. Con qué carpetas y nombres se manifiesta ese rol en el código lo deciden **las convenciones del lenguaje**. En Kotlin se manifiesta con paquetes y sufijos; en Go, con los directorios de capa bajo `internal/` y, dentro de ellos, un paquete por asunto.

A qué capa pertenece un archivo se puede anotar con un **marcador** en un comentario. En la medida de lo posible, las infracciones no las bloquea una persona sino una herramienta: primero el compilador y la visibilidad del lenguaje, después las herramientas de comprobación de arquitectura de cada lenguaje, los hooks del kit como vía rápida, y la revisión solo se ocupa de lo que las herramientas no pueden bloquear.

## Por qué hace falta

Si las capas se definen por nombres de carpeta, la regla se descuadra cada vez que cambias de lenguaje. Por ejemplo, lo que indica la capa es en Kotlin un fragmento del paquete, pero en Rust es la ruta de módulo y en TypeScript, la carpeta y el sufijo del archivo. Si se imponen tal cual en otro lenguaje los nombres de carpeta de un lenguaje, o la costumbre de crear una interfaz por cada struct, el código deja de ser idiomático y el equipo, en lugar de cumplir la regla, busca cómo esquivarla.

Si las capas se definen por roles, el significado es el mismo en cualquier lenguaje y solo la expresión se adapta a cada uno. La regla "un CommandService no referencia directamente a otro servicio de la misma capa (el mismo nivel)" significa lo mismo en Kotlin y en Go, pero el medio para bloquearla cambia según el lenguaje. En Kotlin los servicios son clases distintas, así que una herramienta como ArchUnit puede verlos; en Go son tipos de un mismo paquete de servicio de datos, un linter que mira los imports no puede distinguirlos y la regla se mantiene con la revisión.

## Cómo funciona

### Capas conceptuales

El significado de las capas y la dirección de las dependencias los define `core/rules/layer-rules.yaml`. El backend sigue una estructura que separa comandos (escritura) y consultas (lectura), y la tabla de abajo muestra el orden en que se apilan, de abajo arriba. Las capas de arriba llaman a las de abajo; lo contrario no está permitido.

Las capas se nombran con su nombre completo y su abreviatura. El número que sigue a la L es la altura en la pila, y LM es una capa intermedia que se encaja entre dos capas y ayuda a la que tiene justo encima (altura 1.5, 2.5). Los documentos escriben el nombre completo y la abreviatura juntos la primera vez, como "Capa de componentes sin dependencias (L1)", y a partir de ahí a veces usan solo la abreviatura. La abreviatura viene de los identificadores que leen los comprobadores y el mapa de capas, así que no cambia.

| Capa | Rol que cumple |
|---|---|
| Capa de componentes sin dependencias (L1) | Piezas como funciones puras, constantes y tipos, que no conocen ni el framework ni otras capas |
| Capa de base compartida (LM1) | Base común que L2 recibe por inyección, como las entidades base, la configuración de la base de datos o el registro de auditoría |
| Capa de acceso a datos (L2) | Almacenamiento y consulta de un dominio: servicios de comandos y servicios de consultas |
| Capa de coordinación de dominio (LM2) | Coordinación que agrupa servicios L2 de un mismo asunto para que L3 los reutilice |
| Capa de composición de casos de uso (L3) | Servicio de composición que lleva un caso de uso de principio a fin |
| Capa de entrada de peticiones (Route) | Punto de entrada que recibe la petición, la valida y solo llama a L3 |

El frontend web usa niveles en este orden: Foundation → Contract → DataState → Primitive UI → Semantic Component → Feature Block → Route Surface → App Shell. El mismo archivo indica a qué capas puede referenciar cada capa y si se permiten referencias entre elementos del mismo nivel.

### Llevarlo a un lenguaje

Al llevarlo a un lenguaje hay tres principios.

- **La base es el recipiente que tiene cualquier proyecto.** La disposición de las capas se describe con lo que tiene cualquier proyecto de ese lenguaje. En Kotlin es el fragmento del paquete; en Go, la ruta de paquete bajo `internal/`; en Rust, la ruta de módulo; en TypeScript, la carpeta y el sufijo del archivo.
- **Un recipiente más fuerte se pone encima.** Si hay módulos de Gradle, un workspace de Cargo o módulos de Nest, el compilador o el contenedor protegen la dirección. Que no los haya no es motivo para saltarse la disposición.
- **Los límites los bloquean el compilador, el sistema de paquetes y el linter de ese lenguaje.**

Los nombres siguen el mismo principio. La regla común (`core/rules/naming-convention.yaml`) solo fija cosas como el uso de mayúsculas y minúsculas y las palabras que hay que evitar. Por ejemplo, en lugar de `Manager`, cuya responsabilidad es ambigua, se usa `Coordinator` o `Service`; en lugar de `Helper`, `Util`; y no se añade `Impl` a las clases de implementación. Lo demás sigue las convenciones del lenguaje. La expresión en cada lenguaje está en las páginas de [convenciones de la referencia](../reference/conventions/kotlin.md).

### Dejar el rol en un marcador

La capa y el dominio de un archivo se pueden anotar con un marcador en un comentario.

```kotlin
/**
 * @strata:layer L2
 * @strata:domain order
 */
class OrderCommandService(/* … */)
```

En Go, siguiendo las convenciones de godoc, se escribe sin `@`: `strata:layer L2`. Por ahora el marcador sirve para que lo lean las personas y para encontrarlo con `grep`. Los hooks del kit no leen los marcadores: deciden la capa a partir del mapa de capas del proyecto (`.strata/layer-map.yaml`, que anota la capa de cada ruta) y de la ruta del archivo.

### En qué orden bloquean las herramientas

Los medios para bloquear infracciones se usan así, del más fuerte al más débil.

1. **El compilador y la visibilidad.** Si no compila, la infracción no puede entrar. Aquí entran `internal/` y la prohibición de imports circulares en Go, las dependencias entre módulos e `internal` en un proyecto Kotlin dividido en módulos de Gradle, y la dirección de dependencias entre crates y `pub(crate)` en un workspace de Rust.
2. **Las herramientas de comprobación de arquitectura de cada lenguaje, en la CI.** Herramientas como ArchUnit, dependency-cruiser o depguard leen las reglas de capas y las comprueban. El kit las envuelve con [`kb enforce run`](grades-and-checks.md) para añadirles grado y registro.
3. **Los hooks del kit, como vía rápida.** Un hook es un comando que la aplicación ejecuta automáticamente en momentos concretos, como cuando escribe un archivo. `kb check-layer` y `kb validate-naming` son comandos de hook que pueden ejecutarse cada vez que se escribe un archivo. El proyecto los registra en la configuración de hooks de la aplicación, y avisan al momento sin esperar a la CI.
4. **La revisión.** Solo queda lo que las herramientas no pueden bloquear, como las referencias entre archivos de un mismo paquete.

Una regla nueva empieza por abajo en este orden (revisión, avisos) y, tras comprobar las cifras, se sube. Cómo subir el grado se explica en [Comprobaciones y grados](grades-and-checks.md).

## Ejemplo

Comprobemos con un solo servicio la idea de "el significado es el mismo y solo cambia la expresión". El "servicio de comandos" del dominio de pedidos es de capa L2 en cualquier lenguaje, pero dónde se coloca y cómo se llama cambia así.

| Lenguaje | Dónde | Nombre |
|---|---|---|
| Kotlin · Spring | Paquete `com.example.shop.data.order`: el segmento de paquete `data` indica L2 | `OrderCommandService` |
| Go | Paquete `internal/dataservice/order`: el `dataservice` de la ruta indica L2 | `order.CommandService`: como el paquete ya es el asunto, no se repite la palabra como en `order.OrderService` |

En los dos casos, este servicio no tiene como campo otros servicios del mismo nivel, y Route no lo llama directamente sino que llama al caso de uso L3. El significado es el mismo y solo cambia la expresión.

## Malentendidos frecuentes

- **"Las capas son la estructura de carpetas."** Las capas son roles, y las carpetas son una de las formas de manifestar esos roles. Hay lenguajes que manifiestan las capas con la ruta de módulo, como Rust, o con el sufijo del archivo además de la carpeta, como TypeScript.
- **"Si pongo un marcador, el hook comprueba la capa."** Por ahora los hooks no leen los marcadores. La capa se decide con el mapa de capas y la ruta.
- **"Para un proyecto pequeño las capas son excesivas."** Una tarjeta should del kit recomienda tener capas desde el principio si la vida prevista es de un año o más, o si hay dos o más dominios que escriben datos. Las herramientas y los scripts de un solo uso son la excepción.
- **"Las reglas de nombres se aplican a todos los lenguajes con una sola regla común."** La regla común es mínima; lo demás lo deciden las convenciones del lenguaje.

## Páginas relacionadas

Con qué fuerza bloquear las reglas de capas mediante herramientas se trata en [Comprobaciones y grados](grades-and-checks.md). Para ver cómo se ven las capas y los nombres en tu stack, consulta las convenciones de cada lenguaje.

- Convenciones por lenguaje: [Kotlin · Spring](../reference/conventions/kotlin.md) · [Next.js · React](../reference/conventions/next-web.md) · [Go](../reference/conventions/go.md) · [NestJS](../reference/conventions/nest.md) · [Rust](../reference/conventions/rust.md) · [SwiftUI](../reference/conventions/swiftui.md) · [Python (propuesta)](../reference/conventions/python.md)
- Original de las reglas de capas: [layer-rules.yaml](../../../core/rules/layer-rules.yaml)
