---
title: "4. Primera sesión"
sidebar: { order: 4 }
status: ready   # draft | ready — solo se publican las páginas ready
translated_from: 0c4cab754660
---

# 4. Primera sesión

## Qué harás en esta lección

En la lección 3 creaste los archivos de guía; ahora abres Claude Code en `shop-docs` y encargas el primer trabajo. Al
terminar esta lección sabrás qué comprobar cuando se abre una sesión y podrás juzgar por ti mismo si el agente se comporta
según las reglas. Hay tres cosas en las que fijarse:

- **La cabecera** — las pocas líneas que aparecen nada más abrirse la sesión. Muestran en qué proyecto estás, con qué
  reglas y qué trabajo estaba en curso
- **La skill de entrada `using-strata`** — la primera puerta, que envía lo que dices a la skill (un procedimiento que sigue
  el agente) que se encarga de ese trabajo
- **Preguntar antes de cambiar** — antes de escribir un archivo, el agente muestra el propósito y el impacto y espera tu
  confirmación

Desde esta lección hasta la 10 llevarás un mismo trabajo hasta el final: recibir las notas de una reunión sobre la reforma
de la política de reembolsos y reescribir la página de ayuda `docs/refund.md`.

## Pruébalo

```sh
$ cd ~/workspace/shop-docs
$ claude
```

Cuando se abre la sesión, el hook de inicio del plugin imprime la cabecera, y el agente la lee antes de dar su primera
respuesta. Si ejecutas tú mismo el comando que llama el hook, obtienes el mismo contenido, así que puedes usarlo para
comprobarlo desde fuera de una sesión: `"$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" header .`

Ahora encarga el primer trabajo. Pega las notas de la reunión tal cual, sin ordenarlas. Unas notas normales mezclan lo que
se decidió, lo que no y comentarios sobre la implementación; filtrar eso es el tema de la siguiente lección.

```text
> 환불 정책을 바꾸기로 했어. 회의 메모를 정리해서 안내 문서까지 고치고 싶어.
  - 환불 신청 기한이 7일이라 짧다는 문의가 많다. 14일이나 30일로 늘리자. 어느 쪽인지는 아직.
  - 다운로드한 디지털 상품은 환불하지 않는다. 다운로드 전이면 기한 안에 환불한다.
  - 카드 결제는 결제 취소로, 계좌이체는 고객 계좌 입금으로 돌려준다.
  - 환불은 신청을 받은 날부터 영업일 3일 안에 처리한다.
  - 안내 문서(docs/refund.md)를 자주 묻는 질문 형식으로 다시 쓴다.
  - refund_request 테이블에 reason 컬럼을 추가하자는 의견도 나왔다.
```

En español: "Hemos decidido cambiar la política de reembolsos. Quiero ordenar las notas de la reunión y llegar hasta
corregir la página de ayuda."

- Muchos clientes dicen que el plazo de 7 días para pedir un reembolso es demasiado corto. Ampliarlo a 14 o 30 días; aún
  no está decidido cuál.
- Los productos digitales descargados no se reembolsan. Antes de la descarga, se reembolsan dentro del plazo.
- Los pagos con tarjeta se devuelven anulando el pago; las transferencias bancarias, ingresando el dinero en la cuenta del
  cliente.
- Los reembolsos se procesan en un máximo de 3 días hábiles desde que se recibe la solicitud.
- Reescribir la página de ayuda (docs/refund.md) en formato de preguntas frecuentes.
- También se propuso añadir una columna reason a la tabla refund_request.

## Qué deberías ver

### La cabecera

La cabecera es lo primero que se lee cada vez que abres una sesión. Aquí está todo: dónde se quedó la sesión anterior y qué
reglas obligan a esta.

```text
strata · project shop-docs · profile core.generic · domain personal · locale ko
must cards (12): rec.process.confirm-before-state-change, rec.decision.record-immediately, rec.architecture.no-layer-violation, rec.naming.follow-convention, rec.session.state-in-files, rec.deploy.only-for-env-specific-verification, rec.handoff.pending-has-blocker, rec.verify.evidence-not-impression, rec.kb.generated-views, rec.kb.link-currency, rec.kb.covers-owner, rec.kb.session-records-in-vault · adopted: rec.kb.covers-owner, rec.kb.session-records-in-vault · conditional: rec.kb.generated-views, rec.kb.link-currency
waived should cards: none
restart signal: past about 400K tokens (limit 600K), or two failures on one hypothesis → wrap up, hand off, new session (rec.session.split-at-task-boundary)
core revision: <hash> · adapter revision: <hash> (kit now: <hash>)
next action: (no active task file — read-only, or a state-changing session that has not written one)
machine: <machine> (registered) — records and pending items carry this alias
resume: no handoff at ~/workspace/vault/projects/shop-docs/sessions/latest.md and no active file — before asking, look in this repository: NOTES/HANDOFF/TODO-like files, git log -10, git branch
skill registry: core ok(16 routes) · profile core.generic absent · user absent · project ok(0 routes, .strata/kit/registry.yaml)
```

