---
title: "5. De la planificación a la especificación"
sidebar: { order: 5 }
status: ready   # draft | ready — solo se publican las páginas ready
translated_from: b2572cd71648
---

# 5. De la planificación a la especificación

## Qué harás en esta lección

En la lección 4 pegaste las notas de la reunión y respondiste "de acuerdo". En esta lección sigues esas notas a lo largo de
dos pasos hasta que se convierten en una **especificación**: el documento que dice "qué debe ser cierto cuando este trabajo
esté terminado". Al terminar sabrás qué se filtra y qué queda cuando le das al agente unas notas sin depurar, y en qué
puntos eres tú quien decide.

- **Paso 1, planificación (`strata.planning`)** — dividir las notas en **un hecho por fila** y dar un destino a cada fila.
- **Paso 2, especificación (`strata.spec`)** — escribir las condiciones que deben cumplirse cuando el trabajo esté
  terminado (**criterios de aceptación**), la evidencia que comprueba cada una y la diferencia con la situación actual.

El resultado es un **paquete de planificación** en el vault: una carpeta que guarda una fuente de planificación externa
dividida en el texto original, la evidencia y los documentos depurados.

```text
projects/shop-docs/planning/refund-2026-12/
├── source/2026-12-07-refund-memo.md   원문 — 손대지 않음
├── audit/facts.md                     사실 목록
├── audit/coverage.md                  대조표: 사실마다 갈 곳
├── audit/defects.md                   빈 곳과 모순
├── audit/impact.md                    영향 (생성)
├── prd.md                             정리본: 고객이 관찰하는 규칙
└── spec.md                            바라는 명세: 인수 기준과 차이
```

Por orden: el texto original (sin tocar), la lista de hechos, la tabla de correspondencias (un destino para cada hecho),
huecos y contradicciones, el impacto (generado), el documento depurado (las reglas que observa el cliente) y la
especificación deseada (criterios de aceptación y diferencias).

Fuera del paquete cambia una cosa más. El agente añade el primer tema, `refund`, al índice de temas del proyecto,
`projects/shop-docs/_meta/toc.yaml`. El documento depurado y la especificación indican en su cabecera, con
`nodes: [refund]`, que pertenecen a este tema, y las decisiones, especificaciones y traspasos de las lecciones siguientes
también se reúnen bajo el mismo tema.

```yaml
nodes:
  refund:
    label: "환불"
    order: 1
```

(`환불` significa «reembolso».) El PRD de `prd.md` es un documento de requisitos de
producto (Product Requirements Document); aquí recoge solo las reglas que van a vivir los clientes.

## Pruébalo

La mayor parte del trabajo de esta lección la hace el agente. Tu parte es responder a sus dos preguntas. Abajo tienes ese
flujo y los comandos que comprueban, al final de cada paso, que el paquete está bien.

### 1. Dividir el original en hechos

El agente guarda las notas tal cual en `source/` y las divide línea a línea en hechos. Las seis líneas de las notas se
convierten en nueve filas de hechos (`audit/facts.md`, recortado), porque una línea que contiene dos hechos se convierte en
dos filas: fíjate en cómo la primera línea se divide en un hecho de contexto ("hay muchas consultas de que es corto") y una
regla ("ampliar el plazo").

```text
| # | 원천 위치 | 유형 | 내용 | 역할 | 축 | 하위 주제 |
|---|---|---|---|---|---|---|
| 1 | 첫째 줄 | 배경 | 환불 신청 기한이 7일이라 짧다는 문의가 많다 | 배경 | 해당 없음 | 기한 |
| 2 | 첫째 줄 | 규칙 | 환불 신청 기한을 14일 또는 30일로 늘린다(어느 쪽인지 미정) | 기획 | 시간 | 기한 |
| 3 | 둘째 줄 | 예외 | 다운로드한 디지털 상품은 환불하지 않는다 | 기획 | 소멸 | 예외 |
…
| 8 | 다섯째 줄 | 화면 | 안내 문서를 자주 묻는 질문 형식으로 다시 쓴다 | 명세 | 해당 없음 | 안내 |
| 9 | 여섯째 줄 | 데이터 | 환불 요청 기록에 사유 칸을 더하자는 의견 | 코드 | 해당 없음 | 처리 |
```

