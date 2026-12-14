---
title: Usarlo en otras aplicaciones
status: ready   # draft | ready — solo se publican las páginas ready
translated_from: e0c3c0aaaf84
---

# Usarlo en otras aplicaciones

## Resumen

Esta página es para quien quiere usar strata-kit en una aplicación de agentes distinta de Claude Code (Codex, u otra
aplicación que lea `AGENTS.md`). Al terminar de leerla podrás conectar las skills y el motor en esa aplicación, y sustituir
lo que hacían los hooks a mano o con hooks de git y CI.

strata-kit llega a una aplicación de agentes a través de cuatro partes: la **guía** (`AGENTS.md`), las **skills**
(`SKILL.md`), el **motor** que lee y escribe en el vault (herramientas de línea de comandos y un servidor MCP — la forma
estándar en que una aplicación llama a herramientas externas) y los **hooks**, que se ejecutan automáticamente en momentos
concretos de la aplicación. Las tres primeras son archivos y comandos normales, así que funcionan en cualquier aplicación
capaz de leerlos o ejecutarlos. Solo los hooks dependen de la aplicación, y por ahora Claude Code es la única en la que el
kit instala hooks. En las aplicaciones sin hooks, la cabecera de inicio de sesión se muestra a mano y las comprobaciones
deterministas se trasladan a hooks de git y a CI.

| Parte | Claude Code | Codex | Otras aplicaciones que leen `AGENTS.md` |
|---|---|---|---|
| Guía | `AGENTS.md` + `CLAUDE.md` (generados por el asistente) | `AGENTS.md` + una sección para Codex | `AGENTS.md` |
| Skills | Las registra el plugin | Se instalan en `.codex/skills/` y se invocan con `$<skill>` | Se hace que lea directamente los archivos `SKILL.md` |
| Motor | El plugin registra el servidor MCP; línea de comandos | Línea de comandos; si la aplicación admite MCP, registras el servidor tú mismo | Línea de comandos; si la aplicación admite MCP, registras el servidor tú mismo |
| Hooks | Cabecera de inicio de sesión, instantánea previa a la compactación | Ninguno — hooks de git y CI | Ninguno — hooks de git y CI |

## Qué necesitas

- Una máquina en la que hayas terminado la [instalación](../getting-started/01-install.md) y un proyecto con la guía creada
  por el asistente ([Crear la guía de tu primer proyecto](../getting-started/02-first-project.md)).
- Saber si la aplicación que vas a usar lee el `AGENTS.md` de la raíz del repositorio y si puede registrar servidores MCP.
  Esto se comprueba en la documentación de la aplicación.

Los comandos del kit de esta página se escriben `"$STRATA_PYTHON" "$STRATA_KIT/…"`. Una sesión de Claude Code con el plugin define ambos; fuera de una sesión, `sh <plugin>/hooks/run.sh where` los muestra ([Instalación](../getting-started/01-install.md)).

## Pasos

### Codex

