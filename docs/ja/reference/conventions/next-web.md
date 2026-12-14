---
title: Next.js · React の規約
status: ready   # draft | ready — ready のページだけが公開されます
translated_from: bb8f06cafcd6
---

# Next.js · React の規約

## 概要

Next.js・React で Web の画面を作る人が、コンポーネントをどの層に置き、状態をどこに置くかを引くページです。Next.js・React の Web フロントエンドはプロファイル `frontend.next-web` を使います。実際のプロジェクトで検査器を実行した記録がある active のプロファイルです。画面のコードは八つの層（Foundation → Contract → DataState → Primitive UI → Semantic Component → Feature Block → Route Surface → App Shell）に分け、ルートから画面まで一方向にだけ流れるようにします: route file → `Section` → `View` → Primitive。

最も重要なルールは状態の置き場所です。`Section`（Feature Block）が自分のユースケースの状態の持ち主で、サーバー状態のフック（DataState）を直接呼ぶのも Section です。`View`（Semantic Component）は props を受け取って描画するだけで、route file は params の解釈・認証ガード・metadata・サーバー側の先読み・Section の配置だけを行います。

レイヤーの方向は dependency-cruiser が CI で守り、静的解析では捉えられないもの（インラインの query key、デザイン属性の raw 値など）は、diff ルールが**新しく追加した行だけ**を検査して防ぎます。ルールの全体は [React の規約](../../../../profiles/frontend.next-web/docs/ja/frontend-react.md)、[Next.js の規約](../../../../profiles/frontend.next-web/docs/ja/frontend-next.md)、[Web レイヤーの説明](../../../../core/docs/ja/architecture/frontend-web.md)にあります。

## 表

層ごとに参照できる層は次のとおりです。表にない参照は禁止です。

| 層 | 参照できる層 |
|---|---|
| Foundation | なし |
| Contract | Foundation |
| DataState | Foundation, Contract |
| Primitive UI | Foundation |
| Semantic Component | Foundation, Contract, Primitive UI |
| Feature Block | Foundation, Contract, DataState, Primitive UI, Semantic Component |
| Route Surface | Foundation, Contract, DataState（サーバー側の先読みだけ）, Feature Block, App Shell |
| App Shell | Foundation, Contract, DataState, Primitive UI, Semantic Component |

コンポーネント名の接尾辞が層を表します。

| 接尾辞 | 層 | DataState の呼び出し | ルーターのフック |
|---|---|---|---|
| route file, `{Route}Page` | Route Surface | サーバー側の先読みだけ | 許可 |
| `{UseCase}Section` | Feature Block | 許可 | 禁止 — Page が渡す |
| `{UseCase}Panel` · `Dialog` · `Table` | Feature Block | 許可 | 禁止 |
| `{Domain}{Purpose}View` | Semantic Component | 禁止 | 禁止 |
| Primitive コンポーネント | Primitive UI | 禁止 | 禁止 |

## 補足