Las columnas son: fila, ubicación en la fuente, tipo, contenido, rol, eje y subtema. La columna `축` (eje) es el ángulo desde
el que se examina una regla (tiempo, extinción, etc.); los cinco ejes se explican en la tabla de "Si te atascas", más abajo.

Antes de escribir el documento depurado, el agente pregunta por el orden de los subtemas y por cómo tratar lo que las notas
dejan sin decidir.

```text
하위 주제를 다섯으로 묶었습니다: 기한 · 예외 · 돌려주는 방법 · 처리 · 안내. 이 차례로 PRD 를 써도 될까요?
메모끼리 정해지지 않은 것이 하나 있습니다 — 새 기한이 14일인지 30일인지. 결함으로 적어 두고 결정으로 정하겠습니다.
9행(사유 칸)은 테이블·컬럼 이야기라 기획에 넣지 않고 '코드' 행선지로 보냅니다.
```

En español: "He agrupado los subtemas en cinco: plazo · excepciones · forma de devolver el dinero · tramitación · página de
ayuda. ¿Puedo escribir el PRD en este orden? Hay una cosa que las notas no dejan decidida: si el nuevo plazo es de 14 o de
30 días. La anotaré como defecto y la resolveremos con una decisión. La fila 9 (el campo de motivo) habla de tablas y
columnas, así que no la meto en la planificación y la envío al destino 'código'."

Respondes:

```text
> Escríbelo en ese orden. El plazo lo decido dentro de un rato.
```

### 2. Dar destinos y comprobar

En `audit/coverage.md`, el agente da a cada una de las nueve filas un destino: un número de regla del PRD (`prd R1` a `R7`),
`배경` (contexto) o `코드` (código). Después de escribir el PRD, comprueba el paquete. Cada uno de los tres comandos mira una
cosa distinta:

- `planning check` — si cada hecho tiene exactamente un destino, y si se han colado nombres de implementación en los
  documentos depurados
- `planning impact` — qué especificaciones, código y decisiones existentes toca esta planificación
- `skills next` — las skills que puedes elegir después del paso actual

```sh
$ cd "$STRATA_VAULT"
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" planning check projects/shop-docs/planning/refund-2026-12
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" planning impact projects/shop-docs/planning/refund-2026-12
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" skills next strata.planning
```

### 3. Escribir la especificación

Cuando eliges `strata.spec` entre los candidatos, el agente escribe `spec.md`: el objetivo, el alcance (qué entra y qué
no), los criterios de aceptación con la evidencia de cada uno, las restricciones, las preguntas abiertas con la persona que
debe responderlas y la diferencia con la situación actual. Cuando termina, vuelve a ejecutar el mismo `planning check`.

## Qué deberías ver

`planning check` dice "문제 없음" (sin problemas) cuando ninguna fila se queda sin destino y ninguna se cuenta dos veces. La
línea "답하지 않은 축" (ejes sin responder) es solo de referencia y no cuenta como problema.

```text
refund-2026-12: 사실 9행 · 대조표 9행
  묶음 전체에서 답하지 않은 축: 동일성, 충돌 (참고)
  문제 없음
```

`planning impact` cuenta las especificaciones, el código y las decisiones que toca esta planificación. `주제 노드 1` (nodo temático 1)
es el `refund` que se añadió a `toc.yaml`. Aparte de eso, es un tema nuevo en el que todavía no hay nada, así que todo
está a 0. Si la planificación modificara una funcionalidad existente, aquí
aparecerían las especificaciones y el código que habría que tocar.

```text
씀: projects/shop-docs/planning/refund-2026-12/audit/impact.md
주제 노드 1 · 명세 0 · 맡은 코드 0 · 기대는 코드 0(깊이 1) · 시험 0 · 현행 결정 0 · 같은 노드의 다른 기획 0
```

(Ha escrito `audit/impact.md` e informa: 1 nodo de tema, 0 especificaciones, 0 código propio, 0 código del que se depende,
0 pruebas, 0 decisiones vigentes, 0 planificaciones distintas en el mismo nodo).