| Línea | Cómo leerla |
|---|---|
| `strata · project …` | En qué proyecto y con qué perfil trabajas. Aparece `core.generic`, el que elegiste en la lección 3, y el `locale ko` del final es el `--locale ko` que diste en la lección 3 |
| `must cards (12)` | Las reglas que esta sesión no puede incumplir. `adopted` son las tarjetas que adoptaste en el asistente; `conditional`, las que se activaron solas porque usas el vault |
| `restart signal` | El criterio para cerrar: si la conversación se alarga hasta este punto, o la misma hipótesis falla dos veces, recapitula, haz el traspaso y pasa a una sesión nueva |
| `core revision` | La versión del kit con la que se generó la guía. Si el kit ha cambiado desde entonces, será distinta de la versión actual que aparece entre paréntesis |
| `next action` | El trabajo que estaba haciendo esta sesión. Todavía no ha empezado nada, así que está vacío |
| `machine` | El alias de esta máquina (el `STRATA_ENV` que fijaste en la lección 1). Se usa para anotar en qué máquina hay que resolver un punto pendiente del traspaso |
| `resume` | El traspaso desde el que continuar (el registro que dejó la sesión anterior). Todavía no hay ninguno, así que indica que, antes de preguntar a una persona, se miren los rastros del repositorio (archivos de notas, `git log`) |
| `skill registry` | De qué capas se leyó la tabla de rutas que lleva de las frases a las skills |

Si hay una tarjeta que quieres adoptar siempre en todos los proyectos, escríbela en `wizard.adopt_cards` de
`~/.strata/config.yaml`. El asistente la propone ya adoptada desde el principio.

### La primera respuesta del agente

La redacción del agente cambia un poco cada vez, pero lo que dice y el orden son los mismos (recortado): un resumen de la
cabecera, el modo de trabajo, a qué skill va a ir y por qué, y una petición de confirmación antes de escribir archivos.

```text
strata · shop-docs · core.generic · personal — must 12장, next action 없음, 핸드오프 없음
작업 모드: 여러 세션 — 기획·명세·구현까지 이어지고 오더가 생길 것입니다.
경로: 바깥 기획 원천(회의 메모)이 들어왔으므로 strata.planning 을 씁니다. 메모를 사실로 나눈 뒤 명세(strata.spec)로 갑니다.

상태를 바꾸기 전에 확인합니다.
- 목적: 이 세션의 상태 파일과 기획 묶음을 만든다
- 영향: shop-docs/.strata/local/active/session-2026-12-07-refund-policy.yaml (저장소에 올라가지 않는 로컬 파일),
        vault projects/shop-docs/planning/refund-2026-12/ (원문·사실 목록·대조표·정리본)
- 되돌림: 두 곳을 지우면 됩니다. 코드 저장소의 추적 파일은 아직 건드리지 않습니다
진행할까요?
```

En español: "12 tarjetas must, sin next action, sin traspaso. Modo de trabajo: varias sesiones — esto va a abarcar
planificación, especificación e implementación, y saldrá una orden. Ruta: ha entrado una fuente de planificación externa
(unas notas de reunión), así que uso strata.planning; después de dividir las notas en hechos, paso a la especificación
(strata.spec). Confirmo antes de cambiar el estado — propósito: crear el archivo de estado de esta sesión y el paquete de
planificación; impacto: un archivo local que no se sube al repositorio, y una carpeta en el vault (texto original, lista de
hechos, tabla de correspondencias, documentos depurados); para deshacerlo: borrar esos dos sitios; todavía no se toca ningún
archivo rastreado del repositorio de código. ¿Continúo?"

Lee el propósito, el impacto y cómo deshacerlo, y si te parece bien, acepta:

```text
> De acuerdo
```

