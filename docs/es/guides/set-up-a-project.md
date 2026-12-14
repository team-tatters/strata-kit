---
title: Llevar strata-kit a un proyecto
status: ready   # draft | ready — solo se publican las páginas ready
translated_from: 37c1f81224a9
---

# Llevar strata-kit a un proyecto

## Resumen

Esta página es para quien ya ha instalado el kit y quiere llevar strata-kit a su propio proyecto, sea nuevo o tenga ya
mucho código. Al terminarla, el proyecto tendrá sus archivos de guía y todas las comprobaciones empezarán a funcionar en
un estado en el que solo registran. Si es tu primera vez, haz antes
[Crear la guía de tu primer proyecto](../getting-started/02-first-project.md), que se sigue con una carpeta de
práctica.

Llevar strata-kit a un proyecto consiste en recorrer una vez las cuatro etapas del asistente (diagnóstico → propuesta →
aprobación → generación y revisión). El procedimiento es el mismo para un proyecto nuevo que para uno con mucho código;
solo cambian dos cosas. En un proyecto existente, el asistente mira los archivos y encuentra el perfil que encaja, y
conviene guardar como línea base ([glosario](../glossary.md)) los huecos que ya existían antes de adoptar el kit para que
las comprobaciones no frenen el trabajo desde el primer día. En ambos casos,
todas las comprobaciones empiezan en `advisory` (registran pero no bloquean), y [subes de grado](promote-a-grade.md)
después de ver los números.

## Qué necesitas

- Una máquina que haya completado la [instalación](../getting-started/01-install.md): `STRATA_KIT` y `STRATA_VAULT`
  están definidas y el vault existe.
- Un espacio para este proyecto dentro del vault. Si no lo hay, créalo con
  `"$STRATA_PYTHON" "$STRATA_KIT/kb" vault-init "$STRATA_VAULT" --project <nombre>`. Los archivos que ya existen no se
  sobrescriben.
- Saber si puedes hacer commit de archivos de strata en este repositorio. Si es un repositorio compartido cuyo equipo todavía
  no ha adoptado el kit, sigue [Usarlo solo en un repositorio de equipo](use-in-a-team-repo-alone.md) en lugar de esta
  página.

Los comandos del kit de esta página se escriben `"$STRATA_PYTHON" "$STRATA_KIT/…"`. Una sesión de Claude Code con el plugin define ambos; fuera de una sesión, `sh <plugin>/hooks/run.sh where` los muestra ([Instalación](../getting-started/01-install.md)).

## Pasos

Si le pides al agente «configura la guía de strata en este proyecto», la skill `strata.init-wizard` recorre por ti los
pasos de abajo y te pregunta cada vez que hay algo que decidir. Ejecutarlos tú mismo da el mismo resultado.

1. **Diagnostica.** El asistente busca el perfil a partir de los archivos del repositorio, mide el tamaño de la guía que
   el agente lee siempre en cada sesión y plantea las preguntas necesarias para elegir las reglas.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" diagnose <project> --apply
   ```

   En un repositorio Next.js existente sale esto. `matched_profiles` son los perfiles que encajan y su fundamento; aquí
   encajó `frontend.next-web` porque `package.json` contiene `next`. Las dos líneas de abajo son el tamaño de la guía que
   se lee siempre ahora mismo y si está dentro del límite.

   ```text
   matched_profiles:
     frontend.next-web:
     - content:package.json~"next"
   always_loaded_total: 0
   budget_ok: true
   open_questions:
   # … resto omitido
   ```

2. **Elige el perfil.** En un proyecto nuevo o en un repositorio que solo tiene documentos sale `matched_profiles: {}`.
   En ese caso elige `core.generic`, que usa solo la guía común, o el perfil del stack que vas a usar. Si encajan varios
   perfiles, elige el del stack principal. Un perfil trae consigo un conjunto de tarjetas, reglas de capas y plantillas
   de verificadores. Los perfiles disponibles y su estado (`active`, cuyos verificadores ya han funcionado en un proyecto
   real, o `draft`, que todavía no) están en [Perfiles](../reference/profiles.md).

3. **Genera la propuesta y responde a las preguntas.** Al principio, declara en `advisory` todas las familias de reglas
   que uses. Los nombres de familia que acepta el asistente son `layers`, `naming`, `rules`, `coverage`, `links` y
   `stages`.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" recommend <project> \
       --profile frontend.next-web --uses-vault yes --domain personal --harness claude --locale es \
       --answer team_size=1 --answer lifetime=years --answer shared_envs=none --answer runtime=uv-venv \
       --enforce layers=advisory --enforce naming=advisory --enforce rules=advisory \
       --apply
   ```

   Las familias que no declares quedan en `block`. Solo `coverage`, `stages` y `boundaries` quedan en `advisory` aunque no las
   declares. Para que los verificadores que ya funcionaban en un proyecto existente no detengan el trabajo el primer día,
   declara todas las familias que uses. El resto de opciones (`--uses-vault`, `--domain`, `--answer`, etc.) son las
   respuestas a las preguntas que planteó el diagnóstico.

