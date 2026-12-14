---
title: Ascender de grado
status: ready   # draft | ready — solo se publican las páginas ready
translated_from: 11d4cec1db94
---

# Ascender de grado

## Resumen

Esta página es para quien quiere que una comprobación que durante un tiempo solo avisaba pase ahora a detener el trabajo de
verdad. Al terminar de leerla podrás apartar los huecos existentes en una línea base, subir el grado un escalón basándote en
los registros de ejecución y aplazar con fecha límite las infracciones que no puedes corregir de inmediato. Qué son los
grados y las familias de reglas se explica en [Comprobaciones y grados](../concepts/grades-and-checks.md).

El grado de una familia de reglas se sube de escalón en escalón en este orden: `advisory` (solo registra) → `default`
(falla salvo que haya una anulación con motivo y fecha límite) → `block` (siempre falla). Antes de subirlo hay que tener
dos cosas. Los huecos que ya existían antes de la adopción se guardan como **línea base** y quedan fuera del grado, y la
decisión de subir se toma mirando **las cifras de los registros de ejecución** que `kb enforce run` ha acumulado en el
vault. Después de subirlo, las infracciones que no puedes corregir de inmediato se aplazan escribiendo el motivo y la fecha
límite en una **anulación**. Una anulación con la fecha límite vencida no tiene efecto.

## Qué necesitas

- Una familia de reglas que lleves un tiempo ejecutando envuelta con `kb enforce run`, como se explica en
  [Envolver un verificador existente](wrap-an-existing-checker.md).
- Un proyecto con guía creada. Los grados se escriben en el manifiesto de ubicación del proyecto (`profile.yaml`). En la
  ubicación embedded, que guarda la guía en el repositorio de código, es el `.strata/profile.yaml` del repositorio; en la
  ubicación detached, que la guarda en el vault, es el `projects/<p>/strata/profile.yaml` del vault
  ([glosario](../glossary.md)).

Los comandos del kit de esta página se escriben `"$STRATA_PYTHON" "$STRATA_KIT/…"`. Una sesión de Claude Code con el plugin define ambos; fuera de una sesión, `sh <plugin>/hooks/run.sh where` los muestra ([Instalación](../getting-started/01-install.md)).

## Pasos

1. **Guarda la línea base.** La línea base es la lista de "huecos que ya existían el día de la adopción". Sus elementos no
   reciben grado y se cuentan aparte. Cada comprobación tiene su propia línea base.

   | Comprobación | Comando para guardarla | Dónde se guarda |
   |---|---|---|
   | Cobertura (código fuente sin especificación propietaria) | `"$STRATA_PYTHON" "$STRATA_KIT/kb" coverage-gate --project-dir <project> --write-baseline` | `coverage-baseline.yaml` en la carpeta de guía del proyecto |
   | Enlaces (enlaces rotos, enlaces a documentos reemplazados) | `"$STRATA_PYTHON" "$STRATA_KIT/kb" link-check --write-baseline` | `$STRATA_VAULT/.kb/link-baseline.json` |

   Cada comando informa en una línea de dónde ha guardado y cuántas entradas. Esa cifra es el tamaño de los "huecos
   antiguos que seguirán sin recibir grado después de subirlo".

   ```text
   기준선 저장: <project>/.strata/coverage-baseline.yaml — 소유 명세 없는 소스 1개
   기준선 기록: 0건 → $STRATA_VAULT/.kb/link-baseline.json
   ```

   Cuando un archivo de la línea base de cobertura pasa a tener especificación, sale de la lista la próxima vez que la
   guardas. La línea base de enlaces no es por proyecto sino una sola para todo el vault (no se puede usar con
   `--project`), y los elementos ya corregidos se quitan con `link-check --shrink-baseline`. Las herramientas externas, como
   los verificadores de capas, usan tal cual su propio mecanismo de línea base (por ejemplo, el número de infracciones
   permitidas de ArchUnit).

