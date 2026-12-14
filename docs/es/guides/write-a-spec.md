---
title: Escribir la especificación de una funcionalidad
status: ready   # draft | ready — solo se publican las páginas ready
translated_from: 2e5e9d375632
---

# Escribir la especificación de una funcionalidad

## Resumen

Esta página es para quien ya ha decidido qué funcionalidad construir y quiere convertirla en una especificación que un
agente pueda implementar. Al terminarla sabrás ordenar la fuente de planificación, escribir criterios de aceptación con
su evidencia y, una vez terminada la implementación, dejar la especificación que es dueña del código. Por qué son tres
documentos distintos se explica en [Especificaciones y convergencia](../concepts/specs-and-convergence.md).

Una funcionalidad pasa por tres documentos. El **documento de planificación**, que ordena la fuente de planificación
llegada de fuera; la **especificación deseada**, que se escribe dentro de ese documento de planificación (objetivo,
alcance, criterios de aceptación con evidencia, restricciones, preguntas abiertas y la lista de diferencias con lo
actual); y la **especificación de la forma construida** (especificación as-built), que describe el comportamiento actual
una vez terminada la implementación. El bloque `implementation` del documento de planificación apunta a la
especificación as-built, y la especificación as-built es dueña, mediante `covers`, del código que describe. Gracias a
este enlace, cuando el código cambia, las comprobaciones encuentran qué especificación y qué planificación hay que
volver a mirar.

## Qué necesitas

- Una fuente de planificación: notas de una reunión, un ticket, un documento exportado de una herramienta de
  planificación, una nota de ideas, lo que sea.
- El espacio del proyecto dentro del vault (`$STRATA_VAULT/projects/<p>/`) y la lista de nodos de tema
  ([glosario](../glossary.md)) de ese proyecto (`_meta/toc.yaml`).
- Si existe, la ubicación del documento as-built del área que toca esta funcionalidad. Si no existe, lo escribirás en el
  último paso.

Los comandos del kit de esta página se escriben `"$STRATA_PYTHON" "$STRATA_KIT/…"`. Una sesión de Claude Code con el plugin define ambos; fuera de una sesión, `sh <plugin>/hooks/run.sh where` los muestra ([Instalación](../getting-started/01-install.md)).

## Pasos

1. **Si la fuente está en bruto, ordénala en un paquete de planificación.** Si le pides al agente «ordena esto como
   documento de planificación», se encarga la skill `strata.planning`. El resultado es una carpeta,
   `planning/<paquete>/`.

   | Lugar | Qué contiene |
   |---|---|
   | `source/` | El texto original de la fuente. No se edita |
   | `audit/facts.md` | La fuente dividida en una lista de hechos, uno por línea |
   | `audit/coverage.md` | A dónde fue cada hecho (qué regla de la versión depurada, un defecto, código, contexto, un duplicado, fuera de alcance, etc.) |
   | `*.md` directamente bajo el paquete | La versión depurada (PRD, especificación técnica). Es lo único que lee el agente |

   En la versión depurada no se usan expresiones de código como tablas, clases o rutas de API. Esos hechos se envían a
   `코드` (código) en la tabla de correspondencias. Cuando termines, ejecuta la comprobación para ver que no hay hechos
   sin destino ni hechos contados dos veces.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" planning check "$STRATA_VAULT/projects/shop-api/planning/refund-v2"
   ```

   ```text
   refund-v2: 사실 2행 · 대조표 2행
     묶음 전체에서 답하지 않은 축: 동일성, 소멸, 충돌 (참고)
     문제 없음
   ```

   Si la última línea es «문제 없음» (sin problemas), ha pasado. Los ejes de la línea del medio son aquellas de las cinco
   preguntas que una regla debe responder (identidad, tiempo, derivación, extinción, conflicto) que ningún hecho de todo
   el paquete responde; se indican solo como referencia y no hacen fallar la comprobación.

   `"$STRATA_PYTHON" "$STRATA_KIT/kb" planning impact <paquete>` escribe en `audit/impact.md` las especificaciones, el código, las
   decisiones y otras planificaciones enlazadas a los mismos nodos de tema, para mostrar si esta planificación choca con
   trabajo que ya existe. Si la fuente ya es un único documento de planificación ordenado, sáltate este paso.

2. **Escribe la especificación deseada.** Si pides «escribe los criterios de aceptación», la skill `strata.spec` lee el
   documento de planificación y los documentos as-built relacionados, y escribe en el documento de planificación lo
   siguiente.

   - El objetivo y el alcance (qué incluye y qué deja fuera)
   - Los criterios de aceptación. Para cada criterio se indica también qué lo demuestra (nombre de un test, salida de un
     comando, una pantalla). Un criterio cuya evidencia no puedes decir todavía no es un criterio.
   - Las restricciones que vienen de las tarjetas y del registro de restricciones
   - Las preguntas abiertas y quién debe responder cada una

3. **Escribe las diferencias con lo actual.** Escribe, una por línea, en qué difiere lo que quieres del comportamiento
   actual. Aunque no haya diferencias, deja la lista con «ninguna». Los criterios que solo se pueden fijar con una
   decisión de arquitectura nueva no se fijan aquí: márcalos y pásalos a [Registrar una decisión](record-a-decision.md).

4. **Rellena el bloque de revisión de implementación.** En cada documento de planificación que hayas escrito o
   modificado en esta sesión, rellena `implementation` en su frontmatter.

   ```yaml
   implementation:
     status: partial              # implemented · partial · diverged · not-implemented · superseded
     reviewed: 2026-12-07         # día de la revisión
     spec: "[[kb-shop-api-refund]]"   # especificación as-built dueña del código de esta funcionalidad
   ```

   No dejes `status` en `unreviewed`. Si todavía no hay una especificación dueña del código, no dejes `spec` vacío sin
   decir nada: añade a la lista de diferencias una línea «no hay especificación dueña de este código». La comprobación
   de cobertura sigue `spec` hacia atrás desde el código modificado para encontrar la planificación, así que una
   planificación sin `spec` es invisible para la comprobación. En la tabla `## 구현 검토` (revisión de implementación)
   del final del cuerpo, escribe para cada elemento lo que dice la planificación, lo que hace la implementación, la
   diferencia (ninguna, distinta, sin implementar) y su fundamento.

