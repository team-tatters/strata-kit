---
title: Envolver un verificador existente
status: ready   # draft | ready — solo se publican las páginas ready
translated_from: 83e7fde33b14
---

# Envolver un verificador existente

## Resumen

Esta página es para quien ya tiene un verificador en su proyecto y quiere ligar sus resultados a los grados y registros
de strata-kit. Al terminarla podrás ejecutar el verificador envuelto sin modificarlo, registrar por separado
violaciones, ejecuciones limpias y fallos de la comprobación, y corregir registros que quedaron por error.

Los verificadores que ya usas (tests de capas, dependency-cruiser, linters, los scripts de comprobación del proyecto) no
se cambian: se envuelven con `kb enforce run`. El verificador envuelto funciona como antes, pero cada ejecución añade una
línea al archivo de registro del vault (`projects/<p>/measurements/violations.yaml`), y si una violación bloquea o no el
trabajo lo decide el grado que fijó el proyecto. Las ejecuciones limpias también se registran, así que puedes distinguir
entre «se ejecutó y no hubo violaciones» y «no se ejecutó», y esos números son los que más adelante justifican
[subir de grado](promote-a-grade.md).

## Qué necesitas

- Un proyecto con la guía generada y `STRATA_VAULT`. Los registros se escriben en el vault.
- El comando del verificador que vas a envolver. Tienes que saber qué código de salida devuelve y qué imprime cuando hay
  violaciones.
- El nombre de la familia de reglas ([glosario](../glossary.md)) a la que pertenecerá ese verificador. Normalmente es una
  de `layers` (dependencias entre capas), `naming` (nombres), `rules` (otras reglas de lint), `boundaries` (fronteras de
  datos) y `stages` (comprobaciones de etapas como planificación o diseño).

Los comandos del kit de esta página se escriben `"$STRATA_PYTHON" "$STRATA_KIT/…"`. Una sesión de Claude Code con el plugin define ambos; fuera de una sesión, `sh <plugin>/hooks/run.sh where` los muestra ([Instalación](../getting-started/01-install.md)).

## Pasos

1. **Ejecútalo envuelto.** Escribe el comando original tal cual después de `--`. Si das `--count-regex`, el número de
   violaciones se lee de la salida: el primer grupo entre paréntesis es el número y, si no hay paréntesis, se cuentan las
   líneas que coinciden.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family layers --count-regex '(\d+) violations' -- ./lint.sh
   ```

   Si el grado es `advisory`, termina con 0 aunque haya violaciones y el resultado se registra. La primera línea es el
   resumen que añade el envoltorio (familia, código de salida, número de violaciones, ubicación del registro), y debajo
   aparece la salida original del verificador tal cual.

   ```text
   note   enforce layers — layers 위반 (exit 1, 2건) — 기록: $STRATA_VAULT/projects/shop-api/measurements/violations.yaml
   src/order/RefundController.kt -> order/infra: forbidden
   src/order/OrderView.kt -> order/infra: forbidden
   2 violations
   ```

   Si el grado es `block`, o la familia no está declarada, el mismo resultado se convierte en una línea `BLOCK` y código
   de salida 2. Con `default` se convierte en una línea `FAIL` y 2, y solo pasa si hay una anulación con motivo y fecha
   de caducidad.

2. **Indica qué cuenta como violación.** Un verificador no falla solo por violaciones. Puede no arrancar, tener una
   configuración incorrecta o morir a medias. Por eso `kb enforce run` solo cuenta como violación los códigos de salida
   incluidos en `--violation-exit` (por defecto `1`). Puedes darlo como rango, `1-255`, o como lista, `1,3`. Si das
   `--violation-pattern`, la salida tiene que coincidir además con esa expresión regular para que sea violación. Cualquier
   otro fallo se registra como «fallo de la comprobación», sea cual sea el grado, y termina como fallo. Que el grado sea
   `advisory` no hace que un verificador roto pase por bueno.

3. **Atrapa con un patrón los verificadores en modo aviso.** Para los verificadores que imprimen violaciones y aun así
   terminan con 0 (como ArchUnit ejecutado en modo aviso), da a la vez `--violation-exit 0` y `--violation-pattern`. Aunque
   termine con 0, si la salida coincide con el patrón es una violación; si no coincide, es una ejecución limpia. Si das
   solo `0` sin patrón, todas las ejecuciones limpias contarían como violaciones, así que el comando lo rechaza.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family layers \
       --violation-exit 0 --violation-pattern 'WARNING:' --count-regex 'WARNING:' -- ./gradlew archCheck
   ```

