---
title: "3. Verificador de capas"
sidebar: { order: 3 }
status: ready   # draft | ready — solo se publican las páginas ready
translated_from: a7b8ba95701c
---

# 3. Verificador de capas

## Qué harás en esta lección

La dirección de capas que fijaste en la lección 2 es, por ahora, solo una petición: incumplirla no detiene nada. En esta
lección conectas dependency-cruiser, el verificador que juzga de verdad esa regla. Al terminar sabrás dónde y cómo se
detecta una infracción de capas, y podrás ajustar la fuerza de la comprobación a la situación de tu proyecto.

Primero creas a propósito una infracción en la que un Semantic Component, que solo debería recibir props, llama directamente a un hook de datos, y ves cómo
la detectan el verificador y el hook de edición. Después, dejando la infracción donde está, cambias el **grado** de
comprobación de `advisory` (solo avisa) → `default` (bloquea salvo que haya una anulación con motivo y fecha límite) →
`block` (siempre bloquea), y ves cómo cambia el resultado ([glosario](../../glossary.md)).

## Pruébalo

### Conectar el verificador

Instala dependency-cruiser y un parser de YAML como dependencias de desarrollo, y copia al repositorio las cuatro
plantillas de verificador que trae el perfil.

```sh
$ npm install --save-dev dependency-cruiser yaml
$ mkdir -p scripts/strata
$ E="$STRATA_KIT/profiles/frontend.next-web/enforcement"
$ for f in depcruise-layers.cjs depcruise-layers.core.cjs check-diff-rules.cjs diff-rules.json; do
    cp "$E/$f.template" "scripts/strata/$f"; done
```

Añade dos líneas a `scripts` en `package.json`. La plantilla busca el mapa de capas junto a su propia carpeta, así que,
si la pusiste en `scripts/strata/`, indícale dónde está el mapa con `STRATA_LAYER_MAP`. La segunda línea se usa en la
lección 4.

```json
"depcruise:layers": "STRATA_LAYER_MAP=.strata/layer-map.yaml depcruise --config scripts/strata/depcruise-layers.cjs src app",
"check:diff-rules": "node scripts/strata/check-diff-rules.cjs --base-ref main"
```

Comprueba primero que el verificador quedó conectado y que el código de la lección 2 está limpio.

```sh
$ npm run depcruise:layers
```

```text
✔ no dependency violations found (12 modules, 12 dependencies cruised)
```

Los números entre paréntesis dependen de cómo estén compuestos los archivos del repositorio. Si dice que no hay infracciones, haz commit de lo que tienes hasta ahora. En el apartado siguiente volverás a este
estado.

### Crear una infracción

Quieres que la insignia de estado reciba solo el id del pedido y busque el estado por su cuenta, así que cambias
`OrderStatusBadge`, que es un Semantic Component, para que llame directamente al hook de datos. Como viste en la
lección 2, Semantic Component no puede usar DataState, así que esto incumple la regla.

```tsx
// src/ui/semantic/OrderStatusBadge.tsx
import { Badge } from '../primitives/Badge';
import { useOrderListQuery } from '../../data-state/useOrderListQuery';

export function OrderStatusBadge({ id }: { id: number }) {
  const { data = [] } = useOrderListQuery();
  return <Badge intent="success">{data.find((o) => o.id === id)?.status}</Badge>;
}
```

```sh
$ npm run depcruise:layers
```

```text
  error layer:Semantic_Component: src/ui/semantic/OrderStatusBadge.tsx → src/data-state/useOrderListQuery.ts

x 1 dependency violations (1 errors, 0 warnings). 12 modules, 12 dependencies cruised.
```

Una sola línea muestra qué archivo usó qué otro archivo y por eso se detectó, y el código de salida es 1. El **hook de
edición**, que se ejecuta justo después de que el agente modifica un archivo, ve la misma infracción. `check-layer`
ejecuta ese hook a mano.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" check-layer src/ui/semantic/OrderStatusBadge.tsx
```

```text
❌ Strata 레이어 위반 — 쓴 뒤 감지 — src/ui/semantic/OrderStatusBadge.tsx
   현재 레이어: Semantic_Component
   참조 가능: ['Foundation', 'Contract', 'Primitive_UI']

   ⚠ [dependency_direction] Semantic_Component에서 DataState 참조 불가. 허용: ['Foundation', 'Contract', 'Primitive_UI'] — src/data-state/useOrderListQuery.ts
     import: ../../data-state/useOrderListQuery
