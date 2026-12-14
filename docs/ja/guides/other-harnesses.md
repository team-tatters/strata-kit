---
title: ほかのアプリで使う
status: ready   # draft | ready — ready のページだけが公開されます
translated_from: e0c3c0aaaf84
---

# ほかのアプリで使う

## 概要

この文書は、Claude Code ではないエージェントアプリ（Codex、または `AGENTS.md` を読むほかのアプリ）で strata-kit を使いたい人のためのものです。読み終えると、そのアプリでスキルとエンジンをつなぎ、フックが担っていた仕事を手作業や git フック・CI で代わりに行えるようになります。

strata-kit は四つの部分でエージェントアプリに届きます。**ガイダンス**（`AGENTS.md`）、**スキル**（`SKILL.md`）、vault を読み書きする**エンジン**（コマンドラインツールと MCP サーバー — MCP はアプリが外部ツールを呼び出す標準の方式です）、そしてアプリの決まった瞬間に自動で実行される**フック**です。最初の三つはプレーンなファイルとコマンドなので、それを読んだり実行したりできるアプリならどこでも動きます。フックだけはアプリごとに異なり、キットがフックをインストールするのはいまのところ Claude Code だけです。フックのないアプリでは、セッション開始ヘッダーを手で表示し、決定的な検査は git フックと CI に移します。

| 部分 | Claude Code | Codex | `AGENTS.md` を読むほかのアプリ |
|---|---|---|---|
| ガイダンス | `AGENTS.md` + `CLAUDE.md`（ウィザードが生成） | `AGENTS.md` + Codex 用の一節 | `AGENTS.md` |
| スキル | プラグインが登録 | `.codex/skills/` にインストールし、`$<スキル>` で呼ぶ | `SKILL.md` ファイルを直接読ませる |
| エンジン | プラグインが MCP サーバーを登録、コマンドライン | コマンドライン、アプリが MCP に対応していればサーバーを直接登録 | コマンドライン、アプリが MCP に対応していればサーバーを直接登録 |
| フック | セッション開始ヘッダー、コンパクション前のスナップショット | なし — git フックと CI | なし — git フックと CI |

## 準備するもの

- [インストール](../getting-started/01-install.md) を済ませたマシンと、ウィザードでガイダンスを作ったプロジェクト（[最初のプロジェクトにガイダンスを作る](../getting-started/02-first-project.md)）。
- 使いたいアプリがリポジトリのルートにある `AGENTS.md` を読むか、MCP サーバーを登録できるかの確認。これはアプリのドキュメントで確かめます。

このページのキットコマンドは `"$STRATA_PYTHON" "$STRATA_KIT/…"` と書いています。二つの値は Claude Code のセッションならプラグインが設定し、セッションの外では `sh <plugin>/hooks/run.sh where` が示します([インストール](../getting-started/01-install.md))。

## 手順

### Codex