`skills next` solo muestra los candidatos y el motivo de cada uno; no elige. Eliges tú.

```text
strata.planning 다음 후보 (고르는 것은 사용자, 안건마다 자리를 바꿔 고를 수 있다)
  1. strata.spec — 정리본 검사가 끝났다 — 인수 기준과 차이 목록을 쓴다 [planning: decides]
  2. strata.decision — 사실 목록에서 올린 질문의 답이 앞으로의 일을 묶는 제약이 됐다 [architecture: decides]
  3. strata.review — 누가 그 위에 쌓기 전에 새 컨텍스트에서 묶음을 검사한다
  4. 아무것도 안 함 — 지금은 여기서 멈춘다
```

(Candidatos después de strata.planning; elige el usuario, y en cada asunto se puede cambiar el orden: 1. strata.spec — los
documentos depurados han pasado la comprobación; escribir los criterios de aceptación y la lista de diferencias.
2. strata.decision — la respuesta a una pregunta surgida de la lista de hechos se ha convertido en una restricción para el
trabajo futuro. 3. strata.review — comprobar el paquete en un contexto nuevo antes de que alguien construya encima. 4. No
hacer nada — parar aquí por ahora).

La comprobación posterior a escribir la especificación detectó al principio una línea, porque la columna de evidencia de
un criterio de aceptación nombraba directamente el script de comprobación. Se reproduce tal cual porque muestra cómo
detecta esto la comprobación en la práctica.

```text
refund-2026-12: 사실 9행 · 대조표 9행
  묶음 전체에서 답하지 않은 축: 동일성, 충돌 (참고)
  코드 표현 spec.md:31 [테이블·컬럼·스키마] | AC1 | 문서에 질문 제목(`## Q.`)이 다섯 개 이상 있다 | `python3 tests/check_refund_doc.py` 통과 |
```

(`코드 표현` significa "expresión de código": la línea 31 de `spec.md` nombra un detalle de implementación).

El agente cambió la evidencia a "pasa la comprobación de la página de ayuda (cómo se construye lo decide la orden)", volvió
a ejecutar la comprobación y obtuvo "sin problemas". La especificación terminada queda así (`spec.md`, recortado). Fíjate en
que cada criterio de aceptación lleva la regla del PRD de la que procede (R1, etc.).

```text
## 인수 기준
| AC1 | 문서에 질문 제목(`## Q.`)이 다섯 개 이상 있다 | 안내 문서 검사(만드는 법은 오더가 정함) 통과 |
| AC2 | 기한 질문의 답에 결정된 일수가 적혀 있다(R1)   | 같은 검사 |
| AC3 | 다운로드 전후의 디지털 상품을 구분해 답한다(R2·R3) | 같은 검사 |
| AC4 | 카드는 결제 취소, 계좌이체는 계좌 입금이라고 답한다(R4·R5) | 같은 검사 |
| AC5 | 처리 기간이 영업일 3일이라고 답한다(R6)        | 같은 검사 |

## 미결 질문
| 새 환불 기한은 14일인가 30일인가 | alice |

## 바라는 형상과 지금의 차이
- docs/refund.md 는 제목 한 줄뿐이다 — 질문과 답이 하나도 없다.
- 문서 내용을 확인하는 검사가 없다.
- docs/refund.md 를 맡은 명세 없음.
```

En español — criterios de aceptación: AC1, la página tiene al menos cinco títulos de pregunta (`## Q.`), con la evidencia
"pasa la comprobación de la página de ayuda"; AC2, la respuesta a la pregunta del plazo indica el número de días decidido
(R1); AC3, responde por separado sobre los productos digitales antes y después de la descarga (R2, R3); AC4, dice que las
tarjetas se devuelven anulando el pago y las transferencias ingresando en la cuenta (R4, R5); AC5, dice que la tramitación
tarda 3 días hábiles (R6); de AC2 a AC5 usan la misma comprobación. Pregunta abierta: ¿el nuevo plazo de reembolso es de 14
o de 30 días? — alice. Diferencias con la forma deseada: `docs/refund.md` solo tiene una línea de título, sin ninguna
pregunta ni respuesta; no hay ninguna comprobación del contenido de la página; ninguna especificación es propietaria de
`docs/refund.md`.

