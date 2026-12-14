---
title: "10. Continuar en la sesión siguiente"
sidebar: { order: 10 }
status: ready   # draft | ready — solo se publican las páginas ready
translated_from: 9fcea7e51437
---

# 10. Continuar en la sesión siguiente

## Qué harás en esta lección

En la lección 9 cerraste la sesión con un traspaso. En esta lección abres una sesión nueva al día siguiente. El agente no
recuerda nada de la conversación de ayer, pero vuelve a empezar donde lo dejaste solo con la **[cabecera](../../glossary.md)**
que aparece al iniciar la sesión y el traspaso de ayer.

Continuar tiene dos casos. Uno es enlazar una sesión con otra, como aquí. El otro es no perder lo que estabas haciendo
dentro de una misma sesión cuando la aplicación resume una conversación larga, la **[compactación](../../glossary.md)**.
Al terminar la lección sabrás qué lee el agente para volver en cada caso, y con esta lección termina el curso común.

## Pruébalo

```sh
$ cd ~/workspace/shop-docs
$ claude
```

```text
> Sigamos donde lo dejamos
```

El agente lee la cabecera, abre el traspaso al que apunta `latest.md`, revisa los puntos en curso y escribe un **archivo
activo** nuevo para esta sesión. El archivo activo es un archivo de estado exclusivo de esta máquina que anota qué está
haciendo ahora una sesión (`.strata/local/active/`).

Si Claude Code compacta la conversación a mitad de sesión, justo antes un hook del plugin (un comando que la aplicación
ejecuta automáticamente en un momento determinado) deja una instantánea, y la cabecera que vuelve a aparecer tras la
compactación apunta al archivo activo de esta sesión. El comando al que llama el hook es
`"$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" pre-compact`. No hace falta que lo ejecutes tú.

## Qué deberías ver

### La cabecera de la sesión nueva

Comparada con la cabecera que viste por primera vez en la lección 4, aquí solo se copian las líneas que cambiaron
(abreviado). Fíjate en la última línea.

```text
strata · project shop-docs · profile core.generic · domain personal · locale ko
…
next action: 환불 정책 개정 메모를 기획 묶음으로 나눈다 (strata.planning) [active/session-2026-12-07-refund-policy.yaml] · mode multi-session
machine: <machine> (registered) — records and pending items carry this alias
latest handoff next: 기획 묶음 refund-2026-12 를 strata.review 로 새 컨텍스트에서 검사하고, 사유 칸 건을 alice 에게 묻는다 [sessions/session-2026-12-07-refund-policy.md]
```

- La línea `resume: no handoff …` de la lección 4 se ha convertido en **`latest handoff next:`**. Aparece tal cual el
  `next_session` que anotaste al cerrar en la lección 9.
- Como esta sesión todavía no tiene archivo activo, `next action` muestra el archivo activo más reciente (el de la sesión
  de ayer) junto con su nombre. Sigue ahí el siguiente paso que anotó al principio la sesión de ayer, así que está desfasado.
  Cerrar el traspaso no cambia el archivo activo, así que entre sesiones el punto desde el que continuar se lee en
  `latest handoff next`, no en `next action`. Cuando escribas el archivo activo de esta sesión, `next action` también
  pasará al trabajo de hoy.

### La primera respuesta del agente (abreviada)

El agente retoma tal cual los dos puntos en curso de ayer y separa lo que puede hacer ahora de lo que espera la respuesta
de una persona: la revisión del paquete de planificación en un contexto nuevo se puede hacer ya, porque esta sesión es
ese contexto nuevo; la propuesta del campo de motivo espera a alice. Después pregunta si debe crear el archivo de estado
de esta sesión y empezar.

```text
strata · shop-docs · core.generic · personal — 핸드오프 session-2026-12-07-refund-policy 에서 이어 갑니다.
진행 중 두 항목:
  1. 기획 묶음 refund-2026-12 를 새 컨텍스트에서 검사 — 이 세션이 그 새 컨텍스트입니다. 지금 할 수 있습니다.
  2. 사유 칸 의견 — alice 가 주문 서비스 쪽으로 넘길지 정해야 풀립니다. 정하셨나요?
작업 모드: 단일 세션. 경로: strata.review (묶음 검사만 요청)
이 세션의 상태 파일 .strata/local/active/session-2026-12-08-refund-review.yaml 을 만들고 시작할까요?
```

Cuando das tu conformidad, el agente escribe el archivo activo. En `resumed_from` queda anotado como origen el traspaso
de ayer, y en `harness_session_id` va el ID que identifica esta sesión.

```yaml
harness_session_id: "<session-id>"
session:
  date: "2026-12-08"
  mode: "single-session"
  declared_scope: "기획 묶음 refund-2026-12 를 새 컨텍스트에서 검사"
  resumed_from: "sessions/session-2026-12-07-refund-policy.md"
next_action: "기획 묶음 refund-2026-12 를 strata.review 로 검사한다"
```

### La instantánea antes de la compactación

Si hay una compactación a mitad de sesión, el hook deja líneas como estas (en español: «instantánea de compactación
guardada»; al restaurar, consulta el archivo activo).

```text
📸 Strata: Compaction 스냅샷 저장 — <시각>
   복원 시 .strata/local/active/session-2026-12-08-refund-review.yaml 참조
```

