---
title: "3. Crear la guía"
sidebar: { order: 3 }
status: ready   # draft | ready — solo se publican las páginas ready
translated_from: 7c980f09e6b6
---

# 3. Crear la guía

## Qué harás en esta lección

En las lecciones 1 y 2 preparaste el kit y el vault. Ahora vas a crear el repositorio de ejemplo `shop-docs` y a añadirle
los **archivos de guía** (`AGENTS.md`, `CLAUDE.md`) que el agente lee en cada sesión. Un archivo de guía es el contrato que
dice "estas son las reglas que el agente cumple en este proyecto".

La guía la crea el **asistente** (`tools/wizard.py`). El asistente diagnostica el proyecto y, entre las **tarjetas** (cada
una recoge una regla), elige y propone las que encajan con él. Las tarjetas tienen una fuerza: must se cumple siempre, y
should se puede desactivar dejando escrito el motivo. Los archivos se crean **solo después de que hayas leído la propuesta y
la hayas aprobado**. La guía nunca cambia sin aprobación.

Al terminar esta lección habrás ejecutado tú mismo los cuatro pasos del asistente (diagnóstico → propuesta → aprobación →
generación y comprobación) y sabrás leer qué pregunta cada línea de la propuesta.

## Pruébalo

Primero crea el repositorio de ejemplo: uno pequeño, con un README y una página de ayuda sobre reembolsos que todavía está
vacía.

```sh
$ mkdir -p ~/workspace/shop-docs && cd ~/workspace/shop-docs && git init
$ printf '# shop-docs\n\n주문·결제·환불 안내 문서.\n' > README.md
$ mkdir docs && printf '# 환불 정책\n' > docs/refund.md
$ git add -A && git commit -m init
```

(El README dice "páginas de ayuda sobre pedidos, pagos y reembolsos"; `docs/refund.md` se titula "Política de reembolsos").

Normalmente se lo encargarías al agente así:

```text
> Configura la guía de strata para este proyecto
```

El agente ejecuta por ti los cuatro pasos de abajo y te pregunta cada vez que hay algo que decidir. En esta lección los
ejecutas tú mismo para ver qué ocurre en cada paso.

### Paso 1: diagnóstico

El asistente recorre el repositorio y te devuelve, en forma de preguntas, los datos que necesita para elegir las reglas y
que todavía no conoce. Cada pregunta sale con su texto en inglés (`en:`) y en coreano (`ko:`); abajo solo se han
copiado las líneas en coreano (recortado).

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" diagnose . --apply
```

```text
matched_profiles: {}
always_loaded_total: 0
budget_ok: true
open_questions:
- key: domain
  ko: 업무(회사) 프로젝트입니까, 개인 프로젝트입니까? 핸드오프와 지식이 갈 곳이 정해집니다.
- key: team_size
  ko: 이 프로젝트에 몇 명이 함께 일합니까?
- key: lifetime
  ko: 예상 수명은 몇 달, 몇 년, 아니면 일회성입니까?
- key: cross_domain_writes
  ko: 서로의 데이터를 쓰는 도메인 경계가 몇 개입니까?
- key: shared_envs
  ko: 공유 환경(dev·stage·prod)은 무엇이 있습니까?
- key: harnesses
  ko: 어떤 하네스를 씁니까(Claude Code, Codex, Quilt)?
- key: runtime
  ko: 'kit 이 모든 실행 경로에서 같은 python 으로 돌게 무엇을 쓸까요? …'

wrote ~/workspace/shop-docs/.strata/kit/diagnosis.yaml
```

- `matched_profiles: {}` — un **perfil** es una selección de tarjetas y una configuración de comprobaciones ya preparadas
  para un stack concreto (Next.js, Kotlin/Spring, etc.). Este repositorio solo contiene Markdown, así que no encaja ningún
  perfil de stack. En ese caso eliges `core.generic`, que usa solo la guía común.
- `always_loaded_total: 0` — el tamaño en bytes de la guía que se lee en cada sesión. Todavía no hay guía, así que es 0.
- `open_questions` — los datos que hacen falta para elegir las reglas. Las preguntas (en coreano, por `--locale ko`) son:
  si es un proyecto de trabajo o personal, cuántas personas trabajan en él, cuánto tiempo va a vivir, cuántas fronteras de
  dominio escriben datos de otras, qué entornos compartidos existen, qué harness usas y cómo debe ejecutar Python el kit.
  El harness es la aplicación que ejecuta al agente (Claude Code, Codex, etc.). Estas preguntas las respondes en el paso
  siguiente.

### Paso 2: propuesta

Al responder a las preguntas se genera la propuesta. La mayoría de las respuestas se dan con `--answer clave=valor`, y
algunos datos frecuentes tienen su propia opción (`--uses-vault`, `--domain`, `--harness`). Aquí las respuestas dicen: un
proyecto personal de una sola persona, que usa el vault, que se trabaja en Claude Code y cuyos documentos van a durar años.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" recommend . \
    --profile core.generic --uses-vault yes --domain personal --harness claude --locale ko \
    --answer team_size=1 --answer lifetime=years --answer shared_envs=none --answer runtime=uv-venv \
    --apply
```

