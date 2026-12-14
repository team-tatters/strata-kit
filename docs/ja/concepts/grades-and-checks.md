---
title: 検査と等級
status: ready   # draft | ready — ready のページだけが公開されます
translated_from: f67ad6130260
---

# 検査と等級

> すでに動いているプロジェクトでルールの検査をオンにしたい人のためのページです。読み終えると、検査結果がいつ作業を止めるのか、導入前からあった違反をどう扱うのか、等級をどんな順番で上げればよいのかを判断できるようになります。

## 概要

strata-kit の検査結果には、すべて等級が付きます。**advisory** は知らせるだけで作業を止めません。**default** は既定でブロックしますが、理由と期限を書いたオーバーライドがあれば通します。**block** はオーバーライドを受け付けず、常にブロックします。

等級は、プロジェクトが検査グループ（レイヤー、命名、カバレッジといったルールのまとまり）ごとに決めます。導入する前からあった抜けは**ベースライン**に入れて等級の対象から外し、新しく生まれた問題だけを数えます。すでに使っている検査器は変えずに `kb enforce run` で包み、等級を付けて実行の記録を残します。等級が決めるのはツールが作業を止めるかどうかだけで、エージェントが守るべきルールはどの等級でも同じです。

## なぜ必要か

すでに動いているプロジェクトで初めてルールの検査をオンにすると、たいてい数百件の違反が一気に出てきます。これをすべてブロックする検査としてオンにすると、その日から誰も作業できなくなり、結局は検査をオフにすることになります。逆に警告を出すだけの検査は誰も読まないので、違反が増えても気づけません。

等級は、その間に段階を設けます。最初は advisory でオンにして実際に何件出るのかの記録を集め、数字を見てから default に、さらに block に上げます。上げるたびに決定として残すので、なぜ今この強さなのかが後からでも分かります。

## どう動くか

### 三つの等級

| 等級 | 検査に引っかかると | オーバーライド |
|---|---|---|
| advisory | 結果を表示して通します | 必要ありません |
| default | 失敗します（終了コード 2 — CI やフックが止まります） | 理由と期限のあるオーバーライドがあれば通ります |
| block | 失敗します | 受け付けません |

### プロジェクトが等級を決める場所

等級は、プロジェクトの配置マニフェスト（`profile.yaml`、[記録の置き場所](where-records-live.md)）の `enforcement` 欄に、グループごとに書きます。ウィザードの `recommend` に `--enforce グループ=等級` を渡すと、この欄が埋まります。

```yaml
enforcement:
  layers: advisory     # 記録だけして作業は止めない
  naming: default      # オーバーライドがなければ失敗
  rules: block         # 失敗
```

ウィザードが知っているグループは `layers`、`naming`、`rules`、`coverage`、`links`、`stages` で、三つの境界検査のための `boundaries` もあります。書かれていないグループは block として扱います。すでにある検査器なら、プロジェクトが別に決めるまでは今までどおり作業を止めるままにしておく、という意味です。例外は `coverage`、`stages`、`boundaries` で、書かれていなければ advisory になります。カバレッジゲート（所有する文書なしに変更されたコードを数える検査、[仕様と収束](specs-and-convergence.md)）は導入前からあった抜けまですべて数えるので、最初からブロックすると作業ができなくなるからです。

### オーバーライド

default 等級の失敗を一時的に通すには、Tier P の `gate-overrides.yaml` にオーバーライドを書きます。理由（`reason`）と期限（`until`）が両方ないと効力がなく、期限を過ぎると効力を失って「期限切れのオーバーライド」と表示されます。

```yaml
overrides:
- {check: enforce, key: naming, reason: ベースラインを整理中, until: 2026-12-31, by: alice}
```

### ベースライン

ベースラインは「導入した日にすでにあった問題」の一覧です。ベースラインの中の問題は等級の対象にならず、ベースラインの外の新しい問題だけを数えます。カバレッジのベースラインは `kb coverage-gate --write-baseline` が Tier P の `coverage-baseline.yaml` に、リンクのベースラインは `kb link-check --write-baseline` が vault の `.kb/link-baseline.json` に書きます。抜けを直すたびに、ベースラインは小さくなっていきます。

### 既存の検査器を包む