**サーバーコンポーネントとクライアントコンポーネント。** App Router では `page.tsx` と `layout.tsx` はサーバーコンポーネントで、状態と副作用を持つ `Section`・`View` は `'use client'` を付けたクライアントコンポーネントです。`'use client'` をどこに置くかで、その下のツリーが状態を持てるかが決まるので、境界は Route Surface と Feature Block の間に置きます。サーバーアクションは DataState の送信手段と見なします（[Next.js のドキュメント](https://nextjs.org/docs/app/getting-started/server-and-client-components)）。

**`page.tsx` での先読み。** Route Surface はデータを直接使いませんが、サーバーで先に読み込んでおくことは許可します。キーファクトリと DataState の照会オプションで `queryClient.prefetchQuery(...)` を呼び、結果を `HydrationBoundary` で渡すと、Section の同じ照会フックがそのキャッシュを引き継ぎます（[TanStack Query のドキュメント](https://tanstack.com/query/latest/docs/framework/react/guides/advanced-ssr)）。変更の呼び出しとクライアントのフックは引き続き禁止です。route ファイルの中のクライアントの照会・変更フックは、diff ルール（`no-client-datastate-in-route`）が新しい行で捕まえます。

**禁止された接尾辞とフックの名前。** `Container`・`Block`・`Partial` の接尾辞は使わず、`Section` を使います。サーバー状態のフックは `use{Entity}Query`・`use{Entity}{Action}Mutation` の形で、`useFetch`・`useGet`・`usePost`・`usePut`・`usePatch`・`useDelete` のように HTTP の動詞で始まる名前は使いません。HTTP の動詞は送信層の言葉だからです。

**Props の名前。** [React のイベントの慣習](https://react.dev/learn/responding-to-events)をもとに、prop の名前だけを見て、誰が状態を持っているか、どの方向に流れるか、値なのか振る舞いなのかがわかるように名付けます。親が持つ値は接頭辞のない名詞（`selectedIds`）、変更の要求は `on{State}Change`、イベントは `on{Event}`、複数の子が共有する値と変更の組は `{state}Control` のまとまりです。setter をそのまま渡す `set*` prop は使いません。コンポーネント内のハンドラーの名前は `handle{Event}` にして、子に渡す prop の名前（`on{Event}`）と区別します。

**Section の中に置くもの。** ローカル状態、副作用、その Section だけが使うフックは Section の中に置きます。フックに切り出すのは義務ではありません。外に切り出すのは、サービスの呼び出し（HTTP・ストア・外部 SDK）と、二つ以上の Section が使う加工ロジックだけです。

**検査器。** プロファイルの執行テンプレートは四つです。dependency-cruiser の設定（`depcruise-layers.cjs`, `depcruise-layers.core.cjs`）がキットのレイヤールールを読んで層間の import の方向を検査し、既存の違反が多ければベースラインを固定して新しい違反だけを防げます（`--ignore-known`）。diff ルールのスクリプト（`check-diff-rules.cjs`）はレイヤールールを読まず、自分のルールのまとまり（`diff-rules.json`）だけを読んで `git diff` の新しい行を検査します。最初から新しい行だけを見るので、ベースラインは要りません。既存のフォルダ構成を使うプロジェクトは、レイヤーマップのテンプレート（`layer-map.yaml.template`）から始めてパスを役割で分類します。適用の順序は[執行テンプレートの案内](../../../../profiles/frontend.next-web/enforcement/README.md)にあります。

**diff ルールが捉えるもの。** 既定のまとまりは、HTTP の動詞で始まるフックの名前、禁止されたコンポーネントの接尾辞、key ファクトリのファイル外のインライン `queryKey`、mutation フックの外の `invalidateQueries`、余白・文字サイズ・色のようなデザイン属性の raw 値、Foundation の外のパレットクラス、期限切れのトークン例外、新しい行の `any` を捉えます。実行中に計算される値には、同じ行かすぐ上の行に `@strata:computed {理由}` を、一度だけ使うデザインの値には `@strata:token-exception {理由} until YYYY-MM-DD` を付けます。

**Next なしで React を使うとき。** Vite のようなツールで React の画面を作る場合も、層と名前のルールはそのまま使います。抜けるのは Next 固有の部分（route file、サーバーコンポーネント、`page.tsx` での先読み）だけで、Route Surface はルーターの設定と画面の入口のコンポーネントになります。dependency-cruiser のテンプレートも同じように使えます。こうした画面のための別のプロファイルはまだありません。

**比較できる構造。** コミュニティの [Feature-Sliced Design](https://feature-sliced.design/) と対応させると、App Shell は app、Route Surface は pages、Feature Block は widgets と features、Semantic Component は entities の画面、DataState は entities・features の api と model、Primitive UI は shared/ui、Foundation は shared/lib・config です。違いは切る方向です。FSD はすべての層をドメインごとに切り、このキットの層はドメインを横断し、ドメインの隔離は Feature Block と DataState でだけ行います。

**プロファイルが既定でオンにするカード。** 「基盤からアプリシェルまでのフロントエンド層」と「デザイン値はトークンとバリアントから」の二枚が should として入ります。

**検査結果を記録する。** 二つの検査を `"$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family layers -- pnpm depcruise:layers` のように包むと、実行のたびに結果が vault に残ります。詳しくは[既存の検査器を包む](../../guides/wrap-an-existing-checker.md)にあります。このページのキットコマンドは `"$STRATA_PYTHON" "$STRATA_KIT/…"` と書いています。二つの値は Claude Code のセッションならプラグインが設定し、セッションの外では `sh <plugin>/hooks/run.sh where` が示します（[インストール](../../getting-started/01-install.md)）。
