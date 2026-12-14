---
title: "2. フロントエンドのレイヤー"
sidebar: { order: 2 }
status: ready   # draft | ready — ready のページだけが公開されます
translated_from: bd0772ed7b63
---

# 2. フロントエンドのレイヤー

## このレッスンですること

レッスン 1 でガイダンスに書かれたレイヤーの順序は、まだ文章にすぎません。このレッスンでは、注文一覧の画面一つを実際にその八つの層に分けて置き、どのパスがどの層かを書いた**レイヤーマップ**（`.strata/layer-map.yaml`）を書きます。終えると、新しいファイルをどの層に置くかを自分で決められるようになり、マップがリポジトリを漏れなく覆っているかを確認できます。

レイヤーはフォルダ名ではなく役割です。「このファイルは何を知ってよいか」を決めるもので、マップはその役割をあなたのリポジトリの実際のパスに結び付けます。最後に、層ごとに決まった名前の形を破ったときに出る警告を一度見てみます。

## やってみる

### 八つの層

下の層ほど知っていることが少なくなります。各層は、レイヤールールの表が許した層だけを取り込んで使います。

| 層 | すること | `shop-web` では |
|---|---|---|
| Foundation | トークン、純粋関数、定数 | `src/foundation/tokens.css`, `money.util.ts`（ウォン表記） |
| Contract | DTO、キャッシュキー | `src/contracts/OrderDTO.ts`, `order.keys.ts` |
| DataState | サーバー状態、通信 | `src/data-state/order.service.ts`（fetch）, `useOrderListQuery.ts` |
| Primitive UI | ドメインを知らない部品 | `src/ui/primitives/Badge.tsx` |
| Semantic Component | 意味はあるがデータを呼ばないコンポーネント | `src/ui/semantic/OrderStatusBadge.tsx` |
| Feature Block | 一つのユースケースの画面の断片、データを集める場所 | `src/features/order/OrderListSection.tsx` |
| Route Surface | URL の入口、断片の配置、サーバー側の先読み | `app/orders/page.tsx` |
| App Shell | グローバルなプロバイダー、アプリのレイアウト | `app/layout.tsx`, `src/app-shell/QueryProvider.tsx` |

ファイルを全部見る必要はありません。層の分かれ方が分かる中心のファイル三つだけを見ます。データは DataState のフックが取得し、

```ts
// src/data-state/useOrderListQuery.ts
import { useQuery } from '@tanstack/react-query';
import { orderKeys } from '../contracts/order.keys';
import { fetchOrders } from './order.service';

export const useOrderListQuery = () => useQuery({ queryKey: orderKeys.list(), queryFn: fetchOrders });
```

Feature Block がそのフックと Semantic Component をまとめ、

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

Route Surface は断片を置くだけです（`주문` は韓国語で「注文」）。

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

`OrderStatusBadge` は状態の値を props で受け取り、`Badge` に意図（`intent="warning"` など）を渡すだけで、注文を取得しません。

### レイヤーマップ

Next.js の `app/` フォルダはフレームワークが決めた場所なので、キットの既定のフォルダ名（`src/routes/`）とは異なります。その差をマップが埋めます。上から順にパスの一部が一致するかを見て、**最初に一致した行**が層を決めます。そのため `app/layout.tsx` を `app/` より上に置きます。

`shop-web` のルートレイアウト（`app/layout.tsx`）は、グローバルなプロバイダー（`QueryProvider`）でアプリ全体を包むことだけをするので、App Shell
に置きます。URL 一つに付随する画面の断片を配置するレイアウト（`app/orders/layout.tsx` のようなもの）なら Route Surface です。
層はファイル名ではなく、そのファイルがすることで決めます。

すでにフォルダ構成があるリポジトリなら、マップを一から書かずに、プロファイルのテンプレート
`$STRATA_KIT/profiles/frontend.next-web/enforcement/layer-map.yaml.template` を `.strata/layer-map.yaml` にコピーし、コメントに
書かれた役割ごとの分類どおりにパスを直していけば十分です。テンプレートは `layout.tsx` を既定で Route Surface に置くので、ルート
レイアウトが上のようにプロバイダーだけを置くなら、その行を App Shell に移します。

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

