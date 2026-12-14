---
title: チームのリポジトリで一人で使う
status: ready   # draft | ready — ready のページだけが公開されます
translated_from: 947d613f5e92
---

# チームのリポジトリで一人で使う

## 概要

この文書は、チームで共有しているリポジトリで、チームはまだ strata-kit を使っていないけれど自分だけ先に試してみたい人のためのものです。読み終えると、リポジトリに何もコミットしないままキットを使い、あとでチームが採用したらガイダンスをリポジトリに移せるようになります。

チームがまだ strata-kit を採用していないリポジトリでは、**detached** 配置で使います。プロジェクトのガイダンス（決定レコード、配置マニフェスト、生成されたガイダンスの原本）と作業ログ（ハンドオフ、タスク）はすべて vault に置かれ、リポジトリには何もコミットしません。作業するマシンのリポジトリフォルダにはガイダンスファイルができますが、git から見えないようにローカルでだけ除外されます。あとでチームが採用したら、vault にあったガイダンスをリポジトリの `.strata/` に移して **embedded** 配置に切り替えます。

## 準備するもの

- [インストール](../getting-started/01-install.md) を済ませたマシンと vault。
- チームのリポジトリのローカルクローン。**フォルダ名が vault のプロジェクト名と同じである必要があります。** キットはリポジトリのフォルダ名で `$STRATA_VAULT/projects/<名前>/strata/profile.yaml` を探し、detached プロジェクトであることを知ります。
- このリポジトリに strata のファイルが一つもコミットされていない状態。

このページのキットコマンドは `"$STRATA_PYTHON" "$STRATA_KIT/…"` と書いています。二つの値は Claude Code のセッションならプラグインが設定し、セッションの外では `sh <plugin>/hooks/run.sh where` が示します([インストール](../getting-started/01-install.md))。

## 手順

