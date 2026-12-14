---
title: Crear la guía de tu primer proyecto
status: ready   # draft | ready — solo se publican las páginas ready
translated_from: bd3916ca9d70
---

# Crear la guía de tu primer proyecto

## Resumen

Esta página es para quien ha terminado la [instalación](01-install.md) y quiere aplicar strata-kit a su propio proyecto por primera vez. Si la sigues hasta el final, tu proyecto tendrá los archivos de guía que leen los agentes y sabrás qué hace cada uno.

La guía la crea el [asistente](../glossary.md) (`tools/wizard.py`). El asistente diagnostica el proyecto, elige las [tarjetas de recomendación](../glossary.md) (archivos que recogen cada uno una regla de trabajo) adecuadas para él y prepara una propuesta. Cuando una persona lee la propuesta y la aprueba, el asistente crea los archivos de guía (`AGENTS.md`, `CLAUDE.md`) y los de configuración, y al final comprueba el resultado. El orden es diagnóstico → propuesta → aprobación → generación → comprobación, y sin aprobación no se crea ninguna guía.

## Qué necesitas

- Haber terminado la [instalación](01-install.md) (el plugin instalado y `STRATA_VAULT` apuntando al vault)
- El proyecto para el que vas a crear la guía. Tiene que ser un repositorio git
- El espacio del proyecto dentro del vault. Se crea si le pasas `--project <nombre>` al script de instalación. No toca los archivos que ya existen

El camino más fácil es abrir una sesión en ese proyecto y decirle al agente "configura la guía de strata en este proyecto". La skill del asistente del plugin sigue los cinco pasos de abajo en el mismo orden y te pregunta cada vez que hay algo que elegir. El idioma de la guía también se decide en ese momento: si añades "en español", la guía y las skills se crean en español. Esta página escribe cada paso como comando para que veas qué ocurre. Los comandos se escriben como `"$STRATA_PYTHON" "$STRATA_KIT/…"`; en una sesión de Claude Code el plugin define los dos valores, y fuera de la sesión `sh <plugin>/hooks/run.sh where` los muestra ("Ejecutar tú mismo los comandos del kit" en [Instalación](01-install.md)).

## Pasos

Los comandos siguientes suponen que los ejecutas en la carpeta del proyecto y usan `.`. Si no le pasas `--apply`, el asistente solo muestra el resultado y no escribe nada.

1. **Diagnóstico.** El asistente mira los archivos, busca el [perfil](../glossary.md) que encaja (una selección de tarjetas y un mapa de capas agrupados por stack), mide el tamaño de la guía que se lee siempre y enumera las preguntas que necesita para elegir tarjetas. Miras esta salida para saber qué tendrás que elegir en el paso siguiente.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" diagnose . --apply
   ```

   Si `matched_profiles` está vacío, no hay ningún perfil de stack que encaje; en ese caso elige `core.generic`, que solo usa la guía común. Las preguntas de `open_questions` las respondes en el paso siguiente.

2. **Propuesta.** Cuando eliges un perfil y respondes a las preguntas del diagnóstico, se crea la propuesta `.strata/kit/proposal.yaml`. El ejemplo de abajo supone las respuestas de un proyecto personal que vas a llevar tú solo durante años, y deja todos los grados de comprobación en `advisory`, como se recomienda al principio.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" recommend . \
       --profile core.generic --uses-vault yes --domain personal --harness claude --locale es \
       --answer team_size=1 --answer lifetime=years --answer cross_domain_writes=0 \
       --answer shared_envs=none --answer runtime=uv-venv \
       --enforce layers=advisory --enforce naming=advisory --enforce rules=advisory --enforce links=advisory \
       --apply
   ```

   `--locale` es el idioma de la guía y de las skills (`en` `ko` `ja` `zh` `es` `fr`). La salida muestra, línea a línea, qué tarjetas se activan o desactivan y por qué. Lee esta salida para saber qué vas a aprobar; el símbolo al principio de cada línea indica el tipo de decisión.

   - `=` es algo fijado por los hechos. Por ejemplo, si respondes que usas el vault, se activan las tarjetas condicionales relacionadas con el vault, y si no usas un orquestador, esa tarjeta queda fuera.
   - `?` es algo que puedes decidir tú. Aquí aparecen las tarjetas must adoptables, los grados de comprobación y las preguntas que aún no has respondido.

   Para cambiar una elección, vuelve a ejecutar el mismo comando añadiendo `--adopt <tarjeta>`, `--decline <tarjeta>=<motivo>`, `--waive <tarjeta should>=<motivo>` o `--enforce <familia>=<grado>`. Al desactivar o rechazar algo, escribe también el motivo, porque la siguiente persona tiene que poder saber por qué se decidió así. Al principio te recomendamos dejar todos los grados de comprobación en `advisory`. Las familias que no indiques con `--enforce` se tratan como block (solo `coverage` y `stages` son advisory), y la línea `? enforcement:` de la salida muestra los grados que quedan fijados ([Comprobaciones y grados](../concepts/grades-and-checks.md)).

