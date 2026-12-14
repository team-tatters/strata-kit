---
title: "6. Registrar una decisión"
sidebar: { order: 6 }
status: ready   # draft | ready — solo se publican las páginas ready
translated_from: 9949f52d01f4
---

# 6. Registrar una decisión

## Qué harás en esta lección

En la especificación que escribiste en la lección 5 quedaba una pregunta sin respuesta: "¿el nuevo plazo de reembolso es de
14 o de 30 días?". En esta lección la respondes durante la conversación y ves cómo el agente guarda esa respuesta, mediante
la skill `strata.decision`, en un único archivo de **[registro de decisión](../../glossary.md)**. Al terminar sabrás tres
cosas:

- En qué tipo de archivo se convierte algo decidido durante la conversación, y dónde se guarda
- Que una decisión se cambia **reemplazándola** con un registro nuevo, nunca corrigiendo el antiguo
- Que cuando una decisión da lugar a una regla que hay que cumplir a partir de ahora, esa regla se extrae como
  **restricción** (una regla de proyecto de una línea que leen todas las sesiones) y se incorpora a la guía

## Pruébalo

```text
> Que sean 14 días. La mayoría de las consultas llegaron entre el día 8 y el 14, y con 30 días se vuelve difícil comprobar si el producto se descargó.
```

El agente entiende "que sean" como una elección que debe mantenerse en adelante y pasa a `strata.decision`. Redacta la
decisión en una frase, el motivo y las alternativas que se consideraron pero no se eligieron, y luego ejecuta el comando de
registro de decisiones. Los campos del comando pasan a ser los campos del registro: `--affects` son los archivos a los que
afecta esta decisión, `--nodes` es el tema (aquí `refund`) y `--session` es la sesión en la que se tomó la decisión.

```sh
$ cd ~/workspace/shop-docs
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" decision add --slug refund-window-14-days \
    --topic "환불 신청 기한" \
    --decision "환불 신청 기한은 결제일부터 14일로 한다" \
    --reason "기한 문의의 대부분이 8~14일 사이에 들어왔고, 30일은 디지털 상품의 다운로드 여부를 확인하기 어려워진다" \
    --affects docs/refund.md --affects planning/refund-2026-12/prd.md --nodes refund \
    --alternative "30일: 문의는 거의 다 덮지만 다운로드 여부 확인 기간이 길어진다" \
    --alternative "7일 유지: 문의가 계속된다" \
    --session session-2026-12-07-refund-policy
```