キットはレイヤー検査器を新しく作らず、言語ごとにすでにあるツール（ArchUnit、dependency-cruiser、depguard など）を使います。`kb enforce run` はその検査器を変えずに包んで実行し、等級に応じて終了コードを決め、実行のたびに結果を vault の `projects/<プロジェクト>/measurements/violations.yaml` に一行ずつ追記します。違反がなかった実行も記録するので、「実行してクリーンだった」と「実行されなかった」を区別できます。

包む側は、検査器が違反を見つけたことと、検査器が壊れていることを区別します。決められた終了コード（既定は 1）で終わったときだけ違反として数えます。起動できなかったり設定が壊れていたりして失敗したものはどの等級でも失敗として扱うので、advisory が壊れた検査器を覆い隠すことはありません。何も検査できなかった実行もクリーンとは見なさず、違反と同じように等級に従って扱います。詳しい使い方は[既存の検査器を包む](../guides/wrap-an-existing-checker.md)にあります。

### 等級が縛るのはツールだけです

等級が決めるのは、検査ツールが作業を止めるかどうかです。エージェントが従うカードは等級にかかわらず同じです。たとえばレイヤー検査が advisory でも、エージェントは新しい違反を書いてはいけませんし、書いてしまったら報告しなければなりません。advisory は「守っても守らなくてもよい」ではなく、「まだ機械がブロックしていない」という意味です。

## 例

同じ違反でも、等級によって結果がどう分かれるかを見てみましょう。`shop-docs` プロジェクトが `layers` を advisory に決め、`naming` は書いていないとします。違反を出して終了コード 1 で終わる偽の検査器を、二つのグループで包んで実行します。`echo $?` は、包んだコマンドが返した終了コード、つまり CI が止まるかどうかを確かめるために見ます。

```text
$ "$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family layers --count-regex '(\d+) violations' -- sh -c 'echo "2 violations: order -> payment"; exit 1'
note   enforce layers — layers 위반 (exit 1, 2건) — 기록: ~/workspace/vault/projects/shop-docs/measurements/violations.yaml
2 violations: order -> payment
$ echo $?
0

$ "$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family naming -- sh -c 'echo "1 violations"; exit 1'
BLOCK  enforce naming — naming 위반 (exit 1) — 기록: ~/workspace/vault/projects/shop-docs/measurements/violations.yaml
1 violations
$ echo $?
2
```

出力の「위반」は違反、「2건」は 2 件、「기록」は記録先という意味です。`layers` は advisory なので違反 2 件を記録して通り、`naming` は書かれていないので block としてブロックされました。どちらの実行も記録に残っているので、数週間後に `kb enforce show` と `tools/doctor.py` で数字を見て、等級を上げるかどうかを決められます（[等級を上げる](../guides/promote-a-grade.md)）。

このページのキットコマンドは `"$STRATA_PYTHON" "$STRATA_KIT/…"` と書いています。二つの値は Claude Code のセッションならプラグインが設定し、セッションの外では `sh <plugin>/hooks/run.sh where` が示します([インストール](../getting-started/01-install.md))。

## よくある誤解

- **「オーバーライドは違反を永久に許す方法だ。」** オーバーライドには期限が必要で、期限を過ぎると再び失敗します。長く許す必要があるものなら、オーバーライドではなく決定によってルールを変えるべきです。
- **「検査器が失敗したら違反があるということだ。」** 違反として数えるのは、決められた終了コードと出力パターンに合ったときだけです。それ以外の失敗は検査器のエラーとして別に記録されます。
- **「最初から block でオンにしないとルールは守られない。」** 数字を知らずにブロックすると、検査をオフにすることになりがちです。新しいチームはすべての検査を advisory で始め、数字を見てから一段ずつ上げることを勧めます。

## 関連文書

カードが何を求めるかは[カードと基本ルール](cards-and-constitution.md)に、等級の対象になるレイヤーのルールそのものは[レイヤーと命名](layers-and-naming.md)にあります。実際に試すときは、次のガイドを順にたどってください。

- [既存の検査器を包む](../guides/wrap-an-existing-checker.md) — 使っている検査器に等級と記録を付ける
- [等級を上げる](../guides/promote-a-grade.md) — 溜まった記録を見て、advisory から default、block へ上げる
