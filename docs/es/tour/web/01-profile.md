---
title: "1. Elegir un perfil"
sidebar: { order: 1 }
status: ready   # draft | ready — solo se publican las páginas ready
translated_from: 7a5b9dc20849
---

# 1. Elegir un perfil

## Qué harás en esta lección

El curso web es para quien ya terminó el curso común y quiere aprender solo lo que cambia en un repositorio de frontend.
Al terminar esta lección podrás crear una guía adecuada para un repositorio Next.js y explicar por qué el asistente eligió
ese perfil y qué añadió el perfil a la guía.

El procedimiento es el mismo que en [3. Crear la guía](../common/03-guidance.md) del curso común (diagnóstico → propuesta
→ aprobación de una persona → generación). Cambia una sola cosa. A diferencia de `shop-docs`, que solo tenía documentos,
esta vez el asistente mira los archivos y encuentra el **perfil** `frontend.next-web`. Un perfil es la selección de
tarjetas, el orden de capas, las herramientas de comprobación y las convenciones agrupados para un stack
([glosario](../../glossary.md)). Al elegir este perfil se suman a las tarjetas comunes dos tarjetas de frontend (capas y
contrato de diseño), y la guía recoge el orden de capas y la herramienta de comprobación.

Como se da por hecho que terminaste el curso común, las variables de entorno `STRATA_KIT` y `STRATA_VAULT` tienen que
estar definidas.

## Pruébalo

Primero crea en el vault el lugar donde se irán acumulando los registros de `shop-web`. No sobrescribe archivos que ya
existen, así que puedes volver a ejecutarlo sin problema.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" vault-init "$STRATA_VAULT" --project shop-web
```

Después crea el repositorio de ejemplo. En un proyecto real puedes usar tal cual el repositorio que generó
`create-next-app`. Aquí bastan unos pocos archivos porque, para reconocer Next.js, el asistente solo mira un archivo
`next.config.*` y la dependencia `"next"` de `package.json`.

```sh
$ mkdir -p ~/workspace/shop-web && cd ~/workspace/shop-web && git init
$ cat > package.json <<'EOF'
{
  "name": "shop-web",
  "private": true,
  "scripts": { "dev": "next dev", "build": "next build" },
  "dependencies": {
    "next": "^15.0.0", "react": "^19.0.0", "react-dom": "^19.0.0",
    "@tanstack/react-query": "^5.0.0"
  },
  "devDependencies": { "typescript": "^5.6.0" }
}
EOF
$ printf 'const nextConfig = {};\nexport default nextConfig;\n' > next.config.ts
$ mkdir -p app/orders && printf 'export default function Page() {\n  return <main>주문</main>;\n}\n' > app/orders/page.tsx
$ git add -A && git commit -m init
```

### Diagnóstico

El diagnóstico solo lee los archivos del repositorio y anota qué perfil encaja y qué falta por preguntar.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" diagnose . --apply
```

```text
matched_profiles:
  frontend.next-web:
  - file:next.config.ts
  - content:package.json~"next"
always_loaded_total: 0
budget_ok: true
open_questions:
- key: domain
…
```

Debes ver `frontend.next-web` bajo `matched_profiles`, con dos líneas que justifican esa conclusión (un nombre de
archivo y el contenido de un archivo).

### Propuesta

Reutiliza las respuestas que diste en el curso común y cambia solo `--profile frontend.next-web`. Con esas respuestas y
el resultado del diagnóstico, el asistente elige qué tarjetas activar y escribe una propuesta.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" recommend . \
    --profile frontend.next-web --uses-vault yes --domain personal --harness claude --locale ko \
    --answer team_size=1 --answer lifetime=years --answer shared_envs=none --answer runtime=uv-venv \
    --apply
```

```text
proposal: 21 cards (12 must), 0 waived, 0 problems → .strata/kit/proposal.yaml
  facts: uses_vault True, uses_quilt False, domain_work False
  = rec.decision.orchestrator-decisions-flow-to-records: not loaded (condition uses_quilt)
  = rec.kb.generated-views: loaded (condition uses_vault)
  = rec.kb.link-currency: loaded (condition uses_vault)
  ? rec.data.soft-delete-only: not adopted — “삭제는 소프트 삭제만” 카드를 이 프로젝트의 must 로 채택합니까? …
  …
  ? enforcement: none declared — undeclared families are block (coverage, stages: advisory); --enforce family=advisory|default|block (layers, naming, rules, coverage, links, stages)
  …