(Tema: "plazo para solicitar el reembolso". Decisión: "el plazo para solicitar el reembolso es de 14 días desde la fecha de
pago". Motivo: "la mayoría de las consultas sobre el plazo llegaron entre el día 8 y el 14, y con 30 días se vuelve difícil
comprobar si un producto digital se ha descargado". Alternativas: "30 días: cubre casi todas las consultas, pero alarga el
periodo en que hay que comprobar la descarga" y "mantener 7 días: las consultas continúan").

Después cierra la pregunta abierta de la especificación y cambia el segundo criterio de aceptación (AC2) a "la respuesta a
la pregunta del plazo es 14 días".

## Qué deberías ver

El comando escribe un archivo de registro y, a partir de él, vuelve a generar el índice y la nota de lectura del vault. Las
cuatro líneas son las ubicaciones de esos archivos ("기록", registro; "인덱스 재생성", índice regenerado; "DEC 노트", nota de
decisión).

```text
DEC-2026-12-07-01 기록: ~/workspace/shop-docs/.strata/decisions/DEC-2026-12-07-01-refund-window-14-days.yaml
인덱스 재생성: ~/workspace/shop-docs/.strata/decisions.yaml
DEC 노트: DEC 노트 1건 생성 → ~/workspace/vault/projects/shop-docs/decisions
DEC 노트: 정적 인덱스 생성 → ~/workspace/vault/projects/shop-docs/decisions/_generated-index.md
```

Si abres el archivo de registro, verás que una decisión es un archivo. Comprueba aquí que el motivo y las alternativas que
le diste al comando están todos.

```yaml
# Decision Record — 정본 (1 결정 = 1 파일)
decision:
  id: "DEC-2026-12-07-01"
  date: "2026-12-07"
  session: "session-2026-12-07-refund-policy"
  topic: "환불 신청 기한"
  decision: |
    환불 신청 기한은 결제일부터 14일로 한다
  reason: |
    기한 문의의 대부분이 8~14일 사이에 들어왔고, 30일은 디지털 상품의 다운로드 여부를 확인하기 어려워진다
  alternatives:
    - "30일: 문의는 거의 다 덮지만 다운로드 여부 확인 기간이 길어진다"
    - "7일 유지: 문의가 계속된다"
  verification_tier: "solo"
  affects:
    - "docs/refund.md"
    - "planning/refund-2026-12/prd.md"
  nodes:
    - "refund"
```

El registro está en el repositorio de código, así que hay que hacer commit para que otras máquinas puedan leerlo. Al cerrar
una sesión solo se hace commit automático del vault, así que esta comprobación te avisa si queda algún registro sin commit
(el aviso dice que hay dos archivos sin commit y que otras máquinas no podrán leer el original hasta que se haga commit en
el repositorio del proyecto).

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" decision check-uncommitted --project-dir .
경고: shop-docs — repo .strata/decisions* 에 미커밋 레코드/인덱스 2건. 세션 종료 채널은 vault만 커밋하므로 프로젝트 repo 커밋 전까지 다른 머신에서 정본을 읽을 수 없다 (DEC 노트 미러는 vault로 전달되지만 정본은 아님):
  ?? .strata/decisions.yaml
  ?? .strata/decisions/DEC-2026-12-07-01-refund-window-14-days.yaml
(경고 2건 — 차단 아님. 커밋: git add ~/workspace/shop-docs/.strata/decisions ~/workspace/shop-docs/.strata/decisions.yaml)
```

La última línea son las rutas de las que hay que hacer commit («2 avisos — no bloquea»). Es solo un aviso y no detiene el
trabajo (código de salida 0).

El agente muestra los archivos de los que va a hacer commit y cómo deshacerlo, pide confirmación y entonces hace el commit.

Comprobación: ha funcionado si la respuesta del agente incluye un id de decisión, hay un archivo de registro en
`.strata/decisions/` y ha aparecido una nota con el mismo id en `decisions/` del vault.

## Qué ha pasado

- **El original es el archivo de registro del repositorio; la nota del vault es una copia.** Si no coinciden, la referencia
  (el original) es `.strata/decisions/DEC-…yaml`. `.strata/decisions.yaml` (el índice) y `decisions/DEC-2026-12-07-01.md`
  del vault (la nota de lectura) son [vistas generadas](../../glossary.md) que el comando reconstruye a partir de ese
  original, así que no se editan a mano: cualquier cambio se sobrescribe la próxima vez que se generen.
- **Por qué se guardan las alternativas y el motivo.** Dentro de unos meses, cuando alguien pregunte "¿por qué no 30
  días?", la conversación ya no existirá. Lo que no se eligió, y por qué perdió, tiene que estar en el registro para que
  entonces se pueda volver a discutir.
- **Las decisiones solo se reemplazan.** Si el plazo vuelve a cambiar, no se corrige el registro: se escribe uno nuevo que
  apunta al antiguo con `--supersedes`. Abajo tienes el resultado real de ejecutarlo en una copia del mismo proyecto (las
  siguientes lecciones del tour siguen con 14 días). Fíjate en la primera línea de `decision list`: junto a la decisión
  antigua aparece por cuál se ha reemplazado. La línea `⚠` avisa de que no se indicó ninguna alternativa.

  Si lo vas a reproducir, ten cuidado con una cosa. La copia también se llama `shop-docs` como proyecto, así que la nota de
  la decisión nueva aparece tal cual en `projects/shop-docs/decisions/` de tu vault. Cuando termines, vuelve al
  repositorio original y regenera con `decision regen-index` las notas del vault para que coincidan con los registros
  originales (las notas creadas desde la copia se borran).

  ```sh
  $ cp -R ~/workspace/shop-docs /tmp/shop-docs-copy && cd /tmp/shop-docs-copy
  $ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" decision add --slug refund-window-30-days --topic "환불 신청 기한" \
      --decision "환불 신청 기한은 결제일부터 30일로 한다" --reason "14일 뒤에도 기한 문의가 줄지 않았다" \
      --affects docs/refund.md --nodes refund --supersedes DEC-2026-12-07-01 \
      --date 2027-01-15   # se da una fecha para simular un mes después; normalmente se omite y es hoy
  ⚠ 검토한 대안이 없음 — 있었다면 --alternative '대안: 진 이유' 로 남기세요 (<DEC-id>)
  DEC-2027-01-15-01 기록: …
  $ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" decision list --project-dir .
  DEC-2026-12-07-01  환불 신청 기한  [superseded → DEC-2027-01-15-01]
  DEC-2027-01-15-01  환불 신청 기한
  $ cd ~/workspace/shop-docs   # vuelve al repositorio original y restaura las notas del vault
  $ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" decision regen-index
  인덱스 재생성 완료: 1건 → ~/workspace/shop-docs/.strata/decisions.yaml
  DEC 노트: DEC 노트 1건 생성 → ~/workspace/vault/projects/shop-docs/decisions
  DEC 노트: 정적 인덱스 생성 → ~/workspace/vault/projects/shop-docs/decisions/_generated-index.md
  ```

  El archivo de registro antiguo no cambia ni un carácter. La marca de "reemplazada" la añaden el índice y la nota, leyendo
  hacia atrás desde el registro nuevo. Así el historial no se pierde, y el error de citar como vigente una regla ya
  reemplazada se hace visible en el índice. Para retirar una decisión sin poner otra en su lugar, usa `decision withdraw`.
- **Cuando una decisión da lugar a una regla, se extrae como restricción.** "El plazo es de 14 días" también es una regla que
  la página de ayuda debe cumplir a partir de ahora. Si solo está dentro del registro de decisión, el siguiente worker no la
  verá. Por eso, en la misma sesión, el agente añade una línea a la lista de restricciones del proyecto
  (`.strata/constraint-registry.yaml`), con el id de la decisión como origen y un comando de comprobación como forma de
  verificar que se cumple (esa comprobación se construye en la lección 7).

  ```yaml
  constraints:
    - id: "CON-shop-docs-001"
      source_adr: "DEC-2026-12-07-01"
      severity: "blocking"
      scope: "docs"
      rule: "안내 문서의 환불 기한은 결정 레코드가 정한 일수(지금 14일)와 같다. 일수를 바꾸려면 결정을 먼저 대체한다"
      verification: "python3 tests/check_refund_doc.py 가 exit 0"
      status: "active"
  ```

  (La regla dice: "el plazo de reembolso de la página de ayuda coincide con el número de días fijado por el registro de
  decisión (ahora, 14). Para cambiar el número de días, primero se reemplaza la decisión". La verificación: "python3
  tests/check_refund_doc.py termina con exit 0").

  Si vuelves a generar la guía (`wizard.py generate . --apply`, el asistente de la lección 3), la restricción aparece en
  `AGENTS.md`, bajo "프로젝트 제약" (restricciones del proyecto). A partir de ahora, todas las sesiones que se abran en este
  proyecto leerán esta regla al empezar.

  ```text
  ## 프로젝트 제약

  `.strata/constraint-registry.yaml` 요약 (1건 active). 범위·근거는 파일에서 읽는다.
  - **CON-shop-docs-001** (blocking) 안내 문서의 환불 기한은 결정 레코드가 정한 일수(지금 14일)와 같다. 일수를 바꾸려면 결정을 먼저 대체한다
  ```

## Si te atascas

| Lo que ves | Qué hacer |
|---|---|
| `⚠ 검토한 대안이 없음` (no se consideraron alternativas) | Es un aviso. Si consideraste alternativas, regístralas con `--alternative '대안: 진 이유'` (alternativa: por qué perdió) |
| `미커밋 레코드/인덱스 N건` (N registros o índices sin commit) | Haz commit del registro y del índice en el repositorio de código. La sincronización del vault no hace commit en el repositorio de código |
| El agente deja la decisión solo en la conversación y sigue adelante | Dile "registra como decisión lo que acabamos de decidir". Las sesiones terminan de repente, así que las decisiones se registran en el momento |
| No sabes si esto es una decisión | Si es una elección difícil de deshacer más adelante o que condiciona otro trabajo, es una decisión. Las elecciones de implementación locales, como el nombre de una función, no se registran |

## Siguiente lección

[7. Tareas e implementación](07-task-and-build.md) — divide la especificación, que ya incluye la decisión, en trabajo real
y termínalo pieza a pieza con evidencia. También verás cómo la restricción que acabas de crear acompaña a ese trabajo.