1. **Genera e instala el paquete de skills.** Si `codex` está en el PATH, el script de instalación hace este paso por ti.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/gen_codex_bundle.py" --locale es --out ~/.strata/codex/strata-kit
   mkdir -p ~/.codex/skills
   cp -R ~/.strata/codex/strata-kit/.codex/skills/. ~/.codex/skills/
   ```

   Si quieres las skills solo en un proyecto, cópialas en `.codex/skills/` de ese proyecto.

2. **Añade la sección de Codex a la guía.** Pega el contenido de `~/.strata/codex/strata-kit/AGENTS.snippet.md` al
   final del `AGENTS.md` de la raíz del proyecto. Esta sección indica que las skills se invocan por su nombre, como
   `$using-strata` o `$strata.spec`, que todo hilo empieza con `$using-strata`, y que no se depende de hooks: los
   verificadores se ejecutan en CI y en el pre-commit de git. Si el asistente vuelve a generar `AGENTS.md`, vuelve a pegar
   también esta sección.

3. **Empieza cada hilo con `$using-strata`.** Como no hay hook de cabecera, la skill de entrada lee ella misma el manifiesto
   del proyecto, el registro de skills y el último traspaso, y compone la cabecera.

### Otras aplicaciones que leen `AGENTS.md`

1. **Usa la guía tal cual.** El `AGENTS.md` que crea el asistente es el contrato, y contiene el resumen de las tarjetas must,
   la ubicación de los archivos y el nombre de la skill de entrada.
2. **Señala las skills como archivos.** Si la aplicación no tiene función de skills, al empezar la sesión dile que lea y
   siga `$STRATA_KIT/skills/using-strata/SKILL.md`. La skill de entrada indica la siguiente skill adecuada para el trabajo
   (`$STRATA_KIT/skills/<skill>/SKILL.md`). El texto en coreano está en el `i18n/ko.md` de cada skill.
3. **Conecta el motor.** Si la aplicación admite MCP, traslada la definición del servidor de `.strata/kit/runtime/mcp.json`,
   creado por el asistente, a la configuración MCP de la aplicación. El servidor es `knowledge-base`, que funciona por
   entrada/salida estándar y recibe `STRATA_KIT` y `STRATA_VAULT` como entorno.

   ```json
   {"mcpServers": {"knowledge-base": {"type": "stdio", "command": "uv",
     "args": ["run", "--directory", "~/workspace/strata-kit", "strata-kb-mcp"],
     "env": {"STRATA_KIT": "~/workspace/strata-kit", "STRATA_VAULT": "~/workspace/vault"}}}}
   ```

   El `mcp.json` real contiene las rutas absolutas de esa máquina. Aunque no haya MCP, la línea de comandos
   (`"$STRATA_PYTHON" "$STRATA_KIT/kb" search …`, `decision add`, `handoff`, etc.) es la misma en cualquier aplicación que pueda
   ejecutar una shell.

### Sustituir los hooks cuando no los hay

El plugin de Claude Code instala dos hooks: uno que muestra la cabecera al iniciar la sesión y otro que, justo antes de la
compactación en la que la aplicación resume una conversación larga, guarda el estado del trabajo en `.strata/local/`
([Traspaso y continuación](handoff-and-resume.md)). En otras aplicaciones se sustituyen así.

- **Cabecera**: muéstrala tú al empezar la sesión o pide al agente que la ejecute. La cabecera son unas pocas líneas que
  hacen que el agente sepa desde el principio qué tiene que respetar en este proyecto y desde dónde continuar. Abajo se ve
  cómo queda en un proyecto nuevo que aún no tiene traspaso: el proyecto y el perfil, las tarjetas must activas, la
  siguiente acción y la ubicación del traspaso desde el que continuar, una por línea.

  ```sh
  "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" header <project>
  ```

  ```text
  strata · project shop-api · profile core.generic · domain personal · locale es
  must cards (12): rec.process.confirm-before-state-change, …
  …
  next action: (no active task file — read-only, or a state-changing session that has not written one)
  …
  resume: no handoff at …/projects/shop-api/sessions/latest.md and no active file — …
  …
  ```

- **Instantánea previa a la compactación**: no hay hook que la sustituya. Ese hueco lo cubre la regla de tener siempre el
  estado del trabajo en archivos (el archivo activo y el traspaso). Si la conversación se alarga, haz el
  [traspaso](handoff-and-resume.md) en un límite de tarea y abre una sesión nueva.
- **Comprobación de capas y nombres**: el plugin de Claude Code tampoco instala hooks para estas comprobaciones
  (`kb check-layer`·`kb validate-naming` son hooks que registras tú si quieres). La versión canónica de la comprobación son
  los verificadores de cada lenguaje que se ejecutan en CI. En otras aplicaciones, esos mismos verificadores se ejecutan
  envueltos con `kb enforce run` en un hook pre-commit de git y en un paso de CI. Por ejemplo, para ejecutar antes de cada
  commit la comprobación de dependency-cruiser del perfil de Next.js, escribe esto en `.git/hooks/pre-commit`.

  ```sh
  #!/bin/sh
  exec "$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family layers -- pnpm run depcruise:layers
  ```

  Si en CI no está `STRATA_VAULT`, `kb enforce run` devuelve el código de salida según el grado, pero no deja registro
  ("STRATA_VAULT 없음, 기록 안 함"). Si necesitas registros, los resultados ejecutados desde el hook local se acumulan en el
  vault. Cómo envolver un verificador se explica en [Envolver un verificador existente](wrap-an-existing-checker.md).
- **Fin de sesión**: aunque no haya hooks, si dices "traspaso", la skill `strata.handoff` ejecuta las mismas comprobaciones
  y escribe el traspaso.

## Comprueba que funcionó

- En una sesión nueva, la primera respuesta del agente empieza con la cabecera (proyecto, perfil, tarjetas must, siguiente
  acción).
- Si dices "traspaso", aparece un traspaso en `sessions/` del vault.
- Si conectaste MCP, en la aplicación se ven herramientas del servidor `knowledge-base` como `search_docs`.
- Si instalaste el hook de git, después de un commit el registro de ejecuciones de `measurements/violations.yaml` del vault
  tiene una línea más.

## Qué leer después

- [La visión general](../concepts/overview.md) — las tres capas: núcleo, adaptadores y herramientas
- [Skills y flujo de trabajo](../concepts/skills-and-flow.md) — cómo la skill de entrada envía el trabajo a otras skills
- [Comprobaciones y grados](../concepts/grades-and-checks.md) — el grado que reciben las comprobaciones trasladadas a hooks
  de git y CI