```text
proposal: 19 cards (12 must), 0 waived, 0 problems → ~/workspace/shop-docs/.strata/kit/proposal.yaml
  facts: uses_vault True, uses_quilt False, domain_work False
  = rec.decision.orchestrator-decisions-flow-to-records: not loaded (condition uses_quilt)
  = rec.kb.generated-views: loaded (condition uses_vault)
  = rec.kb.link-currency: loaded (condition uses_vault)
  ? rec.data.soft-delete-only: not adopted — “삭제는 소프트 삭제만” 카드를 이 프로젝트의 must 로 채택합니까? …
  ? rec.kb.covers-owner: adopted (default from fact:uses_vault) — “바뀐 코드에는 소유 문서가 있다” …
  ? rec.kb.session-records-in-vault: adopted (default from fact:uses_vault) — “세션 기록은 코드 저장소가 아니라 vault 에 둔다” …
  ? rec.placement.minimal-strata-in-code-repo: not adopted — “코드 저장소에는 팀이 실행하는 것만 둔다” …
  ? rec.workflow.worktree-only-with-consent: not adopted — “작업 트리는 사용자 동의가 있을 때만” …
  ? enforcement: none declared — undeclared families are block (coverage, stages: advisory) …
  = answer team_size: 1 (no reason given: --because)
  …
  ? cross_domain_writes: not answered (--answer cross_domain_writes=…)
```