En la instantánea (`.strata/local/last-compaction.yaml`) se anotan los archivos que el agente volverá a leer tras la
compactación y en qué orden.

```yaml
compaction:
  occurred_at: "<시각>"
  warning: |
    Compaction이 발생했습니다.
    대화 내역이 요약되었을 수 있습니다.
    다음 파일을 참조하여 컨텍스트를 복원하세요:
    - .strata/local/active/session-2026-12-08-refund-review.yaml
    - .strata/local/session-plan.yaml
    - ~/workspace/shop-docs/.strata/decisions.yaml

recovery_steps:
  - ".strata/local/active/session-2026-12-08-refund-review.yaml 에서 현재 진행 중인 태스크 확인"
  - "session-plan.yaml 에서 세션 실행 계획 확인"
  - "decisions.yaml 에서 이번 세션의 결정 사항 확인"
  - "필요한 참조 파일만 최소한으로 다시 로드"
```

Tras la compactación, la cabecera elige solo el archivo activo **de esta sesión**. El archivo de ayer solo se cuenta,
como `1 other`.

```text
next action: 기획 묶음 refund-2026-12 를 strata.review 로 검사한다 [active/session-2026-12-08-refund-review.yaml, 1 other] · mode single-session
latest handoff next: 기획 묶음 refund-2026-12 를 strata.review 로 새 컨텍스트에서 검사하고, 사유 칸 건을 alice 에게 묻는다 [sessions/session-2026-12-07-refund-policy.md]
```

Si se compacta otra sesión que no escribió archivo activo, no toma prestado el archivo activo de otra; solo dice que no
tiene uno propio.

```text
next action: (no active file for this session, 2 other session file(s) not used)
```

Comprobación: está hecho si la primera respuesta de la sesión nueva retoma tal cual los puntos en curso del traspaso y,
tras la compactación, el `next action` de la cabecera apunta al archivo activo de esta sesión.

## Qué ha pasado

- **La memoria está en los archivos, no en la conversación.** Lo establece la tarjeta must `rec.session.state-in-files`.
  Lo que leyó el agente en esta lección (la cabecera, `latest.md`, la orden, el registro de decisión, la especificación)
  se dejó en archivos en las lecciones 1 a 9. Por eso, aunque lo abra otro agente u otra máquina, empieza en el mismo
  punto.
- **Continuar tiene dos formas.** Entre sesiones se encarga el traspaso (`latest handoff next`); de la compactación
  dentro de una sesión se encargan el archivo activo y la instantánea. El archivo activo reconoce su propia sesión por
  `harness_session_id`, así que aunque haya varias sesiones a la vez en el mismo repositorio, ninguna continúa el trabajo
  de otra tras la compactación.
- **Cuando no hay traspaso.** La cabecera dice en la línea `resume:` dónde buscó y sugiere mirar los archivos de notas del
  repositorio y `git log` antes de preguntar a una persona (lección 4).
- **Para ver un tema de un vistazo, abre su página de nodo.** Al construir el índice, en `projects/shop-docs/nodes/refund.md`
  del vault se reúnen en una sola página la especificación, las decisiones, la planificación y el historial de trabajo del
  tema `refund` (secciones 최종형상 forma final, 결정 decisiones, 작업이력 historial de trabajo). Es una página generada,
  así que solo se lee.

  ```text
  ## 최종형상
  - **[[refund-guide]]** (specification, active, updated 2026-12-07) — paths 2
  ## 결정
  - **[[DEC-2026-12-07-01]] (현행)** 2026-12-07 — 환불 신청 기한
  ## 작업이력
  - 2026-12-07 [[session-2026-12-07-refund-policy]] — doc_change 선언 없음
  ```

## Si te atascas

| Lo que ves | Qué hacer |
|---|---|
| No aparece la línea `latest handoff next:` | Mira si `STRATA_VAULT` está definido y si existe `sessions/latest.md`. Si el `next_session` del traspaso está vacío, la línea no aparece |
| `next action` apunta al trabajo de ayer | Es porque esta sesión todavía no tiene archivo activo. El agente lo escribe antes de empezar cualquier trabajo que cambie archivos |
| `no active file for this session` tras la compactación | El archivo activo de esta sesión no tiene `harness_session_id`, o tiene otro distinto. Haz que el agente anote el ID de sesión del harness |
| `latest handoff pending for other machines: …` | Son puntos pendientes del traspaso de ayer que solo se desbloquean en otras máquinas. No son trabajo de esta máquina |

## Siguiente lección

Aquí termina el curso común. Has dado una vuelta completa: instalación, planificación, especificación, decisión,
implementación, verificación, traspaso y sesión siguiente.

- Para pasar a un proyecto con código, ve al [curso web](../web/01-profile.md) (Next.js) o al
  [curso de API](../api/01-profile.md) (Kotlin y Spring). Los dos dan por hecho que terminaste este curso y solo tratan lo
  que cambia según el stack, como elegir un perfil o comprobar las capas.
- Para aplicarlo directamente a tu proyecto, empieza por [Llevar strata-kit a un proyecto](../../guides/set-up-a-project.md).
  Cada cosa que probaste en este curso se explica con más detalle en guías prácticas como
  [Registrar una decisión](../../guides/record-a-decision.md) y [Traspaso y continuación](../../guides/handoff-and-resume.md).
- Si te preguntas por qué está hecho así, empieza por [La visión general](../../concepts/overview.md).