```

Una línea `?` es una pregunta que este proyecto puede responder; una línea `=` es una tarjeta que queda decidida sola
por un hecho del proyecto (si usa un vault, etc.). La ejecución usó `--locale ko`, por eso los textos de las preguntas
están en coreano. En español, la línea del borrado suave
pregunta: "¿Adoptas la tarjeta 'solo borrado suave' como must de este proyecto?". La última línea, `? enforcement`, se
explica más abajo, en "Qué ha pasado".

### Aprobación y generación

Lee la propuesta `.strata/kit/proposal.yaml`; si la aceptas, cambia `approved: false` del final por `approved: true` y
genera los archivos de guía. `verify` comprueba que la guía generada cabe en su presupuesto de tamaño y que están todas
las tarjetas must aprobadas.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" generate . --apply
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" verify .
```

## Qué deberías ver

Lo esencial de `verify` (recortado). Fíjate en `budget: ok` y `approved_musts: 12`.

```text
always_loaded_total: 5539
budget_bytes: 12288
budget: ok
approved_musts: 12
trigger_samples: 8/8
```

Además, el `AGENTS.md` generado debe incluir las dos tarjetas de frontend (los dos `rec.frontend.…` al final de la línea)
y una sección de capas (con el encabezado `레이어`, "Capas", por `--locale ko`).

```text
## Should cards (on by default; full text in `$STRATA_KIT/core/cards/`)

`rec.context.entry-view-budget` · `rec.decision.extract-constraint` · `rec.kb.document-roles` · `rec.kb.update-in-place` · `rec.session.split-at-task-boundary` · `rec.spec.desired-vs-as-built` · `rec.structure.prepaid` · `rec.frontend.layered-surfaces` · `rec.frontend.design-contract`

## 레이어

- 프로필 레이어: `Foundation → Contract → DataState → Primitive UI → Semantic Component → Feature Block → Route Surface → App Shell` · 집행: dependency-cruiser
```

## Qué ha pasado

- El **diagnóstico** solo mira archivos. Como existe `next.config.ts` y `package.json` tiene `"next"`, respondió que
  encaja `frontend.next-web`. En el `shop-docs` del curso común, ese mismo lugar decía `matched_profiles: {}`.
- **Las dos tarjetas que añadió el perfil** son ambas should. Vienen activadas por defecto, pero puedes desactivarlas
  dejando escrito un motivo (sobre la fuerza de las tarjetas, consulta
  [Tarjetas y reglas base](../../concepts/cards-and-constitution.md)).
  - `rec.frontend.layered-surfaces`: el código de UI se divide en ocho capas, de Foundation a App Shell, y cada capa
    solo hace referencia a las capas que permite la tabla (la tabla no es una línea, sino un grafo). Las llamadas a datos
    van en DataState, y una pantalla de ruta solo coloca bloques de funcionalidad y puede precargar en el servidor; no
    tiene nada más. Es el tema de las dos próximas lecciones.
  - `rec.frontend.design-contract`: colores, espaciados y tamaños de letra salen de tokens, y los componentes usan
    variantes con nombre en lugar de valores arbitrarios. Es el tema de la lección 4.
- El número de tarjetas must (12) es el mismo que en el curso común. Un perfil no cambia "cómo se trabaja"; solo añade
  "cómo se divide el código" en este stack.
- **La sección de capas** recoge el orden de capas y la herramienta de comprobación (dependency-cruiser): `프로필 레이어`
  significa "capas del perfil" y `집행`, "aplicado por". El agente lee esta línea para decidir en qué capa va un archivo
  nuevo. El bloqueo real lo hace el verificador que conectas en la lección 3.
- `? enforcement: none declared` significa que aún no se ha fijado el **grado** de comprobación (con cuánta fuerza
  detiene el trabajo el resultado de una comprobación). Una familia de reglas sin grado se trata como `block` (una
  infracción detiene el trabajo); solo `coverage` y `stages` se limitan a avisar. En la lección 3 cambias el grado.

## Si te atascas

| Lo que ves | Qué hacer |
|---|---|
| `matched_profiles: {}` | Comprueba que `next.config.*` o `package.json` (con la dependencia `"next"`) están en la raíz del repositorio. En un monorepo, ejecútalo sobre la carpeta de la aplicación |
| Una pregunta que dice que encajan dos o más perfiles | Elige tu stack principal con `--profile` |
| must no es 12 | Las tarjetas que pusiste en `wizard.adopt_cards` de `~/.strata/config.yaml` se proponen como adoptadas en todos los proyectos. Si al final de esa línea aparece `default from user`, es este caso |
| Una página de una sola pantalla | Es un caso en el que la tarjeta de capas no encaja (el "cuándo no encaja" de la tarjeta). Desactívala con `--waive rec.frontend.layered-surfaces=<motivo>` |

## Siguiente lección

[2. Capas de frontend](02-layers.md): divides de verdad la pantalla de pedidos en las ocho capas que recoge la guía y
escribes el mapa de capas, que dice qué ruta pertenece a qué capa.
