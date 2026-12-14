---
title: "2. 프론트엔드 레이어"
sidebar: { order: 2 }
status: ready   # draft | ready — ready 만 공개된다
---

# 2. 프론트엔드 레이어

## 이 레슨에서 할 일

1 레슨에서 지침에 적힌 레이어 순서는 아직 글일 뿐입니다. 이 레슨에서는 주문 목록 화면 하나를 그 여덟 층에 실제로
나눠 놓고, 어느 경로가 어느 층인지 적은 **레이어 맵**(`.strata/layer-map.yaml`)을 씁니다. 마치면 새 파일을 어느 층에
둘지 스스로 정할 수 있고, 맵이 저장소를 빠짐없이 덮는지 확인할 수 있습니다.

레이어는 폴더 이름이 아니라 역할입니다. "이 파일은 무엇을 알아도 되나" 를 정하는 것이고, 맵은 그 역할을 여러분
저장소의 실제 경로에 잇습니다. 끝에서는 층마다 정해진 이름 모양을 어겼을 때 나오는 경고를 한 번 봅니다.

## 해 보기

### 여덟 층

아래쪽 층일수록 아는 것이 적습니다. 각 층은 레이어 규칙의 표가 허용한 층만 가져다 씁니다.

| 층 | 하는 일 | `shop-web` 에서 |
|---|---|---|
| Foundation | 토큰, 순수 함수, 상수 | `src/foundation/tokens.css`, `money.util.ts`(원화 표기) |
| Contract | DTO, 캐시 키 | `src/contracts/OrderDTO.ts`, `order.keys.ts` |
| DataState | 서버 상태, 전송 | `src/data-state/order.service.ts`(fetch), `useOrderListQuery.ts` |
| Primitive UI | 도메인을 모르는 부품 | `src/ui/primitives/Badge.tsx` |
| Semantic Component | 뜻이 있지만 데이터를 부르지 않는 컴포넌트 | `src/ui/semantic/OrderStatusBadge.tsx` |
| Feature Block | 쓰임새 하나의 화면 조각, 데이터를 모으는 곳 | `src/features/order/OrderListSection.tsx` |
| Route Surface | 주소의 입구, 조각 배치, 서버 측 미리 받기 | `app/orders/page.tsx` |
| App Shell | 전역 공급자, 앱 레이아웃 | `app/layout.tsx`, `src/app-shell/QueryProvider.tsx` |

파일을 다 볼 필요는 없습니다. 층이 어떻게 나뉘는지 드러나는 핵심 파일 셋만 봅니다. 데이터는 DataState 훅이 가져오고,

```ts
// src/data-state/useOrderListQuery.ts
import { useQuery } from '@tanstack/react-query';
import { orderKeys } from '../contracts/order.keys';
import { fetchOrders } from './order.service';

export const useOrderListQuery = () => useQuery({ queryKey: orderKeys.list(), queryFn: fetchOrders });
```

Feature Block 이 그 훅과 Semantic Component 를 묶고,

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

Route Surface 는 조각을 놓기만 합니다.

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

`OrderStatusBadge` 는 상태 값을 props 로 받아 `Badge` 에 의도(`intent="warning"` 같은)를 넘길 뿐, 주문을 가져오지 않습니다.

### 레이어 맵

Next.js 의 `app/` 폴더는 프레임워크가 정한 자리라 키트의 기본 폴더 이름(`src/routes/`)과 다릅니다. 맵이 그 차이를
메웁니다. 위에서부터 경로의 일부가 맞는지 보고, **처음 맞는 줄**이 층을 정합니다. 그래서 `app/layout.tsx` 를
`app/` 보다 위에 둡니다.

`shop-web` 의 루트 레이아웃(`app/layout.tsx`)은 전역 공급자(`QueryProvider`)로 앱 전체를 감싸는 일만 하므로 App Shell
로 둡니다. 주소 하나에 딸린 화면 조각을 배치하는 레이아웃(`app/orders/layout.tsx` 같은)이라면 Route Surface 입니다 —
층은 파일 이름이 아니라 그 파일이 하는 일로 정합니다.

이미 폴더 구조가 있는 저장소라면 맵을 처음부터 쓰지 말고 프로필의 템플릿
`$STRATA_KIT/profiles/frontend.next-web/enforcement/layer-map.yaml.template` 을 `.strata/layer-map.yaml` 로 복사해, 주석에
적힌 역할별 분류대로 경로를 고쳐 나가면 됩니다. 템플릿은 `layout.tsx` 를 기본으로 Route Surface 에 두니, 루트
레이아웃이 위처럼 공급자만 둔다면 그 줄을 App Shell 로 옮깁니다.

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

