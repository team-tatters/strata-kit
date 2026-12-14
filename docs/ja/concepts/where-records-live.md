---
title: 記録の置き場所
status: ready   # draft | ready — ready のページだけが公開されます
translated_from: e98fb4ce9082
---

# 記録の置き場所

> プロジェクトにキットを導入する前に、キットが作るファイルがどこに溜まり、何が git に入るのかを知りたい人のためのページです。読み終えると、自分のリポジトリに何がコミットされるのか、チームのリポジトリではどの配置を選ぶべきかを判断できるようになります。

## 概要

strata-kit が残すファイルは、性質によって三つの置き場所に分かれ、それぞれを Tier と呼びます。マシンごとに違い、いつでも作り直せるものは **Tier L**（プロジェクトの `.strata/local/`、git から除外）、そのプロジェクトの決定やルールのようにコードと一緒にレビューされるべきものは **Tier P**、セッションの記録やタスク、知識文書のような作業の履歴と協業の成果物は **Tier V**（vault）に置きます。

Tier P は二か所のどちらかに置かれます。コードリポジトリの中の `.strata/` に置く **embedded** が既定で、チームのリポジトリのように `.strata` をコミットしてはいけない場所では、vault の中に置く **detached** を使います。どちらの場合も、コードリポジトリに残すものは最小限にします。

## なぜ必要か

キットを作りはじめた頃は、セッションどうしで記録を共有するために、ハンドオフとタスクをコードリポジトリにコミットしていました。すると三つの問題が起きました。セッションごとに変わる記録のせいでコミットが多くなりすぎ、同じ内容がリポジトリと vault の二か所に残り、ツールごとに別の場所を原本と見なすことが起きたのです。

解決策は、作業の履歴をコードリポジトリの外（vault）に出し、リポジトリにはそのプロジェクトに結びついたガイダンスだけを残すことでした。履歴は vault の同期で共有し、コードリポジトリはコードとガイダンスが変わったときだけコミットされます。

## どう動くか

### 三つの置き場所

次の表は、置き場所ごとにファイルが置かれる場所、git に入るかどうか、何を入れるかを示しています。初めて見る言葉（配置マニフェスト、レイヤーマップ、オーバーライド、ベースライン）は[用語集](../glossary.md)で一行ずつ定義しています。

| 置き場所 | 場所 | git | 入れるもの |
|---|---|---|---|
| Tier L | `<プロジェクト>/.strata/local/` | 除外 | 進行中のタスクの状態、コンパクション（会話の圧縮）前のスナップショット、セッション記録のログ — マシンに結びつき、作り直せるもの |
| Tier P | embedded: `<プロジェクト>/.strata/` · detached: `$STRATA_VAULT/projects/<プロジェクト>/strata/` | 追跡 | 配置マニフェスト（`profile.yaml`）、決定レコードと索引、制約の一覧、レイヤーマップ、オーバーライドとベースライン |
| Tier V | `$STRATA_VAULT/projects/<プロジェクト>/` | vault の git | ハンドオフとセッション記録、タスクとオーダー、知識文書、企画、決定ノートとノードページ（生成物）、計測の記録 |

一行にまとめると、いつでも作り直せるなら L、プロジェクトに結びついたガイダンスなら P、作業の履歴や協業の成果物なら V です。

### vault

vault はプレーンな Markdown フォルダで、git リポジトリにしておくことを勧めます。Obsidian で開いて見ることもできます。複数のプロジェクトが一つの vault を共有し、プロジェクトごとに `projects/<名前>/` の下に `knowledge-base/`、`sessions/`、`tasks/` といったフォルダがあります。エンジンは `STRATA_VAULT` 環境変数でだけ vault を探し、場所を推測しません。

決定の原本は Tier P のレコードです。vault の `decisions/` にある決定ノートは、人が読んでリンクするためにレコードから生成するコピーなので、手で直しません。

### embedded と detached

Tier P をどこに置くかを**配置**と呼びます。二つの配置の違いは、コードリポジトリに何が残るかです。

| 配置 | Tier P の場所 | コードリポジトリに残るもの | 向いている場所 |
|---|---|---|---|
| embedded（既定） | `<プロジェクト>/.strata/` | `.strata/` の Tier P ファイルと、`.strata/local/` を除外する一行 | 個人のリポジトリや、チームがキットを採用したリポジトリ — Tier P をコードと同じ PR でレビューします |
| detached | `$STRATA_VAULT/projects/<プロジェクト>/strata/` | コミットは 0 件。git が無視する `.strata/local/` だけ | チームのリポジトリのように、`.strata` をコミットしてはいけない場所 |

