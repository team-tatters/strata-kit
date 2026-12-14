---
title: "1. Instalación"
sidebar: { order: 1 }
status: ready   # draft | ready — solo se publican las páginas ready
translated_from: 462e6ea4e161
---

# 1. Instalación

## Qué harás en esta lección

Es la primera lección del tour. El objetivo es que, si nunca has usado strata-kit, lo dejes todo listo para seguir el tour.
Al terminar esta lección tendrás tres cosas en tu máquina.

- **El plugin strata-kit de Claude Code** — la conexión que carga el kit cada vez que abres una sesión. Trae dentro las herramientas y el motor del kit
- **El vault** (`~/workspace/vault`) — la carpeta de Markdown donde se acumularán los registros de sesión y los documentos
- **Un clon del kit** (`~/workspace/strata-kit`) — el tour ejecuta los comandos del kit directamente en la terminal para que se vea lo que pasa, así que descargas una copia del repositorio del kit

El plugin se instala con dos comandos, y el vault y el clon del kit con una línea del script de instalación. Necesitas
Claude Code, git y [uv](https://docs.astral.sh/uv/).

## Pruébalo

Primero instala el plugin. El primer comando añade el repositorio público de strata-kit como marketplace del que se
descargan los plugins, y el segundo instala el plugin desde ese marketplace.

```sh
$ claude plugin marketplace add team-tatters/strata-kit
$ claude plugin install strata-kit@strata-kit
```

Después descarga el script de instalación para crear el vault y el clon del kit. `--project shop-docs` crea además en el
vault el espacio para `shop-docs`, el proyecto de ejemplo del tour; `--dev` clona el kit y crea dentro su entorno de Python. Como
acabas de instalar el plugin, `--no-plugin` evita que el script lo vuelva a instalar. `--write-rc` añade al archivo de
configuración de tu shell las variables de entorno que hacen falta. La configuración de la shell solo cambia si pasas esta opción.

```sh
$ curl -fsSL https://raw.githubusercontent.com/team-tatters/strata-kit/main/install.sh | sh -s -- --project shop-docs --dev --no-plugin --write-rc
```

Si prefieres hacerlo a mano sin el script, sigue «Instalación manual para quien contribuye» en
[Instalación](../../getting-started/01-install.md). El resultado es el mismo.

Después fija el **alias** de esta máquina. Al crear el vault, el script de instalación generó un alias a partir del nombre de
la máquina y lo registró en el `env-config.yaml` del vault. Lee ese alias y añádelo a la configuración de tu shell como
`STRATA_ENV`. Los registros de sesión y la reserva de órdenes anotan con este alias qué máquina los escribió. Ejecútalo en
una terminal nueva, con `STRATA_VAULT` ya definido.

```sh
$ grep -A1 '^environments:' "$STRATA_VAULT/env-config.yaml"
environments:
  <machine>:
$ echo 'export STRATA_ENV=<machine>' >> ~/.zshrc   # pon en <machine> el alias que salió arriba. En bash, ~/.bashrc
```

Por último, abre de nuevo Claude Code en cualquier carpeta y lee la cabecera al principio de la sesión.

## Qué deberías ver

Los dos comandos del plugin avisan de que se ha añadido el marketplace y de que se ha instalado el plugin. El script de
instalación muestra en cada paso el comando que ejecuta tal cual, así que puedes comprobar en pantalla qué se ha creado y
dónde. La primera ejecución tiene este aspecto.

```text
==> 1. requirements
  uv 0.11.8 (<hash> <date> aarch64-apple-darwin): ok

==> 2. Claude Code plugin
  developer mode → kit clone at ~/workspace/strata-kit
  $ git clone --quiet --branch main https://github.com/team-tatters/strata-kit.git ~/workspace/strata-kit
  $ uv sync --quiet --directory ~/workspace/strata-kit
  plugin skipped (--no-plugin)

==> 3. the kit's Python environment
  the clone's .venv: ~/workspace/strata-kit/.venv

==> 4. vault → ~/workspace/vault
  $ ~/workspace/strata-kit/.venv/bin/python ~/workspace/strata-kit/kb vault-init ~/workspace/vault --project shop-docs
created  .gitignore
created  _meta/taxonomy.yaml
created  env-config.yaml
created  _index/projects.md
created  projects/
created  projects/shop-docs/overview.md
created  projects/shop-docs/_meta/taxonomy.yaml
created  projects/shop-docs/_meta/toc.yaml
created  projects/shop-docs/knowledge-base/domain/_index.md
created  projects/shop-docs/knowledge-base/architecture/_index.md
created  projects/shop-docs/knowledge-base/guides/_index.md
created  projects/shop-docs/knowledge-base/references/_index.md
created  projects/shop-docs/knowledge-base/_index.md
created  projects/shop-docs/sessions/
created  projects/shop-docs/tasks/

vault: ~/workspace/vault
next: export STRATA_VAULT=~/workspace/vault — and `git init` there if you want history and sync

==> 5. Codex skills
  skipped: codex is not on PATH

==> 6. environment
  appending to ~/.zshrc

==> done
  next: open a new Claude Code session in your project — the strata header appears at the top
  (the very first session may say the kit's Python environment is being prepared; the next one shows the header).
  then ask the agent: "set up strata guidance for this project".
  uninstall: claude plugin uninstall strata-kit@strata-kit, then rm -rf ~/.strata/runtime (and ~/.strata/codex if this script installed the Codex skills)
```

En una máquina con `codex` instalado, el paso 5 instala también las skills de Codex. A la configuración de la shell se
añaden estas dos líneas.

```sh
# strata-kit
export STRATA_KIT="~/workspace/strata-kit"
export STRATA_VAULT="~/workspace/vault"
```

Fíjate en las líneas `projects/shop-docs/…` del paso del vault: significan que se ha creado el espacio del proyecto de
ejemplo.

Al principio de la sesión nueva aparece una línea que empieza por `strata`. Si en la terminal nueva `STRATA_KIT` está
definido, el hook usa el clon del kit y el entorno de Python que lleva dentro, así que la cabecera aparece enseguida. Si solo
instalaste el plugin, sin clon, en la primera sesión el kit crea su propio entorno de Python. Si está listo en 15 segundos
(al medirlo tardó unos 7), la cabecera aparece ya en esa sesión; si tarda más, en lugar de la cabecera aparece la línea de
abajo. La preparación continúa en segundo plano y la cabecera se ve a partir de la siguiente sesión.

```text
strata: preparing the kit's Python environment (first run) in ~/.strata/runtime/<id> with uv — the header appears in the next session (log: ~/.strata/runtime/<id>.log)
```

Como la carpeta todavía no tiene guía, la cabecera dice que en esta carpeta no hay configuración de strata y que ejecutes
primero el asistente. El `locale en` del final es el idioma de la sesión, que se elige al crear la guía en la lección 3. Si
ves esta línea, el hook de inicio de sesión del plugin ha encontrado el kit y se ha ejecutado.

```text
strata: no .strata/profile.yaml here → run strata.init-wizard first · locale en
```

Por último, comprueba que las variables añadidas a la configuración del shell se cargan de verdad. Abre una terminal nueva;
si ves las dos rutas, la del clon del kit y la del vault, y el alias
aparece como `registered`, la instalación ha terminado.

```sh
$ echo $STRATA_KIT $STRATA_VAULT
~/workspace/strata-kit ~/workspace/vault
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" machine show
machine: <machine> (registered) — records and pending items carry this alias
  fingerprint here: <hash> · registry: ~/workspace/vault/env-config.yaml
```

## Qué ha pasado

- **El plugin** registra cinco cosas en Claude Code: el hook de cabecera, que muestra el estado actual al abrir una sesión;
  un hook que, justo antes de comprimir la conversación, deja en un archivo el estado del trabajo en curso; 16 skills; seis
  agentes de rol; y el servidor MCP de la base de conocimiento. Hay un solo plugin y contiene los seis idiomas, así que el
  idioma de la guía y de las skills se elige al crear la guía en la lección 3. Las salidas del tour se grabaron en coreano
  (`--locale ko`). Si eliges otro idioma, solo cambia la redacción.
- **Tu Python sigue como estaba.** El kit toma prestado el uv que ya tienes para crear su propio entorno bajo
  `~/.strata/runtime/`. El Python del sistema, el pip global, el `PATH` y la versión de Python por defecto no cambian, y si
  no hay un Python adecuado, uv descarga uno en su propio almacén. Al abrir una sesión, el plugin pasa `STRATA_KIT` y `STRATA_PYTHON` solo a los
  comandos Bash que Claude Code ejecuta en esa sesión, y no escribe nada en la configuración de la shell. Cómo quitarlo está
  en «Qué cambia en tu ordenador» en [Instalación](../../getting-started/01-install.md).
- **El vault** es una carpeta de Markdown normal y corriente. Ahí se acumulan los registros de sesión, las tareas, las
  decisiones y los documentos de conocimiento. Como está separado del repositorio de código, los registros se conservan
  aunque muevas el repositorio o cambies de agente.
- **El clon del kit** contiene la metodología (las tarjetas, que escriben las reglas; las skills, que son los procedimientos
  que sigue el agente; y los roles, que reparten el trabajo), el asistente que genera la guía para un proyecto y el motor de
  la base de conocimiento, que lee y escribe en el vault. Es el mismo kit que va dentro del plugin, y el tour lo usa para
  ejecutar los comandos directamente y enseñarlos. El kit no se copia en tus proyectos. Lo único que tiene cada proyecto son
  los archivos de guía que el kit genera para él (lección 3).
- **`--write-rc`** ha añadido `STRATA_KIT` y `STRATA_VAULT` a la configuración del shell. El motor no intenta adivinar dónde
  está el vault, así que sin `STRATA_VAULT` no puede ni leer ni escribir registros. Si `STRATA_KIT` está definido, los hooks del plugin también usan
  este clon en lugar del motor que va dentro del plugin.
- **`STRATA_ENV`** es el alias de máquina que añadiste tú. El script de instalación solo registra el alias en el vault y no lo
  escribe en la configuración de la shell. Sin alias, la cabecera muestra `machine: (none) — WARN no machine alias` y la
  reserva de órdenes anota la máquina como `unknown`.
- **Los comandos del tour** escriben el Python del clon como `"$STRATA_KIT/.venv/bin/python"`. Quien usa solo el plugin, sin
  clon, pone `"$STRATA_PYTHON"` en ese mismo lugar. En una sesión de Claude Code lo define el plugin, y fuera de la sesión
  `sh <plugin>/hooks/run.sh where` muestra su valor.

Las palabras que no conozcas están explicadas en una línea cada una en el [Glosario](../../glossary.md).

## Si te atascas

| Lo que ves | Qué hacer |
|---|---|
| La cabecera dice que no encuentra uv | [instala uv](https://docs.astral.sh/uv/getting-started/installation/) y abre una sesión nueva |
| En la sesión siguiente sigue diciendo que prepara el entorno | abre el archivo de registro que indica esa línea y mira por qué se detuvo uv |
| La cabecera dice que ha fallado con `wizard header failed` | como propone esa línea, vuelve a crear el entorno con `sh <plugin>/hooks/run.sh sync` o define `STRATA_PYTHON`. Qué Python se usó lo muestra `sh <plugin>/hooks/run.sh where` |
| Abres una sesión y no hay cabecera | comprueba que `strata-kit@strata-kit` aparece en `claude plugin list` |
| El script de instalación se detiene porque falta uv o git | instala lo que falta y vuelve a ejecutar el mismo comando. Los pasos ya terminados se saltan |
| El script de instalación se detiene porque donde va el kit hay una carpeta que no es un clon de git | elige otra ubicación con `--dir` |
| `machine show` da `(none) — WARN no machine alias` | no añadiste `STRATA_ENV` o no abriste una terminal nueva. Repite el paso del alias de arriba |

Puedes volver a ejecutar el script de instalación sin riesgo. No borra ni sobrescribe archivos que ya existen. Cuando hayas
creado la guía de un proyecto en la lección 3, podrás comprobar en cualquier momento si strata funciona bien en ese
proyecto con `"$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/doctor.py" <carpeta del proyecto>`.

## Siguiente lección

[2. Recorrido por el vault](02-vault.md) — abre el vault que acabas de crear y mira qué registros se acumulan en cada
carpeta.