맵을 다 썼으면 저장소의 모든 코드 파일이 어느 줄엔가 걸리는지 봅니다. 맵에 빠진 파일은 어느 층인지 알 수 없어
검사에서도 빠지기 때문입니다.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" check-layer --audit
```

## 이렇게 보이면 된 것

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

덮는 비율 100% 와 `미대응 0` 이면 된 것입니다. 숫자는 그 경로에 걸리는 코드 파일 수입니다(`tokens.css` 같은 스타일
파일은 세지 않습니다).

### 이름 규칙

층마다 이름 모양이 있습니다. 일부러 틀린 이름 둘을 만들어, 에이전트가 파일을 쓰려 할 때 도는 **이름 훅**이 무엇을
말하는지 봅니다. `validate-naming` 은 그 훅과 같은 검사를 손으로 돌리는 명령입니다.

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

경고마다 금지된 모양과 대안 이름이 함께 나옵니다. 둘 다 경고일 뿐이라 종료 코드는 0 입니다. 확인했으면 두 파일을
지웁니다.

## 무슨 일이 일어났나

- **방향**: 각 층이 가져다 쓸 수 있는 층은 키트의 레이어 규칙 파일(`core/rules/layer-rules.yaml`)에 적혀 있습니다. 예를 들어
  Semantic Component 는 Foundation·Contract·Primitive UI 만 쓸 수 있고 DataState 는 쓸 수 없습니다. 뜻 있는 컴포넌트가
  데이터를 직접 부르기 시작하면 props 만 받아 그리는 부품이 아니게 되어, 다른 화면에서 다시 쓸 수 없기 때문입니다.
  Route Surface 는 Foundation·Contract·DataState·Feature Block·App Shell 을 쓸 수 있지만, DataState 는 서버에서 미리
  받는 데만 씁니다(`queryClient.prefetchQuery` 로 받아 `HydrationBoundary` 로 넘기기). 라우트 파일 안의 클라이언트
  조회·변경 훅은 3 레슨에서 함께 붙이는 diff 규칙(`no-client-datastate-in-route`)이 잡습니다. 3 레슨에서 방향 규칙을 어겨 봅니다.
- **맵은 프로젝트의 것, 규칙은 키트의 것**입니다. 규칙을 저장소에 복사하지 않으니, 키트가 규칙을 고치면 검사기가
  다시 만들 것 없이 따라갑니다. 여러분은 경로가 바뀔 때만 맵을 고칩니다.
- **Feature Block 은 도메인끼리 격리됩니다.** `feature_root` 바로 아래 폴더 하나(`order/`)가 도메인입니다. 다른 도메인의
  Section 을 가져다 쓰지 않고, 여러 도메인을 한 화면에 모으는 일은 Route Surface 가 합니다.
- **이름 규칙**은 편집할 때 경고로만 알려 줍니다. `Block`·`Container`·`Partial` 대신 쓰임새 이름(`OrderListSection`)을,
  HTTP 동사 대신 `use{대상}Query` 를 씁니다. 이름이 층을 드러내야 사람과 에이전트가 파일 이름만 보고 자리를 압니다.

## 막히면

| 보이는 것 | 할 일 |
|---|---|
| `미대응 N` | 어느 줄에도 걸리지 않는 코드 파일이 있습니다. 그 경로를 맵에 더하거나, 검사하지 않을 경로라면 `_` 로 시작하는 층(`_test` 같은)으로 보냅니다 |
| 파일이 엉뚱한 층으로 잡힌다 | 위쪽의 더 짧은 경로가 먼저 걸린 것입니다. 구체적인 경로를 위로 올립니다 |
| `레이어 맵 없음` | 맵은 `.strata/layer-map.yaml` 에 둡니다 |
| 이 층에 맞는 이름이 떠오르지 않는다 | 이름이 안 맞으면 대개 파일의 자리가 틀린 것입니다. 무엇을 아는 파일인지부터 봅니다 |

## 다음 레슨

[3. 레이어 검사기](03-layer-check.md) — 지금은 방향 규칙을 어겨도 아무것도 막지 않습니다. 다음 레슨에서
dependency-cruiser 를 붙이고, 위반 하나를 일부러 만들어 잡히는 모습을 봅니다.
