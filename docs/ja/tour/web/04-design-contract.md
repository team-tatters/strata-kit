---
title: "4. デザイン契約"
sidebar: { order: 4 }
status: ready   # draft | ready — ready のページだけが公開されます
translated_from: fb4ab4af49bc
---

# 4. デザイン契約

## このレッスンですること

レッスン 1 でプロファイルが加えた二枚目のカードは、デザイン契約です。色・間隔・文字サイズは**トークン**（名前を付けて一か所に集めたデザインの値）から取り、コンポーネントは任意の値を使わない、という約束です。このレッスンを終えると、その約束がコードでどう守られるかが分かり、本当に必要な例外を期限付きで残せるようになります。

注文の合計を表示するコンポーネントを一つ追加しながら、デザインカンプの色と余白をコードに直接書いてみます。レッスン 3 で一緒にコピーしておいた **diff ルール**の検査が、新しく追加した行からその値を見つけ出すのを見て、トークンに置き換えて通過させます。

## やってみる

### トークン

`shop-web` のトークンは、一番下の層である Foundation にあります。トークンは二段です。実際の値を持つ原値（検査メッセージでは T1）にはパレットの名前を、その原値を指すエイリアス（T2）には**用途の意味**を付けます。コンポーネントはエイリアスだけを使います。

```css
/* src/foundation/tokens.css */
:root {
  --blue-60: #2f6fde;
  --gray-10: #f4f5f7;
  --gray-70: #4a4f57;
  --space-2: 8px;
  --space-3: 12px;

  --color-surface-default: var(--gray-10);
  --color-text-muted: var(--gray-70);
  --color-action-primary-bg: var(--blue-60);
}
```

### 値を直接書いたコンポーネント

diff ルールは基準ブランチ（`main`）との差分だけを見るので、新しいブランチで作業します。合計のコンポーネントを作りながら、カンプで見た色と余白をそのまま書き写しました（`합계` は「合計」、コミットメッセージの `주문 합계` は「注文の合計」です）。

```sh
$ git checkout -b order-total
```

```tsx
// src/ui/semantic/OrderTotal.tsx
import { formatWon } from '../../foundation/money.util';

export function OrderTotal({ amount }: { amount: number }) {
  return (
    <p className="rounded-[6px] bg-[#f4f5f7]" style={{ color: '#4a4f57', padding: '12px' }}>
      합계 {formatWon(amount)}
    </p>
  );
}
```

```sh
$ git add -A && git commit -m "주문 합계"
$ npm run --silent check:diff-rules
```

```text
❌ diff rule violations: 3

src/ui/semantic/OrderTotal.tsx:5  [no-arbitrary-design-value] Do not use raw arbitrary values in spacing, font size, line height, radius, shadow or z-index utilities — use an alias token class or a variable reference (p-[--space-3], p-(--space-3), p-[var(--space-3)]) …
    <p className="rounded-[6px] bg-[#f4f5f7]" style={{ color: '#4a4f57', padding: '12px' }}>
src/ui/semantic/OrderTotal.tsx:5  [no-arbitrary-color-value] Do not use raw color arbitrary values (bg-[#fff], text-[rgb(…)]) in color utilities — use an alias color class or bg-[var(--…)] …
    <p className="rounded-[6px] bg-[#f4f5f7]" style={{ color: '#4a4f57', padding: '12px' }}>
src/ui/semantic/OrderTotal.tsx:5  [no-raw-style-value] Do not use raw values for design properties of a style object (color, margin/padding/gap, fontSize/lineHeight, borderRadius, boxShadow, zIndex) — use 'var(--…)' or a token constant. …
    <p className="rounded-[6px] bg-[#f4f5f7]" style={{ color: '#4a4f57', padding: '12px' }}>
```

違反ごとに、ファイルと行、ルール名、代わりに使う方法が出ます。一行で三つのルールに引っかかりました。角の半径 `rounded-[6px]`、背景色 `bg-[#f4f5f7]`、そしてスタイルオブジェクトの `color`・`padding` です。

### トークンに置き換える

色と余白にはすでにエイリアスがあるので、それを指せば済みます。半径のトークンはまだないので Foundation に一つ加え、コンポーネントがその変数を指すように直します。

```css
/* src/foundation/tokens.css — :root の中に一行 */
  --radius-sm: 6px;
```

```tsx
<p className="rounded-[--radius-sm] bg-[var(--color-surface-default)]" style={{ color: 'var(--color-text-muted)', padding: 'var(--space-3)' }}>
```

```sh
$ git add -A && git commit -m "주문 합계: 토큰으로"
$ npm run --silent check:diff-rules
```

## こう表示されれば成功

```text
✅ diff rules passed (10 added lines, 13 rules)
```

`tokens.css` に原値（`6px`）を加えた行は引っかかりません。原値は Foundation にだけあるべきもので、ルールも `foundation/` フォルダは検査しません。

