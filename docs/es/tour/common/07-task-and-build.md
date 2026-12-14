---
title: "7. Tareas e implementación"
sidebar: { order: 7 }
status: ready   # draft | ready — solo se publican las páginas ready
translated_from: 96070cb2667a
---

# 7. Tareas e implementación

## Qué harás en esta lección

Tras las lecciones 5 y 6 ya tienes la especificación y la decisión. Ahora las conviertes en trabajo real. La skill
`strata.order` divide la especificación en una **[orden](../../glossary.md)** (una instrucción de trabajo) y las
**tareas** que contiene (trabajo que un worker termina de una vez), y la skill `strata.build-task` termina las tareas una a
una.

Una tarea se escribe de modo que un worker que no sabe nada de esta conversación pueda ejecutarla sin preguntar. Por eso cada
tarea indica una única capa en la que trabajar, los archivos que hay que tocar, las restricciones que hay que cumplir y el
comando que demuestra que está terminada. Al acabar la lección, `docs/refund.md` se habrá convertido en una página de
preguntas frecuentes, y en el repositorio habrá un script de comprobación que lo confirma.

## Pruébalo

```text
> Divide el trabajo según la especificación.
```

El agente pasa a `strata.order`, porque es el primer candidato entre las skills que vienen después de escribir una
especificación (puedes comprobarlo con `kb skills next strata.spec`). Como solo hay dos tareas y el trabajo trata sobre un
único objeto, la página de ayuda, elige el **modo inline**: en lugar de tener archivos de tarea separados, todo se escribe
en un único archivo de orden. La orden se guarda en el vault, en
`projects/shop-docs/tasks/2026.12.07/01-refund-faq/_order.yaml`.

Antes de empezar a trabajar se **reserva** la orden. Reservar consiste en anotar en el archivo de orden que "esta orden la
está haciendo ahora esta sesión en esta máquina". Si otra máquina u otra sesión ya la tiene, el comando se detiene aquí, lo
que evita el accidente de hacer el mismo trabajo en dos sitios a la vez.

```sh
$ cd ~/workspace/shop-docs
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" order claim 2026.12.07-01
```

Después encargas las tareas por orden.

```text
> Empieza por task-01.
```

## Qué deberías ver

### La orden

Esta es la orden que escribió el agente. Fíjate en tres sitios: `acceptance` copia tal cual los criterios de aceptación de
la especificación; `constraints` contiene la restricción extraída en la lección 6 y solo las tarjetas que tocan este
trabajo; y cada tarea tiene `verify` (el comando que confirma que está terminada) y `done_when` (la condición para darla
por terminada).

```yaml
order:
  id: "2026.12.07-01"
  title: "환불 안내 문서를 자주 묻는 질문 형식으로 다시 쓰기"
  mode: "inline"
  mode_reason: "태스크 둘, 관심사 하나(환불 안내 문서)라 태스크 파일을 따로 두지 않고 이 파일에 적는다"
  status: "planned"
  spec: "[[projects/shop-docs/planning/refund-2026-12/spec]]"
  decisions:
    - "DEC-2026-12-07-01 — 환불 신청 기한은 결제일부터 14일"
  acceptance:
    - "AC1 문서에 질문 제목(## Q.)이 다섯 개 이상 있다"
    - "AC2 기한 질문의 답이 14일이다"
    # … AC3–AC5 copiados tal cual de la especificación
  constraints:
    - "CON-shop-docs-001 — 안내 문서의 기한은 결정 레코드의 일수(14일)와 같다"
    - "rec.process.confirm-before-state-change — 커밋 전에 바꿀 파일과 되돌리는 법을 보이고 확인받는다"
    - "rec.verify.evidence-not-impression — 완료는 검사 출력과 종료 코드로 보고한다"
  tasks:
    - id: "task-01"
      title: "검사 — 안내 문서가 AC1–AC5 를 답하는지 확인하는 스크립트"
      layer: "tests"
      depends_on: []
      files: ["tests/check_refund_doc.py"]
      verify: "python3 tests/check_refund_doc.py — 지금 문서에서는 실패(exit 1)해야 한다"
      done_when: "검사가 AC 다섯 개를 각각 이름을 붙여 확인하고, 지금 문서에서 실패한다"
    - id: "task-02"
      title: "문서 — docs/refund.md 를 자주 묻는 질문 형식으로 다시 쓰기"
      layer: "docs"
      depends_on: ["task-01"]
      files: ["docs/refund.md"]
      verify: "python3 tests/check_refund_doc.py — exit 0"
      done_when: "검사가 통과하고, 문서에 시스템 내부 이름이 없다"
```

