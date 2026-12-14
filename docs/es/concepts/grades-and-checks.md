---
title: Comprobaciones y grados
status: ready   # draft | ready — solo se publican las páginas ready
translated_from: f67ad6130260
---

# Comprobaciones y grados

> Para quien quiere activar comprobaciones de reglas en un proyecto que ya está en marcha. Al terminar podrás decidir cuándo un resultado de comprobación detiene el trabajo, cómo tratar las infracciones que ya existían antes de adoptar el kit y en qué orden conviene subir los grados.

## Resumen

Todos los resultados de comprobación de strata-kit llevan un grado. **advisory** solo avisa y no detiene el trabajo. **default** bloquea por defecto, pero deja pasar si hay una anulación con motivo y fecha límite. **block** bloquea siempre, sin anulaciones.

El proyecto fija el grado por familia de reglas (agrupaciones de reglas como capas, nombres o cobertura). Los huecos que ya existían antes de adoptar el kit se meten en la **línea base** y quedan fuera del grado; solo se cuentan los problemas nuevos. Los verificadores que ya usas no se modifican: se envuelven con `kb enforce run`, que les aplica el grado y deja registro de cada ejecución. El grado solo determina si la herramienta detiene el trabajo; las reglas que debe cumplir el agente son las mismas en cualquier grado.

## Por qué hace falta

La primera vez que activas comprobaciones de reglas en un proyecto que ya está en marcha suelen salir cientos de infracciones. Si las activas todas como comprobaciones que bloquean, desde ese día nadie puede trabajar y al final se acaba desactivando la comprobación. Al revés, una comprobación que solo da avisos no la lee nadie, y las infracciones crecen sin que nadie se dé cuenta.

Los grados ponen escalones entre ambos extremos. Primero se activa en advisory para reunir registros de cuántas infracciones salen de verdad; después de ver las cifras se sube a default y luego a block. Cada subida se registra como decisión, así que más adelante se puede saber por qué la fuerza es la que es.

## Cómo funciona

### Los tres grados

| Grado | Si la comprobación falla | Anulación |
|---|---|---|
| advisory | Muestra el resultado y deja pasar | No hace falta |
| default | Falla (código de salida 2: se detienen la CI o el hook) | Deja pasar si hay una anulación con motivo y fecha límite |
| block | Falla | No se aceptan |

### Dónde fija el proyecto los grados

Los grados se anotan por familia en el campo `enforcement` del manifiesto de ubicación del proyecto (`profile.yaml`, [Dónde viven los registros](where-records-live.md)). Si pasas `--enforce familia=grado` a `recommend` del asistente, se rellena ese campo.

```yaml
enforcement:
  layers: advisory     # solo registra, nunca detiene el trabajo
  naming: default      # falla si no hay anulación
  rules: block         # falla
```

Las familias que conoce el asistente son `layers`, `naming`, `rules`, `coverage`, `links` y `stages`, y también existe `boundaries` para las comprobaciones de los tres límites. Las familias que no se anotan se tratan como block: si ya había un verificador, la idea es que siga deteniendo el trabajo como hasta ahora mientras el proyecto no decida otra cosa. Las excepciones son `coverage`, `stages` y `boundaries`, que sin anotar quedan en advisory. La puerta de cobertura (la comprobación que cuenta el código modificado sin documento propietario, [Especificaciones y convergencia](specs-and-convergence.md)) cuenta todos los huecos, incluidos los que ya existían antes de adoptar el kit, así que si bloqueara desde el principio no se podría trabajar.

### Anulaciones

Para dejar pasar temporalmente un fallo de grado default, se escribe una anulación en `gate-overrides.yaml` de Tier P. Solo tiene efecto si lleva motivo (`reason`) y fecha límite (`until`); cuando vence la fecha pierde efecto y se marca como "anulación vencida".

```yaml
overrides:
- {check: enforce, key: naming, reason: limpiando la línea base, until: 2026-12-31, by: alice}
```

### Línea base

La línea base es la lista de "problemas que ya existían el día de la adopción". Los problemas dentro de la línea base no reciben grado; solo se cuentan los problemas nuevos que quedan fuera. La línea base de cobertura la escribe `kb coverage-gate --write-baseline` en `coverage-baseline.yaml` de Tier P, y la de enlaces la escribe `kb link-check --write-baseline` en `.kb/link-baseline.json` del vault. Cada vez que corriges un hueco, la línea base se reduce.

### Envolver verificadores existentes

