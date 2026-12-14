---
title: 最初のセッション
status: ready   # draft | ready — ready のページだけが公開されます
translated_from: 0f85efaa472b
---

# 最初のセッション

## 概要

[最初のプロジェクトにガイダンスを作る](02-first-project.md)を終え、初めてエージェントと一緒に作業してみる人のための文書です。最後まで進めると、セッションを一つ開いて閉じるまでの一巡りを自分で体験できます。

ガイダンスを作ったプロジェクトでセッションを開くと、冒頭にプロジェクトと守るべき must カード、次にやることを載せた[ヘッダー](../glossary.md)が表示されます。やりたいことをふだんの言葉で伝えると、[入口スキル](../glossary.md)がその作業を担当するスキルに振り分けます。この文書では、ヘッダーを読み、作業を一つ任せ、決定を一つ記録し、ハンドオフでセッションを閉じてから、次のセッションがその場所から続けるところまでを追います。

## 準備するもの

- [最初のプロジェクトにガイダンスを作る](02-first-project.md)を終えたプロジェクト
- Claude Code と strata-kit プラグイン

例は、注文・決済・返金の案内文書を書く `shop-docs` プロジェクトです。

このページのキットコマンドは `"$STRATA_PYTHON" "$STRATA_KIT/…"` と書いています。二つの値は Claude Code のセッションならプラグインが設定し、セッションの外では `sh <plugin>/hooks/run.sh where` が示します([インストール](01-install.md))。

## 手順

### 1. ヘッダーを読む

プロジェクトのフォルダで Claude Code を開きます。セッション開始フックが次のようなヘッダーを表示します（カードの一覧と一部の行は省略）。このセッションが何を守るべきで、どこから続けるべきかがすべてここにあるので、作業を任せる前に一度読みます。

```text
strata · project shop-docs · profile core.generic · domain personal · locale ja
must cards (12): rec.process.confirm-before-state-change, rec.decision.record-immediately, … · adopted: rec.kb.covers-owner, rec.kb.session-records-in-vault · conditional: rec.kb.generated-views, rec.kb.link-currency
waived should cards: none
restart signal: past about 400K tokens (limit 600K), or two failures on one hypothesis → wrap up, hand off, new session (rec.session.split-at-task-boundary)
core revision: <hash> · adapter revision: <hash> (kit now: <hash>)
next action: (no active task file — read-only, or a state-changing session that has not written one)
resume: no handoff at ~/workspace/vault/projects/shop-docs/sessions/latest.md and no active file — before asking, look in this repository: NOTES/HANDOFF/TODO-like files, git log -10, git branch
```

| 行 | 読み方 |
|---|---|
| 一行目 | プロジェクト id、プロファイル、業務か個人かの区分、セッションの言語 |
| `must cards` | このセッションが破ってはいけないカード。後ろに採用型（`adopted`）と条件付き（`conditional`）が別に表示されます |
| `waived should cards` | 理由を添えてオフにした should カード |
| `restart signal` | この合図が来たら、作業を整理してハンドオフし、新しいセッションを開きます |
| `core revision` | ガイダンスを作ったキットのリビジョンと、いまのキットのリビジョン。違っていたらガイダンスを作り直す時期です |
| `next action` | 進行中だったタスクファイルから読んだ次にやること |
| `resume` または `latest handoff` | 最後のハンドオフ。最初のセッションなのでまだありません |

ヘッダーは、エージェントとあなたが同じ事実から出発するためにあります。エージェントが最初の応答でヘッダーを繰り返し、今回のセッションの作業モード（読むだけか、このセッションで終わる変更か、複数のセッションにまたがる作業か）を明らかにするのも同じ理由です。

### 2. 作業を言葉で任せる

スキルの名前を覚える必要はありません。やりたいことを伝えます。

```text
> 返金案内の文書に部分返金の節を追加しよう
```

入口スキル `using-strata` がルーティング表から合うスキルを探し、「using <スキル> because <理由>」と知らせて、そのスキルの手順に従います。ファイルを直したりコミットしたりする前には、何をなぜ変えるのか、どう戻すのかを示して、あなたの確認を受けます。これは基本ルールの一つです。

### 3. 決定を一つ記録する