4. **Filtra las ejecuciones que no comprobaron nada.** Si la salida se oculta con opciones como `-q`, el verificador
   puede terminar con 0 sin haber evaluado nada en realidad. Si das con `--expect-pattern` la línea de resumen que el
   verificador imprime siempre al terminar, las ejecuciones sin esa línea se registran como «sin juicio posible» y no
   como limpias.

   ```text
   note   enforce layers — layers 판정 불가 — 선언이 코드와 맞지 않음 (깨끗함이 아님): 출력에 기대한 표식 'archCheck:' 이 없음 …
   ```

   «Sin juicio posible» sigue el grado igual que una violación: `advisory` pasa con un aviso, y `default`·`block` fallan.

5. **Ponlo tal cual en hooks, CI y scripts.** Donde hoy llamas al verificador (hooks de git, pasos de CI, scripts de
   ejecución del proyecto), basta con poner `"$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family <familia> … --` delante del
   comando original. El `enforcement/README.md` del perfil tiene ejemplos de comandos que envuelven los verificadores de
   ese perfil.

6. **Corrige los registros que quedaron por error.** El archivo de registro solo admite añadidos. Un registro erróneo,
   como una ejecución de prueba, no se edita ni se borra: se añade una corrección que apunta a la hora y la familia de ese
   registro. Como hora, usa tal cual el valor `at` del archivo de registro.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" enforce correct --family layers --at 2026-12-07T13:49:24+00:00 \
       --as void --reason "Registro de una prueba con un verificador falso"
   ```

   `--as` es uno de `violation` (en ese caso, con el número en `--count`), `clean` y `void`, y `--reason` es obligatorio.
   Quien lee los registros ve los valores con las correcciones aplicadas.

7. **Mira el resultado.** Para ver si el verificador envuelto funciona con el grado previsto, usa
   `"$STRATA_PYTHON" "$STRATA_KIT/kb" enforce show`. Muestra la declaración de grados de este proyecto y la ubicación del archivo
   de registro.

   ```text
   enforcement: layers advisory · undeclared families: block (coverage: advisory)
   ledger: $STRATA_VAULT/projects/shop-api/measurements/violations.yaml
   ```

   Para ver si el verificador se está ejecutando de verdad, usa `"$STRATA_PYTHON" "$STRATA_KIT/tools/doctor.py" <project>`.
   Muestra la última ejecución del verificador y su resultado, el número de registros y si el verificador está
   instalado, junto con el resto de comprobaciones.

   ```text
   - [enforcement] 마지막 검사기 실행 2026-12-07 — violation (layers)
       근거: projects/shop-api/measurements/violations.yaml 기록 7건, kit <hash>
   ```

## Comprueba que funcionó

- Después de ejecutar el verificador una vez, `violations.yaml` tiene la línea de esa ejecución. Si fue limpia, su
  `kind` es `clean`.
- Si envuelves un comando roto a propósito (una ruta que no existe, por ejemplo), termina como «fallo de la comprobación»
  sea cual sea el grado.
- El elemento enforcement de doctor muestra la fecha de la última ejecución.

## Qué leer después

- [Comprobaciones y grados](../concepts/grades-and-checks.md) — por qué se envuelven los verificadores en lugar de
  cambiarlos
- [Ascender de grado](promote-a-grade.md) — el siguiente paso: subir de grado con los números acumulados
- [Comandos](../reference/cli.md) — todas las opciones de `kb enforce`
