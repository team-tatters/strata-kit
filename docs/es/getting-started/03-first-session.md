---
title: Primera sesión
status: ready   # draft | ready — solo se publican las páginas ready
translated_from: 0f85efaa472b
---

# Primera sesión

## Resumen

Esta página es para quien ha terminado [Crear la guía de tu primer proyecto](02-first-project.md) y va a trabajar con un agente por primera vez. Si la sigues hasta el final, habrás recorrido tú mismo una vuelta completa: abrir una sesión y cerrarla.

Cuando abres una sesión en un proyecto con guía, al principio aparece una [cabecera](../glossary.md) con el proyecto, las tarjetas must que hay que respetar y la siguiente acción. Si dices con palabras normales lo que quieres hacer, la [skill de entrada](../glossary.md) lo envía a la skill que se encarga de ese trabajo. Esta página recorre todo el camino: leer la cabecera, encargar un trabajo, registrar una decisión, cerrar la sesión con un traspaso y ver cómo la siguiente sesión continúa desde ese punto.

## Qué necesitas

- Un proyecto en el que hayas terminado [Crear la guía de tu primer proyecto](02-first-project.md)
- Claude Code y el plugin de strata-kit

El ejemplo es el proyecto `shop-docs`, que escribe documentos de ayuda sobre pedidos, pagos y reembolsos.

Los comandos del kit de esta página se escriben `"$STRATA_PYTHON" "$STRATA_KIT/…"`. Una sesión de Claude Code con el plugin define ambos; fuera de una sesión, `sh <plugin>/hooks/run.sh where` los muestra ([Instalación](01-install.md)).

## Pasos

### 1. Leer la cabecera

Abre Claude Code en la carpeta del proyecto. El hook de inicio de sesión muestra una cabecera como esta (la lista de tarjetas y algunas líneas están abreviadas). Aquí está todo lo que esta sesión tiene que respetar y desde dónde tiene que continuar, así que léela una vez antes de encargar trabajo.

```text
strata · project shop-docs · profile core.generic · domain personal · locale es
must cards (12): rec.process.confirm-before-state-change, rec.decision.record-immediately, … · adopted: rec.kb.covers-owner, rec.kb.session-records-in-vault · conditional: rec.kb.generated-views, rec.kb.link-currency
waived should cards: none
restart signal: past about 400K tokens (limit 600K), or two failures on one hypothesis → wrap up, hand off, new session (rec.session.split-at-task-boundary)
core revision: <hash> · adapter revision: <hash> (kit now: <hash>)
next action: (no active task file — read-only, or a state-changing session that has not written one)
resume: no handoff at ~/workspace/vault/projects/shop-docs/sessions/latest.md and no active file — before asking, look in this repository: NOTES/HANDOFF/TODO-like files, git log -10, git branch
```

| Línea | Cómo leerla |
|---|---|
| Primera línea | El id del proyecto, el perfil, si es de trabajo o personal, y el idioma de la sesión |
| `must cards` | Las tarjetas que esta sesión no puede incumplir. Detrás se indican aparte las adoptables (`adopted`) y las condicionales (`conditional`) |
| `waived should cards` | Las tarjetas should desactivadas, con su motivo |
| `restart signal` | Cuando llega esta señal, recoges, haces el traspaso y abres una sesión nueva |
| `core revision` | La revisión del kit con la que se creó la guía y la revisión actual del kit. Si no coinciden, toca volver a crear la guía |
| `next action` | La siguiente acción, leída del archivo de tarea en curso |
| `resume` o `latest handoff` | El último traspaso. Como es la primera sesión, todavía no hay ninguno |

La cabecera existe para que el agente y tú partáis de los mismos hechos. Por la misma razón, en su primera respuesta el agente repite la cabecera y declara el modo de trabajo de esta sesión (si solo va a leer, si es un cambio que termina en esta sesión o si es un trabajo que abarca varias sesiones).

### 2. Encargar trabajo con palabras

No hace falta memorizar los nombres de las skills. Di lo que quieres hacer.

```text
> Añadamos una sección sobre reembolsos parciales a la guía de reembolsos
```

La skill de entrada `using-strata` busca en la tabla de enrutamiento la skill que corresponde, avisa con "using <skill> because <motivo>" y sigue el procedimiento de esa skill. Antes de modificar archivos o hacer commit, te muestra qué va a cambiar y por qué, y cómo deshacerlo, y espera tu confirmación. Es una de las reglas base.

### 3. Registrar una decisión