作業をしていると、これからの作業を縛る選択が出てきます。そうした選択を会話の中だけに置いておくと次のセッションのエージェントは知らずに通り過ぎてしまうので、決めたその場で記録します。

```text
> 部分返金は注文の明細単位で計算することにしよう。決済代行会社が明細単位の取り消ししか対応していないし、金額の比率で分けると端数の差が精算と合わなくなる
```

「〜することにしよう」のような言葉は `strata.decision` に振り分けられます。エージェントは決定と理由、検討して捨てた代替案を整理して示し、確認を受けてから決定 CLI を実行します。

```sh
"$STRATA_PYTHON" "$STRATA_KIT/kb" decision add --slug refund-partial --topic "返金の計算" \
    --decision "部分返金は注文の明細単位で計算する" \
    --reason "決済代行会社が明細単位の取り消ししか対応していない" \
    --alternative "金額の比率で分ける: 端数の差が精算と合わなくなる"
```

会話で伝えた理由は `--reason` に、捨てた代替案とその理由は `--alternative` に入ります。決定は一件につき一ファイルとして `.strata/decisions/` に残り、決定の一覧と vault の決定ノートはその記録から自動で作り直されます。詳しくは[決定を記録する](../guides/record-a-decision.md)にあります。

### 4. ハンドオフで閉じる

作業を止める時が来たら、こう伝えます。次のセッションのエージェントはこの会話を覚えていないので、続けるのに必要なものをいまファイルに残しておきます。

```text
> ハンドオフ
```

`strata.handoff` が vault の `projects/shop-docs/sessions/` にハンドオフファイルを作って埋めます。終えた作業とその証拠、進行中の作業、今回のセッションの決定、判断の過程、次のセッションが知っておくべき注意点が入ります。終わっていない作業には、何で止まっているのかと、何があれば進められるのかを一緒に書きます。

```yaml
in_progress:
  - description: "返金案内の文書の部分返金の節を書く"
    blocker: "送料の返金ルールがまだ決まっていない"
    unblocked_by: "決済担当の alice がルールを確認してくれたら"
```

閉じる前に、スキルがカバレッジゲート（変わったコードに、そのコードを担当する仕様があるかを見る検査）とリンク検査を実行し、結果をハンドオフに書きます。`sessions/latest.md` は、いま書いたハンドオフを指すようになります。最後にスキルは、ハンドオフの先頭の `next_session` に次のセッションのファイル名か `none` を埋めます。空のままでは閉じません。

決定レコードはプロジェクトリポジトリの `.strata/decisions/` にあるので、まだコミットしていない決定レコードがあればハンドオフが警告します。vault はセッションを閉じるときに同期されますが、プロジェクトリポジトリはそうではないので、ほかのマシンでも決定を読めるように決定レコードをコミットします。

### 5. 次のセッションで続ける

新しいセッションを開くと、ヘッダーの `resume:` の行が `latest handoff next:` の行に変わります。この行はハンドオフの `next_session` が埋まっているときに出て、いま書いたハンドオフを指しているかを見れば、記録が次のセッションまでつながったかが分かります。

```text
latest handoff next: none [sessions/session-2026-12-09-refund-guide.md]
```

エージェントはこのハンドオフを読み、進行中だった作業と、その作業が何で止まっているのかをヘッダーと一緒に示してから続けます。前の会話を覚えていなくても、同じ記録から出発するので同じ場所に戻ってきます。

## 終わったかを確認する

- プロジェクトの `.strata/decisions/` に決定ファイルが一つあり、`"$STRATA_PYTHON" "$STRATA_KIT/kb" decision list` にその決定が表示されます。
- vault の `projects/shop-docs/sessions/latest.md` が今回のセッションのハンドオフを指しています。
- 新しいセッションのヘッダーにそのハンドオフが表示されます。

## 次に読むもの

- [全体像](../concepts/overview.md) — いま見たものがなぜこう動くのかを説明します。
- [ハンドオフと再開](../guides/handoff-and-resume.md) — ハンドオフの各節と、コンテキストが圧縮されるときの動き。
- 同じ流れを企画と仕様、実装と検証まで続けて追うなら、[ツアー](../tour/index.md)を見てください。
