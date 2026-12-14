---
title: プロジェクトに導入する
status: ready   # draft | ready — ready のページだけが公開されます
translated_from: 37c1f81224a9
---

# プロジェクトに導入する

## 概要

この文書は、キットをインストールしたあと、自分のプロジェクト（新しいプロジェクトでも、すでにコードの多いプロジェクトでも）に strata-kit を導入したい人のためのものです。読み終えると、プロジェクトにガイダンスファイルができ、すべての検査が記録だけを行う状態で動き始めます。初めてなら、練習用のフォルダでたどる [最初のプロジェクトにガイダンスを作る](../getting-started/02-first-project.md) を先に試してください。

プロジェクトに strata-kit を導入するとは、ウィザードの四つの段階（診断 → 提案 → 承認 → 生成と点検）を一度通ることです。新しいプロジェクトでもコードの多いプロジェクトでも手順は同じで、違いは二つです。既存のプロジェクトではウィザードがファイルを見て合うプロファイルを見つけてくれること、そして導入前からあった欠落をベースライン（[用語集](../glossary.md)）として保存しておかないと、初日から検査が作業を止めてしまうことです。どちらの場合も、すべての検査は `advisory`（記録だけして止めない）で始め、数値を見てから [等級を上げます](promote-a-grade.md)。

## 準備するもの

- [インストール](../getting-started/01-install.md) を済ませたマシン。`STRATA_KIT`・`STRATA_VAULT` が設定され、vault があること。
- vault の中にこのプロジェクトの場所。なければ `"$STRATA_PYTHON" "$STRATA_KIT/kb" vault-init "$STRATA_VAULT" --project <名前>` で作ります。既存のファイルは上書きしません。
- このリポジトリに strata のファイルをコミットしてよいかどうかの答え。チームがまだ採用していない共有リポジトリなら、この文書ではなく [チームのリポジトリで一人で使う](use-in-a-team-repo-alone.md) に従ってください。

このページのキットコマンドは `"$STRATA_PYTHON" "$STRATA_KIT/…"` と書いています。二つの値は Claude Code のセッションならプラグインが設定し、セッションの外では `sh <plugin>/hooks/run.sh where` が示します([インストール](../getting-started/01-install.md))。

## 手順

エージェントに「このプロジェクトに strata のガイダンスを設定して」と伝えると、`strata.init-wizard` スキルが以下の段階を代わりに進め、決めることがあるたびに尋ねます。自分で実行しても結果は同じです。

1. **診断します。** ウィザードがリポジトリのファイルからプロファイルを探し、エージェントがセッションごとに常に読むガイダンスの大きさを測り、ルールを選ぶのに必要な質問を出します。

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" diagnose <project> --apply
   ```

   既存の Next.js リポジトリなら次のように出ます。`matched_profiles` は合致したプロファイルとその根拠です。ここでは `package.json` に `next` があるので `frontend.next-web` が合致しました。下の二行は、いま常に読まれているガイダンスの大きさと、それが上限内に収まっているかです。

   ```text
   matched_profiles:
     frontend.next-web:
     - content:package.json~"next"
   always_loaded_total: 0
   budget_ok: true
   open_questions:
   # … 以下省略
   ```

2. **プロファイルを選びます。** 新しいプロジェクトや文書だけのリポジトリでは `matched_profiles: {}` と出ます。その場合は共通のガイダンスだけを使う `core.generic` を選ぶか、これから使うスタックのプロファイルを選びます。複数のプロファイルが合致したら、主なスタックを一つ選びます。プロファイルはカードのまとまり、レイヤーのルール、検査器のテンプレートを一緒に持ってきます。いまあるプロファイルとその状態（実際のプロジェクトで検査器が動いたことのある `active`、まだそうでない `draft`）は [プロファイル一覧](../reference/profiles.md) で確認します。

3. **提案を作り、質問に答えます。** 最初は、使う検査グループをすべて `advisory` と書きます。ウィザードが受け付ける検査グループの名前は `layers`、`naming`、`rules`、`coverage`、`links`、`stages` です。

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" recommend <project> \
       --profile frontend.next-web --uses-vault yes --domain personal --harness claude --locale ja \
       --answer team_size=1 --answer lifetime=years --answer shared_envs=none --answer runtime=uv-venv \
       --enforce layers=advisory --enforce naming=advisory --enforce rules=advisory \
       --apply
   ```

   宣言しなかったグループは `block` になります。`coverage`・`stages`・`boundaries` だけは、宣言しなくても `advisory` です。既存のプロジェクトですでに動いていた検査器に導入初日から作業を止めさせたくなければ、使うグループをすべて書いておいてください。残りのオプション（`--uses-vault`、`--domain`、`--answer` など）は、診断が出した質問への答えです。

