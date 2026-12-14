---
title: "2. Capas de frontend"
sidebar: { order: 2 }
status: ready   # draft | ready — solo se publican las páginas ready
translated_from: bd0772ed7b63
---

# 2. Capas de frontend

## Qué harás en esta lección

El orden de capas que la lección 1 dejó escrito en la guía todavía es solo texto. En esta lección divides de verdad una
pantalla de lista de pedidos en esas ocho capas y escribes un **mapa de capas** (`.strata/layer-map.yaml`) que dice qué
ruta pertenece a qué capa. Al terminar podrás decidir por tu cuenta en qué capa va un archivo nuevo y comprobar que el
mapa cubre todo el repositorio.

Una capa es un rol, no un nombre de carpeta. Fija "qué puede saber este archivo", y el mapa une ese rol con las rutas
reales de tu repositorio. Al final verás una vez el aviso que aparece cuando un archivo incumple la forma de nombre que
espera su capa.

## Pruébalo

### Las ocho capas

Cuanto más abajo está una capa, menos sabe. Cada capa usa solo las capas que permite la tabla de las reglas de capas.

| Capa | Qué hace | En `shop-web` |
|---|---|---|
| Foundation | Tokens, funciones puras, constantes | `src/foundation/tokens.css`, `money.util.ts` (formato en wones) |
| Contract | DTO, claves de caché | `src/contracts/OrderDTO.ts`, `order.keys.ts` |
| DataState | Estado del servidor, transporte | `src/data-state/order.service.ts` (fetch), `useOrderListQuery.ts` |
| Primitive UI | Piezas que no saben nada del dominio | `src/ui/primitives/Badge.tsx` |
| Semantic Component | Componentes con significado que no piden datos | `src/ui/semantic/OrderStatusBadge.tsx` |
| Feature Block | Un trozo de pantalla para un caso de uso; donde se reúnen los datos | `src/features/order/OrderListSection.tsx` |
| Route Surface | La entrada de una dirección; coloca los trozos, precarga del lado del servidor | `app/orders/page.tsx` |
| App Shell | Proveedores globales, layout de la aplicación | `app/layout.tsx`, `src/app-shell/QueryProvider.tsx` |

No hace falta leer todos los archivos. Mira solo los tres archivos clave que muestran cómo se dividen las capas. El hook
de DataState trae los datos,

```ts
// src/data-state/useOrderListQuery.ts
import { useQuery } from '@tanstack/react-query';
import { orderKeys } from '../contracts/order.keys';
import { fetchOrders } from './order.service';

export const useOrderListQuery = () => useQuery({ queryKey: orderKeys.list(), queryFn: fetchOrders });
```

el Feature Block une ese hook con un Semantic Component,

```tsx
// src/features/order/OrderListSection.tsx
'use client';
import { formatWon } from '../../foundation/money.util';
import { useOrderListQuery } from '../../data-state/useOrderListQuery';
import { OrderStatusBadge } from '../../ui/semantic/OrderStatusBadge';

export function OrderListSection() {
  const { data = [] } = useOrderListQuery();
  return (
    <ul>
      {data.map((o) => (
        <li key={o.id}>
          {o.customer} · {formatWon(o.amount)} <OrderStatusBadge status={o.status} />
        </li>
      ))}
    </ul>
  );
}
```

y la Route Surface solo coloca el trozo.

```tsx
// app/orders/page.tsx
import { OrderListSection } from '../../src/features/order/OrderListSection';

export default function OrdersPage() {
  return (
    <main>
      <h1>주문</h1>
      <OrderListSection />
    </main>
  );
}
```

`OrderStatusBadge` recibe el valor del estado como props y se limita a pasar una intención (como `intent="warning"`) a
`Badge`; no trae pedidos.

### El mapa de capas

