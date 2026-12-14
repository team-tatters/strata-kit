---
title: "1. プロファイルを選ぶ"
sidebar: { order: 1 }
status: ready   # draft | ready — ready のページだけが公開されます
translated_from: 7a5b9dc20849
---

# 1. プロファイルを選ぶ

## このレッスンですること

Web コースは、共通コースを終えた人が、フロントエンドのリポジトリで変わる部分だけを身につけるコースです。このレッスンを終えると、Next.js のリポジトリに合ったガイダンスを作れるようになり、ウィザードがなぜそのプロファイルを選んだのか、プロファイルがガイダンスに何を加えたのかを説明できます。

手順は共通コースの [3. ガイダンスを作る](../common/03-guidance.md)と同じです（診断 → 提案 → 人の承認 → 生成）。違いは一つです。文書しかなかった `shop-docs` と違い、今回はウィザードがファイルを見て**プロファイル** `frontend.next-web` を見つけ出します。プロファイルは、スタックごとにまとめたカードの選択、レイヤーの順序、検査ツール、規約です（[用語集](../../glossary.md)）。このプロファイルを選ぶと、共通のカードにフロントエンドのカード二枚（レイヤー、デザイン契約）が加わり、ガイダンスにレイヤーの順序と検査ツールが書かれます。

共通コースを終えている前提なので、環境変数 `STRATA_KIT`・`STRATA_VAULT` が設定されている必要があります。

## やってみる

まず、vault に `shop-web` の記録がたまる場所を作ります。既存のファイルは上書きしないので、何度実行してもかまいません。

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" vault-init "$STRATA_VAULT" --project shop-web
```

次に、サンプルのリポジトリを作ります。実際のプロジェクトなら、`create-next-app` が作ったリポジトリをそのまま使えば十分です。下のように最小限のファイルだけでかまわないのは、ウィザードが Next.js かどうかを見分けるために見るのが、`next.config.*` ファイルと `package.json` の `"next"` 依存だけだからです。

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

（ページの中の `주문` は「注文」という意味の韓国語で、コースの実行例そのままにしています。）

### 診断

診断はリポジトリのファイルだけを読み、どのプロファイルが合うかと、ほかに何を尋ねるべきかを書き出します。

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

`matched_profiles` の下に、`frontend.next-web` と、そう判断した根拠（ファイル名、ファイルの内容）の二行が見えれば大丈夫です。

### 提案

共通コースで答えた内容をそのまま使い、`--profile frontend.next-web` だけを変えます。ウィザードはこの回答と診断結果からオンにするカードを選び、提案書を書きます。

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

出力の `?` の行はこのプロジェクトが答えられる質問で、`=` の行はプロジェクトの事実（vault を使うかどうかなど）から自動的に決まったカードです。`rec.data.soft-delete-only` の行の韓国語は、「『削除はソフトデリートのみ』カードをこのプロジェクトの must として採用しますか?」という質問です（`--locale ko` で実行したため韓国語で表示されています）。最後の `? enforcement` の行は、下の「何が起きたか」で説明します。

### 承認と生成

提案書 `.strata/kit/proposal.yaml` を読み、受け入れるなら一番下の `approved: false` を `approved: true` に変えてから、ガイダンスファイルを作ります。`verify` は、作られたガイダンスがサイズの予算内に収まり、承認した must カードがすべて載っているかを確認します。

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" generate . --apply
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" verify .
```

## こう表示されれば成功

`verify` の要点（抜粋）です。`budget: ok` と `approved_musts: 12` を見ます。

```text
always_loaded_total: 5539
budget_bytes: 12288
budget: ok
approved_musts: 12
trigger_samples: 8/8
```

そして、生成された `AGENTS.md` にフロントエンドのカード二枚（行末の `rec.frontend.…` の二つ）とレイヤーの節が入っていれば成功です。`## 레이어` は「レイヤー」の節で、`--locale ko` で生成したため見出しが韓国語になっています。

```text
## Should cards (on by default; full text in `$STRATA_KIT/core/cards/`)

`rec.context.entry-view-budget` · `rec.decision.extract-constraint` · `rec.kb.document-roles` · `rec.kb.update-in-place` · `rec.session.split-at-task-boundary` · `rec.spec.desired-vs-as-built` · `rec.structure.prepaid` · `rec.frontend.layered-surfaces` · `rec.frontend.design-contract`

## 레이어

- 프로필 레이어: `Foundation → Contract → DataState → Primitive UI → Semantic Component → Feature Block → Route Surface → App Shell` · 집행: dependency-cruiser
```

## 何が起きたか

- **診断**はファイルだけを見ます。`next.config.ts` があり、`package.json` に `"next"` があるので、`frontend.next-web` が合うと答えました。共通コースの `shop-docs` では `matched_profiles: {}` だった箇所です。
- **プロファイルが加えたカード二枚**は、どちらも should です。既定でオンになりますが、理由を書けばオフにできます（カードの強度は[カードと基本ルール](../../concepts/cards-and-constitution.md)を参照）。
  - `rec.frontend.layered-surfaces` — UI のコードを Foundation から App Shell まで八つの層に分け、各層は表が許した層だけを参照します（表は一本の列ではなくグラフです）。データの呼び出しは DataState に置き、ルートの画面は機能ブロックを配置し、サーバーで先読みできるだけで、ほかのものは持ちません。次の二つのレッスンのテーマです。
  - `rec.frontend.design-contract` — 色・間隔・文字サイズはトークンから取り、コンポーネントは任意の値ではなく名前の付いたバリアントを使います。レッスン 4 のテーマです。
- must カードの数（12）は共通コースと同じです。プロファイルは「どう働くか」を変えず、このスタックで「コードをどう分けるか」だけを加えます。
- **レイヤーの節**は、レイヤーの順序と検査ツール（dependency-cruiser）を書いたものです。エージェントはこの行を見て、新しいファイルをどの層に置くかを決めます。実際に防ぐのは、レッスン 3 で取り付ける検査器です。
- `? enforcement: none declared` — 検査の**等級**（検査結果がどれだけ強く作業を止めるか）をまだ決めていない、という意味です。決めていない検査グループは `block`（違反なら止める）として扱い、`coverage`・`stages` の二つだけは知らせるだけにします。レッスン 3 で等級を変えてみます。

## 詰まったら

| 表示されるもの | すること |
|---|---|
| `matched_profiles: {}` | リポジトリの最上位に `next.config.*` か `package.json`（`"next"` 依存）があるかを確かめます。モノレポなら、アプリのフォルダを対象に実行します |
| 二つ以上のプロファイルが合うという質問 | 主なスタックを一つ `--profile` で選びます |
| must が 12 ではない | `~/.strata/config.yaml` の `wizard.adopt_cards` に書いたカードは、すべてのプロジェクトで採用された状態で提案されます。その行の末尾に `default from user` が付いていれば、このケースです |
| 画面が一つだけのページ | レイヤーのカードが合わないケースです（カードの「当てはまらない場合」）。`--waive rec.frontend.layered-surfaces=理由` でオフにします |

## 次のレッスン

[2. フロントエンドのレイヤー](02-layers.md) — ガイダンスに書かれた八つの層に注文画面を実際に分けて置き、どのパスがどの層かを書くレイヤーマップを書きます。