1. **スキルのバンドルを作ってインストールします。** インストールスクリプトは、`codex` が PATH にあればこの手順を代わりに行います。

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/gen_codex_bundle.py" --locale ja --out ~/.strata/codex/strata-kit
   mkdir -p ~/.codex/skills
   cp -R ~/.strata/codex/strata-kit/.codex/skills/. ~/.codex/skills/
   ```

   スキルを一つのプロジェクトだけに置きたい場合は、プロジェクトの `.codex/skills/` にコピーします。

2. **ガイダンスに Codex の節を加えます。** `~/.strata/codex/strata-kit/AGENTS.snippet.md` の内容を、プロジェクトのルートにある `AGENTS.md` の末尾に貼り付けます。この節は、スキルを `$using-strata`、`$strata.spec` のように名前で呼ぶこと、すべてのスレッドを `$using-strata` で始めること、フックに頼らず検査器は CI と git pre-commit で実行されることを伝えます。ウィザードが `AGENTS.md` を作り直したら、この節も貼り直します。

3. **スレッドを `$using-strata` で始めます。** ヘッダーのフックがないので、入口スキルがプロジェクトのマニフェストとレジストリ、最後のハンドオフを直接読んでヘッダーを作ります。

### `AGENTS.md` を読むほかのアプリ

1. **ガイダンスはそのまま使います。** ウィザードが作った `AGENTS.md` が契約であり、must カードの要約、ファイルの置き場所、入口スキルの名前がすべて入っています。
2. **スキルはファイルで指し示します。** スキル機能のないアプリなら、セッションを始めるときに `$STRATA_KIT/skills/using-strata/SKILL.md` を読んで従うように伝えます。入口スキルが作業に合った次のスキル（`$STRATA_KIT/skills/<スキル>/SKILL.md`）を教えてくれます。日本語の本文は各スキルの `i18n/ja.md` にあります。
3. **エンジンをつなぎます。** MCP に対応したアプリなら、ウィザードが作った `.strata/kit/runtime/mcp.json` のサーバー定義をアプリの MCP 設定に移します。サーバーは標準入出力で動く `knowledge-base` で、`STRATA_KIT` と `STRATA_VAULT` を環境変数として受け取ります。

   ```json
   {"mcpServers": {"knowledge-base": {"type": "stdio", "command": "uv",
     "args": ["run", "--directory", "~/workspace/strata-kit", "strata-kb-mcp"],
     "env": {"STRATA_KIT": "~/workspace/strata-kit", "STRATA_VAULT": "~/workspace/vault"}}}}
   ```

   実際の `mcp.json` には、このマシンの絶対パスが入っています。MCP がなくても、コマンドライン（`"$STRATA_PYTHON" "$STRATA_KIT/kb" search …`、`decision add`、`handoff` など）はシェルを実行できるアプリならどれでも同じです。

### フックがないときの代わり

Claude Code プラグインがインストールするフックは二つです。セッション開始時にヘッダーを表示するフックと、アプリが長い会話を縮めるコンパクション（会話の圧縮）の直前に進行状態を `.strata/local/` に残すフックです（[ハンドオフと再開](handoff-and-resume.md)）。ほかのアプリでは次のように代わりを用意します。

- **ヘッダー**: セッションを始めるときに自分で表示するか、エージェントに実行させます。ヘッダーは、このプロジェクトで何を守り、どこから続けるべきかをエージェントに最初に知らせる数行です。以下はまだハンドオフのない新しいプロジェクトの様子で、プロジェクトとプロファイル、オンになっている must カード、次の行動、再開するハンドオフの場所が一行ずつ表示されます。

  ```sh
  "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" header <project>
  ```

  ```text
  strata · project shop-api · profile core.generic · domain personal · locale ja
  must cards (12): rec.process.confirm-before-state-change, …
  …
  next action: (no active task file — read-only, or a state-changing session that has not written one)
  …
  resume: no handoff at …/projects/shop-api/sessions/latest.md and no active file — …
  …
  ```

- **コンパクション前のスナップショット**: 代わりになるフックはありません。進行状態を常にファイル（アクティブファイルとハンドオフ）に置くというルールがこの穴を埋めます。会話が長くなったら、作業の区切りで [ハンドオフ](handoff-and-resume.md) して新しいセッションを開きます。
- **レイヤー・命名の検査**: Claude Code プラグインもこの検査のフックはインストールしません（`kb check-layer`・`kb validate-naming` は、必要なら自分で登録するフックです）。検査の正本は CI で実行される言語ごとの検査器です。ほかのアプリでは、同じ検査器を git pre-commit フックと CI のステップで `kb enforce run` で包んで実行します。たとえば Next.js プロファイルの dependency-cruiser 検査をコミット前に実行するには、`.git/hooks/pre-commit` に次のように書きます。

  ```sh
  #!/bin/sh
  exec "$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family layers -- pnpm run depcruise:layers
  ```

  CI で `STRATA_VAULT` がなければ、`kb enforce run` は等級どおりの終了コードを返しますが、記録は残しません（「STRATA_VAULT 없음, 기록 안 함」— STRATA_VAULT がないので記録しない、という意味のメッセージが出ます）。記録が必要なら、ローカルのフック側で実行した結果が vault に蓄積されます。包み方は [既存の検査器を包む](wrap-an-existing-checker.md) にあります。
- **セッション終了**: フックがなくても「ハンドオフ」と言えば、`strata.handoff` スキルが同じ検査を実行してハンドオフを書きます。

## 終わったかを確認する

- 新しいセッションで、エージェントの最初の応答がヘッダー（プロジェクト、プロファイル、must カード、次の行動）で始まります。
- 「ハンドオフ」と言うと、vault の `sessions/` にハンドオフができます。
- MCP をつないだなら、アプリで `knowledge-base` サーバーの `search_docs` のようなツールが見えます。
- git フックを入れたなら、コミット後に vault の `measurements/violations.yaml` に実行記録が一行増えます。

## 次に読むもの

- [全体像](../concepts/overview.md) — コア・アダプター・ツールの三つの層
- [スキルと作業の流れ](../concepts/skills-and-flow.md) — 入口スキルが作業をほかのスキルに振り分ける仕組み
- [検査と等級](../concepts/grades-and-checks.md) — git フック・CI に移した検査が受ける等級
