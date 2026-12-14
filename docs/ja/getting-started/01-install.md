---
title: インストール
status: ready   # draft | ready — ready のページだけが公開されます
translated_from: 62ef9af06303
---

# インストール

## 概要

strata-kit は Claude Code プラグインとしてインストールします。コマンド二行で終わり、新しいセッションを開いて冒頭に `strata` で始まるヘッダーが表示されればインストールは完了です。プラグインはあなたの Python やシェルの設定を変えません。キットが使う環境はホームフォルダの `~/.strata/runtime/` 一か所にだけ作られ、消すときもそのフォルダとプラグインを消すだけです。記録が積み重なる [vault](../glossary.md) と Codex 用のスキルは、インストールスクリプトで追加します。次の章からは vault が必要なので、その章をなぞる人はインストールスクリプトで vault も作っておきます。インストールを終えたら、次は[最初のプロジェクトにガイダンスを作る](02-first-project.md)です。

## 準備するもの

- Claude Code。ほかのアプリで使う方法は[ほかのアプリで使う](../guides/other-harnesses.md)にあります
- [uv](https://docs.astral.sh/uv/) — キットが自分の Python 環境を作るときに借りて使います。なくてもプラグインはインストールされ、何をすればよいかをヘッダーが教えてくれます（下の「コンピューターで何が変わるか」）

## 手順

1. Claude Code に strata-kit のマーケットを追加します。マーケットはプラグインをダウンロードする場所で、strata-kit の公開リポジトリがそのマーケットです。

   ```sh
   claude plugin marketplace add team-tatters/strata-kit
   ```

2. プラグインをインストールします。

   ```sh
   claude plugin install strata-kit@strata-kit
   ```

   プラグインは、セッション開始時にヘッダーを表示するフック、コンテキスト圧縮の直前に進行状況を残すフック、16 のスキル、六つの役割エージェント、知識ベースの MCP サーバーを登録します。キットのツールとエンジンもプラグインの中に入っているので、別に取得するものはありません。

3. 新しいセッションを開いてヘッダーを読みます。どのフォルダでも Claude Code を新しく起動すると、セッションの冒頭に `strata` で始まる行が表示されます。最初に開いたセッションで、キットは自分の Python 環境を作ります。15 秒以内に準備できれば（たいていは数秒です）、そのセッションにすぐヘッダーが表示されます。まだガイダンスを作っていないフォルダなら、ヘッダーは次のとおりです。

   ```text
   strata: no .strata/profile.yaml here → run strata.init-wizard first · locale en
   ```

   このフォルダには strata の設定がないのでガイダンスウィザード（`strata.init-wizard`）から実行するように、という意味です。末尾の `locale en` は、ガイダンスとスキルを読む言語です（下の「言語を選ぶ」）。環境の準備に 15 秒より長くかかると、ヘッダーの代わりに次の一行が表示され、準備は裏で続きます。次のセッションからヘッダーが表示されます。

   ```text
   strata: preparing the kit's Python environment (first run) in ~/.strata/runtime/<id> with uv — the header appears in the next session (log: ~/.strata/runtime/<id>.log)
   ```

   uv がなければ何もインストールせず、uv をインストールするか、`STRATA_PYTHON` で使う Python を指定するようにという一行が表示されます。

   ```text
   strata: the kit needs Python 3.11+ and uv is not installed — install uv (https://docs.astral.sh/uv/getting-started/installation/) and open a new session; or set STRATA_PYTHON to a Python 3.11+ that has PyYAML, numpy and mcp
   ```

キットを更新するときは `claude plugin marketplace update strata-kit` と `claude plugin update strata-kit@strata-kit` を実行します。

### コンピューターで何が変わるか

すでに使っている Python と uv をそのままにしておくことが、このインストールの原則です。

- システムの Python、グローバルの pip、`PATH`、シェルの設定ファイル（`~/.zshrc` など）、既定の Python バージョンには手を触れません。
- プラグイン自体は Claude Code のプラグインキャッシュ（`~/.claude/plugins/cache/strata-kit/`）にあり、インストール・更新・削除は Claude Code が受け持ちます。キットのエンジンもこの中に入っています。
- キットはすでにインストールされている `uv` を借りて、自分専用の環境を `~/.strata/runtime/<id>/` に作り、作った過程を `~/.strata/runtime/<id>.log` に残します。`<id>` はキットの依存関係の一覧から出る値なので、更新で依存関係が変わると新しいフォルダができます。キットのツールとフックはこの環境の中でだけ動きます。
- 合うバージョンの Python がなければ、uv が自分の保管場所（`~/.local/share/uv/python`）に一つ取得してきます。その Python があなたの既定の `python` として登録されることはありません。
- セッションを開くとき、プラグインは `STRATA_KIT`（キットのエンジンの場所）と `STRATA_PYTHON`（キットの環境の Python）を、そのセッションで Claude Code が実行する Bash コマンドにだけ渡します。そのためエージェントはスキルに書かれたキットのコマンドをそのまま実行でき、あなたのターミナルとシェルの設定には何も残りません。二つの値をすでに設定していれば、その値をそのまま使います。
- uv がなければ何もインストールしません。uv をインストールする方法か、自分で選んだ Python を `STRATA_PYTHON` 環境変数で指す方法を、ヘッダーが教えてくれます。その Python は 3.11 以上で、PyYAML、numpy、mcp を備えている必要があります。

キットがどのエンジンとどの Python を使っているかは、プラグインフォルダの実行スクリプトが教えてくれます。以下で `<plugin>` はプラグインキャッシュの中のプラグインフォルダ（`~/.claude/plugins/cache/strata-kit/strata-kit/<版>/`）で、Claude Code のセッションの中では `"$STRATA_KIT"` が同じ場所を指します（開発用のクローンを使っていないとき）。

```sh
sh <plugin>/hooks/run.sh where   # エンジンの場所、Python、その Python をどこから得たか
sh <plugin>/hooks/run.sh sync    # キットの環境を今作ります（次のセッションを待たずに）
```

すべて消すには、プラグインを削除し、キットの環境フォルダを消します。

```sh
claude plugin uninstall strata-kit@strata-kit
rm -rf ~/.strata/runtime
```

インストールスクリプトで Codex のスキルをインストールしたなら、`rm -rf ~/.strata/codex` も一緒に実行し、`~/.codex/skills` にコピーされたキットのスキルフォルダ（名前が `strata.` で始まるものと `using-strata`）も消します。マーケットまで消すには `claude plugin marketplace remove strata-kit` を加えます。uv が取得した Python は uv のものなので、`uv python uninstall` で別に管理します。あなたの vault と、プロジェクトにできたガイダンスファイルはあなたの記録なので、これらのコマンドは消しません。

### キットのコマンドを直接実行するとき

文書に出てくるキットのコマンドは `"$STRATA_PYTHON" "$STRATA_KIT/kb" …` のように書かれています。Claude Code のセッションの中ではプラグインが二つの値を両方設定するので、エージェントに任せればそのまま動きます。セッションの外のターミナルで直接実行するには、`sh <plugin>/hooks/run.sh where` が示すエンジンの場所と Python を `STRATA_KIT` と `STRATA_PYTHON` に指定します。開発用のクローンを使う人は、`STRATA_PYTHON` の代わりにクローンの `"$STRATA_KIT/.venv/bin/python"` を使っても構いません。

### 言語を選ぶ

プラグインは一つで、六つの言語（`en` `ko` `ja` `zh` `es` `fr`）をすべて含んでいます。ガイダンスとスキルをどの言語で使うかは、インストールのときではなく設定で選びます（インストールスクリプトで入れる Codex のスキルだけは、スクリプトの `--locale` でインストールのときに言語が決まります）。プロジェクトにガイダンスを作るときにガイダンスウィザードに `--locale ja` のように言語を渡すか、エージェントに任せるときに「日本語で」と言えば十分です。マシン全体の既定値はユーザー設定ファイル `~/.strata/config.yaml` に `locale: ja` のように置きます。

セッションが使う言語は、ヘッダーの一行目の末尾にある `· locale ja` のような表示でわかります。決める順序は次のとおりです。環境変数 `STRATA_LOCALE` があればそれを、なければそのプロジェクトにガイダンスを作るときにガイダンスウィザードに渡した `--locale` を、それもなければ `~/.strata/config.yaml` の `locale:` を使い、何もなければ `en` です。

### 任意の設定: インストールスクリプト

プラグインの外で必要なものは、インストールスクリプト `install.sh` が受け持ちます。最初はなくても構わず、必要になったときに追加すれば十分です。スクリプトは上の二つのコマンドで行うプラグインのインストール（すでにあれば更新）とキットの環境づくりも一緒に行うので、二つのコマンドの代わりにスクリプト一つで始めても構いません。

- **vault を作る。** vault は、ハンドオフ、タスク、知識文書、計測の記録が積み重なる普通の Markdown フォルダです。次のセッションやほかのマシンがこのフォルダを読んで作業を引き継ぐので、git リポジトリにしておくことをお勧めします。エンジンは vault の場所を推測しないので、`STRATA_VAULT` 環境変数が vault を指している必要があります。プラグインの知識ベース MCP サーバーも、この値がなければ vault を読めません。プラグインは `STRATA_VAULT` を代わりに設定しないので、シェルの設定に自分で書くか、スクリプトに `--write-rc` を渡します。
- **Codex のスキル。** `codex` があれば、同じスキルを Codex にもインストールします（[ほかのアプリで使う](../guides/other-harnesses.md)）。
- **開発用のクローン。** キットを直したり、文書のコマンドをターミナルで直接実行したりしたい人のために、キットのリポジトリを取得しておきます（`--dev`）。

一行の実行コマンドはリポジトリの README にあります。よく使うオプションは次のとおりです。

| オプション | すること |
|---|---|
| `--project 名前` | vault の中にプロジェクトの場所を一つ一緒に作ります |
| `--detached` | そのプロジェクトの設定をコードリポジトリではなく vault に置きます（`--project` と一緒に使います） |
| `--dev` | キットを `~/workspace/strata-kit` にクローンし（`--dir` で変更）、そのクローンから作ったプラグインをインストールします |
| `--no-plugin` | プラグインのインストールを飛ばします |
| `--write-rc` | 必要な環境変数をシェルの設定ファイル（zsh なら `~/.zshrc`、bash なら `~/.bashrc`、それ以外は `~/.profile`）に追記します。このオプションを渡したときだけシェルの設定が変わります |
| `--dry-run` | 実行せず、コマンドだけを表示します |

スクリプトは実行したコマンドをすべて表示し、すでにあるファイルは消したり上書きしたりしません。すべてのオプションは `--help` で確認します。

### コントリビューター向けの手動インストール

キット自体を直す人は、マーケットの代わりにクローンからプラグインを作って使います。フックと MCP サーバーは、`STRATA_KIT` が設定されていれば、プラグインの中のエンジンの代わりにそのクローンを使います。インストールスクリプトの `--dev` が下の段階を代わりに行います。ここでは同じことを手で行う順序を書きます。

1. キットを取得して Python 環境を作ります。クローンがあれば、Claude Code のセッションはこの環境の Python（`"$STRATA_KIT/.venv/bin/python"`）を `STRATA_PYTHON` として渡し、下の段階のようにセッションの外ではこのパスで直接呼び出します。システムの `python3` にはキットが使う PyYAML が入っていないことが多く、それで呼び出すと `yaml` モジュールが見つからずに止まります。

   ```sh
   git clone https://github.com/team-tatters/strata-kit.git ~/workspace/strata-kit
   export STRATA_KIT=~/workspace/strata-kit
   cd "$STRATA_KIT" && uv sync
   ```

2. vault を作ります。このコマンドは、作ったファイルと、すでにあったのでそのままにしたファイルを列挙します。チームのリポジトリに何もコミットしたくなければ `--detached` を加えます（[チームのリポジトリで一人で使う](../guides/use-in-a-team-repo-alone.md)）。

   ```sh
   "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" vault-init ~/workspace/vault --project my-app
   export STRATA_VAULT=~/workspace/vault
   ```

3. クローンからプラグインを作ってインストールします。マーケットから取得したプラグインがすでにあれば、先に削除します。

   ```sh
   "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/gen_claude_plugin.py"
   claude plugin marketplace add "$STRATA_KIT/dist/claude"
   claude plugin install strata-kit@strata-kit
   ```

4. `STRATA_KIT` と `STRATA_VAULT` をシェルの設定ファイルに書きます。Claude Code が起動するフックと MCP サーバーもこの値を読む必要があるので、zsh なら対話型でないシェルも読む `~/.zshenv` が適しています。インストールスクリプトの `--write-rc` は `~/.zshrc` に書くので、開発用には手で `~/.zshenv` に移します。

## 終わったかを確認する

新しいセッションの冒頭に `strata` で始まるヘッダーが表示されれば、プラグインのセッション開始フックがキットを実行したということです。ガイダンスを作っていないフォルダではガイダンスウィザードから実行するようにという案内が、ガイダンスを作ったプロジェクトでは同じ場所にプロジェクトと must カード、次にすることが表示されます。どちらでも、一行目の末尾にセッションの言語（`· locale en` のような）が付きます。

次のように表示されたら、直すところがあります。

| 表示されるもの | すること |
|---|---|
| ヘッダーが uv を見つけられなかったと言う | [uv をインストール](https://docs.astral.sh/uv/getting-started/installation/)して新しいセッションを開きます。uv を使わないなら、`STRATA_PYTHON` に PyYAML、numpy、mcp のある Python 3.11 以上を指定します |
| ヘッダーが環境を準備中だと言う | 最初の一回は正常です。少し待ってから新しいセッションを開きます。次のセッションでも同じなら、その行に書かれたログファイルを確認するか、`sh <plugin>/hooks/run.sh sync` で環境を今作り、何が妨げているかを見ます |
| ヘッダーが `wizard header failed` で失敗したと言う | その行の末尾に、使われた Python とその Python をどこから得たか、そして `run: sh <plugin>/hooks/run.sh sync, or set STRATA_PYTHON` が書かれています。キットの環境なら `sync` で作り直します。`STRATA_PYTHON` を自分で指定したなら、その Python にキットの依存関係がない場合がほとんどなので、指定を外してキットに自分の環境を使わせれば解決します |
| どの Python が使われているかわからない | `sh <plugin>/hooks/run.sh where` が、エンジンの場所と Python、その Python をどこから得たかを一行で示します |
| 何も表示されない | `claude plugin list` に `strata-kit@strata-kit` があるか確かめます |

## 次に読むもの

- [最初のプロジェクトにガイダンスを作る](02-first-project.md) — プロジェクトでガイダンスウィザードを実行し、ガイダンスファイルを作ります。
- この文書に出てきた言葉に見慣れないものがあれば、[用語集](../glossary.md)を見てください。
