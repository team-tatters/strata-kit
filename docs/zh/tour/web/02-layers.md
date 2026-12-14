---
title: "2. 前端分层"
sidebar: { order: 2 }
status: ready   # draft | ready — 只有 ready 页面会公开
translated_from: bd0772ed7b63
---

# 2. 前端分层

## 本课要做的事

第 1 课里写进指引的层顺序目前还只是文字。本课把一个订单列表画面实际拆分到那八个层中，并编写说明哪个路径属于哪一层的
**层映射**（`.strata/layer-map.yaml`）。学完后，你能自己决定新文件放在哪一层，也能确认映射是否毫无遗漏地覆盖了整个仓库。

层不是文件夹名，而是角色。它规定的是“这个文件可以知道什么”，而映射把这些角色连到你仓库里的实际路径上。
最后还会看一次违反各层规定的命名形式时出现的警告。

## 动手试试

### 八个层

越往下的层知道得越少。每一层只能使用层规则表所允许的层。

| 层 | 职责 | 在 `shop-web` 中 |
|---|---|---|
| Foundation | 令牌、纯函数、常量 | `src/foundation/tokens.css`、`money.util.ts`（韩元金额格式） |
| Contract | DTO、缓存键 | `src/contracts/OrderDTO.ts`、`order.keys.ts` |
| DataState | 服务器状态、传输 | `src/data-state/order.service.ts`（fetch）、`useOrderListQuery.ts` |
| Primitive UI | 不了解领域的基础部件 | `src/ui/primitives/Badge.tsx` |
| Semantic Component | 有业务含义但不调用数据的组件 | `src/ui/semantic/OrderStatusBadge.tsx` |
| Feature Block | 一个用例的画面片段，汇集数据的地方 | `src/features/order/OrderListSection.tsx` |
| Route Surface | 地址的入口，摆放片段，服务端预取 | `app/orders/page.tsx` |
| App Shell | 全局 provider、应用布局 | `app/layout.tsx`、`src/app-shell/QueryProvider.tsx` |

不必看完所有文件。只看能体现层如何划分的三个核心文件。数据由 DataState 的钩子获取，

```ts
// src/data-state/useOrderListQuery.ts
import { useQuery } from '@tanstack/react-query';
import { orderKeys } from '../contracts/order.keys';
import { fetchOrders } from './order.service';

export const useOrderListQuery = () => useQuery({ queryKey: orderKeys.list(), queryFn: fetchOrders });
```

Feature Block 把这个钩子和 Semantic Component 组合起来，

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

Route Surface 只负责摆放片段。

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

`OrderStatusBadge` 只是通过 props 接收状态值，再把意图（如 `intent="warning"`）传给 `Badge`，它并不获取订单。

### 层映射

Next.js 的 `app/` 文件夹是框架规定的位置，与工具包默认的文件夹名（`src/routes/`）不同。映射填补了这个差别。
它从上往下检查路径的一部分是否匹配，由**第一个匹配的行**决定层。所以 `app/layout.tsx` 要放在 `app/` 之前。

`shop-web` 的根布局（`app/layout.tsx`）只负责用全局提供者（`QueryProvider`）包住整个应用，所以放在 App Shell。如果是摆放某个地址所属画面片段的布局（比如 `app/orders/layout.tsx`），就是 Route Surface——层不是由文件名决定的，而是由这个文件做的事决定的。

如果仓库已经有文件夹结构，不必从头写映射，而是把配置文件的模板 `$STRATA_KIT/profiles/frontend.next-web/enforcement/layer-map.yaml.template` 复制为 `.strata/layer-map.yaml`，再按注释中写的按职责分类逐步修改路径即可。模板默认把 `layout.tsx` 放在 Route Surface，如果根布局像上面那样只放提供者，就把那一行移到 App Shell。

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

写完映射后，确认仓库里所有代码文件都能被某一行匹配到。映射遗漏的文件无法判断属于哪一层，也就会被检查漏掉。

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" check-layer --audit
```

## 看到这些就对了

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

输出是韩语：第二行的意思是“代码文件 11 · 映射匹配 11 · 排除范围 0 · 未对应 0”，第三行给出映射覆盖的比例。
覆盖率 100% 且 `미대응 0`（未对应 0）就算完成。数字是该路径匹配到的代码文件数（`tokens.css` 这类样式文件不计入）。

### 命名规则

每一层都有自己的命名形式。故意建两个名字不对的文件，看看智能体要写文件时运行的**命名钩子**会说什么。
`validate-naming` 是手动运行与该钩子相同检查的命令。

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

每条警告都会同时给出被禁止的形式和替代名称。第一条说组件以被禁止的后缀 `Block` 结尾，Feature Block 应命名为
`{UseCase}Section`（按形式也可以是 Panel、Dialog、Table）；第二条说钩子以被禁止的前缀 `useFetch` 开头，因为 HTTP 动词属于传输层词汇，
建议改用 `use{Entity}Query` 或 `use{Entity}{Action}Mutation`。两条都只是警告，所以退出码为 0。看过之后，删掉这两个文件。

## 发生了什么

- **方向**：每一层可以使用哪些层，写在工具包的层规则文件（`core/rules/layer-rules.yaml`）里。例如
  Semantic Component 只能使用 Foundation、Contract、Primitive UI，不能使用 DataState。有含义的组件一旦开始直接调用数据，
  就不再是只接收 props 来绘制的部件，无法在其他画面中复用。Route Surface 可以使用 Foundation、Contract、DataState、
  Feature Block、App Shell，但 DataState 只用于在服务端预取（用 `queryClient.prefetchQuery` 获取，再交给 `HydrationBoundary`）。
  路由文件中的客户端查询、变更钩子，由第 3 课一起接入的 diff 规则（`no-client-datastate-in-route`）拦下。第 3 课会故意违反方向规则。
- **映射属于项目，规则属于工具包。** 规则不会复制到仓库里，所以工具包修改规则后，检查器无需重新生成就会跟着变化。
  你只需要在路径变化时修改映射。
- **Feature Block 按领域相互隔离。** `feature_root` 正下方的一个文件夹（`order/`）就是一个领域。不使用其他领域的
  Section，把多个领域汇集到一个画面上的工作由 Route Surface 来做。
- **命名规则**只在编辑时以警告提示。用用例名（`OrderListSection`）代替 `Block`、`Container`、`Partial`，
  用 `use{对象}Query` 代替 HTTP 动词。名字体现出层，人和智能体只看文件名就知道它的位置。

## 遇到问题时

| 看到的内容 | 怎么做 |
|---|---|
| `미대응 N`（未对应 N） | 有代码文件没有匹配任何一行。把该路径加入映射；如果是不需要检查的路径，就把它归到以 `_` 开头的层（如 `_test`） |
| 文件被归到了错误的层 | 上方更短的路径先匹配上了。把更具体的路径往上移 |
| `레이어 맵 없음`（没有层映射） | 映射放在 `.strata/layer-map.yaml` |
| 想不出适合这一层的名字 | 名字对不上，通常是文件的位置放错了。先看这个文件知道些什么 |

## 下一课

[3. 层检查器](03-layer-check.md)——现在即使违反方向规则，也什么都不会被阻止。下一课接上
dependency-cruiser，故意制造一个违规，看看它被抓住的样子。