Comprobación: ha funcionado si `planning check` dice "sin problemas", todos los criterios de aceptación de la
especificación tienen rellena la evidencia y cada pregunta abierta indica quién debe responderla.

## Qué ha pasado

- **La planificación es un paso de filtrado.** Unas notas de reunión mezclan lo que se decidió, lo que no y comentarios
  sobre la implementación. Si las resumes tal cual, no se ve qué se descartó. La lista de hechos conserva incluso lo
  descartado, fila a fila, con un destino. El comentario sobre el campo de motivo no se borra, sino que va a una fila
  `코드` (código), y el plazo sin decidir va a `audit/defects.md` como defecto.
- **Los documentos depurados no usan nombres de implementación.** El PRD y la especificación contienen solo reglas que una
  persona puede observar. Si aparecen nombres de tablas, columnas o archivos de script, la comprobación los detecta como
  "expresión de código". Cómo implementarlo se decide en el paso siguiente, la orden (lección 7).
- **El orden y el tratamiento de los defectos los decide una persona.** Por eso el agente preguntó por el orden de los
  subtemas antes de escribir el documento depurado.
- **La especificación recoge la forma deseada junto con la diferencia respecto a la situación actual.** Con una lista de
  diferencias, más adelante puedes comprobar "¿está terminado?" contra esa lista. Su última línea, "ninguna especificación
  es propietaria de `docs/refund.md`", es importante. En strata-kit, cada fragmento de código o documento que cambia debe
  tener una **especificación propietaria**, y una especificación declara las rutas que le pertenecen en el campo `covers`
  de su frontmatter. Por ahora, el hecho de que no exista esa especificación se anota como diferencia; en la lección 8, la
  puerta de cobertura (la comprobación de que cada archivo modificado tiene una especificación propietaria) detecta ese
  hueco y lo rellena.
- El bloque `implementation` (`status`, `reviewed`, `spec`) del frontmatter de la especificación registra hasta qué punto
  se ha implementado la planificación. Por ahora es `not-implemented`; cuando el trabajo esté hecho, se cambia para que
  apunte a la especificación propietaria.

Cómo se encuentran la especificación deseada y la especificación as-built se explica en
[Especificaciones y convergencia](../../concepts/specs-and-convergence.md), y el procedimiento para hacer lo mismo fuera del
tour está en [Escribir la especificación de una funcionalidad](../../guides/write-a-spec.md).

## Si te atascas

| Lo que ves | Qué hacer |
|---|---|
| `코드 표현 … [테이블·컬럼·스키마]` | Se ha colado un nombre de implementación en un documento depurado (PRD o especificación). Reescríbelo con palabras que una persona pueda observar, y envía el material de implementación a una fila `코드` de la tabla de correspondencias. En el original y en `audit/` se puede escribir cualquier cosa |
| Una fila sin destino, o una fila contada dos veces | Da a esa fila de la tabla de correspondencias exactamente un destino |
| `답하지 않은 축` (ejes sin responder) | Es de referencia. Es una señal para pensar, en cada regla, cómo se reconoce que algo es lo mismo (identidad), cuándo se aplica (tiempo), de qué se deriva (derivación), cuándo deja de existir (extinción) y qué pasa cuando choca con otra regla (conflicto) |
| `planning impact` da `주제 노드 0` y en `impact.md` aparece `refund — toc.yaml 에 없는 노드` (nodo que no está en `toc.yaml`) | No añadiste el tema a `_meta/toc.yaml`. Añade la entrada `refund` de arriba y vuelve a ejecutarlo |
| El agente escribe el documento depurado sin preguntar por el orden | Dile "enséñame primero el árbol". El documento depurado se escribe después de que una persona haya confirmado el orden de los subtemas |

La skill pide una comprobación más del paquete (`strata.review`) en un contexto nuevo, distinto de la sesión que lo
escribió. En este tour, esa comprobación queda como punto en curso en el traspaso de la lección 9, y la nueva sesión de la
lección 10 la retoma.

## Siguiente lección

[6. Registrar una decisión](06-decision.md) — responde a la pregunta abierta "¿14 o 30 días?" y guarda la respuesta como
registro de decisión.
