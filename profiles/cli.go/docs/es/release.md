# Publicar una CLI en Go — los requisitos previos viajan con el cambio

> Canónico: strata-kit `profiles/cli.go/docs/en/release.md` (2026-12-16, orden 2026.12.16-01 task-05)

## Resumen

- Un cambio que añade un requisito previo de publicación — una clave de firma, una versión de toolchain, una credencial, un archivo que lee el paso de publicación — lleva, en la misma orden, el paso que lo crea y la comprobación que lo demuestra. Sin ellos, el día de la publicación es la primera vez que alguien descubre que falta.
- Una orden que termina en una publicación empieza con una tarea de comprobación previa que ejecuta las comprobaciones de abajo. Una comprobación fallida detiene la publicación y se convierte en una tarea propia; no se arregla a mano el día de la publicación.

## Comprobaciones previas

| Comprobación | Comando | Pasa cuando |
|---|---|---|
| El toolchain coincide con go.mod | `go env GOVERSION GOROOT` y `go mod edit -json` (sus `Go` y `Toolchain`) | la versión es al menos la que pide go.mod y GOROOT es la instalación que querías — un gestor de versiones como asdf puede fijar GOROOT en el shell |
| Las dependencias compilan con ese toolchain | `go build ./...` y `go vet ./...` con ese `go` | ambos salen con 0 — un Go más nuevo puede fallar en una dependencia que el anterior compilaba |
| La cuenta de GitHub | `gh auth status` y `gh api user -q .login` | el login es la cuenta que puede publicar el repositorio; poner otra instalación primero en el PATH puede elegir un `gh` con sesión de otra persona |
| La clave de firma | el archivo de clave privada existe, no está vacío y tiene modo 0600; la clave pública del repositorio no está vacía | se cumplen las tres |
| Requisitos que añadieron cambios anteriores | la lista de requisitos de la orden de publicación, cada uno con su comprobación | todas las comprobaciones de la lista pasaron |

## De dónde viene

La publicación de Quilt 1.0.0-beta.19 (2026-12-16) se bloqueó tres veces. Una pull request había hecho de un paquete de piezas firmado un requisito de publicación sin ningún paso que creara la clave, así que el archivo de clave pública estaba vacío y la clave se creó por primera vez el día de la publicación. main pedía go 1.26 mientras el valor por defecto de asdf en la máquina era 1.25.6, con GOROOT fijado por el shell. El go 1.27.5 de Homebrew no pudo compilar una dependencia, y poner Homebrew primero en el PATH eligió un `gh` con sesión en otra cuenta.
