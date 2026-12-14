---
title: "3. レイヤー検査器"
sidebar: { order: 3 }
status: ready   # draft | ready — ready のページだけが公開されます
translated_from: a7b8ba95701c
---

# 3. レイヤー検査器

## このレッスンですること

レッスン 2 で決めたレイヤーの方向は、いまは守ってくださいという言葉にすぎず、破っても何も防ぎません。このレッスンでは、そのルールを実際に判定する検査器 dependency-cruiser を取り付けます。終えると、レイヤー違反がどこでどう捕まるかが分かり、プロジェクトの事情に合わせて検査の強さを決められるようになります。

まず、props だけを受け取るべき Semantic Component がデータのフックを直接呼ぶ違反をわざと作り、検査器と編集フックがそれを捕まえる様子を見ます。次に、同じ違反を残したまま検査の**等級**を `advisory`（知らせるだけ）→ `default`（理由と期限を書いたオーバーライドがなければ止める）→ `block`（常に止める）と変えていき、結果がどう変わるかを見ます（[用語集](../../glossary.md)）。

## やってみる

### 検査器を取り付ける

dependency-cruiser と YAML パーサーを開発依存として入れ、プロファイルが用意している検査器のテンプレート四つをリポジトリにコピーします。

```sh
$ npm install --save-dev dependency-cruiser yaml
$ mkdir -p scripts/strata
$ E="$STRATA_KIT/profiles/frontend.next-web/enforcement"
$ for f in depcruise-layers.cjs depcruise-layers.core.cjs check-diff-rules.cjs diff-rules.json; do
    cp "$E/$f.template" "scripts/strata/$f"; done
```

`package.json` の `scripts` に二行を加えます。テンプレートはレイヤーマップを自分のフォルダの隣で探すので、`scripts/strata/` に置いたなら `STRATA_LAYER_MAP` でマップの場所を教えます。二行目はレッスン 4 で使います。

```json
"depcruise:layers": "STRATA_LAYER_MAP=.strata/layer-map.yaml depcruise --config scripts/strata/depcruise-layers.cjs src app",
"check:diff-rules": "node scripts/strata/check-diff-rules.cjs --base-ref main"
```

まず、検査器が正しく取り付けられたか、レッスン 2 のコードがきれいかを確かめます。

```sh
$ npm run depcruise:layers
```

```text
✔ no dependency violations found (12 modules, 12 dependencies cruised)
```

括弧の中の数字はリポジトリのファイル構成によって違います。違反がないと出たら、ここまでをコミットしておきます。次の節でこの状態に戻ってきます。

### 違反を一つ作る

状態バッジが注文 id だけを受け取って状態を自分で探してくるようにしたくなったとして、Semantic Component である `OrderStatusBadge` がデータのフックを
直接呼ぶように変えます。レッスン 2 で見たとおり Semantic Component は DataState を使えないので、ルール違反です。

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

どのファイルがどのファイルを取り込んで引っかかったのかが一行で出て、終了コードは 1 です。エージェントがファイルを直した直後に動く**編集フック**も、同じ違反を見ます。`check-layer` は、そのフックを手で実行するコマンドです。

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

出力は「Strata のレイヤー違反 — 書き込み後に検出」で、現在のレイヤー（`현재 레이어`）、参照できるレイヤー（`참조 가능`）、そして「Semantic_Component から DataState は参照できない。許可されているのは…」という違反の内容を示しています。編集フックは、いまの層が使える層の一覧まで見せてくれます。終了コードは 2 で、Claude Code ではこのメッセージがそのままエージェントに返り、エージェントが自分で直すことになります。

### 等級を変えてみる

検査器を `kb enforce run` で包んで実行すると、結果を vault の違反記録に残し、プロジェクトが決めた等級に従って止めるかどうかを決めます。等級の違いを見るため、違反はそのままにして実行します。

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" enforce run --family layers -- npm run --silent depcruise:layers
```

```text
BLOCK  enforce layers — layers 위반 (exit 1) — 기록: ~/workspace/vault/projects/shop-web/measurements/violations.yaml
…
```

行頭の `BLOCK` が判定です（`위반` は「違反」、`기록` は「記録」）。等級を決めたことがないので `block` として扱われ、終了コード 2 で止まりました。既存のコードに違反が多く、すぐには直せないプロジェクトなら `advisory` で始めます。等級もガイダンスの一部なので、ウィザードの提案書に書いて承認を経ます。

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

ウィザードは承認済みの提案書には手を付けず、隣に `proposal.next.yaml` を作ります。何が変わるかを差分で確かめます。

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

変わるのは等級の一行と承認の印だけです。受け入れるなら新しい提案書に置き換えて承認し、もう一度生成してから、同じ検査をもう一度実行します。

```sh
$ mv .strata/kit/proposal.next.yaml .strata/kit/proposal.yaml   # そして approved: true
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" generate . --apply
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" enforce run --family layers -- npm run --silent depcruise:layers
```

```text
note   enforce layers — layers 위반 (exit 1) — 기록: ~/workspace/vault/projects/shop-web/measurements/violations.yaml
…
```

同じ違反なのに、今回は `note` として記録するだけで、終了コード 0 で通過します。同じ方法で `--enforce layers=default` を適用して実行し直すと、次のようになります。

```text
FAIL   enforce layers — layers 위반 (exit 1) — 기록: ~/workspace/vault/projects/shop-web/measurements/violations.yaml (default: 사유·기한으로 덮어쓸 수 있음)
…
```

`FAIL` は失敗ですが、行末の案内（`사유·기한으로 덮어쓸 수 있음` は「理由と期限でオーバーライドできる」）のとおり、理由と期限を書いた**オーバーライド**があれば通過します。ここで違反を直します。データは Feature Block である `OrderListSection` が取ってきて、バッジに状態の値を props で渡せば済みます。ここではバッジのファイルを
元に戻します。

```sh
$ git checkout src/ui/semantic/OrderStatusBadge.tsx
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" enforce run --family layers -- npm run --silent depcruise:layers
```

## こう表示されれば成功

```text
enforce layers: clean (default)