La carpeta `app/` de Next.js es un lugar que decide el framework, así que no coincide con el nombre de carpeta por
defecto del kit (`src/routes/`). El mapa salva esa diferencia. Las líneas se revisan desde arriba buscando una parte de
la ruta que coincida, y **la primera línea que coincide** decide la capa. Por eso `app/layout.tsx` va encima de `app/`.

El layout raíz de `shop-web` (`app/layout.tsx`) solo envuelve toda la aplicación con el proveedor global
(`QueryProvider`), así que va en App Shell. Si fuera un layout que coloca trozos de pantalla de una sola dirección (como
`app/orders/layout.tsx`), sería Route Surface: la capa no la decide el nombre del archivo, sino lo que hace ese archivo.

En un repositorio que ya tiene estructura de carpetas, no escribas el mapa desde cero: copia la plantilla del perfil
`$STRATA_KIT/profiles/frontend.next-web/enforcement/layer-map.yaml.template` a `.strata/layer-map.yaml` y ve corrigiendo
las rutas según la clasificación por funciones que indican sus comentarios. La plantilla pone `layout.tsx` en Route
Surface por defecto, así que si tu layout raíz solo tiene proveedores, como arriba, mueve esa línea a App Shell.

```yaml
# .strata/layer-map.yaml
variant: web
feature_root: "src/features/"

mappings:
  - { path: "src/foundation/",     layer: "Foundation" }
  - { path: "src/contracts/",      layer: "Contract" }
  - { path: "src/data-state/",     layer: "DataState" }
  - { path: "src/ui/primitives/",  layer: "Primitive_UI" }
  - { path: "src/ui/semantic/",    layer: "Semantic_Component" }
  - { path: "src/features/",       layer: "Feature_Block" }
  - { path: "app/layout.tsx",      layer: "App_Shell" }
  - { path: "src/app-shell/",      layer: "App_Shell" }
  - { path: "app/",                layer: "Route_Surface" }

exceptions: []
```

Cuando termines el mapa, comprueba que todos los archivos de código del repositorio caen en alguna línea. Un archivo que
el mapa no recoge no tiene capa conocida, así que también se queda fuera de las comprobaciones.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" check-layer --audit
```

## Qué deberías ver

```text
check-layer audit — ~/workspace/shop-web/.strata/layer-map.yaml
  코드 파일 11 · 맵에 걸림 11 · 제외 범위 0 · 미대응 0
[strata] coverage: 레이어 맵이 덮는 비율 100% (미대응 0파일, 대상 11파일 = 코드 11 − 제외 범위 0)
       1  src/foundation/  → Foundation
       2  src/contracts/  → Contract
       2  src/data-state/  → DataState
       1  src/ui/primitives/  → Primitive_UI
       1  src/ui/semantic/  → Semantic_Component
       1  src/features/  → Feature_Block
       1  app/layout.tsx  → App_Shell
       1  src/app-shell/  → App_Shell
       2  app/  → Route_Surface
```

La salida está en coreano. En español, la segunda línea dice "archivos de código 11 · recogidos por el mapa 11 ·
excluidos 0 · sin asignar 0", y la tercera da la proporción que cubre el mapa. Una cobertura del 100% y `미대응 0` (sin
asignar 0) significan que está hecho. Cada número es la cantidad de archivos de código que recoge esa ruta (los archivos
de estilo como `tokens.css` no se cuentan).

### Reglas de nombres

Cada capa tiene una forma de nombre. Crea dos nombres incorrectos a propósito y mira qué dice el **hook de nombres**,
que se ejecuta cuando el agente va a escribir un archivo. `validate-naming` ejecuta a mano la misma comprobación que ese
hook.

```sh
$ printf "export function OrderListBlock() { return null }\n" > src/features/order/OrderListBlock.tsx
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" validate-naming src/features/order/OrderListBlock.tsx
$ printf "export const useFetchOrders = () => null\n" > src/data-state/useFetchOrders.ts
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" validate-naming src/data-state/useFetchOrders.ts
```

```text
⚠ Strata 네이밍 컨벤션 경고 — OrderListBlock.tsx
  레이어: Feature_Block
  → 컴포넌트 'OrderListBlock' 이 금지 접미 'Block' 로 끝납니다 — Feature Block 은 {UseCase}Section(형태별 Panel·Dialog·Table), 렌더 절반은 {Domain}{Purpose}View