El kit no crea verificadores de capas nuevos: usa las herramientas que ya existen para cada lenguaje (ArchUnit, dependency-cruiser, depguard y similares). `kb enforce run` envuelve ese verificador y lo ejecuta sin modificarlo, decide el código de salida según el grado y, en cada ejecución, añade una línea con el resultado a `projects/<proyecto>/measurements/violations.yaml` del vault. También registra las ejecuciones sin infracciones, así que se puede distinguir entre "se ejecutó y salió limpio" y "no se ejecutó".

El envoltorio distingue entre que el verificador haya encontrado infracciones y que el verificador esté roto. Solo cuenta como infracción cuando termina con el código de salida acordado (por defecto, 1). Si no llegó a arrancar o falló porque la configuración está rota, se trata como fallo en cualquier grado, así que advisory no tapa un verificador roto. Una ejecución que no comprobó nada tampoco se considera limpia: se trata según el grado, como una infracción. El uso detallado está en [Envolver un verificador existente](../guides/wrap-an-existing-checker.md).

### El grado solo ata a las herramientas

Lo que determina el grado es si la herramienta de comprobación detiene o no el trabajo. Las tarjetas que sigue el agente son las mismas sea cual sea el grado. Por ejemplo, aunque la comprobación de capas esté en advisory, el agente no debe introducir infracciones nuevas, y si llega a introducir alguna, debe informar de ello. advisory no significa "se puede cumplir o no", sino "la máquina todavía no lo bloquea".

## Ejemplo

Veamos cómo cambia el resultado de una misma infracción según el grado. Supón que el proyecto `shop-docs` ha puesto `layers` en advisory y no ha anotado `naming`. Envolvemos con las dos familias un verificador falso que emite infracciones y termina con código de salida 1. Miramos `echo $?` para ver el código de salida que devuelve el comando envuelto, es decir, si la CI se detendría.

```text
$ "$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family layers --count-regex '(\d+) violations' -- sh -c 'echo "2 violations: order -> payment"; exit 1'
note   enforce layers — layers 위반 (exit 1, 2건) — 기록: ~/workspace/vault/projects/shop-docs/measurements/violations.yaml
2 violations: order -> payment
$ echo $?
0

$ "$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family naming -- sh -c 'echo "1 violations"; exit 1'
BLOCK  enforce naming — naming 위반 (exit 1) — 기록: ~/workspace/vault/projects/shop-docs/measurements/violations.yaml
1 violations
$ echo $?
2
```

`layers` está en advisory, así que registró las dos infracciones y dejó pasar; `naming` no estaba anotado, así que se trató como block y se bloqueó. (Algunos mensajes de la herramienta siguen en coreano: "위반" significa infracción y "기록" significa registrado en.) Las dos ejecuciones quedaron registradas, de modo que unas semanas después puedes mirar las cifras con `kb enforce show` y `tools/doctor.py` y decidir si subes el grado ([Ascender de grado](../guides/promote-a-grade.md)).

Los comandos del kit de esta página se escriben `"$STRATA_PYTHON" "$STRATA_KIT/…"`. Una sesión de Claude Code con el plugin define ambos; fuera de una sesión, `sh <plugin>/hooks/run.sh where` los muestra ([Instalación](../getting-started/01-install.md)).

## Malentendidos frecuentes

- **"Una anulación es una forma de permitir una infracción para siempre."** Una anulación tiene que tener fecha límite, y cuando vence vuelve a fallar. Si algo debe permitirse durante mucho tiempo, no se usa una anulación: se cambia la regla mediante una decisión.
- **"Si el verificador falla, es que hay infracciones."** Solo cuenta como infracción cuando coinciden el código de salida acordado y el patrón de salida. Cualquier otro fallo se registra aparte como error del verificador.
- **"Para que las reglas se cumplan hay que activarlas en block desde el principio."** Si bloqueas sin conocer las cifras, es fácil acabar desactivando la comprobación. A un equipo nuevo se le recomienda empezar con todas las comprobaciones en advisory y, tras ver las cifras, subir de escalón en escalón.

## Páginas relacionadas

Lo que exige una tarjeta está en [Tarjetas y reglas base](cards-and-constitution.md), y las reglas de capas que reciben grado están en [Capas y nombres](layers-and-naming.md). Para probarlo tú mismo, sigue en orden las guías de abajo.

- [Envolver un verificador existente](../guides/wrap-an-existing-checker.md) — añadir grado y registro al verificador que ya usas
- [Ascender de grado](../guides/promote-a-grade.md) — pasar de advisory a default y a block a partir de los registros acumulados