```

El hook de edición (su mensaje está en coreano; en español: "infracción de capas — detectada después de escribir", capa
actual, capas que puede referenciar) muestra también la lista de capas que la capa actual puede usar. Su código de salida
es 2, y en Claude Code este mensaje vuelve directamente al agente, de modo que el agente lo corrige por sí mismo.

### Cambiar el grado

Si envuelves el verificador con `kb enforce run`, el resultado queda en el registro de infracciones del vault, y el grado
que fijó el proyecto decide si se detiene. Para ver la diferencia entre grados, ejecútalo con la infracción todavía en su
sitio.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" enforce run --family layers -- npm run --silent depcruise:layers
```

```text
BLOCK  enforce layers — layers 위반 (exit 1) — 기록: ~/workspace/vault/projects/shop-web/measurements/violations.yaml
…
```

El `BLOCK` del principio de la línea es el veredicto (`위반` significa "infracción" y `기록`, "registrado en"). Como nunca
se fijó un grado, se trata como `block` y se detiene con código de salida 2. Un proyecto con demasiadas infracciones
existentes para corregirlas de inmediato empieza con `advisory`. El grado también forma parte de la guía, así que se
escribe en la propuesta del asistente y pasa por aprobación.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" recommend . \
    --profile frontend.next-web --uses-vault yes --domain personal --harness claude --locale ko \
    --enforce layers=advisory --apply
```

```text
proposal: … → .strata/kit/proposal.next.yaml — .strata/kit/proposal.yaml is approved and kept; review proposal.next.yaml, then replace it and set approved: true
…
  ? enforcement: layers advisory — undeclared families are block (coverage, stages: advisory); …
```

El asistente no toca la propuesta ya aprobada y escribe `proposal.next.yaml` a su lado. Comprueba qué cambia con un diff.

```sh
$ diff .strata/kit/proposal.yaml .strata/kit/proposal.next.yaml
```

```text
…
< enforcement: {}
---
> enforcement:
>   layers: advisory
…
< approved: true
---
> approved: false
```

Solo cambian la línea del grado y la marca de aprobación. Si lo aceptas, sustituye la propuesta por la nueva, apruébala,
vuelve a generar y ejecuta otra vez la misma comprobación.

```sh
$ mv .strata/kit/proposal.next.yaml .strata/kit/proposal.yaml   # y luego approved: true
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" generate . --apply
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" enforce run --family layers -- npm run --silent depcruise:layers
```

```text
note   enforce layers — layers 위반 (exit 1) — 기록: ~/workspace/vault/projects/shop-web/measurements/violations.yaml
…
```

Es la misma infracción, pero esta vez solo se registra como `note` y pasa con código de salida 0. Aplica del mismo modo
`--enforce layers=default` y vuelve a ejecutarlo:

```text
FAIL   enforce layers — layers 위반 (exit 1) — 기록: ~/workspace/vault/projects/shop-web/measurements/violations.yaml (default: 사유·기한으로 덮어쓸 수 있음)
…
```

`FAIL` es un fallo, pero, como indica la nota del final de la línea ("se puede anular con un motivo y una fecha límite"),
pasa si existe una **anulación** que deje escritos un motivo y una fecha límite. Ahora corrige la infracción. Los datos
los obtiene `OrderListSection`, que es un Feature Block, y le pasa a la insignia el valor del estado como props. Aquí basta
con restaurar el archivo de la insignia.

```sh
$ git checkout src/ui/semantic/OrderStatusBadge.tsx
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" enforce run --family layers -- npm run --silent depcruise:layers
```

## Qué deberías ver

```text
enforce layers: clean (default)