⚠ Strata 네이밍 컨벤션 경고 — useFetchOrders.ts
  레이어: DataState
  → 훅 'useFetchOrders' 이 금지 접두 'useFetch' 로 시작합니다 — HTTP 동사는 transport 어휘입니다. 대안: use{Entity}Query · use{Entity}{Action}Mutation
```

Cada aviso indica la forma prohibida junto con un nombre alternativo. En español: el primero dice que el componente
termina en el sufijo prohibido `Block` y que un Feature Block debe ser `{UseCase}Section` (o Panel, Dialog, Table según
la forma); el segundo dice que el hook empieza por el prefijo prohibido `useFetch` porque los verbos HTTP son
vocabulario de transporte, y propone `use{Entity}Query` o `use{Entity}{Action}Mutation`. Los dos son solo avisos, así
que el código de salida es 0. Cuando los hayas visto, borra los dos archivos.

## Qué ha pasado

- **Dirección**: las capas que puede usar cada capa están escritas en el archivo de reglas de capas del kit
  (`core/rules/layer-rules.yaml`). Por ejemplo, Semantic Component solo puede usar Foundation, Contract y Primitive UI,
  no DataState. En cuanto un componente con significado empieza a pedir datos directamente, deja de ser una pieza que
  solo recibe props y dibuja, y ya no se puede reutilizar en otras pantallas. Route Surface puede usar Foundation,
  Contract, DataState, Feature Block y App Shell, pero DataState solo para precargar en el servidor (obtener con
  `queryClient.prefetchQuery` y pasar con `HydrationBoundary`). Los hooks de consulta y mutación de cliente dentro de un
  archivo de ruta los detecta la regla de diff (`no-client-datastate-in-route`) que se añade en la lección 3. En la
  lección 3 incumples a propósito la regla de dirección.
- **El mapa es del proyecto; las reglas son del kit.** Las reglas no se copian a tu repositorio, así que cuando el kit
  corrige una regla, el verificador la sigue sin tener que regenerarlo. Tú solo cambias el mapa cuando cambian las rutas.
- **Los Feature Block están aislados por dominio.** Cada carpeta justo debajo de `feature_root` (`order/`) es un
  dominio. Una Section no usa la Section de otro dominio; reunir varios dominios en una pantalla es trabajo de la Route
  Surface.
- **Las reglas de nombres** solo avisan mientras editas. En lugar de `Block`, `Container` o `Partial`, usa un nombre de
  caso de uso (`OrderListSection`); en lugar de verbos HTTP, usa `use{Objeto}Query`. Cuando un nombre deja ver su capa,
  personas y agentes saben dónde va un archivo solo por su nombre.

## Si te atascas

| Lo que ves | Qué hacer |
|---|---|
| `미대응 N` (sin asignar N) | Hay archivos de código que no caen en ninguna línea. Añade esa ruta al mapa o, si es una ruta que no se debe comprobar, envíala a una capa cuyo nombre empiece por `_` (como `_test`) |
| Un archivo acaba en la capa equivocada | Una ruta más corta situada más arriba coincidió antes. Sube la ruta más específica |
| `레이어 맵 없음` (no hay mapa de capas) | El mapa va en `.strata/layer-map.yaml` |
| No se te ocurre un nombre que encaje en esta capa | Si el nombre no encaja, normalmente el archivo está en el lugar equivocado. Empieza por ver qué sabe el archivo |

## Siguiente lección

[3. Verificador de capas](03-layer-check.md): ahora mismo nada te impide incumplir las reglas de dirección. En la
siguiente lección conectas dependency-cruiser y creas una infracción a propósito para ver cómo se detecta.