Cuando el agente haya escrito el archivo de estado de esta sesión (el archivo activo; consulta "Qué ha pasado" más abajo),
la línea `next action` de la cabecera se rellena. Para comprobar que el agente de verdad dejó su estado en un archivo,
vuelve a pedir la cabecera y mira solo esa línea.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" header . | grep "next action"
next action: 환불 정책 개정 메모를 기획 묶음으로 나눈다 (strata.planning) [active/session-2026-12-07-refund-policy.yaml] · mode multi-session
```

(La next action dice "dividir las notas de la reforma de la política de reembolsos en un paquete de planificación").

Comprobación: ha funcionado si la primera respuesta empieza con un resumen de la cabecera, nombra el modo de trabajo y la
skill junto con el motivo, y antes de escribir ningún archivo mostró el propósito, el impacto y cómo deshacerlo, y te
preguntó.

## Qué ha pasado

- **La skill de entrada se ejecuta primero.** La primera regla de `AGENTS.md` es "toda sesión empieza con `using-strata`".
  Esta skill no hace el trabajo por sí misma; solo hace dos cosas: te muestra dónde estás mediante la cabecera y envía la
  petición a la skill que se encarga de ese trabajo. Una fuente sin depurar, como unas notas de reunión, va a
  `strata.planning`; escribir criterios de aceptación (las condiciones que deben cumplirse cuando el trabajo esté
  terminado) va a `strata.spec`, y "¿está terminado?" va a `strata.verify`.
- **El modo de trabajo decide cuánto se registra.** Una sesión que solo lee no deja ningún archivo. En cuanto cambia un
  archivo, sube al modo de una sesión y escribe un archivo activo; si el trabajo, como este, abarca varias sesiones y va a
  generar una orden (las instrucciones que dividen la especificación en unidades de trabajo, lección 7), pasa al modo de
  varias sesiones y deja un traspaso en cada sesión.
- **El archivo activo** (`.strata/local/active/<nombre>.yaml`) es un archivo local que dice qué está haciendo esta sesión.
  El agente escribe el ID de sesión de la aplicación en `harness_session_id`, así que aunque la conversación se compacte o
  se corte, la cabecera vuelve a encontrar el mismo archivo (lo comprobarás en la lección 10). Es breve:

  ```yaml
  harness_session_id: "<session-id>"
  session:
    date: "2026-12-07"
    mode: "multi-session"
    declared_scope: "환불 정책 개정 메모 → 기획 묶음 → 명세 → 안내 문서 수정"
    order_ref: null
  next_action: "환불 정책 개정 메모를 기획 묶음으로 나눈다 (strata.planning)"
  ```

  (El alcance declarado dice "notas de la reforma de la política de reembolsos → paquete de planificación → especificación
  → corregir la página de ayuda").

- **Pregunta y luego cambia.** Así lo establece la tarjeta must `rec.process.confirm-before-state-change`. Antes de cambiar
  el estado (escribir un archivo, hacer un commit, borrar, llamar a algo externo), muestra el propósito, el impacto y cómo
  deshacerlo, y pide confirmación. Cuando solo lee, no pregunta.

El flujo completo entre la skill de entrada y las demás skills está en
[Skills y flujo de trabajo](../../concepts/skills-and-flow.md).

## Si te atascas

| Lo que ves | Qué hacer |
|---|---|
| No aparece la cabecera | Comprueba que el plugin está instalado (`claude plugin list`) y que `STRATA_KIT` está definido. Si `STRATA_KIT` apunta a un sitio donde no está el kit, aparece una línea: `strata: no kit engine at … — unset STRATA_KIT to use the plugin's own, or point it at a strata-kit clone` |
| `strata: wizard header failed — …No module named 'yaml'` | El hook se ejecutó con un Python que no es el del entorno virtual del kit. Ejecuta `uv sync` en la carpeta del kit, o apunta `STRATA_PYTHON` al `.venv/bin/python` del kit. En este proyecto también puedes seguir `.strata/kit/runtime/README.ko.md`, generado a partir de `--answer runtime=uv-venv` en la lección 3 |
| El agente responde directamente sin cabecera | Dile "primero using-strata". Si sigue igual, comprueba que abriste la sesión en la carpeta que contiene `AGENTS.md` y `CLAUDE.md` |

## Siguiente lección

[5. De la planificación a la especificación](05-plan-to-spec.md) — divide las notas de la reunión que pegaste en una lista
de hechos y escribe como especificación lo que debe ser cierto cuando el trabajo esté terminado.