✔ no dependency violations found (12 modules, 12 dependencies cruised)
```

Lo que va entre paréntesis es el grado aplicado ahora. Súbelo a `--enforce layers=block`, ejecútalo una vez más, y cuando
veas `clean (block)` habrás terminado. `enforce show` te dice cuál es el grado actual y dónde se acumulan los registros.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" enforce show
```

```text
enforcement: layers block · undeclared families: block (coverage: advisory)
ledger: ~/workspace/vault/projects/shop-web/measurements/violations.yaml
```

## Qué ha pasado

- **El verificador no guarda las reglas.** Al ejecutarse, `depcruise-layers.cjs` lee el `layer-rules.yaml` del kit y tu
  mapa de capas y construye a partir de ellos las reglas de prohibición. Si una regla cambia, no hace falta volver a
  copiar la plantilla.
- **Dos niveles de comprobación**: el hook de edición (`kb check-layer`) es la vía rápida que avisa al agente justo
  después de escribir, y dependency-cruiser, que se ejecuta en CI, da el veredicto de referencia. El hook de edición solo
  bloquea las infracciones que **ha creado esta edición**; las que ya estaban en el archivo solo las avisa.
- **Las reglas que la dirección de los imports no puede distinguir del todo** las cubre la regla de diff. Un archivo de
  ruta puede usar DataState para precargar en el servidor, así que, mirando solo la dirección del import, que un archivo
  de ruta llame a un hook de consulta de cliente (`use…Query`) no es una infracción. Por eso dependency-cruiser y el hook
  de edición lo dejan pasar, y lo detecta en las líneas nuevas la regla de diff que copiaste a la vez
  (`no-client-datastate-in-route`). La regla de diff la ejecutas en la lección 4.
- **El grado** decide cómo se trata una misma infracción.

  | Grado | Si aparece una infracción |
  |---|---|
  | `advisory` | Se registra y pasa |
  | `default` | Falla, salvo que exista una anulación (`.strata/gate-overrides.yaml`) con motivo y fecha límite, en cuyo caso pasa |
  | `block` | Falla |

  Una familia de reglas sin grado fijado es `block` (solo `coverage` y `stages` son la excepción y se limitan a avisar).
  Así el kit no libera en silencio lo que un verificador existente ya detenía.
- **Todas las ejecuciones se registran**, incluidas las limpias. Con los números acumulados en `violations.yaml` juzgas
  "las infracciones ya se mantienen en 0, así que podemos subir el grado". Subirlo también es una decisión, así que pasa
  por una propuesta y una aprobación.
- Con cualquier grado, la regla del agente es la misma: no escribir infracciones nuevas y, si acaba escribiendo una,
  informar de ello. El grado solo indica con cuánta fuerza bloquea el harness.

## Si te atascas

| Lo que ves | Qué hacer |
|---|---|
| El verificador falla buscando `scripts/strata/.strata/layer-map.yaml` | La plantilla busca el mapa junto a su propia carpeta. Pon `STRATA_LAYER_MAP=.strata/layer-map.yaml` delante del comando |
| El verificador no encuentra un módulo de YAML | `npm install --save-dev yaml` (o `js-yaml`) |
| `warn layer:unmapped-target` | Usaste un archivo que no recoge ninguna línea del mapa. Amplía el mapa o envíalo a una capa `_` |
| La ejecución envuelta falla aunque no hay infracción | El verificador no pudo arrancar o su configuración está rota. Eso es un error del verificador, no una infracción, así que falla incluso con `advisory`: el grado no oculta una comprobación rota |
| Hay demasiadas infracciones existentes | Empieza con `advisory`, observa los números y luego sube el grado. Las excepciones intencionadas se anotan en `exceptions:` del mapa junto con el id de la decisión que las fijó |

El procedimiento para subir de grado está aparte, en [Ascender de grado](../../guides/promote-a-grade.md).

## Siguiente lección

[4. Contrato de diseño](04-design-contract.md): con la comprobación de reglas de diff que copiaste en esta lección, ves
cómo se detectan los colores y espaciados escritos directamente en el código.
