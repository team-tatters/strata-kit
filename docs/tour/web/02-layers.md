---
title: "2. Frontend layers"
sidebar: { order: 2 }
status: ready   # draft | ready — only ready pages are published
translated_from: bd0772ed7b63
---

# 2. Frontend layers

## What you will do in this lesson

The layer order written into the guidance in lesson 1 is still only text. In this lesson you divide one order-list
screen into those eight layers and write a **layer map** (`.strata/layer-map.yaml`) that says which path belongs to which
layer. By the end you can decide for yourself which layer a new file belongs in, and check that the map covers the
whole repository.

A layer is a role, not a folder name. It settles "what is this file allowed to know", and the map connects that role to
the real paths in your repository. At the end you see, once, the warning that appears when a file breaks the name shape
its layer expects.

## Try it

### Eight layers

The lower the layer, the less it knows. Each layer uses only the layers the table in the layer rules allows.

| Layer | What it does | In `shop-web` |
|---|---|---|
| Foundation | Tokens, pure functions, constants | `src/foundation/tokens.css`, `money.util.ts` (won formatting) |
| Contract | DTOs, cache keys | `src/contracts/OrderDTO.ts`, `order.keys.ts` |
| DataState | Server state, transport | `src/data-state/order.service.ts` (fetch), `useOrderListQuery.ts` |
| Primitive UI | Parts that know nothing of the domain | `src/ui/primitives/Badge.tsx` |
| Semantic Component | Components with meaning that do not fetch data | `src/ui/semantic/OrderStatusBadge.tsx` |
| Feature Block | A screen piece for one use case; where data is gathered | `src/features/order/OrderListSection.tsx` |
| Route Surface | The entry for an address; arranges pieces; prefetches on the server | `app/orders/page.tsx` |
| App Shell | Global providers, app layout | `app/layout.tsx`, `src/app-shell/QueryProvider.tsx` |

You do not need to read every file. Look only at the three key files that show how the layers divide. The DataState
hook fetches the data,

```ts
// src/data-state/useOrderListQuery.ts
import { useQuery } from '@tanstack/react-query';
import { orderKeys } from '../contracts/order.keys';
import { fetchOrders } from './order.service';

export const useOrderListQuery = () => useQuery({ queryKey: orderKeys.list(), queryFn: fetchOrders });
```

the Feature Block ties that hook to a Semantic Component,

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

and the Route Surface only places the piece.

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

`OrderStatusBadge` takes the status value as props and only passes an intent (such as `intent="warning"`) to `Badge`;
it does not fetch orders.

### The layer map

Next.js's `app/` folder is a place the framework decides, so it differs from the kit's default folder name
(`src/routes/`). The map bridges that gap. Lines are checked from the top for a matching part of the path, and **the
first matching line** decides the layer. That is why `app/layout.tsx` sits above `app/`.

The root layout of `shop-web` (`app/layout.tsx`) does nothing but wrap the whole app in the global provider
(`QueryProvider`), so it goes in App Shell. A layout that arranges the screen pieces of one address (such as
`app/orders/layout.tsx`) would be Route Surface — a layer is decided by what the file does, not by its name.

If the repository already has a folder structure, do not write the map from scratch: copy the profile's template
`$STRATA_KIT/profiles/frontend.next-web/enforcement/layer-map.yaml.template` to `.strata/layer-map.yaml` and adjust the
paths following the role-by-role classification in its comments. The template puts `layout.tsx` in Route Surface by
default, so if your root layout holds only providers as above, move that line to App Shell.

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

When the map is written, check that every code file in the repository is caught by some line. A file the map misses has
no known layer, so it also drops out of the checks.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" check-layer --audit
```

## What you should see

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

The output is in Korean: the second line reads "code files 11 · caught by the map 11 · excluded 0 · unmapped 0", and
the third gives the share the map covers. A coverage of 100% and `미대응 0` (unmapped 0) mean you are done. Each number is
the count of code files caught by that path (style files such as `tokens.css` are not counted).

### Naming rules

Each layer has a name shape. Create two deliberately wrong names and see what the **naming hook**, which runs when the
agent is about to write a file, says. `validate-naming` runs the same check as that hook by hand.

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

Each warning names the forbidden shape and the alternative. The first says the component ends in the forbidden suffix
`Block` and a Feature Block should be `{UseCase}Section` (or Panel, Dialog, Table by form); the second says the hook
starts with the forbidden prefix `useFetch` because HTTP verbs are transport vocabulary, and suggests
`use{Entity}Query` or `use{Entity}{Action}Mutation`. Both are only warnings, so the exit code is 0. Once you have seen
them, delete the two files.

## What happened

- **Direction**: the layers each layer may use are written in the kit's layer rules file
  (`core/rules/layer-rules.yaml`). For example, Semantic Component may use only Foundation, Contract and Primitive UI,
  not DataState. Once a meaningful component starts calling data directly, it is no longer a part that only draws the
  props it receives, and it cannot be reused on another screen. Route Surface may use Foundation, Contract, DataState,
  Feature Block and App Shell, but it uses DataState only to prefetch on the server (fetch with
  `queryClient.prefetchQuery` and pass it down with `HydrationBoundary`). Client query and mutation hooks inside a route
  file are caught by the diff rule attached in lesson 3 (`no-client-datastate-in-route`). In lesson 3 you break the
  direction rule on purpose.
- **The map belongs to the project; the rules belong to the kit.** The rules are not copied into your repository, so
  when the kit fixes a rule, the checker follows without being regenerated. You change the map only when paths change.
- **Feature Blocks are isolated by domain.** Each folder directly under `feature_root` (`order/`) is a domain. A Section
  does not use another domain's Section; gathering several domains on one screen is the Route Surface's job.
- **Naming rules** only warn while you edit. Instead of `Block`, `Container` or `Partial`, use a use-case name
  (`OrderListSection`); instead of HTTP verbs, use `use{Target}Query`. When a name reveals its layer, people and agents
  know a file's place from its name alone.

## If you get stuck

| What you see | What to do |
|---|---|
| `미대응 N` (unmapped N) | Some code file is caught by no line. Add its path to the map, or, if the path should not be checked, send it to a layer whose name starts with `_` (such as `_test`) |
| A file lands in the wrong layer | A shorter path higher up matched first. Move the more specific path up |
| `레이어 맵 없음` (no layer map) | Put the map at `.strata/layer-map.yaml` |
| No name fits this layer | When the name does not fit, the file's place is usually wrong. Start from what the file knows |

## Next lesson

[3. Layer checker](03-layer-check.md) — right now nothing stops you from breaking the direction rules. In the next
lesson you attach dependency-cruiser and create one violation on purpose to watch it get caught.