マップを書き終えたら、リポジトリのすべてのコードファイルがどこかの行に一致するかを確かめます。マップから漏れたファイルはどの層か分からず、検査からも漏れるからです。

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" check-layer --audit
```

## こう表示されれば成功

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

出力の韓国語は、二行目が「コードファイル 11 · マップに一致 11 · 除外範囲 0 · 未対応 0」、三行目が「レイヤーマップが覆う割合 100%（未対応 0 ファイル、対象 11 ファイル = コード 11 − 除外範囲 0）」という意味です。覆う割合が 100% で `미대응 0`（未対応 0）なら成功です。数字はそのパスに一致するコードファイルの数です（`tokens.css` のようなスタイルファイルは数えません）。

### 命名ルール

層ごとに名前の形があります。わざと間違った名前を二つ作り、エージェントがファイルを書こうとするときに動く**命名フック**が何を言うかを見ます。`validate-naming` は、そのフックと同じ検査を手で実行するコマンドです。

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

出力は「Strata の命名規約の警告」です。一つ目は、コンポーネント `OrderListBlock` が禁止された接尾辞 `Block` で終わっていること、Feature Block は `{UseCase}Section`（形に応じて Panel・Dialog・Table）、描画の半分は `{Domain}{Purpose}View` にすることを伝えています。二つ目は、フック `useFetchOrders` が禁止された接頭辞 `useFetch` で始まっていること、HTTP 動詞は transport の語彙であり、代わりに `use{Entity}Query` · `use{Entity}{Action}Mutation` を使うことを伝えています。このように警告ごとに禁止された形と代わりの名前が一緒に出ます。どちらも警告にすぎないので、終了コードは 0 です。確認したら二つのファイルを消します。

## 何が起きたか

- **方向**: 各層が取り込んで使える層は、キットのレイヤールールファイル（`core/rules/layer-rules.yaml`）に書かれています。たとえば Semantic Component が使えるのは Foundation・Contract・Primitive UI だけで、DataState は使えません。意味のあるコンポーネントがデータを直接呼び始めると、props だけを受け取って描く部品ではなくなり、ほかの画面で再利用できなくなるからです。Route Surface は Foundation・Contract・DataState・Feature Block・App Shell を使えますが、DataState はサーバーで先読みするためだけに使います（`queryClient.prefetchQuery` で受け取り、`HydrationBoundary` で渡す）。ルートのファイルの中のクライアントの照会・変更フックは、レッスン 3 で一緒に付ける diff ルール（`no-client-datastate-in-route`）が捕まえます。レッスン 3 で方向のルールを破ってみます。
- **マップはプロジェクトのもの、ルールはキットのもの**です。ルールをリポジトリにコピーしないので、キットがルールを直せば、検査器を作り直さなくてもそれに追従します。あなたがマップを直すのは、パスが変わったときだけです。
- **Feature Block はドメイン同士で隔離されます。** `feature_root` 直下のフォルダ一つ（`order/`）が一つのドメインです。ほかのドメインの Section を取り込んで使わず、複数のドメインを一つの画面に集めるのは Route Surface の仕事です。
- **命名ルール**は、編集時に警告で知らせるだけです。`Block`・`Container`・`Partial` の代わりにユースケースの名前（`OrderListSection`）を、HTTP 動詞の代わりに `use{対象}Query` を使います。名前が層を表していてこそ、人もエージェントもファイル名を見ただけで置き場所が分かります。

## 詰まったら

| 表示されるもの | すること |
|---|---|
| `미대응 N`（未対応 N） | どの行にも一致しないコードファイルがあります。そのパスをマップに加えるか、検査しないパスなら `_` で始まる層（`_test` など）に送ります |
| ファイルが見当違いの層になる | 上にある、より短いパスが先に一致しています。具体的なパスを上に移します |
| `레이어 맵 없음`（レイヤーマップなし） | マップは `.strata/layer-map.yaml` に置きます |
| この層に合う名前が思い浮かばない | 名前が合わないときは、たいていファイルの置き場所が間違っています。何を知っているファイルなのかから見直します |

## 次のレッスン

[3. レイヤー検査器](03-layer-check.md) — いまは方向のルールを破っても何も防ぎません。次のレッスンで dependency-cruiser を取り付け、違反を一つわざと作って、それが捕まる様子を見ます。