Mientras trabajas surgen elecciones que condicionan el trabajo futuro. Si se quedan solo en la conversación, el agente de la siguiente sesión las pasará por alto, así que regístralas en el momento en que se toman.

```text
> Calculemos los reembolsos parciales por línea de pedido. La pasarela de pago solo permite cancelar por línea, y repartir por proporción del importe genera diferencias de redondeo que no cuadran con la liquidación
```

Frases como "hagámoslo así" van a `strata.decision`. El agente resume la decisión, el motivo y las alternativas que se consideraron y se descartaron, te pide confirmación y luego ejecuta el comando de registro de decisiones.

```sh
"$STRATA_PYTHON" "$STRATA_KIT/kb" decision add --slug refund-partial --topic "cálculo de reembolsos" \
    --decision "Los reembolsos parciales se calculan por línea de pedido" \
    --reason "La pasarela de pago solo permite cancelar por línea" \
    --alternative "Repartir por proporción del importe: las diferencias de redondeo no cuadran con la liquidación"
```

El motivo dicho en la conversación va en `--reason`, y la alternativa descartada con su motivo, en `--alternative`. Cada decisión queda en un archivo propio en `.strata/decisions/`, y la lista de decisiones y las notas de decisión del vault se regeneran automáticamente a partir de esos registros. Los detalles están en [Registrar una decisión](../guides/record-a-decision.md).

### 4. Cerrar con un traspaso

Cuando llegue el momento de parar, dilo así. El agente de la siguiente sesión no recordará esta conversación, así que lo que necesita para continuar se deja ahora en un archivo.

```text
> traspaso
```

`strata.handoff` crea y rellena un archivo de traspaso en `projects/shop-docs/sessions/` del vault. Incluye el trabajo terminado y su evidencia, el trabajo en curso, las decisiones de esta sesión, el razonamiento seguido y las advertencias que la siguiente sesión debe conocer. Para cada trabajo sin terminar escribe también qué lo bloquea y qué lo desbloquea.

```yaml
in_progress:
  - description: "Redactar la sección de reembolsos parciales de la guía de reembolsos"
    blocker: "La regla de reembolso de los gastos de envío aún no está decidida"
    unblocked_by: "Cuando alice, responsable de pagos, confirme la regla"
```

Antes de cerrar, la skill ejecuta la puerta de cobertura (una comprobación de que el código modificado tiene una especificación que se encarga de él) y la comprobación de enlaces, y escribe los resultados en el traspaso. `sessions/latest.md` pasa a apuntar al traspaso que se acaba de escribir. Por último, la skill rellena el `next_session` de la cabecera del traspaso con el nombre del archivo de la siguiente sesión o con `none`; no lo cierra dejándolo vacío.

Los registros de decisión están en `.strata/decisions/` del repositorio del proyecto, así que el traspaso avisa si hay registros de decisión aún sin commitear. El vault se sincroniza al cerrar la sesión, pero el repositorio del proyecto no, así que commitea los registros de decisión para que también se puedan leer desde otras máquinas.

### 5. Continuar en la siguiente sesión

Al abrir una sesión nueva, la línea `resume:` de la cabecera se convierte en una línea `latest handoff next:`. Esta línea aparece cuando el `next_session` del traspaso está relleno, y si apunta al traspaso que acabas de escribir, sabrás que el registro ha llegado a la siguiente sesión.

```text
latest handoff next: none [sessions/session-2026-12-09-refund-guide.md]
```

El agente lee ese traspaso, te muestra junto con la cabecera el trabajo que estaba en curso y lo que lo bloquea, y continúa. Aunque no recuerde la conversación anterior, parte del mismo registro y vuelve al mismo punto.

## Comprueba que funcionó

- En `.strata/decisions/` del proyecto hay un archivo de decisión, y esa decisión aparece en `"$STRATA_PYTHON" "$STRATA_KIT/kb" decision list`.
- `projects/shop-docs/sessions/latest.md` del vault apunta al traspaso de esta sesión.
- Ese traspaso aparece en la cabecera de la sesión nueva.

## Qué leer después

- [La visión general](../concepts/overview.md) — explica por qué funciona así todo lo que acabas de ver.
- [Traspaso y continuación](../guides/handoff-and-resume.md) — cada sección del traspaso y qué pasa durante la compactación del contexto.
- Si quieres seguir el mismo flujo pasando por la planificación y la especificación hasta la implementación y la verificación, mira el [tour](../tour/index.md).