2. **Mira las cifras.** `kb enforce run` deja una línea por ejecución en `projects/<p>/measurements/violations.yaml` del
   vault. Cada línea tiene la hora, la familia, el tipo de resultado (`violation`·`clean`·`checker_error`), el grado en
   ese momento, el código de salida, el número de infracciones y la revisión del kit. Las dos líneas de abajo son dos
   ejecuciones de la misma familia: la primera con 2 infracciones y la segunda, una ejecución limpia.

   ```text
   - {"at": "2026-12-07T13:49:24+00:00", "family": "layers", "kind": "violation", "grade": "advisory", "kit_revision": "<hash>", "command": "./lint.sh", "exit_code": 1, "count": 2, …}
   - {"at": "2026-12-07T13:49:24+00:00", "family": "layers", "kind": "clean", "grade": "advisory", "kit_revision": "<hash>", "command": "true", "exit_code": 0}
   ```

   Para decidir si subirlo, mira tres cosas: si hay ejecuciones recientes con regularidad (una comprobación que no se
   ejecuta no detiene nada aunque la subas), si el número de infracciones es 0 o va bajando, y si no hay fallos de la
   comprobación ni resultados indeterminados. `"$STRATA_PYTHON" "$STRATA_KIT/kb" enforce show` muestra el grado actual y dónde está
   el registro, y `"$STRATA_PYTHON" "$STRATA_KIT/tools/doctor.py" <project>` muestra la última ejecución y el número de registros.

3. **Súbelo un escalón.** Vuelve a generar la propuesta con `--enforce familia=grado` del asistente.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" recommend <project> --profile <id> --uses-vault yes \
       --enforce layers=default --apply
   ```

   La propuesta ya aprobada se queda como está, y la nueva se crea a su lado como `.strata/kit/proposal.next.yaml`.
   Después de leerla, cámbiale el nombre a `proposal.yaml`, apruébala con `approved: true` y ejecuta `generate --apply`;
   así cambia el `enforcement:` del manifiesto. El flujo de propuesta, aprobación y generación del asistente es el mismo
   que en [Llevar strata-kit a un proyecto](set-up-a-project.md).

   ```yaml
   enforcement:   # per rule family: advisory | default | block; undeclared = block
     layers: default
     naming: advisory
   ```

   Subir un grado cambia la forma de trabajar del equipo, así que [regístralo como decisión](record-a-decision.md). A
   `block` se sube después de pasar un tiempo en `default` sin anulaciones.

4. **Escribe anulaciones.** En `default`, una infracción que no puedes corregir de inmediato se deja en
   `gate-overrides.yaml` de la carpeta de guía del proyecto (`.strata/gate-overrides.yaml` si es embedded). `check` y `key`
   señalan el objetivo, y `reason` y `until` son obligatorios. La anulación de un verificador envuelto es
   `check: enforce`, `key: <familia>`.

   ```yaml
   overrides:
   - {check: enforce, key: naming, reason: "renombrando los paquetes antiguos", until: 2026-12-31, by: alice}
   ```

   Cuando la anulación surte efecto, en la salida de la comprobación esa familia aparece, en lugar de fallar, como `pass`
   con el motivo y la fecha límite, como abajo.

   ```text
   pass   enforce naming — 덮어씀: renombrando los paquetes antiguos (~2026-12-31)
   ```

   Al vencer la fecha límite, la anulación pierde su efecto, el fallo vuelve a aparecer y en la salida se marca como
   "기한 지난 덮어쓰기" (anulación vencida). Una anulación sin motivo o sin fecha límite no tiene efecto desde el principio y
   se marca como "무효 덮어쓰기(사유·기한 필수)" (anulación no válida: motivo y fecha límite obligatorios). En `key` también
   se pueden usar patrones como `*`. Las anulaciones no funcionan con el grado `block`.

## Comprueba que funcionó

- El `enforcement:` del manifiesto tiene el grado al que has subido, y `kb enforce show` muestra ese mismo grado.
- El siguiente registro de ejecución después de subirlo lleva el nuevo grado (`"grade": "default"`, etc.).
- Cada anulación vigente tiene motivo y fecha límite, y las vencidas se han borrado o se han vuelto a escribir con una nueva
  fecha límite y motivo.
- En la sección "사유와 기한이 필요한 것(default)" (lo que necesita motivo y fecha límite) de doctor no queda ningún
  elemento sin anulación.

## Qué leer después

- [Comprobaciones y grados](../concepts/grades-and-checks.md) — los tres grados y por qué hace falta la línea base
- [Envolver un verificador existente](wrap-an-existing-checker.md) — el paso previo a subir de grado: envolver el
  verificador y acumular registros
- [Registrar una decisión](record-a-decision.md) — dejar constancia de la decisión de subir el grado
- [Traspaso y continuación](handoff-and-resume.md) — cuando el grado de cobertura impide cerrar la sesión
