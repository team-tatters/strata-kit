---
title: Instalación
status: ready   # draft | ready — solo se publican las páginas ready
translated_from: 62ef9af06303
---

# Instalación

## Resumen

strata-kit se instala como plugin de Claude Code. Bastan dos comandos, y la instalación ha terminado cuando, al abrir una sesión nueva, ves al principio una cabecera que empieza por `strata`. El plugin no cambia tu Python ni la configuración de tu shell. El entorno que usa el kit se crea en un único sitio de tu carpeta personal, `~/.strata/runtime/`, y para quitarlo basta con borrar esa carpeta y el plugin. El [vault](../glossary.md) donde se guardan los registros y las skills para Codex se añaden con el script de instalación. A partir del capítulo siguiente hace falta el vault, así que quien vaya a seguir esos capítulos crea también el vault con el script de instalación. Cuando termines la instalación, lo siguiente es [Crear la guía de tu primer proyecto](02-first-project.md).

## Qué necesitas

- Claude Code. Cómo usarlo en otras aplicaciones se explica en [Usarlo en otras aplicaciones](../guides/other-harnesses.md)
- [uv](https://docs.astral.sh/uv/) — el kit lo toma prestado para crear su propio entorno de Python. Sin él el plugin se instala igual y la cabecera te dice qué hacer (más abajo, "Qué cambia en tu ordenador")

## Pasos

1. Añade a Claude Code el marketplace de strata-kit. El marketplace es el sitio de donde se descargan los plugins, y el repositorio público de strata-kit es ese marketplace.

   ```sh
   claude plugin marketplace add team-tatters/strata-kit
   ```

2. Instala el plugin.

   ```sh
   claude plugin install strata-kit@strata-kit
   ```

   El plugin registra un hook que muestra la cabecera al iniciar la sesión, un hook que guarda el estado del trabajo justo antes de compactar el contexto, 16 skills, seis agentes de rol y el servidor MCP de la base de conocimiento. Las herramientas y el motor del kit también van dentro del plugin, así que no hay nada más que descargar.

3. Abre una sesión nueva y lee la cabecera. Si inicias Claude Code de nuevo en cualquier carpeta, al principio de la sesión aparece una línea que empieza por `strata`. En la primera sesión el kit crea su propio entorno de Python. Si está listo en 15 segundos (normalmente bastan unos pocos), la cabecera aparece ya en esa sesión. En una carpeta que aún no tiene guía, la cabecera es así.

   ```text
   strata: no .strata/profile.yaml here → run strata.init-wizard first · locale en
   ```

   Quiere decir que en esta carpeta no hay configuración de strata y que ejecutes primero el asistente (`strata.init-wizard`); el `locale en` del final es el idioma en que se leen la guía y las skills (más abajo, "Elegir el idioma"). Si preparar el entorno tarda más de 15 segundos, en lugar de la cabecera aparece la línea siguiente y la preparación continúa en segundo plano. La cabecera se verá a partir de la siguiente sesión.

   ```text
   strata: preparing the kit's Python environment (first run) in ~/.strata/runtime/<id> with uv — the header appears in the next session (log: ~/.strata/runtime/<id>.log)
   ```

   Si no tienes uv, no se instala nada y aparece una línea que te dice que instales uv o que indiques con `STRATA_PYTHON` el Python que quieres usar.

   ```text
   strata: the kit needs Python 3.11+ and uv is not installed — install uv (https://docs.astral.sh/uv/getting-started/installation/) and open a new session; or set STRATA_PYTHON to a Python 3.11+ that has PyYAML, numpy and mcp
   ```

Para actualizar el kit, ejecuta `claude plugin marketplace update strata-kit` y `claude plugin update strata-kit@strata-kit`.

### Qué cambia en tu ordenador

El principio de esta instalación es dejar como están el Python y el uv que ya usas.

- No toca el Python del sistema, el pip global, el `PATH`, los archivos de configuración de la shell (como `~/.zshrc`) ni la versión de Python por defecto.
- El plugin en sí está en la caché de plugins de Claude Code (`~/.claude/plugins/cache/strata-kit/`), y Claude Code se encarga de instalarlo, actualizarlo y quitarlo. El motor del kit también va ahí dentro.
- El kit toma prestado el `uv` que ya tienes instalado para crear su propio entorno en `~/.strata/runtime/<id>/` y deja el registro de cómo lo creó en `~/.strata/runtime/<id>.log`. El `<id>` sale de la lista de dependencias del kit, así que si una actualización cambia las dependencias se crea una carpeta nueva. Las herramientas y los hooks del kit solo se ejecutan en ese entorno.
- Si no hay un Python de la versión adecuada, uv descarga uno en su propio almacén (`~/.local/share/uv/python`). Ese Python no se registra como tu `python` por defecto.
- Al abrir una sesión, el plugin pasa `STRATA_KIT` (dónde está el motor del kit) y `STRATA_PYTHON` (el Python del entorno del kit) solo a los comandos Bash que Claude Code ejecuta en esa sesión. Así el agente puede ejecutar tal cual los comandos del kit que aparecen en las skills, y en tu terminal y en la configuración de tu shell no aparece nada. Si ya habías definido esos dos valores, se usan tal cual.
- Si no tienes uv, no se instala nada. La cabecera te explica cómo instalar uv o cómo apuntar con la variable de entorno `STRATA_PYTHON` a un Python que elijas tú. Ese Python tiene que ser 3.11 o posterior y tener PyYAML, numpy y mcp.

Qué motor y qué Python usa el kit te lo dice el script de ejecución de la carpeta del plugin. Abajo, `<plugin>` es la carpeta del plugin dentro de la caché de plugins (`~/.claude/plugins/cache/strata-kit/strata-kit/<versión>/`); dentro de una sesión de Claude Code, `"$STRATA_KIT"` apunta al mismo sitio (cuando no usas un clon de desarrollo).

```sh
sh <plugin>/hooks/run.sh where   # dónde está el motor, el Python y de dónde salió ese Python
sh <plugin>/hooks/run.sh sync    # crea el entorno del kit ahora (sin esperar a la siguiente sesión)
```

Para quitarlo todo, desinstala el plugin y borra la carpeta del entorno del kit.

```sh
claude plugin uninstall strata-kit@strata-kit
rm -rf ~/.strata/runtime
```

Si instalaste las skills de Codex con el script de instalación, ejecuta también `rm -rf ~/.strata/codex` y borra las carpetas de skills del kit copiadas en `~/.codex/skills` (las que empiezan por `strata.` y `using-strata`). Para quitar también el marketplace, añade `claude plugin marketplace remove strata-kit`. El Python que descargó uv pertenece a uv, así que se gestiona aparte con `uv python uninstall`. Tu vault y los archivos de guía creados en tus proyectos son tus registros, así que estos comandos no los borran.

### Ejecutar tú mismo los comandos del kit

Los comandos del kit de la documentación se escriben como `"$STRATA_PYTHON" "$STRATA_KIT/kb" …`. Dentro de una sesión de Claude Code el plugin define los dos valores, así que si se lo encargas al agente funcionan tal cual. Para ejecutarlos tú en una terminal fuera de la sesión, define `STRATA_KIT` y `STRATA_PYTHON` con la ubicación del motor y el Python que muestra `sh <plugin>/hooks/run.sh where`. Quien usa un clon de desarrollo puede usar el `"$STRATA_KIT/.venv/bin/python"` del clon en lugar de `STRATA_PYTHON`.

### Elegir el idioma

Hay un solo plugin y contiene los seis idiomas (`en` `ko` `ja` `zh` `es` `fr`). El idioma de la guía y de las skills no se elige al instalar sino en la configuración (solo las skills de Codex que pone el script de instalación fijan el idioma al instalarse, con el `--locale` del script). Al crear la guía de un proyecto, pásale al asistente el idioma, como `--locale es`, o, si se lo encargas al agente, dile "en español". El valor por defecto de toda la máquina va en el archivo de configuración de usuario `~/.strata/config.yaml`, como `locale: es`.

El idioma que usa la sesión se ve en la marca del final de la primera línea de la cabecera, como `· locale es`. Se decide en este orden: si existe la variable de entorno `STRATA_LOCALE`, esa; si no, el `--locale` que le diste al asistente al crear la guía de ese proyecto; si tampoco, el `locale:` de `~/.strata/config.yaml`; y si no hay nada, `en`.

### Configuración opcional: el script de instalación

Lo que se necesita fuera del plugin lo hace el script de instalación `install.sh`. Al principio no hace falta; añádelo cuando lo necesites. El script también hace la instalación del plugin de los dos comandos de arriba (o la actualiza si ya está) y crea el entorno del kit, así que puedes empezar con el script en lugar de los dos comandos.

- **Crear el vault.** El vault es una carpeta normal de Markdown donde se acumulan los traspasos, las tareas, los documentos de conocimiento y los registros de medición. La siguiente sesión y otras máquinas leen esta carpeta para continuar el trabajo, así que te recomendamos tenerla como repositorio git. El motor no adivina dónde está el vault, así que la variable de entorno `STRATA_VAULT` tiene que apuntar a él. El servidor MCP de la base de conocimiento del plugin también necesita este valor para leer el vault. El plugin no define `STRATA_VAULT` por ti, así que escríbelo tú en la configuración de tu shell o pásale `--write-rc` al script.
- **Skills para Codex.** Si tienes `codex`, instala las mismas skills también en Codex ([Usarlo en otras aplicaciones](../guides/other-harnesses.md)).
- **Clon de desarrollo.** Descarga el repositorio del kit para quien quiera modificar el kit o ejecutar directamente en la terminal los comandos de la documentación (`--dev`).

El comando de una línea está en el README del repositorio. Estas son las opciones más habituales.

| Opción | Qué hace |
|---|---|
| `--project nombre` | Crea además el espacio de un proyecto dentro del vault |
| `--detached` | Guarda la configuración de ese proyecto en el vault en lugar de en el repositorio de código (junto con `--project`) |
| `--dev` | Clona el kit en `~/workspace/strata-kit` (se cambia con `--dir`) e instala el plugin generado desde ese clon |
| `--no-plugin` | Se salta la instalación del plugin |
| `--write-rc` | Añade las variables de entorno necesarias al archivo de configuración de tu shell (`~/.zshrc` en zsh, `~/.bashrc` en bash, `~/.profile` en las demás). La configuración de la shell solo cambia si pasas esta opción |
| `--dry-run` | Muestra los comandos sin ejecutarlos |

El script muestra todos los comandos que ejecuta y no borra ni sobrescribe los archivos que ya existen. Todas las opciones se ven con `--help`.

### Instalación manual para quien contribuye

Quien modifica el propio kit genera el plugin desde un clon en lugar del marketplace. Si `STRATA_KIT` está definido, los hooks y el servidor MCP usan ese clon en lugar del motor que va dentro del plugin. El `--dev` del script de instalación hace los pasos de abajo por ti; aquí se describe cómo hacer lo mismo a mano.

1. Descarga el kit y crea el entorno de Python. Con un clon, la sesión de Claude Code pasa el Python de este entorno (`"$STRATA_KIT/.venv/bin/python"`) como `STRATA_PYTHON`, y fuera de la sesión, como en los pasos de abajo, se llama directamente con esa ruta. El `python3` del sistema a menudo no tiene PyYAML, que usa el kit, y los comandos ejecutados con él se detienen porque no encuentran el módulo `yaml`.

   ```sh
   git clone https://github.com/team-tatters/strata-kit.git ~/workspace/strata-kit
   export STRATA_KIT=~/workspace/strata-kit
   cd "$STRATA_KIT" && uv sync
   ```

2. Crea el vault. Este comando lista los archivos que ha creado y los que ya existían y ha dejado como estaban. Si no quieres hacer ningún commit en el repositorio del equipo, añade `--detached` ([Usarlo solo en un repositorio de equipo](../guides/use-in-a-team-repo-alone.md)).

   ```sh
   "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" vault-init ~/workspace/vault --project my-app
   export STRATA_VAULT=~/workspace/vault
   ```

3. Genera el plugin desde el clon e instálalo. Si ya tienes el plugin descargado del marketplace, desinstálalo primero.

   ```sh
   "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/gen_claude_plugin.py"
   claude plugin marketplace add "$STRATA_KIT/dist/claude"
   claude plugin install strata-kit@strata-kit
   ```

4. Escribe `STRATA_KIT` y `STRATA_VAULT` en el archivo de configuración de tu shell. Los hooks y el servidor MCP que lanza Claude Code también tienen que leer estos valores, así que en zsh conviene `~/.zshenv`, que también leen las shells no interactivas. El `--write-rc` del script de instalación escribe en `~/.zshrc`, así que para desarrollo muévelo a mano a `~/.zshenv`.

## Comprueba que funcionó

Si al principio de una sesión nueva ves una cabecera que empieza por `strata`, el hook de inicio de sesión del plugin ha ejecutado el kit. En una carpeta sin guía aparece el aviso de que ejecutes primero el asistente; en un proyecto con guía, en el mismo sitio aparecen el proyecto, las tarjetas must y la siguiente acción. En los dos casos, al final de la primera línea va el idioma de la sesión (como `· locale en`).

Si ves alguna de estas cosas, hay algo que arreglar.

| Lo que ves | Qué hacer |
|---|---|
| La cabecera dice que no encuentra uv | [Instala uv](https://docs.astral.sh/uv/getting-started/installation/) y abre una sesión nueva. Si no quieres usar uv, indica en `STRATA_PYTHON` un Python 3.11 o posterior con PyYAML, numpy y mcp |
| La cabecera dice que está preparando el entorno | La primera vez es normal. Abre una sesión nueva un poco después. Si en la siguiente sesión sigue igual, mira el archivo de registro que indica esa línea, o crea el entorno ahora con `sh <plugin>/hooks/run.sh sync` para ver qué lo bloquea |
| La cabecera dice que ha fallado con `wizard header failed` | Al final de esa línea aparecen el Python usado y de dónde salió, y `run: sh <plugin>/hooks/run.sh sync, or set STRATA_PYTHON`. Si es el entorno del kit, vuelve a crearlo con `sync`. Si indicaste tú `STRATA_PYTHON`, lo habitual es que a ese Python le falten las dependencias del kit; quita esa indicación para que el kit use su propio entorno |
| No sabes qué Python se está usando | `sh <plugin>/hooks/run.sh where` muestra en una línea dónde está el motor, el Python y de dónde salió ese Python |
| No aparece ninguna línea | Comprueba que `strata-kit@strata-kit` aparece en `claude plugin list` |

## Qué leer después

- [Crear la guía de tu primer proyecto](02-first-project.md) — ejecutas el asistente en un proyecto para crear los archivos de guía.
- Si alguna palabra de esta página no te resulta familiar, consulta el [glosario](../glossary.md).
