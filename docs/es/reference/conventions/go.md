---
title: Convenciones de servicios Go
status: ready   # draft | ready — solo se publican las páginas ready
translated_from: 417944c3b16f
---

# Convenciones de servicios Go

## Resumen

Esta página es para quien construye un servicio de backend en Go y quiere saber cómo hacer visibles las capas como paquetes y con qué proteger sus fronteras. El perfil es `backend.go-service` y sigue en draft. Eso significa que tiene documentación, reglas y plantilla de comprobación de imports, pero todavía no tiene registro de haberse ejecutado en un proyecto real. Las herramientas de línea de comandos y los demonios usan otro perfil (`cli.go`) y se tratan aparte en [Convenciones de Go CLI · demonios](cli-go.md).

En Go la unidad de encapsulación es el paquete. Por eso las capas se hacen visibles como **rutas de paquete** bajo `internal/`. Hay un directorio por capa (`kit`, `platform`, `dataservice`, `coordinate`, `usecase`, `handler`), y cada asunto (un dominio o una parte de él) es un paquete dentro de él. Como la capa es un paquete, la dirección la protegen el compilador y la comprobación de imports. No se crean de antemano interfaces para cada struct ([disposición de módulos](https://go.dev/doc/modules/layout)).

La disposición que pone un paquete por dominio y hace visibles las capas dentro de él mediante **archivos por rol** (`store.go`, `command.go`, `query.go`, `usecase.go`, `http.go`) no es la predeterminada. Un proyecto que ya contiene así su almacenamiento y sus casos de uso conserva tal cual esa disposición y sus propias reglas de import. Si hay una disposición se decide por lo que el código ya contiene: un proyecto que solo tiene un archivo de entrada y configuración, o en el que todo está plano en un solo paquete, se considera sin disposición y se coloca según la tabla de abajo. Cuál de los dos casos es se anota en `.strata/layer-map.yaml` antes de la primera modificación.

El reparto de roles es el mismo que en otros lenguajes. La Capa de acceso a datos (L2) solo hace control de datos simple y no abre transacciones por su cuenta. La Capa de composición de casos de uso (L3) agrupa varias llamadas, calcula, da forma de respuesta y abre la transacción del conjunto que se guarda de una vez.

Las fronteras las protegen el compilador (que prohíbe los imports circulares), el directorio `internal/`, los identificadores en minúscula y las reglas de `depguard`, que miran los imports entre los paquetes de capa. Que dos servicios de un mismo paquete se usen entre sí no lo distingue ningún linter, así que se protege con la revisión. Las reglas completas están en la [documentación del perfil de Go](../../../../profiles/backend.go-service/docs/es/backend-go.md).

## Tabla

Las capas se hacen visibles así.

| Capa | En Go | Ejemplo de nombre |
|---|---|---|
| Capa de componentes sin dependencias (L1) | paquete `internal/kit`, y un paquete por cada tecnología externa que la envuelve | `PageRequest`, `func Convert(...)` |
| Capa de base compartida (LM1) | `internal/platform` — pool de BD, ayudante de transacciones, configuración | `NewPool`, `WithTx` |
| Capa de acceso a datos (L2), nivel inferior | el store de `internal/dataservice/<asunto>` — almacenamiento que envuelve las funciones de consulta generadas por sqlc | `type store struct{ q *db.Queries }` |
| Capa de acceso a datos (L2), nivel superior | los tipos de servicio del mismo paquete | `order.CommandService`, `order.QueryService` |
| Capa de coordinación de dominio (LM2) | `internal/coordinate/<asunto>` | `PaymentCoordinator` |
| Capa de composición de casos de uso (L3) | `internal/usecase/<asunto>` | `CommandCompositeService` |
| Capa de entrada de peticiones (Route) | `internal/handler`, `cmd/<app>` | `func (h *Handler) CreateOrder(w, r)` |

Estas son las herramientas que protegen cada frontera.

| Qué | Herramienta | Estado actual |
|---|---|---|
| Dependencias circulares | compilador | funciona |
| Exposición fuera del paquete | identificadores en minúscula, `internal/` | funciona |
| Dirección de las capas; imports entre paquetes de `dataservice`, entre los de `coordinate` y entre los de `usecase`; `handler`, que solo debe importar `usecase`; y `kit`, que no debe importar nada de este módulo | `depguard` (golangci-lint) | con plantilla del kit: se instala con `"$STRATA_PYTHON" "$STRATA_KIT/tools/install_checks.py" . --set MODULE=<ruta del módulo> --apply`. Un proyecto que conserva la disposición de archivos por rol usa `--choice depguard-rolefiles` |
| Referencias entre dos servicios de un mismo paquete | ninguna | revisión |
| Formato, análisis estático y pruebas | `gofmt`, `go vet`, `staticcheck`, `go test ./...` | funciona |

## Notas

**Nombres.** El nombre del paquete ya da el contexto, así que no se repite en el nombre. No es `order.OrderService`, sino `order.CommandService` ([nombres de paquetes](https://go.dev/blog/package-names)). La capa ya está en la ruta, así que tampoco se repite en el nombre del paquete (`dataservice/order`, no `dataservice/orderdata`). El nivel inferior (`store`) se deja como tipo en minúscula para que ni los casos de uso ni los handlers lo usen directamente. Lo único que usan otros paquetes son los tipos de servicio, las entidades y los tipos de modelo. `internal/kit` solo contiene piezas cohesionadas y no debe convertirse en un paquete `util` que lo junta todo.

**El dueño de una tabla.** Un paquete de servicio de datos lleva el nombre de un asunto, no el de una tabla, y las tablas que sostienen un mismo asunto pueden ir juntas en un paquete. Cada tabla tiene exactamente un dueño y ningún otro paquete la lee ni la escribe. El esquema, se agrupe como se agrupe en el código, se guarda en un archivo por tabla (`<table>.sql` o `<table>.hcl`).

**Código generado por sqlc.** sqlc siempre exporta `Queries` y los tipos de modelo en mayúscula, y no tiene opción para generarlos en minúscula. Para que otros paquetes no usen directamente el código generado, ponlo bajo un `internal/` dentro del paquete de servicio de datos, como `internal/dataservice/order/internal/db`. Así la regla `internal` de Go impide en tiempo de compilación los imports desde fuera de ese paquete.

**Interfaces pequeñas, en el lado que las usa.** La convención de Go "acepta interfaces, devuelve structs" ([Code Review Comments](https://go.dev/wiki/CodeReviewComments#interfaces)) es, en sí misma, el principio de propiedad de los puertos. Las implementaciones las construye y las entrega un único lugar, `cmd/<app>/main.go`. Las interfaces solo se crean en las fronteras donde se va a enchufar un doble de prueba u otra implementación. Por eso `store` es un struct y no una interfaz. Lo de "Repository es la implementación de una interfaz" del archivo de reglas del kit es el enlace para la JVM y no se aplica a Go.

**Otros asuntos.** Los paquetes de `dataservice` no se importan entre sí, ni los de `coordinate`, ni los de `usecase`. Un caso de uso llega a otro asunto solo hacia abajo. Llama al servicio de datos de ese asunto, o pasa por una combinación (el `<Concern>Coordinator` de `coordinate/<asunto>`) que los dos casos de uso llaman. Para rodear esta prohibición no se pasa un caso de uso a otro como interfaz: la parte compartida se baja a una combinación.

**Construir tipos.** Fuera de su propio paquete, un tipo se construye con su función constructora (`New<Type>(...)`), no con un literal de struct. Cuando se añade una dependencia a un tipo que ya está en uso, el ensamblado existente debe seguir funcionando sin modificarse. La función constructora da un valor por defecto, o la dependencia se obtiene de algo que el tipo ya tiene. La razón es que, en Go, un literal de struct al que le falta un campo compila y solo falla al ejecutarse.

**Transacciones.** Los métodos del `CommandService` de L2 no abren transacciones por su cuenta: se ejecutan dentro de la transacción que reciben. El caso de uso (`usecase/<asunto>`) abre el conjunto con `platform.WithTx` y, dentro de él, llama a varias operaciones de L2. Para la lectura, `QueryService` puede devolver directamente el resultado de la consulta de sqlc, sin necesidad de pasar por tipos de entidad. Lo que un handler recibe y devuelve son tipos definidos para ese fin, no entidades.

**Errores y context.** Se sigue la convención de Go de devolver los fallos como valores. Se envuelven añadiendo contexto (`fmt.Errorf("place order: %w", err)`), y los errores que el llamador debe distinguir se dejan comprobables con `errors.Is` y `errors.As` ([errores de Go 1.13](https://go.dev/blog/go1.13-errors)). `context.Context` se recibe como primer argumento y no se guarda en un struct ([Code Review Comments](https://go.dev/wiki/CodeReviewComments#contexts)).

**Registrar los resultados de las comprobaciones.** Si envuelves el linter instalado así, `"$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family layers -- golangci-lint run ./...`, el resultado de cada ejecución queda en el vault. Los detalles están en [Envolver un verificador existente](../../guides/wrap-an-existing-checker.md). Los comandos del kit de esta página se escriben `"$STRATA_PYTHON" "$STRATA_KIT/…"`. En una sesión de Claude Code, el plugin define ambos valores; fuera de una sesión, `sh <plugin>/hooks/run.sh where` los muestra ([Instalación](../../getting-started/01-install.md)).

**Tarjetas que el perfil activa por defecto.** Como es un servicio con almacenamiento, la tarjeta «Solo borrado lógico» se propone ya activada en la pregunta de adopción.

**Marcadores.** En Go van en el comentario godoc, sin `@`. La capa del archivo es `// strata:layer L2`, y cuando también se anota el nombre del servicio, `// strata:port L2-QueryService`. Qué es un marcador se explica en [Capas y nombres](../../concepts/layers-and-naming.md).
