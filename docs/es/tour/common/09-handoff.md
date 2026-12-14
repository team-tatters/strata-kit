---
title: "9. Traspaso"
sidebar: { order: 9 }
status: ready   # draft | ready — solo se publican las páginas ready
translated_from: a5244e4aacdb
---

# 9. Traspaso

## Qué harás en esta lección

En la lección 8 se confirmó con evidencia lo que hiciste hoy. Ahora cierras la sesión. Si dices "handoff", la skill
`strata.handoff` escribe un **[traspaso](../../glossary.md)** en el vault. El traspaso es el registro que se deja para
que la sesión siguiente pueda continuar **sin esta conversación**, y contiene cuatro cosas.

- Qué se terminó y cuál es la evidencia
- Qué queda, por qué está bloqueado y qué lo desbloquea
- Qué decisiones se tomaron
- A qué debe prestar atención la siguiente persona

Por último, hace que `sessions/latest.md` apunte a este registro, para que la sesión siguiente sepa enseguida por dónde
empezar a leer. Al terminar la lección podrás comprobar por tu cuenta si cerraste bien una sesión.

## Pruébalo

```text
> handoff
```

Primero el agente crea el esqueleto del traspaso. Este comando crea un archivo con secciones vacías y, a la vez,
comprueba de nuevo si el registro de decisión de la lección 6 tiene commit, vuelve a ejecutar la puerta de cobertura de
la lección 8 y rellena de antemano en la cabecera del archivo los nodos de tema que encontró la puerta.

```sh
$ cd ~/workspace/shop-docs
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" handoff refund-policy "환불 정책 개정 — 기획·명세·결정·안내 문서"
```

El agente rellena las secciones, cambia el `status` de la orden de la lección 7 a `done` y cierra la sesión anotando lo
que debe hacer la sesión siguiente (`--next`) y el motivo.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" ledger close "$STRATA_VAULT/projects/shop-docs/sessions/session-2026-12-07-refund-policy.md" \
    --next "기획 묶음 refund-2026-12 를 strata.review 로 새 컨텍스트에서 검사하고, 사유 칸 건을 alice 에게 묻는다" \
    --reason "진행 중 두 항목이 남음"
```

## Qué deberías ver

### El esqueleto

Esta es la salida del comando del esqueleto. De arriba abajo aparecen: la comprobación de commits de los registros de
decisión, la puerta de cobertura, la creación del archivo de traspaso («핸드오프 생성»), la comprobación de enlaces y el
commit del vault. Está bien si al final sale `✅ 핸드오프 준비 완료` (traspaso listo). El `새 위반 0건` (0 infracciones
nuevas) de la comprobación de enlaces significa que esta sesión no ha roto ningún enlace nuevo.

```text
clean — ~/workspace/shop-docs/.strata/decisions 미커밋 레코드 없음
커버리지 게이트 — shop-docs (since 2026-12-07)
  명세 없는 변경 코드 0 · 후보 0
  변경 파일 21 · 소유 명세 1 · 미소유 소스 0 · 유도 노드 1
  소유: [[refund-guide]] refund — 갱신됨 (updated 2026-12-07)
  WARN[advisory]: nodes 누락: refund — 세션 frontmatter nodes 에 추가
📝 핸드오프 생성: ~/workspace/vault/projects/shop-docs/sessions/session-2026-12-07-refund-policy.md
핸드오프는 vault(Tier V)에 작성됩니다 — 프로젝트 repo 커밋 불필요.
Builder가 내용을 채운 뒤 vault 동기화가 실행됩니다.
링크 검사: 전체 위반 1건 (broken 1) · 참고(생성 문서·원문 불변 문서·대체 문서 참조) 1건 · 기준선 0건 · 새 위반 0건 · 고쳐짐 0건
vault commit: session shop-docs 2026-12-07: 환불 정책 개정 — 기획·명세·결정·안내 문서 ( 13 files changed, 395 insertions(+), 2 deletions(-))
vault-git 경고: push 실패 (오프라인?) — 다음 동기화 때 재시도됨
✅ 핸드오프 준비 완료
```

### El traspaso rellenado (abreviado)

Este es el traspaso que rellenó el agente. Fíjate sobre todo en la sección `## 진행 중` (en curso). Cada tarea pendiente
lleva emparejados el motivo por el que está bloqueada (`blocker`) y la condición que la desbloqueará (`unblocked_by`).
Las demás secciones son 완료 (completado), 결정 사항 (decisiones tomadas), 판단 과정 (proceso de juicio) y 주의 사항
(advertencias).