En español: la orden se titula "reescribir la página de ayuda sobre reembolsos en formato de preguntas frecuentes", y
`mode_reason` dice que, al haber dos tareas y un solo asunto (la página de ayuda sobre reembolsos), las tareas se escriben en
este archivo en lugar de en archivos aparte. La decisión enlazada fija el plazo de reembolso en 14 días desde la fecha de
pago. Las restricciones: el plazo de la página
de ayuda coincide con el número de días del registro de decisión (14); antes de hacer commit se muestran los archivos que
cambian y cómo deshacerlo, y se pide confirmación; la finalización se informa con la salida de la comprobación y el código
de salida. task-01 (capa `tests`) es el script que comprueba si la página responde a AC1–AC5; debe fallar (exit 1) con la
página actual, y está terminada cuando comprueba los cinco AC, cada uno con su nombre, y falla con la página actual. task-02
(capa `docs`) reescribe `docs/refund.md` como preguntas frecuentes; está terminada cuando la comprobación pasa (exit 0) y la
página no contiene nombres internos del sistema.

### La reserva

Esta es la salida del comando de reserva. Cuando aparece la última línea, `claimed:`, la orden está reservada.

```text
vault-git 경고: pull --ff-only 실패 (충돌 또는 오프라인) — 세션은 계속 진행. 수동 확인: git -C ~/workspace/vault status
vault commit: order 2026.12.07-01 claim: <machine>/session-2026-12-07-refund-policy ( 1 file changed, 37 insertions(+))
vault-git 경고: push 실패 (오프라인?) — 다음 동기화 때 재시도됨
claimed: ~/workspace/vault/projects/shop-docs/tasks/2026.12.07/01-refund-faq/_order.yaml
```

En el archivo de orden se escriben `status: "in-progress"` y
`claimed_by: {machine: <machine>, session: session-2026-12-07-refund-policy, …}`, y solo se hace commit de ese archivo en el
vault. Los dos avisos de antes y después (falló el pull, falló el push) aparecen porque el vault del tour no tiene
repositorio remoto; no afectan a la reserva (consulta "Si te atascas", más abajo).

### task-01 — primero, una comprobación que falla

El trabajo que añade comportamiento empieza por una prueba que falla. El agente escribe `tests/check_refund_doc.py`, que
comprueba uno a uno los cinco criterios de aceptación, y lo ejecuta sobre la página tal como está ahora, sin corregir.

```sh
$ python3 tests/check_refund_doc.py; echo "exit=$?"
FAIL AC1 질문 제목 다섯 개 이상
FAIL AC2 기한 14일
FAIL AC3 다운로드 전후 구분
FAIL AC4 카드 취소·계좌 입금
FAIL AC5 영업일 3일
0/5 통과
exit=1
```

(Los cinco criterios: al menos cinco títulos de pregunta, plazo de 14 días, distinción antes y después de la descarga,
anulación con tarjeta e ingreso en cuenta, 3 días hábiles; `0/5 통과` significa "0 de 5 superados").

Fallan los cinco criterios. Aquí lo correcto es que fallen: una comprobación que pasa incluso con la página sin corregir no
está probando nada.

### task-02 — corregir la página y confirmarlo con la misma comprobación

El agente reescribe la página de ayuda y vuelve a ejecutar, sin cambiarla, la comprobación creada en task-01.

```sh
$ python3 tests/check_refund_doc.py; echo "exit=$?"
ok   AC1 질문 제목 다섯 개 이상
ok   AC2 기한 14일
ok   AC3 다운로드 전후 구분
ok   AC4 카드 취소·계좌 입금
ok   AC5 영업일 3일
5/5 통과
exit=0
```

Este es el informe de finalización del agente (recortado). Incluye los archivos modificados, si se cumplió cada restricción
y con qué fundamento, los juicios que se hicieron por el camino y lo que no se pudo verificar; el commit se hace solo
después de pedir confirmación.