レッスン 3 のように結果を記録し、等級に従って止めるようにするには、`kb enforce run` で包んで実行します。diff ルールは `rules` 検査グループに属します。このグループの等級を決めたことがないので、`block` として判定されます。

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" enforce run --family rules -- npm run --silent check:diff-rules
```

```text
enforce rules: clean (block)
✅ diff rules passed (10 added lines, 13 rules)
```

## 何が起きたか

- **新しい行だけを見ます。** `check-diff-rules.cjs` は、`main` との差分で追加された行にだけルールを適用します。すでに値が埋め込まれている既存のコードはそのままにして、新しく書くコードから契約を守らせるためのツールです。
- **トークンを二段に分ける理由**: `--gray-70` のような原値はパレットの名前で、`--color-text-muted` は意図です。コンポーネントが意図だけを指していれば、ダークモードやブランドの変更はエイリアスの値を変えるだけで済みます。デザイナー・エージェント・コードが同じ語彙（エイリアスの名前）で話せるようになることが、より大きな利点です。
- **パレットのクラスも原値です。** Tailwind の `text-gray-700` のようなクラスをコンポーネントで使うと、別のルールが捕まえます（例文の韓国語は「返金は 3 営業日以内に処理されます。」です）。

  ```text
  src/ui/semantic/RefundNotice.tsx:2  [no-primitive-token-class] T1 (palette scale) classes are not allowed in components — use alias classes (bg-surface-*, text-*-muted …) (frontend-tokens.md). Adjust the pattern to the project's palette names
      return <p className="text-gray-700">환불은 3영업일 안에 처리됩니다.</p>;
  ```

- **ルールの対象外のもの**: 幅・高さ・位置のような配置の値（`w-[320px]`）、値 `0`、エイリアス変数を指す任意値は捕まえません。見た目（色・文字・内側の余白・枠線）はトークンの仕事で、配置はレイアウトの仕事だからです。
- このレッスンでは `diff-rules.json` の既定のルールだけを使いました。ルールは JSON にあり、スクリプトはルールを知りません — パレットの名前が違うなら、そのファイルのパターンをプロジェクトに合わせて直します。

## 詰まったら

本当に必要な例外は、コードにコメントの**マーカー**（`@strata:…` で始まるコメント）を付けて残します。

| 表示されるもの | すること |
|---|---|
| 本当に一度しか使わない値だ | 同じ行かすぐ上の行に `@strata:token-exception <理由> until YYYY-MM-DD` を付けます。理由が空だったり日付が過ぎていたりすると効果がありません |
| 実行時に測る値だ（仮想スクロールの位置、測った幅） | `@strata:computed <理由>` を付けます。期限はありません。パレットのクラスには効果がありません |
| `[token-exception-expiry] token-exception expired` | 例外の期限が過ぎています。その値をエイリアスに昇格させる（新しいエイリアスは決定として記録）か、消します。このルールは、変わっていない行も含めてすべての追跡ファイルを見ます |
| 同じ値が何か所にも必要だ | 例外を増やさず、エイリアスを一つ作ります |
| 基準ブランチが `main` ではない | `--base-ref <ブランチ>` を変えます。コミットしていないファイル一つだけを見るなら `--file <パス>` |

例外を付けた様子です。期限内なら検査は通過します（コメントは「年末イベントのバナーの色 — デザインがエイリアスを決めるまで」という意味です）。

```text
// @strata:token-exception 연말 행사 배너 색 — 디자인이 alias 를 정하기 전까지 until 2030-12-31
return <p className="bg-[#ff5a00]">환불은 3영업일 안에 처리됩니다.</p>;
```

```text
✅ diff rules passed (4 added lines, 13 rules)
```

同じ例外の期限が過ぎると（日付をすでに過ぎた日に変えてみればすぐ確かめられます）例外は効力を失い、もとの違反と期限切れが一緒に捕まります。一時的に置いた値がそのまま固まらないようにする仕組みです。

```text
❌ diff rule violations: 2

src/ui/semantic/RefundNotice.tsx:3  [no-arbitrary-color-value] Do not use raw color arbitrary values (bg-[#fff], text-[rgb(…)]) in color utilities …
src/ui/semantic/RefundNotice.tsx:2  [token-exception-expiry] token-exception expired — promote it to an alias (DEC) or remove the value (core/docs/en/conventions/strata-markers.md)
```

## 次のレッスン

Web コースはここまでです。プロファイルを選び、レイヤーを分け、検査器を取り付けて等級を決め、デザインの値をトークンにまとめる流れを一通り試しました。

- バックエンドも扱うなら [API コース](../api/01-profile.md)に進みます。同じ流れを Kotlin・Spring のリポジトリで行います。
- 検査の等級を実際のプロジェクトで上げる手順は[等級を上げる](../../guides/promote-a-grade.md)に、すでに使っている検査器をキットにつなぐ方法は[既存の検査器を包む](../../guides/wrap-an-existing-checker.md)にあります。
- デザイン契約の全体（バリアントの軸、組み合わせの妥当性、カンプとコードの整合）は、キットのリポジトリにあるフロントエンドのデザイン契約の文書（`core/docs/ja/architecture/frontend-design-contract.md`）にあります。