4. **Responde a las tarjetas adoptables.** En la salida de la propuesta, las líneas que empiezan por `?` son cosas que
   decides tú. Las tarjetas que preguntan «¿la adoptas como must de este proyecto?» son tarjetas adoptables (tarjetas
   que, si las adoptas, pasan a ser must en este proyecto), y ahora mismo hay cinco.

   | Tarjeta | Qué pregunta | Valor propuesto al principio |
   |---|---|---|
   | `rec.data.soft-delete-only` | si los datos de dominio no se borran físicamente y solo se marcan como borrados | se adopta con perfiles de backend (Kotlin·Spring, servicios Go, NestJS) |
   | `rec.kb.covers-owner` | si cada código modificado tiene un documento que es su dueño | se adopta si usas vault |
   | `rec.kb.session-records-in-vault` | si los registros de sesión van al vault y no al repositorio de código | se adopta si usas vault |
   | `rec.placement.minimal-strata-in-code-repo` | si en el repositorio de código solo va lo que ejecuta la CI | se adopta en proyectos de trabajo (`--domain work`) |
   | `rec.workflow.worktree-only-with-consent` | si los árboles de trabajo solo se crean con consentimiento | no se adopta |

   Para cambiar alguna, vuelve a ejecutar el mismo comando añadiendo `--adopt <tarjeta>` o
   `--decline <tarjeta>=<motivo>`. Al rechazar, escribe el motivo: así la siguiente persona sabrá por qué se decidió
   así. Las tarjetas que quieras adoptar en todos tus proyectos puedes ponerlas en `wizard.adopt_cards` de
   `~/.strata/config.yaml`, y se propondrán ya adoptadas desde el principio. Las ocho tarjetas de las reglas base no se
   preguntan y están siempre activas; para desactivar una tarjeta should activa, usa `--waive <tarjeta>=<motivo>`.

5. **Aprueba.** Abre y lee `.strata/kit/proposal.yaml`, y cambia `approved: false`, al final del archivo, por
   `approved: true`. Antes de aprobar, `generate` se niega a ejecutarse.

6. **Genera y revisa.**

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" generate <project> --apply
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" verify <project>
   ```

   `generate` escribe `AGENTS.md`, `CLAUDE.md`, `.strata/profile.yaml` y, bajo `.strata/kit/`, el registro y los
   fragmentos del entorno de ejecución. Si es un proyecto personal (`--domain personal`), añade también una línea
   `.strata/local/` al `.gitignore` del repositorio para que no se commitee el estado de sesión
   (`updated .gitignore: .strata/local/`). `verify` vuelve a leer la guía generada y comprueba que su tamaño esté dentro del
   límite y que las peticiones de ejemplo lleguen a la skill correcta. Si ya existen un `AGENTS.md` o un `CLAUDE.md`
   escritos a mano, no los sobrescribe y los deja como están. Lo que hace cada archivo se explica en
   [Crear la guía de tu primer proyecto](../getting-started/02-first-project.md).

7. **En un proyecto existente, guarda la línea base.** Si guardas como línea base los archivos de código fuente que hoy
   no tienen especificación dueña, esos archivos no reciben grado hasta que tengan especificación y solo se cuentan como
   «línea base».

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" coverage-gate --project-dir <project> --write-baseline
   ```

   ```text
   기준선 저장: <project>/.strata/coverage-baseline.yaml — 소유 명세 없는 소스 1개
   ```

   El número de la salida es la cantidad de archivos que entraron en la línea base. Si las violaciones de enlaces del
   vault también necesitan línea base, ejecuta además `"$STRATA_PYTHON" "$STRATA_KIT/kb" link-check --write-baseline`.
   La línea base se trata con más detalle en [Ascender de grado](promote-a-grade.md).

8. **Si el perfil trae verificadores, instálalos.** En la carpeta `enforcement/` del perfil hay plantillas de
   verificadores e instrucciones de instalación: dependency-cruiser para Next.js y ArchUnit para Kotlin·Spring. Si
   envuelves el verificador con `kb enforce run`, como en [Envolver un verificador existente](wrap-an-existing-checker.md),
   cada ejecución deja un registro.

## Comprueba que funcionó

- En la salida de `verify` aparecen `budget: ok` y el número de tarjetas must aprobadas (`approved_musts`), y todas las
  líneas `sample:` llegan a la skill esperada.
- En `enforcement:` de `.strata/profile.yaml` figuran en `advisory` todas las familias de reglas que usas.
- Al abrir una sesión nueva en el proyecto, la primera línea de la cabecera muestra el nombre del proyecto y el perfil.
- Puedes ver de una vez la instalación y los registros de comprobación cuando quieras con
  `"$STRATA_PYTHON" "$STRATA_KIT/tools/doctor.py" <project>`. Este comando solo lee.

## Qué leer después

- [Comprobaciones y grados](../concepts/grades-and-checks.md) — por qué se empieza en `advisory`
- [Tarjetas y reglas base](../concepts/cards-and-constitution.md) — must·should y las tarjetas adoptables
- [Ascender de grado](promote-a-grade.md) — el procedimiento para subir un escalón cada vez a la vista de los números