La primera línea es el resumen: se proponen 19 tarjetas, 12 de ellas must, y la propuesta se ha guardado en
`.strata/kit/proposal.yaml`. Las líneas de debajo se leen por el símbolo con el que empiezan. (Las frases citadas en coreano
son el enunciado de cada tarjeta: "los borrados son solo borrados lógicos", "el código modificado tiene un documento
propietario", "los registros de sesión van en el vault, no en el repositorio de código", "el repositorio de código contiene
solo lo que ejecuta el equipo", "árboles de trabajo solo con el consentimiento del usuario").

| Símbolo | Significado | En este ejemplo |
|---|---|---|
| `=` | Ya está decidido por tus respuestas o por los datos del proyecto | Dijiste que usas el vault, así que se activaron dos tarjetas del vault; no usas Quilt, así que la tarjeta del orquestador queda fuera |
| `?` | Algo que puedes cambiar | Cinco tarjetas must cuya adopción decides tú, la declaración de grados de las comprobaciones y una pregunta aún sin responder |

Para cambiar si una tarjeta se adopta, añade `--adopt rec.data.soft-delete-only` o `--decline rec.kb.covers-owner=motivo`
al mismo comando y vuelve a ejecutarlo. Cuando rechazas una tarjeta, escribe siempre el motivo, para que la siguiente
persona sepa por qué se decidió así. Las respuestas también pueden llevar un motivo, con `--because team_size=motivo`; si no
lo pones, aparece `no reason given`, como arriba.

### Paso 3: aprobación

Abre `.strata/kit/proposal.yaml`, léelo y cambia el `approved: false` del final por `approved: true`. Esa línea es la marca
de que "una persona lo ha leído y lo ha aceptado". Si intentas crear los archivos antes de aprobar, el asistente se niega.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" generate . --apply
proposal.yaml is not approved (set approved: true after the user reviews it); use --out <dir> for a review copy
```

### Paso 4: generación y comprobación

Una vez aprobada, crea los archivos de guía (`generate`) y comprueba que la guía generada cumple los criterios (`verify`).

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" generate . --apply
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" verify .
```

## Qué deberías ver

`generate` muestra cada archivo que ha escrito, uno por línea: `AGENTS.md` y `CLAUDE.md` en la raíz del repositorio, y los
archivos de configuración bajo `.strata/`.
La primera línea significa que se ha metido en `.gitignore` la carpeta de estado local de esta sesión (`.strata/local/`). El
tamaño de los archivos bajo `runtime/` varía un poco de una máquina a otra porque contienen rutas.

```text
updated .gitignore: .strata/local/ (session state stays untracked)
wrote AGENTS.md (3718 B)
wrote CLAUDE.md (1664 B)
wrote .strata/profile.yaml (136 B)
wrote .strata/kit/registry.yaml (1139 B)
wrote .strata/kit/quilt-charter.ko.md (1279 B)
wrote .strata/kit/quilt-piece.ko.md (863 B)
wrote .strata/kit/runtime/env.sh (608 B)
wrote .strata/kit/runtime/claude-settings.json (768 B)
wrote .strata/kit/runtime/mcp.json (686 B)
wrote .strata/kit/runtime/launchd-environment.plist.xml (950 B)
wrote .strata/kit/runtime/README.ko.md (964 B)
```

`verify` comprueba que la guía de verdad sirve. Estas son las líneas clave (recortado):

```text
always_loaded_total: 5382
budget_bytes: 12288
budget: ok
…
approved_musts: 12
sample:set up guidance for this project: strata.init-wizard (expected strata.init-wizard)
sample:write the acceptance criteria: strata.spec (expected strata.spec)
sample:handoff: strata.handoff (expected strata.handoff)
sample:is it done? verify: strata.verify (expected strata.verify)
```

Ha funcionado si ves `budget: ok` y `approved_musts: 12`, y si en cada línea `sample:` la skill de delante coincide con la
skill esperada entre paréntesis.

## Qué ha pasado

- **`AGENTS.md` es el contrato.** Contiene las 12 tarjetas must aprobadas, las tarjetas should y los datos del proyecto, y
  cualquier agente (Claude Code, Codex u otro) lee este archivo. **`CLAUDE.md`** es un índice breve para Claude Code: solo
  contiene "lee primero `AGENTS.md`", dónde está la base de conocimiento y la lista de hooks.
- **Hay un presupuesto de tamaño.** Los dos archivos se leen en cada sesión, así que se generan para que juntos no pasen de
  12 KB (`budget_bytes: 12288`). Los textos largos de las reglas quedan detrás de enlaces y se leen solo cuando hacen falta.
  Este ejemplo ocupa 5382 bytes.
- **Las líneas `sample:` prueban que cada frase llega a la skill adecuada.** Son el resultado de comprobar que frases como
  "traspaso" o "¿está terminado?" se envían a la skill que se encarga de ese trabajo. En la siguiente lección encargarás
  trabajo real por esta vía.
- **`.strata/kit/runtime/`** contiene la configuración de Python y de variables de entorno que el kit usa en este proyecto.
  Se generó a partir de `--answer runtime=uv-venv` en el paso 2.
- **Una propuesta aprobada nunca se sobrescribe.** Si más adelante cambian las tarjetas del kit y vuelves a ejecutar
  `recommend`, el `proposal.yaml` aprobado se queda como está y la nueva propuesta se escribe al lado, como
  `proposal.next.yaml`. Compara las dos, pasa lo que quieras y vuelve a aprobar.

Las tarjetas y su fuerza se explican con detalle en [Tarjetas y reglas base](../../concepts/cards-and-constitution.md).

## Si te atascas

| Lo que ves | Qué hacer |
|---|---|
| `proposal.yaml is not approved` | Vuelve al paso 3, lee la propuesta y cámbiala a `approved: true` |
| `budget: FAIL` (`AGENTS.md+CLAUDE.md … B > 12,288 B`) | La guía supera los 12 KB. Desactiva con `--waive tarjeta=motivo` las tarjetas should que este proyecto no necesita y vuelve a generar la propuesta |
| Una pregunta que dice que encajan varios perfiles | Elige con `--profile` el stack que más usas |
| Quieres revisar sin escribir todavía en el repositorio | Usa `--out /tmp/review` en lugar de `--apply` para generar los archivos en otra carpeta |

## Siguiente lección

[4. Primera sesión](04-first-session.md) — abre Claude Code en `shop-docs`, lee la cabecera y encarga el primer trabajo.