3. **Aprobación.** Abre y lee `.strata/kit/proposal.yaml`, y cambia `approved: false`, al final del archivo, por `approved: true`. Esa línea queda como registro de que una persona decidió qué entra en la guía. Si intentas generar antes de aprobar, el asistente se niega.

4. **Generación.** Escribe los archivos de guía y de configuración según la propuesta aprobada. Los archivos que se crean están en la tabla de más abajo.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" generate . --apply
   ```

5. **Comprobación.** Comprueba que la guía creada cabe en el presupuesto y que lleva correctamente a las skills. Es un comando de solo lectura.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" verify .
   ```

La salida completa y el significado de cada línea los puedes ver con un ejemplo real en [la lección de creación de la guía del tour](../tour/common/03-guidance.md).

### Los archivos nuevos

| Archivo | Qué hace |
|---|---|
| `AGENTS.md` | Es el contrato. Contiene el resumen de una línea de cada tarjeta must aprobada, la lista de tarjetas should, las capas y los grados de comprobación, y dónde van los registros. Lo leen Claude Code, Codex y los demás agentes |
| `CLAUDE.md` | Es el índice para Claude Code. Solo contiene "lee primero `AGENTS.md`", dónde están la base de conocimiento y el último traspaso, y la tabla de hooks instalados |
| `.strata/profile.yaml` | El manifiesto de ubicación. Recoge el id del proyecto, la ubicación (embedded·detached), el perfil, la distinción entre trabajo y personal, y los grados de comprobación fijados con `--enforce` |
| `.strata/kit/diagnosis.yaml` | El resultado del diagnóstico. Lo escribe `diagnose --apply` |
| `.strata/kit/proposal.yaml` | La propuesta que has aprobado. Si vuelves a ejecutar `recommend`, la deja como está y crea `proposal.next.yaml` a su lado |
| `.strata/kit/registry.yaml` | La capa de enrutamiento de skills de este proyecto. Añade o anula las rutas del proyecto sobre las del kit y el perfil |
| `.strata/kit/runtime/` | Fragmentos para pegar en la shell, en Claude Code y en el servidor MCP con el Python y las variables de entorno que el kit usará en este proyecto. El asistente no modifica directamente los archivos de tu directorio personal. Por ahora, si eliges `runtime=uv-venv`, el `STRATA_PYTHON` del fragmento apunta al `.venv` dentro de la carpeta del kit; pero si instalaste el kit como plugin, esa carpeta no existe y el entorno del kit está en `~/.strata/runtime/<id>`. Mientras uses el plugin, la sesión te pasa los dos valores, así que no hace falta pegar este fragmento |
| `.gitignore` | Se añade una línea para que no se commitee el estado de sesión propio de cada máquina (`.strata/local/`) |

Los archivos que empiezan por `quilt-` son para Quilt, el orquestador, que es un adaptador opcional. Si no lo usas, puedes ignorarlos.

`AGENTS.md` y `CLAUDE.md` son archivos generados. No los edites a mano; si quieres cambiarlos, vuelve a ejecutar `recommend`, apruébalo y ejecuta `generate`.

## Comprueba que funcionó

En la salida de `verify` mira tres cosas.

```text
budget: ok
approved_musts: 12
trigger_samples: 8/8
```

- `budget: ok` — la suma de los dos archivos que se leen siempre cabe en el presupuesto (12KB).
- `approved_musts` — el número de tarjetas must aprobadas. Depende de las respuestas que hayas elegido.
- `trigger_samples` — todas las frases de muestra, como "traspaso" o "¿está terminado?", han ido a la skill adecuada.

Y si abres Claude Code en este proyecto, en lugar del aviso de «ejecuta primero el asistente» que veías tras la instalación aparecerá una cabecera con el nombre del proyecto y las tarjetas must.

## Qué leer después

- [Primera sesión](03-first-session.md) — lees la cabecera, encargas trabajo y cierras con un traspaso.
- Si es un repositorio de equipo, lee primero [Usarlo solo en un repositorio de equipo](../guides/use-in-a-team-repo-alone.md).
- La elección de perfil y las tarjetas adoptables se tratan con más detalle en [Llevar strata-kit a un proyecto](../guides/set-up-a-project.md).
