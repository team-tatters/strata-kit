---
title: "1. インストール"
sidebar: { order: 1 }
status: ready   # draft | ready — ready のページだけが公開されます
translated_from: 462e6ea4e161
---

# 1. インストール

## このレッスンですること

ツアーの最初のレッスンです。strata-kit を初めて使う人が、ツアーについていく準備を終えることが目標です。このレッスンを
終えると、あなたのマシンに次の三つが揃います。

- **Claude Code の strata-kit プラグイン** — セッションを開くたびにキットを呼び出してくれるつなぎ。キットのツールとエンジンも一緒に入っています
- **vault**（`~/workspace/vault`）— セッションの記録と文書が積み重なっていく Markdown フォルダ
- **キットのクローン**（`~/workspace/strata-kit`）— ツアーは何が起きているかを見せるためにキットのコマンドをターミナルで直接実行するので、キットのリポジトリを一つ取得しておきます

プラグインはコマンド二行で、vault とキットのクローンはインストールスクリプト一行で作ります。準備するものは Claude Code、git、
[uv](https://docs.astral.sh/uv/) です。

## やってみる

まずプラグインをインストールします。最初のコマンドは strata-kit の公開リポジトリをプラグインを取得するマーケットとして
追加し、二つ目のコマンドがそのマーケットからプラグインをインストールします。

```sh
$ claude plugin marketplace add team-tatters/strata-kit
$ claude plugin install strata-kit@strata-kit
```

次に、インストールスクリプトを取得して vault とキットのクローンを作ります。`--project shop-docs` はツアーのサンプル
プロジェクト `shop-docs` の場所を vault の中に一緒に作り、`--dev` はキットをクローンしてその中に Python 環境を作ります。
プラグインはさきほどインストールしたので、`--no-plugin` でスクリプトがプラグインをもう一度インストールしないようにします。
`--write-rc` は必要な環境変数をシェルの設定ファイルに追記します。シェルの設定が変わるのは、このオプションを渡したときだけです。

```sh
$ curl -fsSL https://raw.githubusercontent.com/team-tatters/strata-kit/main/install.sh | sh -s -- --project shop-docs --dev --no-plugin --write-rc
```

スクリプトを使わず手でやりたい場合は、[インストール](../../getting-started/01-install.md)の「コントリビューター向けの手動
インストール」に従ってください。結果は同じです。

次に、このマシンの**別名**を決めます。インストールスクリプトは vault を作るときに、マシン名から別名を一つ作って vault の
`env-config.yaml` に登録しておきました。その別名を読み、`STRATA_ENV` としてシェル設定に追記します。セッションの記録とオーダーの
取得は、この別名でどのマシンが書いたものかを記録します。新しいターミナルを開き、`STRATA_VAULT` が設定された状態で実行します。

```sh
$ grep -A1 '^environments:' "$STRATA_VAULT/env-config.yaml"
environments:
  <machine>:
$ echo 'export STRATA_ENV=<machine>' >> ~/.zshrc   # <machine> の場所に上に出た別名を入れます。bash なら ~/.bashrc
```

最後に、どのフォルダでも Claude Code を新しく開き、セッション冒頭のヘッダーを読みます。

## こう表示されれば成功

二つのプラグインコマンドは、マーケットが追加されたこととプラグインがインストールされたことを知らせます。インストール
スクリプトは段階ごとに自分が実行したコマンドをそのまま表示するので、何がどこにできたのかを画面ですぐ確かめられます。
初めて実行すると、次のような流れになります。

```text
==> 1. requirements
  uv 0.11.8 (<hash> <date> aarch64-apple-darwin): ok

==> 2. Claude Code plugin
  developer mode → kit clone at ~/workspace/strata-kit
  $ git clone --quiet --branch main https://github.com/team-tatters/strata-kit.git ~/workspace/strata-kit
  $ uv sync --quiet --directory ~/workspace/strata-kit
  plugin skipped (--no-plugin)

==> 3. the kit's Python environment
  the clone's .venv: ~/workspace/strata-kit/.venv

==> 4. vault → ~/workspace/vault
  $ ~/workspace/strata-kit/.venv/bin/python ~/workspace/strata-kit/kb vault-init ~/workspace/vault --project shop-docs
created  .gitignore
created  _meta/taxonomy.yaml
created  env-config.yaml
created  _index/projects.md
created  projects/
created  projects/shop-docs/overview.md
created  projects/shop-docs/_meta/taxonomy.yaml
created  projects/shop-docs/_meta/toc.yaml
created  projects/shop-docs/knowledge-base/domain/_index.md
created  projects/shop-docs/knowledge-base/architecture/_index.md
created  projects/shop-docs/knowledge-base/guides/_index.md
created  projects/shop-docs/knowledge-base/references/_index.md
created  projects/shop-docs/knowledge-base/_index.md
created  projects/shop-docs/sessions/
created  projects/shop-docs/tasks/

vault: ~/workspace/vault
next: export STRATA_VAULT=~/workspace/vault — and `git init` there if you want history and sync

==> 5. Codex skills
  skipped: codex is not on PATH

==> 6. environment
  appending to ~/.zshrc

==> done
  next: open a new Claude Code session in your project — the strata header appears at the top
  (the very first session may say the kit's Python environment is being prepared; the next one shows the header).
  then ask the agent: "set up strata guidance for this project".
  uninstall: claude plugin uninstall strata-kit@strata-kit, then rm -rf ~/.strata/runtime (and ~/.strata/codex if this script installed the Codex skills)
```

`codex` がインストールされたマシンなら、段階 5 で Codex のスキルも一緒にインストールされます。シェル設定には次の二行が追記されます。

```sh
# strata-kit
export STRATA_KIT="~/workspace/strata-kit"
export STRATA_VAULT="~/workspace/vault"
```

注目してほしいのは、vault の段階の `projects/shop-docs/…` の行です。サンプルプロジェクトの場所ができたという意味です。

新しいセッションの冒頭には `strata` で始まる行が表示されます。新しいターミナルで `STRATA_KIT` が設定されていれば、フックは
キットのクローンとその中の Python 環境を使うので、すぐにヘッダーが表示されます。クローンなしでプラグインだけをインストール
したなら、最初に開いたセッションでキットが自分の Python 環境を作ります。15 秒以内に準備できれば（測ってみると 7 秒ほど
でした）そのセッションにすぐヘッダーが表示され、もっとかかるとヘッダーの代わりに次の一行が表示されます。準備は裏で続き、
次のセッションからヘッダーが表示されます。

```text
strata: preparing the kit's Python environment (first run) in ~/.strata/runtime/<id> with uv — the header appears in the next session (log: ~/.strata/runtime/<id>.log)
```

ヘッダーは、まだガイダンスを作っていないフォルダなので、このフォルダには strata の設定がないのでガイダンスウィザードから
実行するように言います。末尾の `locale en` はセッションの言語で、レッスン 3 でガイダンスを作るときに選びます。この行が
表示されれば、プラグインのセッション開始フックがキットを見つけて実行したということです。

```text
strata: no .strata/profile.yaml here → run strata.init-wizard first · locale en
```

最後に、シェル設定に追記した変数が実際に読み込まれるかを確かめます。新しいターミナルを開き、キットのクローンと vault の
二つのパスが表示され、別名が `registered` と出ればインストールは完了です。

```sh
$ echo $STRATA_KIT $STRATA_VAULT
~/workspace/strata-kit ~/workspace/vault
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" machine show
machine: <machine> (registered) — records and pending items carry this alias
  fingerprint here: <hash> · registry: ~/workspace/vault/env-config.yaml
```

## 何が起きたか

- **プラグイン**は Claude Code に五つのものを登録します。セッションが開いたときに現在の状態を表示するヘッダーのフック、
  会話を圧縮する直前に進行状況をファイルに残すフック、16 のスキル、六つの役割エージェント、知識ベースの MCP サーバーです。
  プラグインは一つで六つの言語をすべて含んでいるので、ガイダンスとスキルの言語はレッスン 3 でガイダンスを作るときに
  選びます。ツアーの出力は韓国語（`--locale ko`）で記録しました。ほかの言語を選ぶと文言だけが変わります。
- **あなたの Python はそのままです。** キットはすでにある uv を借りて、自分専用の環境を `~/.strata/runtime/` の下に
  作ります。システムの Python、グローバルの pip、`PATH`、既定の Python バージョンは変わらず、合う Python がなければ uv が
  自分の保管場所に取得してきます。セッションを開くとき、プラグインは `STRATA_KIT` と `STRATA_PYTHON` を、そのセッションで
  Claude Code が実行する Bash コマンドにだけ渡し、シェル設定には何も書きません。消し方は
  [インストール](../../getting-started/01-install.md)の「コンピューターで何が変わるか」にあります。
- **vault** はプレーンな Markdown フォルダです。セッションの記録、タスク、決定、知識文書がここに積み重なります。コード
  リポジトリとは別に置くので、リポジトリを移したりエージェントを替えたりしても記録はそのまま残ります。
- **キットのクローン**には、方法論（ルールを書いた推奨カード、エージェントが従う手順であるスキル、作業を分担する役割）、
  プロジェクトにガイダンスを作ってくれるガイダンスウィザード、vault を読み書きする知識ベースエンジンが入っています。
  プラグインの中にあるものと同じキットで、ツアーはこれでコマンドを直接実行して見せます。キットはあなたのプロジェクトに
  コピーされません。プロジェクトが持つのは、キットが生成したガイダンスファイルだけです（レッスン 3）。
- **`--write-rc`** は `STRATA_KIT`・`STRATA_VAULT` をシェル設定に追記しました。エンジンは vault の場所を推測しないので、
  `STRATA_VAULT` がなければ記録を読むことも書くこともできません。`STRATA_KIT` が設定されていれば、プラグインのフックもプラグインの
  中のエンジンの代わりにこのクローンを使います。
- **`STRATA_ENV`** は自分で追記したマシンの別名です。インストールスクリプトは別名を vault に登録するだけで、シェル設定には書きません。
  別名がなければヘッダーに `machine: (none) — WARN no machine alias` が出て、オーダーの着手宣言がマシンを `unknown` と記録します。
- **ツアーのコマンド**は、クローンの Python を `"$STRATA_KIT/.venv/bin/python"` と書きます。クローンなしでプラグインだけを
  使う人は、同じ場所に `"$STRATA_PYTHON"` を使います。Claude Code のセッションならプラグインが設定し、セッションの外では
  `sh <plugin>/hooks/run.sh where` がその値を示します。

初めて見る言葉は[用語集](../../glossary.md)に一行ずつまとめてあります。

## 詰まったら

| 表示されるもの | すること |
|---|---|
| ヘッダーが uv を見つけられなかったと言う | [uv をインストール](https://docs.astral.sh/uv/getting-started/installation/)して新しいセッションを開きます |
| 次のセッションでも環境を準備中だと言う | その行に書かれたログファイルを開き、uv が止まった理由を確かめます |
| ヘッダーが `wizard header failed` で失敗したと言う | その行が勧めるとおり `sh <plugin>/hooks/run.sh sync` で環境を作り直すか、`STRATA_PYTHON` を指定します。どの Python が使われたかは `sh <plugin>/hooks/run.sh where` が示します |
| セッションを開いてもヘッダーがない | `claude plugin list` に `strata-kit@strata-kit` があるか確かめます |
| インストールスクリプトが uv や git がないと言って止まる | ないものをインストールし、同じコマンドをもう一度実行します。すでに終わった段階は飛ばされます |
| インストールスクリプトが、キットの場所に git のクローンではないフォルダがあると言って止まる | `--dir` で別の場所を選びます |
| `machine show` が `(none) — WARN no machine alias` | `STRATA_ENV` を追記していないか、新しいターミナルを開いていません。上の別名の手順をもう一度行います |

インストールスクリプトは何度実行しても安全です。既存のファイルを消したり上書きしたりしません。レッスン 3 でプロジェクトに
ガイダンスを作った後は、`"$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/doctor.py" <プロジェクトのフォルダ>` で、
そのプロジェクトで strata が正しく動いているかをいつでも点検できます。

## 次のレッスン

[2. vault を見て回る](02-vault.md) — 作ったばかりの vault を開いて、どのフォルダにどんな記録が積み重なるのかを見ます。
