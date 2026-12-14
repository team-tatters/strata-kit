---
title: Convenciones de SwiftUI
status: ready   # draft | ready — solo se publican las páginas ready
translated_from: be4d97bc2115
---

# Convenciones de SwiftUI

## Resumen

Esta página es para quien construye una aplicación con SwiftUI y quiere saber en qué capa poner un tipo y dónde poner el estado. Las aplicaciones SwiftUI usan el perfil `frontend.swiftui`. Este perfil es active. Eso significa que tiene documentación, reglas y plantillas de verificador, y que hay registro de haber ejecutado su verificador en un proyecto real.

Las capas son las mismas ocho que en la web (Foundation → … → App Shell) y la dirección de las referencias también es la misma. Lo que cambia es el criterio para asignar la capa. En Swift la capa no la decide el directorio, sino **el rol del tipo que contiene el archivo**: los archivos no se mueven, y se clasifican por rol en `.strata/layer-map.yaml`. La referencia de la aplicación es el compilador. Cuanto más subes las capas a paquetes SPM locales, una a una, más fronteras se hacen visibles como `import` y más impide el compilador; el verificador de referencias de tipos (`check-swift-layers.py`) solo se encarga de la dirección entre archivos dentro de un mismo módulo.

El propietario del estado es el Feature Block. Crear el Store y ponerlo en el entorno se hace en un único sitio, el App Shell. Los nombres siguen las Swift API Design Guidelines, y si chocan con las reglas base del kit, gana la convención de Swift. Las reglas completas están en la [documentación del perfil de SwiftUI](../../../../profiles/frontend.swiftui/docs/es/frontend-swiftui.md) y en la [explicación de las capas móviles](../../../../core/docs/es/architecture/frontend-mobile.md).

## Tabla

Esto es lo que corresponde a cada capa en Swift.

| Capa | En Swift | Seña | Prohibido |
|---|---|---|---|
| Foundation | enums de tokens, `Shape` puros, constantes | `enum {Name}Tokens`, solo `static let` | modelos de observación, I/O, vistas |
| Contract | modelos `Codable`, valores de estado de pantalla, reglas de cálculo puras, protocolos de puerto | tipos de valor, solo `import Foundation` | importar SwiftUI, el nombre `ViewModel` |
| DataState | propietarios de estado en el actor principal e I/O | `@MainActor @Observable final class {Name}Store`, `{Name}Repository` | renderizar vistas, referenciar Stores de otro dominio |
| Primitive UI | vistas del sistema de diseño que no conocen el dominio | `public struct {Name}: View` en un paquete aparte | modelos de dominio, Store |
| Semantic Component | vistas que solo reciben props y dibujan | `struct {Domain}{Purpose}View`, sin objetos de entorno | acceder a un Store, crear un Store |
| Feature Block | propietario del estado de un fragmento de pantalla | `struct {UseCase}View` que tiene el Store | referenciar Features de dominios hermanos |
| Route Surface | puntos de entrada `TabView` y `NavigationStack`, interpretación de deep links | `MainTabView`, `{Flow}Flow` | crear y referenciar Stores |
| App Shell | `@main`, creación de Stores globales e inyección en el entorno | `{Name}App`, `{Name}Shell` | lógica de casos de uso del dominio |

La escalera que protege las fronteras es esta.

| Peldaño | De qué se encarga | Fuerza |
|---|---|---|
| Paquetes SPM locales | separa Foundation, Contract, DataState y Primitive UI de la aplicación. Entre paquetes, solo la dirección declarada en `dependencies:` | compilador — la referencia |
| Targets (aplicación, widget, reloj, pruebas) | fronteras entre targets. Compartir es añadir el archivo al target | compilador |
| `check-swift-layers.py` | dirección entre archivos dentro de un módulo, aislamiento de dominios, dirección de ensamblado de Features, compartición entre targets | falla en la CI |
| `--style` o reglas de SwiftLint | nueva entrada de `Color(hex:)` en vistas, literales de color hex y fuentes del sistema (las tres reglas de la plantilla) | falla en la CI, se recomienda aplicarlo a las líneas nuevas |
| Hook de edición | archivos cambiados en el árbol de trabajo de git (`--changed`) | avisa al agente con el código de salida 2 |

## Notas