```markdown
---
title: "session 2026-12-07 refund-policy"
type: session
project: shop-docs
machine: <machine>
created: 2026-12-07
topic: "환불 정책 개정 — 기획·명세·결정·안내 문서"
nodes: ["refund"]
orders: ["[[projects/shop-docs/tasks/2026.12.07/01-refund-faq/_order]]"]
kb_updates: ["[[refund-guide]]", "constraint-registry CON-shop-docs-001"]
next_session: "기획 묶음 refund-2026-12 를 strata.review 로 새 컨텍스트에서 검사하고, 사유 칸 건을 alice 에게 묻는다"
---

> 커버리지: 명세 없는 변경 코드 0 · 후보 0

## 완료
completed:
  - description: "오더 2026.12.07-01 task-01·02 — 안내 문서 검사와 자주 묻는 질문 형식의 안내 문서"
    files_created: ["tests/check_refund_doc.py"]
    files_modified: ["docs/refund.md"]
    tests_passed: true
    evidence: ".strata/local/verify/session-2026-12-07-refund-policy.yaml — passed · fresh"
  # … elementos del paquete de planificación y de la especificación propietaria

## 진행 중
in_progress:
  - description: "기획 묶음 refund-2026-12 를 새 컨텍스트에서 검사 (strata.review)"
    blocker: "묶음을 쓴 이 세션은 자기 글을 검사할 수 없다"
    unblocked_by: "새 세션이 묶음을 읽고 kb planning check 와 리뷰를 돌림"
  - description: "환불 요청에 사유 칸을 더하자는 의견 (대조표 9행, 코드 행선지)"
    blocker: "안내 문서 저장소 밖(주문 서비스)의 일이라 이 프로젝트에서 할 수 없다"
    unblocked_by: "alice 가 주문 서비스 쪽 기획으로 넘길지 정함"

## 결정 사항
decisions_made:
  - "DEC-2026-12-07-01"

## 판단 과정
judgement:
  - asked: "새 환불 기한은 14일인가 30일인가"
    answered: "alice — 14일. 문의 대부분이 8~14일에 몰렸고 30일은 다운로드 확인이 어려움"
  - reversed: "안내 문서에 '어디서 신청하나요' 질문을 넣었다가 뺌"
    why: "PRD 에 없는 내용이라 명세 밖의 추가였다"

## 주의 사항
warnings:
  - "기한을 바꾸려면 DEC-2026-12-07-01 을 먼저 대체한다 (CON-shop-docs-001). 문서와 검사를 같이 고친다"
```

En el archivo real, el contenido de cada sección va dentro de un bloque ```` ```yaml ````. Los títulos de sección no se
cambian a mano.

### El cierre

Esta es la salida de `ledger close`. Justo antes de cerrar vuelve a ejecutar la puerta («통과 — 경고 없음», pasa, sin
avisos) y en la última línea repite lo que debe hacer la sesión siguiente.

```text
커버리지 게이트 — shop-docs (since 2026-12-07)
  명세 없는 변경 코드 0 · 후보 0
  변경 파일 21 · 소유 명세 1 · 미소유 소스 0 · 유도 노드 1
  소유: [[refund-guide]] refund — 갱신됨 (updated 2026-12-07)
  통과 — 경고 없음