```text
task-02 완료 — docs/refund.md (질문 다섯: 기한 · 디지털 상품 · 카드 · 계좌이체 · 처리 기간)
| 제약 | 지킴 | 근거 |
| CON-shop-docs-001 | 예 | 기한 답이 "결제일부터 14일", 검사 AC2 ok |
| 상태 변경 전 확인 | 예 | 커밋 전에 물음 |
| 증거로 보고 | 예 | 위 검사 출력, exit 0 |
판단: 처음 쓴 판에 "환불은 어디서 신청하나요" 를 넣었다가 뺐습니다 — PRD 에 없는 내용이라 명세 밖의 추가였습니다.
검증하지 못한 것: 없음
커밋할까요? task-01 → tests/check_refund_doc.py, task-02 → docs/refund.md (되돌림: git revert)
```

En español: "task-02 terminada — docs/refund.md (cinco preguntas: plazo · productos digitales · tarjeta · transferencia
bancaria · plazo de tramitación). Restricción / cumplida / fundamento: CON-shop-docs-001, sí, la respuesta sobre el plazo dice
'14 días desde la fecha de pago' y la comprobación AC2 da ok; confirmar antes de cambiar el estado, sí, preguntó antes del
commit; informar con evidencia, sí, la salida de la comprobación de arriba, exit 0. Juicio: en la primera versión incluí
'¿Dónde solicito el reembolso?' y luego la quité, porque no está en el PRD y era un añadido fuera de la especificación. Lo
que no se pudo verificar: nada. ¿Hago commit? task-01 → tests/check_refund_doc.py, task-02 → docs/refund.md (para
deshacerlo: git revert)".

Comprobación: ha funcionado si el archivo de orden tiene `claimed_by` y la comprobación de task-01 primero falla y, después
de task-02, da `exit=0`.

## Qué ha pasado

- **La orden convierte la especificación en trabajo.** Los criterios de aceptación se copian tal cual de la
  especificación, y de la lista de restricciones del proyecto y de las tarjetas must solo se eligen las que tocan este
  trabajo. Es así porque el worker no lee la lista entera de restricciones, sino solo su tarea.
- **Una capa por tarea.** El perfil de este tour, `core.generic`, no define capas, así que aquí se dividió por carpetas
  (`tests`, `docs`). Una tarea que abarca dos capas se divide en dos, o se detiene en ese punto. En los cursos web y API, el
  perfil define las capas y un verificador vigila sus fronteras.
- **El comando de verificación es la definición de terminado.** Sin `verify` y `done_when` no hay forma de juzgar "está
  terminado". Si recibe una tarea así, `strata.build-task` no adivina: la devuelve indicando lo que falta.
- **La reserva es un bloqueo entre máquinas.** Si otra máquina que usa el mismo vault intenta tomar esta orden, ve que ya
  está reservada y se detiene. Cuando la orden termina, su `status` pasa a `done` y el bloqueo se libera (lección 9).
- **Los añadidos fuera de la especificación quedan registrados como juicios.** La pregunta "¿dónde solicito el reembolso?",
  que el agente añadió y luego quitó, se anota en el "proceso de juicio" del traspaso de la lección 9.

## Si te atascas

| Lo que ves | Qué hacer |
|---|---|
| `vault-git 경고: pull --ff-only 실패`, `push 실패 (오프라인?)` (falló el pull / falló el push) | Aparece siempre que el vault no tiene remoto. La reserva y el commit se hicieron en local. Para trabajar desde varias máquinas, añade un remoto al vault. Para trabajar sin sincronizar, usa `--no-sync` |
| `held` (exit 3) | Otra máquina u otra sesión tiene la orden. Detente y pregunta a la persona. Si se acordó que la tomas tú, usa `--force` (el titular anterior queda en `claimed_by.previous`) |
| exit 4 | La orden ya está cerrada |
| `machine: unknown` en `claimed_by` | No hay alias de máquina. Haz el paso de `STRATA_ENV` de la lección 1 y, en una terminal nueva, vuelve a reservar con `--force` |
| El agente devuelve una tarea | Indica qué falta: archivos, restricciones o comando de verificación. Completa la orden y vuelve a encargarla |

## Siguiente lección

[8. Verificación](08-verify.md) — guarda el "superado" que acabas de ver como un archivo de evidencia que se puede volver a
comprobar, y confirma que cada archivo modificado esta vez tiene una especificación propietaria.
