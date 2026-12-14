---
title: Convenciones de Go CLI · demonios
status: ready   # draft | ready — solo se publican las páginas ready
translated_from: 4c7f91b2d786
---

# Convenciones de Go CLI · demonios

## Resumen

Esta página es para quien construye en Go una herramienta de línea de comandos o un demonio de larga duración y quiere saber cómo dividir los paquetes y con qué proteger sus fronteras. El perfil es `cli.go` y está active. Eso significa que hay registro de haber ejecutado el verificador de este perfil en un proyecto real (un demonio de Go con varios binarios). Ese registro no viene de la CI, sino de mediciones ejecutando el verificador a mano, y en él queda cómo fue bajando el número de infracciones.

Una CLI o un demonio no usa las seis capas de un servicio de backend, sino la forma **punto de entrada → núcleo → adaptadores**. El grupo de capas `cli` (Core, Adapter, Entry) del archivo de reglas del kit es la referencia de esta forma. La idea es la misma. Los adaptadores (archivos, red, procesos externos, almacenamiento) solo hacen control simple, los paquetes del núcleo los agrupan para hacer el trabajo, y un único lugar, `cmd/<binario>`, elige las implementaciones y las conecta. El núcleo define por sí mismo, como interfaces pequeñas (puertos), las funciones que necesita, y no conoce los adaptadores. Los adaptadores tampoco se conocen entre sí.

Las fronteras las protegen el compilador (que prohíbe los imports circulares), `internal/` y la plantilla de depguard del perfil. Las convenciones de Go como los nombres, los errores y el formato son las mismas que en [Convenciones de servicios Go](go.md), y desde allí se enlaza a la documentación oficial.

## Tabla

Esto es lo que hace cada paquete.

| Lugar | Qué hace | Qué puede importar |
|---|---|---|
| `cmd/<binario>` | interpretar flags, leer la configuración, crear e inyectar adaptadores, gestionar señales, código de salida | cualquier cosa |
| `internal/<funcionalidad>` (núcleo) | el trabajo en sí. Define por sí mismo, como interfaces pequeñas, las funciones externas que necesita | otros paquetes del núcleo, la biblioteca estándar |
| `internal/adapters/<nombre>` | conexión con el exterior, como archivos, red, procesos o almacenamiento; solo control simple | tipos definidos por el núcleo, la biblioteca estándar |

La plantilla de depguard del perfil (`.golangci.yml.template`) impide estas dos reglas.

| Regla | Qué impide |
|---|---|
| `adapters-stay-apart` | que un adaptador importe otro adaptador o `cmd` |
| `core-has-no-adapters` | que un paquete de `internal/` que no es adaptador importe un adaptador o `cmd` |

`cmd/` no tiene reglas, porque es el lugar donde se eligen y conectan los adaptadores.

## Notas

**Un `main` delgado.** `cmd/<binario>` es el lugar donde se conecta, no donde se trabaja. Como no tiene reglas de comprobación, si el trabajo se acumula ahí las fronteras dejan de verse. De hecho, en un proyecto que usa este perfil, el paquete del binario más grande creció hasta decenas de miles de líneas y aparecieron varios archivos que llamaban directamente a adaptadores. En `main` solo se dejan los flags, la configuración, el montaje, las señales y el código de salida; lo demás se mueve a paquetes del núcleo en `internal/`. Si varios binarios usan el mismo código, ese código va en `internal/` y cada `cmd/` lo importa.

**`os.Exit` solo en `main`.** El núcleo y los adaptadores devuelven errores, y el código de salida lo decide `main`. `os.Exit` se salta los `defer`, así que si se llama desde muy dentro no se ejecuta el código de limpieza.

**El ciclo de vida del demonio.** Las señales se convierten en cancelación de `context` con `signal.NotifyContext`, y ese `context` se pasa hacia abajo al núcleo. Todas las goroutines de larga duración deben terminar cuando se cancela el `context`, y `main` espera a que terminen antes de salir.

**Flags y subcomandos.** Si basta con el `flag` estándar, se usa ese. Solo cuando hay muchos subcomandos y hacen falta ayuda y autocompletado se elige una biblioteca, y en un proyecto se usa solo una.

**Logs.** Se unifican en una sola forma. Para código nuevo se recomienda el `log/slog` estándar, que deja logs estructurados. Los paquetes del núcleo reciben el logger por inyección y no crean un logger global por su cuenta.

**Código por plataforma.** Las implementaciones que cambian según el sistema operativo se separan con sufijos en el nombre del archivo (`_windows.go`, `_darwin.go`) o con líneas `//go:build`. Los archivos por plataforma de una misma funcionalidad van en el mismo paquete, y la interfaz común se define en el lado del núcleo. La CI ejecuta la compilación y las pruebas en cada sistema operativo soportado.

**Archivos incluidos en el binario.** Archivos como plantillas, pantallas estáticas o la configuración por defecto se incluyen en el binario con `go:embed`. Los archivos incluidos se colocan junto al paquete que los usa.

**Pruebas.** Por defecto se usa `go test -race ./...`, y las pruebas que levantan varios binarios a la vez van en un directorio aparte (como `e2e/`). Los archivos de prueba (`*_test.go`) quedan fuera de las reglas de depguard por defecto (`"!$test"` en `files`). Es porque una prueba puede usar un adaptador como doble de prueba; para comprobar también las pruebas, borra `"!$test"` de las reglas.

**Adoptar el verificador.** Sustituye `{{MODULE}}` de la plantilla por la ruta del módulo de `go.mod` y déjala como `.golangci.yml`. Los proyectos que ponen los adaptadores en otro sitio que no sea `internal/adapters/` solo corrigen la ruta de las dos reglas. La primera ejecución saca las infracciones que ya existían; sepáralas en lo que se corregirá y lo que se dejará, anotando el motivo, y ve reduciéndolas. En la CI se pone `go vet ./... && golangci-lint run ./... && go test -race ./...`. La explicación de la plantilla está en la [guía de plantillas de aplicación](../../../../profiles/cli.go/enforcement/README.md).

**Registrar los resultados de las comprobaciones.** Como la plantilla solo activa depguard, si lo envuelves así, `"$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family layers --count-regex '\(depguard\)' -- golangci-lint run ./...`, se cuentan solo las infracciones de capas y quedan en el vault. Los detalles están en [Envolver un verificador existente](../../guides/wrap-an-existing-checker.md). Los comandos del kit de esta página se escriben `"$STRATA_PYTHON" "$STRATA_KIT/…"`. En una sesión de Claude Code, el plugin define ambos valores; fuera de una sesión, `sh <plugin>/hooks/run.sh where` los muestra ([Instalación](../../getting-started/01-install.md)).

**Tarjetas.** Este perfil no activa ninguna tarjeta por defecto. Si es una herramienta sin base de datos, las tarjetas de almacenamiento como «Solo borrado lógico» se rechazan en la pregunta de adopción, dejando el motivo.

**Marcadores.** Van en el comentario godoc, sin `@`. Un adaptador anota qué envuelve con `// strata:adapter <biblioteca>`. La capa de un archivo se anota con los nombres del grupo `cli` del archivo de reglas del kit, como `// strata:layer Core`, `// strata:layer Adapter` o `// strata:layer Entry`. Qué es un marcador se explica en [Capas y nombres](../../concepts/layers-and-naming.md).