vault commit: session shop-docs 2026-12-07: 환불 정책 개정 — 기획·명세·결정·안내 문서 ( 2 files changed, 40 insertions(+), 32 deletions(-))
vault-git 경고: push 실패 (오프라인?) — 다음 동기화 때 재시도됨
closed → next=기획 묶음 refund-2026-12 를 strata.review 로 새 컨텍스트에서 검사하고, 사유 칸 건을 alice 에게 묻는다
```

Después de cerrar, si miras la carpeta `sessions`, verás que `latest.md` apunta al traspaso de hoy. La sesión siguiente
encuentra el registro de hoy a través de este enlace.

```sh
$ ls "$STRATA_VAULT/projects/shop-docs/sessions"
latest.md
session-2026-12-07-refund-policy.md
$ readlink "$STRATA_VAULT/projects/shop-docs/sessions/latest.md"
session-2026-12-07-refund-policy.md
```

Comprobación: está hecho si la puerta da "통과 — 경고 없음", cada punto en curso tiene `blocker` y `unblocked_by`, y
`latest.md` apunta al traspaso de hoy.

## Qué ha pasado

- **El traspaso es para la sesión siguiente.** El agente de la sesión siguiente no conoce la conversación de hoy. Lo
  único que lee es este archivo y los enlaces que contiene (la orden, la especificación, la decisión). Por eso en
  "completado" se anotan los archivos cambiados y la evidencia, y en "decisiones tomadas" solo los id de las decisiones:
  el contenido de la decisión tiene como referencia el archivo de registro de la lección 6, así que no se copia aquí.
- **Lo que queda pendiente lleva el motivo del bloqueo y la condición que lo desbloquea.** Lo establece la tarjeta must
  `rec.handoff.pending-has-blocker`. Con una sola línea de "a la espera del usuario" nadie sabe qué se está esperando, y
  esos puntos solo pasan de una sesión a otra. Si un punto solo se puede desbloquear en una máquina concreta, anota el
  alias de esa máquina en `machine:`.
- **El "proceso de juicio" es material para la retrospectiva.** Se dejan unas pocas líneas con lo que se preguntó a la
  persona y su respuesta, y con los juicios que se revirtieron y por qué. Cuando más adelante te preguntes "¿por qué
  acabó así?", aquí estarán los juicios que no eran lo bastante grandes para un registro de decisión.
- **Al cerrar se vuelve a ejecutar la puerta.** El aviso "nodes 누락" (faltan nodos) que salió con el esqueleto pasó a
  "pasa" al cerrar, porque `nodes: ["refund"]` entró en el frontmatter del traspaso. Si la puerta da un grado que detiene el
  trabajo, la sesión no se cierra como completada: escribes la especificación, o dejas un motivo y un plazo, y después
  cierras.
- **Solo se hace commit de lo que escribió esta sesión.** Los dos comandos hacen commit solo de `projects/shop-docs/` en
  el vault (salvo las páginas de nodo, que se generan automáticamente). No suben archivos escritos por otras sesiones y
  no tocan el repositorio de código.
- Si esta sesión hubiera escrito el estado del trabajo en la memoria del agente, el agente propondría pasarlo al traspaso
  (`kb hygiene --memory`). Esta sesión no usó la memoria.

## Si te atascas

| Lo que ves | Qué hacer |
|---|---|
| `오류: 이미 존재 — …` (error: ya existe) | Ya hay un traspaso con el mismo nombre el mismo día. Usa otro nombre (slug) |
| `vault-git 경고: push 실패 (오프라인?)` (falló el push) | Sale siempre si el vault no tiene remoto. El commit se hizo en local |
| El cierre termina con exit 4 | Es una infracción de enlaces nueva, fuera de la línea base. Mírala con `kb link-check --project shop-docs`, corrige el enlace y vuelve a cerrar (se puede cerrar otra vez sin problema) |
| Vas a cerrar con `next_session: null` | Anota el siguiente paso o, si de verdad no hay ninguno, cierra con `--next none --reason "<motivo>"` |
| Aviso `미커밋 레코드/인덱스` (registros o índices sin commit) | Como en la lección 6, haz commit del registro de decisión en el repositorio de código |

## Siguiente lección

[10. Continuar en la sesión siguiente](10-resume.md): al día siguiente abres una sesión nueva y ves cómo un agente que no
recuerda nada de hoy vuelve al punto donde lo dejaste solo con este traspaso.