✔ no dependency violations found (12 modules, 12 dependencies cruised)
```

括弧の中は、いま適用されている等級です。`--enforce layers=block` まで上げてもう一度実行し、`clean (block)` と出れば完了です。いまの等級が何で、記録がどこにたまるかは `enforce show` で確かめます。

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" enforce show
```

```text
enforcement: layers block · undeclared families: block (coverage: advisory)
ledger: ~/workspace/vault/projects/shop-web/measurements/violations.yaml
```

## 何が起きたか

- **検査器はルールを抱えていません。** `depcruise-layers.cjs` は実行時にキットの `layer-rules.yaml` とあなたのレイヤーマップを読み、禁止ルールを組み立てます。ルールが変わっても、テンプレートをコピーし直す必要はありません。
- **二重の確認**: 編集フック（`kb check-layer`）はエージェントが書いた直後に知らせる速い経路で、CI で動く dependency-cruiser が正本の判定です。編集フックが止めるのは、今回の編集が**新しく作った**違反だけで、ファイルにもともとあった違反は知らせるだけです。
- **import の方向だけでは見分けきれないルール**は diff ルールが受け持ちます。ルートのファイルはサーバーで先読みするために DataState を
  取り込んで使えるので、ルートのファイルがクライアントの照会フック（`use…Query`）を呼ぶことは、import の方向だけでは違反に
  なりません。そのため dependency-cruiser と編集フックは通し、一緒にコピーした diff ルール（`no-client-datastate-in-route`）が
  新しい行で捕まえます。diff ルールはレッスン 4 で実行してみます。
- **等級**は、同じ違反をどう扱うかを決めます。

  | 等級 | 違反が出たら |
  |---|---|
  | `advisory` | 記録だけして通過 |
  | `default` | 失敗。ただし、理由と期限を書いたオーバーライド（`.strata/gate-overrides.yaml`）があれば通過 |
  | `block` | 失敗 |

  等級を決めていない検査グループは `block` です（`coverage`・`stages` だけは例外で、知らせるだけです）。既存の検査器が止めていたものを、キットが黙って緩めないためです。
- **すべての実行が記録されます**。きれいな実行も含めてです。`violations.yaml` にたまった数字を見て、「もう違反が 0 のまま保たれているので上げてよい」と判断します。上げることも決定なので、提案書を経て承認します。
- どの等級でも、エージェントのルールは同じです — 新しい違反を書かず、書くことになったら報告します。等級は、ハーネスがどれだけ強く止めるかにすぎません。

## 詰まったら

| 表示されるもの | すること |
|---|---|
| 検査器が `scripts/strata/.strata/layer-map.yaml` を探して失敗する | テンプレートはマップを自分のフォルダの隣で探します。コマンドの前に `STRATA_LAYER_MAP=.strata/layer-map.yaml` を付けます |
| 検査器が YAML モジュールを見つけられない | `npm install --save-dev yaml`（または `js-yaml`） |
| `warn layer:unmapped-target` | マップのどの行にも一致しないファイルを取り込みました。マップを広げるか、`_` の層に送ります |
| 包んだ実行が、違反ではないのに失敗する | 検査器が起動できなかったか、設定が壊れています。これは違反ではなく検査器のエラーなので、`advisory` でも失敗します — 壊れた検査を等級が隠すことはありません |
| 既存の違反が多すぎる | `advisory` で始め、数字を見てから上げます。意図した例外は、マップの `exceptions:` にその例外を決めた決定の id と一緒に書きます |

等級を上げる手順は[等級を上げる](../../guides/promote-a-grade.md)に別にあります。

## 次のレッスン

[4. デザイン契約](04-design-contract.md) — このレッスンで一緒にコピーした diff ルールの検査で、色や間隔をコードに直接書くとどう捕まるかを見ます。