**La escalera de paquetes SPM.** Una aplicación existente empieza con un único paquete de sistema de diseño (Foundation + Primitive UI) y luego sube paquetes en este orden: Contract, DataState. Con cada peldaño que subes, esa frontera se hace visible en los `import`, y la parte del verificador se reduce al interior del target de la aplicación (Semantic → Feature → Route → Shell). La gestión de paquetes se hace solo con SPM, y el archivo de proyecto no se edita a mano, sino que se genera desde el `project.yml` de XcodeGen (o con Tuist). El grafo de targets tiene que revisarse como texto para que las decisiones sobre capas y targets se vean en el PR.

**Propiedad del estado.** La inyección por entorno también es una referencia. Un archivo con `@Environment(TodoStore.self) var store` (o `@EnvironmentObject var store: TodoStore`) hace referencia a `TodoStore`, así que un Semantic Component no debe tener objetos de entorno. Crear un Store con `@State` (o `@StateObject`) es poseerlo. Los Stores globales solo se crean en el App Shell, y el estado limitado a una pantalla solo en el Feature Block. Si un Route Surface crea un Store, es una infracción. Las Features solo se ensamblan de padre a hijo dentro del mismo árbol de dominio (`today` → `today/mood`), y los fragmentos que comparten hermanos se bajan a Semantic Component.

**Modelo de observación.** Si el destino de despliegue es iOS 17, macOS 14 o watchOS 10 o posterior, lo predeterminado es `@MainActor` + `@Observable` ([guía de migración de Apple](https://developer.apple.com/documentation/swiftui/migrating-from-the-observable-object-protocol-to-the-observable-macro)). Si se da soporte a destinos anteriores, se usa `ObservableObject` + `@Published`. Los dos modelos difieren en los property wrappers y en la unidad de actualización, así que en un proyecto se usa solo uno; si el proyecto se ha decidido por el otro, esa decisión se deja como restricción del proyecto para que tenga prioridad sobre lo predeterminado en el kit. Por ejemplo, en una aplicación que decidió unificar con `ObservableObject` hasta subir el sistema operativo de destino, la referencia es esa decisión.

**Concurrencia.** Todos los Stores que tocan las vistas son `@MainActor`. El estado objetivo es aislar la I/O en `actor {Name}Repository`, devolver luego el resultado al Store del actor principal y hacer que las structs de modelo sean `Sendable`. Eso no significa que las aplicaciones que hoy usan este perfil ya estén así. La comprobación estricta de concurrencia de Swift 6 no se activa de golpe, sino en este orden: `SWIFT_STRICT_CONCURRENCY = targeted` → `complete` → modo de lenguaje 6 ([guía de adopción de Swift 6](https://developer.apple.com/documentation/swift/adoptingswift6)).

**Nombres.** Se siguen las [Swift API Design Guidelines](https://www.swift.org/documentation/api-design-guidelines/), y hay puntos que difieren de lo predeterminado en el kit. Los casos de enum y las constantes van en lowerCamelCase (`static let graceDays`), no en `UPPER_SNAKE`. Los valores de estado de pantalla son `{Name}UiState` y los propietarios de estado, `{Name}Store`; en móvil, ViewModel significa propietario de estado, así que ese nombre no se usa para tipos de valor. No se usan los sufijos `Manager`, `Helper` ni `Impl`. El nombre del archivo coincide con el tipo de nivel superior que contiene.

**Tokens.** La referencia de los tokens es el `tokens.json` del repositorio, y el archivo de tokens de Swift se genera a partir de él. En las vistas no se usan colores hex, fuentes del sistema ni números raw, solo nombres de alias. Los valores temporales llevan fecha de caducidad con `/// @strata:token-exception {motivo} until YYYY-MM-DD`.

**Orden de introducción.** Crea `.strata/layer-map.yaml` con el `layer-map.yaml.template` del perfil (`variant: mobile`), deja en 0 los archivos sin clasificar con `check-swift-layers.py --summary` y luego mira las infracciones con `--all`. Las infracciones se reparten en tres grupos: las que se corrigen ahora, las que se dejan como excepción junto con una decisión y las que se fijan con `--write-baseline` para bloquear solo las nuevas. En la CI se pone `--all --style --ignore-known`. La lista de plantillas está en la [guía de plantillas de aplicación](../../../../profiles/frontend.swiftui/enforcement/README.md).

**Tarjetas que el perfil activa por defecto.** Entran dos tarjetas como should: «Capas de frontend desde la base hasta el shell de la aplicación» y «Los valores de diseño vienen de tokens y variantes».

**Marcadores.** Se dejan en el comentario de documentación `///`: `/// @strata:layer Contract`. Qué es un marcador se explica en [Capas y nombres](../../concepts/layers-and-naming.md).