5. **Implementa.** Cuando se aprueba la especificación deseada, `strata.order` la divide en tareas y
   `strata.build-task` implementa una tarea cada vez. La evidencia escrita en los criterios de aceptación pasa a ser, tal
   cual, la evidencia de que está terminado.

6. **Escribe la especificación as-built.** Cuando termine la implementación, escribe el comportamiento actual en un
   documento de conocimiento. No escribas requisitos futuros como si ya estuvieran implementados. Este documento es un
   documento `type: specification` bajo `knowledge-base/`, y declara con `covers` la superficie de código de la que es
   fuente de verdad.

   ```yaml
   ---
   title: "Reembolso parcial"
   id: kb-shop-api-refund
   type: specification
   project: shop-api
   status: active
   nodes: ["orders.refund"]
   sources: ["[[session-2026-12-07-refund-partial]]"]
   covers:
     paths: ["src/main/kotlin/com/example/order/refund/"]
     symbols: ["RefundCalculationService"]
     endpoints: ["POST /v1/orders/{id}/refunds"]
     tables: ["refund_items"]
   created: 2026-12-07
   ---
   ```

   Las cuatro claves de `covers` son prefijos de ruta, nombres de clases y funciones, prefijos `METHOD ruta` y nombres de
   tablas. No anotes archivo por archivo, sino unidades que se mantengan estables aunque se muevan, como paquetes o
   módulos, y cada superficie tiene un único documento dueño. Un documento que solo la menciona usa `related` en lugar
   de `covers`. Cuando más adelante este código cambie, `strata.kb-update` corregirá este documento en el sitio o, si la
   forma no ha cambiado, dejará en el registro de la sesión `doc_change: none` con el motivo.

## Comprueba que funcionó

- Cada criterio de aceptación de la especificación deseada tiene su evidencia escrita, y están la lista de diferencias
  y las preguntas abiertas (con quién debe responderlas).
- El `implementation.status` del documento de planificación no es `unreviewed`, y `spec` apunta a la especificación
  as-built o la lista de diferencias tiene una línea que dice que no hay especificación dueña.
- Si usaste un paquete de planificación, `kb planning check` devuelve «문제 없음» (sin problemas).
- Al cerrar la sesión, la línea de resumen de la comprobación de cobertura (`kb coverage-gate`, que el traspaso ejecuta
  también) es «명세 없는 변경 코드 0» (0 archivos de código modificados sin especificación).

## Qué leer después

- [Especificaciones y convergencia](../concepts/specs-and-convergence.md) — por qué son tres documentos distintos y cómo
  llegan a coincidir
- [Juzgar una divergencia entre planificación e implementación](judge-a-divergence.md) — cuando la revisión de
  implementación encuentra diferencias
- [Formato de documentos](../reference/document-format.md) — todos los campos del frontmatter