1. **vault に detached プロジェクトを作ります。**

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" vault-init "$STRATA_VAULT" --project shop-web --detached
   ```

   通常のプロジェクトの場所（セッション記録、タスク、知識文書のフォルダ）と一緒に、`projects/shop-web/strata/profile.yaml` ができます。このファイルが「このプロジェクトのガイダンスは vault にある」という宣言です。

   ```yaml
   profile: detached
   project: shop-web
   ```

2. **ウィザードを業務プロジェクトとして実行します。** `--domain work` と答えると、「コードリポジトリにはチームが実行するものだけを置く」（`rec.placement.minimal-strata-in-code-repo`）カードが採用された状態で提案されます。

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" recommend ~/workspace/shop-web \
       --profile core.generic --uses-vault yes --domain work --harness claude --locale ja --apply
   ```

   提案書（`.strata/kit/proposal.yaml`）を読んで `approved: true` に変えたあと、生成します。出力で見るのは、何が vault に書かれ、何がリポジトリフォルダにだけ残るかです。

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" generate ~/workspace/shop-web --apply
   ```

   ```text
   updated detached manifest $STRATA_VAULT/projects/shop-web/strata/profile.yaml: kit_profile: core.generic, domain: work
   updated .git/info/exclude (local only): AGENTS.md, CLAUDE.md, .strata/* except profile.yaml
   wrote AGENTS.md (4216 B)
   wrote canonical $STRATA_VAULT/projects/shop-web/strata/AGENTS.md
   wrote CLAUDE.md (1769 B)
   wrote canonical $STRATA_VAULT/projects/shop-web/strata/CLAUDE.md
   …
   ```

   ウィザードがしたことは三つです。配置マニフェストにプロファイルと領域を加え、`AGENTS.md`・`CLAUDE.md` の原本を vault に書き、リポジトリフォルダのコピーと `.strata/` を `.git/info/exclude` に書きました。このファイルはコミットされないローカルの除外リストなので、チームメンバーには何の痕跡も見えません。

3. **（任意）グローバルの除外にも書いておきます。** 複数のリポジトリで同じやり方を使うなら、git のグローバル除外ファイル `~/.config/git/ignore` に `.strata/` を一行加えておくと、リポジトリごとに気を配る手間が減ります。チームのリポジトリの `.gitignore` は直しません。それもコミットになるからです。

4. **普段どおりに作業します。** 決定を記録するとレコードは vault の `projects/shop-web/strata/decisions/` に、ハンドオフとタスクは `projects/shop-web/sessions/`・`tasks/` に書かれます。リポジトリの git には何も引っかかりません。別のマシンでは、vault を取得して同じ名前でクローンすれば、決定と記録がそのまま続きます。リポジトリフォルダのガイダンスのコピーは、vault の原本からコピーするか、そのマシンでウィザードを再実行して作ります。

何がどこに置かれるかは、次のようにまとめられます。

| 何か | 置かれる場所 | コミットされる場所 |
|---|---|---|
| 配置マニフェスト `profile.yaml` | vault `projects/<p>/strata/` | vault |
| 決定レコードと索引 | vault `projects/<p>/strata/decisions/` | vault |
| `AGENTS.md`・`CLAUDE.md` の原本 | vault `projects/<p>/strata/` | vault |
| `AGENTS.md`・`CLAUDE.md` のコピー、`.strata/kit/` | リポジトリフォルダ | なし（ローカルで除外） |
| ハンドオフ・タスク・知識文書 | vault `projects/<p>/` | vault |

### チームが採用したら embedded に移す

チームがキットを使うと決めたら、ガイダンスをリポジトリに移してコードと一緒にレビューされるようにします。この移行には専用のコマンドがないので、次の順序で手作業で行います。

1. チームが採用したという事実を決定として記録します。ウィザードも、リポジトリで追跡されている strata のファイルを見つけると「チームでの採用は決定として記録すべきだ」と警告します。
2. vault の `projects/<p>/strata/` にある `decisions/`（中の `.lock` ファイルは除く）と `decisions.yaml`、そしてあれば `layer-map.yaml`・`constraint-registry.yaml`・`gate-overrides.yaml` をリポジトリの `.strata/` に移します。
3. vault の `projects/<p>/strata/profile.yaml` を片付けます。このファイルが残っていると、キットは引き続き detached として読みます。
4. ウィザードを再実行し、配置のカードを理由とともに断ります。

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" recommend ~/workspace/shop-web \
       --profile core.generic --uses-vault yes --domain work --locale ja \
       --decline "rec.placement.minimal-strata-in-code-repo=チームがキットを採用した" \
       --enforce layers=advisory --enforce naming=advisory --enforce rules=advisory --apply
   ```

   `--enforce` を省くと、新しい `.strata/profile.yaml` に `enforcement:` がなく、`layers`・`naming`・`rules` がすべて `block` になります。チームが使う検査グループをすべて書いておく理由は、[プロジェクトに導入する](set-up-a-project.md)の 3 段階目と同じです。

   すでに承認した提案書はそのまま残り、`proposal.next.yaml` が隣にできます。読んだうえで `proposal.yaml` に変え、改めて承認してから `generate --apply` を実行します。今回は `.strata/profile.yaml` がリポジトリに書かれます。
5. `.git/info/exclude` からウィザードが書いた五行（`# strata-kit adapters stay local …`、`AGENTS.md`、`CLAUDE.md`、`.strata/*`、`!.strata/profile.yaml`）を削除し、グローバルの除外に `.strata/` を書いていたならそれも削除します。業務プロジェクトでは `generate` がまだ追跡されていないガイダンスファイルを再びローカルの除外に書くので、この手順はコミットの直前に行います。
6. リポジトリの `.gitignore` に `.strata/local/` と `.strata/cowork/` を加えます。マシンごとに変わるランタイムの状態です。`.strata/kit/runtime/` にもマシンの絶対パスが入っているので、コミットしないほうがよいでしょう。
7. `AGENTS.md`、`CLAUDE.md`、`.strata/` をコミットして、チームのレビューを受けます。それ以降、`generate` は追跡されているファイルには手を付けず、警告だけを残します。

## 終わったかを確認する

- detached で使っているあいだ、リポジトリで `git status --short` が何も表示しません。この行が、チームメンバーに痕跡が残っていないことの確認です。
- `"$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" header <リポジトリ>` の一行目にプロジェクト名とプロファイルが表示されます。セッションを開くと、同じ行がヘッダーとして表示されます。
- 決定を一つ記録したとき、レコードのパスが vault の `projects/<p>/strata/decisions/` と表示されます。
- embedded に移したあとは、生成された `AGENTS.md` の「ファイルの置き場所」の節が配置 `embedded` を示しています。

## 次に読むもの

- [記録の置き場所](../concepts/where-records-live.md) — 三つの Tier と embedded・detached の違い
- [プロジェクトに導入する](set-up-a-project.md) — ウィザードの段階と採用型カード
- [ハンドオフと再開](handoff-and-resume.md) — vault だけでマシンを移って作業を続ける