4. **採用型カードに答えます。** 提案の出力で `?` で始まる行は、あなたが決めることです。そのうち「このプロジェクトの must として採用しますか？」と尋ねるカードが採用型カード（採用するとこのプロジェクトで must になるカード）で、いまは五枚あります。

   | カード | 尋ねること | 最初に提案される値 |
   |---|---|---|
   | `rec.data.soft-delete-only` | ドメインデータを物理削除せず、削除の印だけを付けるか | バックエンドのプロファイル（Kotlin・Spring、Go サービス、NestJS）なら採用 |
   | `rec.kb.covers-owner` | 変更したコードごとに、それを所有する文書があるか | vault を使うなら採用 |
   | `rec.kb.session-records-in-vault` | セッションの記録をコードリポジトリではなく vault に置くか | vault を使うなら採用 |
   | `rec.placement.minimal-strata-in-code-repo` | コードリポジトリには CI が実行するものだけを置くか | 業務プロジェクト（`--domain work`）なら採用 |
   | `rec.workflow.worktree-only-with-consent` | 作業ツリーは同意を得てからだけ作るか | 採用しない |

   変えるには、同じコマンドに `--adopt <カード>` や `--decline <カード>=<理由>` を加えて再実行します。断るときは理由を書きます。次の人が、なぜそう決めたのかを分かるようにするためです。すべてのプロジェクトで採用したいカードは `~/.strata/config.yaml` の `wizard.adopt_cards` に書いておくと、最初から採用された状態で提案されます。基本ルールの八枚は尋ねられることなく常にオンで、オンになっている should カードをオフにするには `--waive <カード>=<理由>` を使います。

5. **承認します。** `.strata/kit/proposal.yaml` を開いて読み、一番下の `approved: false` を `approved: true` に変えます。承認する前は `generate` が拒否します。

6. **生成して点検します。**

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" generate <project> --apply
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" verify <project>
   ```

   `generate` は `AGENTS.md`、`CLAUDE.md`、`.strata/profile.yaml`、そして `.strata/kit/` の下のレジストリと実行環境の断片を書きます。個人プロジェクト（`--domain personal`）なら、セッションの状態がコミットされないよう、リポジトリの `.gitignore` に `.strata/local/` の一行も加えます（`updated .gitignore: .strata/local/`）。`verify` は作ったガイダンスを読み直し、大きさが上限内か、例のリクエストが正しいスキルに振り分けられるかを点検します。手書きの `AGENTS.md`・`CLAUDE.md` がすでにあれば、上書きせずに残します。各ファイルの役割は [最初のプロジェクトにガイダンスを作る](../getting-started/02-first-project.md) で説明しています。

7. **既存のプロジェクトならベースラインを保存します。** いま所有する仕様のないソースファイルをベースラインとして残すと、それらのファイルは仕様ができるまで等級を受けず、「ベースライン」としてだけ数えられます。

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" coverage-gate --project-dir <project> --write-baseline
   ```

   ```text
   기준선 저장: <project>/.strata/coverage-baseline.yaml — 소유 명세 없는 소스 1개
   ```

   出力の数（「所有する仕様のないソース 1 件」）が、ベースラインに入ったファイルの数です。vault のリンク違反にもベースラインが必要なら、`"$STRATA_PYTHON" "$STRATA_KIT/kb" link-check --write-baseline` も一緒に実行します。ベースラインについては [等級を上げる](promote-a-grade.md) でさらに扱います。

8. **プロファイルに検査器があればインストールします。** プロファイルの `enforcement/` フォルダに、検査器のテンプレートとインストールの案内があります。Next.js は dependency-cruiser、Kotlin・Spring は ArchUnit です。検査器を [既存の検査器を包む](wrap-an-existing-checker.md) のとおりに `kb enforce run` で包んで実行すると、実行のたびに記録が残ります。

## 終わったかを確認する

- `verify` の出力に `budget: ok` と承認した must カードの数（`approved_musts`）が表示され、`sample:` の行がすべて期待したスキルに振り分けられています。
- `.strata/profile.yaml` の `enforcement:` に、使う検査グループがすべて `advisory` と書かれています。
- プロジェクトで新しいセッションを開くと、ヘッダーの一行目にプロジェクト名とプロファイルが表示されます。
- インストールと検査の記録は、いつでも `"$STRATA_PYTHON" "$STRATA_KIT/tools/doctor.py" <project>` で一度に見られます。このコマンドは読み取りだけを行います。

## 次に読むもの

- [検査と等級](../concepts/grades-and-checks.md) — なぜ `advisory` で始めるのか
- [カードと基本ルール](../concepts/cards-and-constitution.md) — must・should と採用型カード
- [等級を上げる](promote-a-grade.md) — 数値を見て一段階ずつ上げる手順