どの配置かは `profile.yaml` マニフェストが決めます。このファイルは、embedded ならリポジトリの `.strata/profile.yaml`、detached なら vault の `projects/<プロジェクト>/strata/profile.yaml` にあります。そのため detached のプロジェクトは、新しいマシンでも vault を取ってくるだけで設定が戻ります。detached でリポジトリの痕跡を完全になくしたいときは、チームのリポジトリの `.gitignore` ではなく、個人のグローバル gitignore（`~/.config/git/ignore`）に `.strata/` を書きます。

### コードリポジトリには最小限だけ

ほかの人も一緒にコミットするリポジトリなら、キットがリポジトリの中に残すものは多くても二つです。CI が実行する検査の設定とテスト、そしてプロジェクトの id と配置を書いた `.strata/profile.yaml` です。エージェントのガイダンス（`AGENTS.md`、`CLAUDE.md`）、フック、スキル、決定レコード、ハンドオフは、チーム全体がキットを採用してその決定を記録するまでリポジトリの外に置きます。一人のガイダンスが他人の PR に紛れ込まないようにするためです。

このルールは採用型の must カード（ウィザードが採用するかを尋ねるカード、[カードと基本ルール](cards-and-constitution.md)）で、ウィザードで業務（会社）のプロジェクトだと答えると、オンの状態で提案されます。一人で使うリポジトリなら、embedded にして生成されたファイルをコミットしてかまいません。

## 例

同じ `shop-api` を二つの配置で作ると、ファイルは次のように置かれます。左右を比べると、detached ではコードリポジトリにコミットされるものが一つもないことが分かります。

```text
embedded (個人領域)                        detached
~/workspace/shop-api/                      ~/workspace/shop-api/
  .strata/profile.yaml        (コミット)      .strata/local/            (git が無視)
  .strata/decisions/…         (コミット)
  .strata/local/              (git が無視)  ~/workspace/vault/projects/shop-api/
~/workspace/vault/projects/shop-api/          strata/profile.yaml
  sessions/  tasks/  knowledge-base/          strata/decisions/…
  decisions/  (決定ノート、生成物)          sessions/  tasks/  knowledge-base/
                                              decisions/  (決定ノート、生成物)
```

左は個人領域（`--domain personal`）の様子です。業務領域（既定値）では、ウィザードが `.gitignore` を書いて、コードリポジトリに `.strata/profile.yaml` 一つだけがコミットされるようにします。上の「コードリポジトリには最小限だけ」を参照してください。

detached のプロジェクトを始めるときは、先に vault に Tier P の置き場所を作る必要があります。`kb vault-init` に `--detached` を付けると、その置き場所とマニフェストができます。

```text
$ "$STRATA_PYTHON" "$STRATA_KIT/kb" vault-init ~/workspace/vault --project shop-web --detached
…
created  projects/shop-web/strata/profile.yaml
```

このページのキットコマンドは `"$STRATA_PYTHON" "$STRATA_KIT/…"` と書いています。二つの値は Claude Code のセッションならプラグインが設定し、セッションの外では `sh <plugin>/hooks/run.sh where` が示します([インストール](../getting-started/01-install.md))。

## よくある誤解

- **「vault は決定の原本だ。」** 原本は常に Tier P のレコードです。detached のプロジェクトではその Tier P が vault の中にあるだけで、`decisions/` の決定ノートは配置にかかわらず生成されたコピーです。
- **「embedded のプロジェクトの決定は、記録すればすぐほかのマシンで見える。」** レコードはコードリポジトリにあるので、リポジトリにコミットして push しないとほかのマシンでは読めません。その間を埋めるために vault にも決定ノートを作り、セッションを閉じるときにコミットしていないレコードがあれば警告します。
- **「detached だとチームと何も共有できない。」** チームと共有すべき決定は、vault とは別にリポジトリの文書へ移せば済みます。CI が実行する検査の設定もリポジトリに置けます。
- **「ハンドオフをリポジトリにコミットしないと、ほかのマシンで続けられない。」** ハンドオフは vault に書き、vault の同期で移ります。コードリポジトリにコミットする必要はありません。

## 関連文書

先に[全体像](overview.md)を読んでいれば、このページの位置づけがつかめます。配置を決めたら、次のガイドへ進んでください。

- [チームのリポジトリで一人で使う](../guides/use-in-a-team-repo-alone.md) — detached の配置で、チームのリポジトリに痕跡を残さず導入する
- [ハンドオフと再開](../guides/handoff-and-resume.md) — vault に残した記録で、別のセッション・別のマシンから続ける
- [プロジェクトに導入する](../guides/set-up-a-project.md) — 配置を選んでプロジェクトを設定する全体の手順
- 配置ルールの原本: [データ配置の境界](../../../core/docs/ja/environment/data-placement.md)
