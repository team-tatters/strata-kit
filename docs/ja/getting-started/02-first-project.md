---
title: 最初のプロジェクトにガイダンスを作る
status: ready   # draft | ready — ready のページだけが公開されます
translated_from: bd3916ca9d70
---

# 最初のプロジェクトにガイダンスを作る

## 概要

[インストール](01-install.md)を終え、自分のプロジェクトに strata-kit を初めて適用しようとしている人のための文書です。最後まで進めると、プロジェクトにエージェントが読むガイダンスファイルができ、それぞれのファイルが何をするのかが分かります。

ガイダンスは[ガイダンスウィザード](../glossary.md)（`tools/wizard.py`）が作ります。ウィザードがプロジェクトを診断し、このプロジェクトに合う[推奨カード](../glossary.md)（作業のルールを一つ書いたファイル）を選んで提案書を作ります。人が提案書を読んで承認すると、ウィザードがガイダンスファイル（`AGENTS.md`、`CLAUDE.md`）と設定ファイルを作り、最後にその結果を点検します。順序は診断 → 提案 → 承認 → 生成 → 点検で、承認がなければガイダンスは一切作られません。

## 準備するもの

- [インストール](01-install.md)を終えた状態（プラグインがインストールされ、`STRATA_VAULT` が vault を指していること）
- ガイダンスを作るプロジェクト。git リポジトリである必要があります
- vault の中のプロジェクトの場所。インストールスクリプトに `--project <名前>` を渡すと作られます。すでにあるファイルには手を付けません

いちばん簡単なのは、そのプロジェクトでセッションを開き、エージェントに「このプロジェクトに strata のガイダンスを設定して」と言うことです。プラグインのガイダンスウィザードのスキルが下の五つの段階を同じ順序でたどり、選ぶことが出てくるたびにあなたに尋ねます。ガイダンスの言語もこのときに決めます — 「日本語で」と付け加えれば、ガイダンスとスキルが日本語で作られます。この文書では、何が起きるのかが見えるように各段階をコマンドで書きました。コマンドは `"$STRATA_PYTHON" "$STRATA_KIT/…"` と書きました。二つの値は Claude Code のセッションならプラグインが設定し、セッションの外では `sh <plugin>/hooks/run.sh where` が示します（[インストール](01-install.md)の「キットのコマンドを直接実行するとき」）。

## 手順

以下のコマンドはプロジェクトのフォルダで実行するものとして `.` を使います。ウィザードは `--apply` を付けなければ結果を表示するだけで、何も書きません。

1. **診断。** ウィザードがファイルを見て合う[プロファイル](../glossary.md)（スタックごとにまとめたカードの選択とレイヤーマップ）を探し、いま常に読み込まれるガイダンスの大きさを測り、カードを選ぶのに必要な質問を並べます。次の段階で何を選べばよいかを知るために、この出力を見ます。

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" diagnose . --apply
   ```

   `matched_profiles` が空なら合うスタックのプロファイルがないという意味で、そのときは共通のガイダンスだけを使う `core.generic` を選びます。`open_questions` の項目には次の段階で答えます。

2. **提案。** プロファイルを選び、診断が出した質問に答えると、提案書 `.strata/kit/proposal.yaml` が作られます。下の例は、一人で何年も使う個人プロジェクトを想定した答えで、検査の等級は最初のおすすめどおりすべて `advisory` にします。

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" recommend . \
       --profile core.generic --uses-vault yes --domain personal --harness claude --locale ja \
       --answer team_size=1 --answer lifetime=years --answer cross_domain_writes=0 \
       --answer shared_envs=none --answer runtime=uv-venv \
       --enforce layers=advisory --enforce naming=advisory --enforce rules=advisory --enforce links=advisory \
       --apply
   ```

   `--locale` はガイダンスとスキルの言語です（`en` `ko` `ja` `zh` `es` `fr`）。出力は、どのカードがなぜオンになり、なぜオフになったのかを一行ずつ示します。何を承認することになるのかを知るためにこの出力を読み、各行の先頭の記号で判定を見分けます。

   - `=` は事実によって決まったものです。たとえば vault を使うと答えれば vault 関連の条件付きカードがオンになり、オーケストレーターを使わなければそのカードは外れます。
   - `?` はあなたが決められるものです。採用型の must カード、検査の等級、まだ答えていない質問がここに出ます。

   選択を変えるには、同じコマンドに `--adopt <カード>`、`--decline <カード>=<理由>`、`--waive <should カード>=<理由>`、`--enforce <グループ>=<等級>` を加えて実行し直します。オフにしたり断ったりするときは理由も書きます。次の人が、なぜそう決めたのかを分かるようにするためです。最初は検査の等級をすべて `advisory` にしておくことをおすすめします。`--enforce` で書かなかったグループは block として扱われ（`coverage`・`stages` だけは advisory）、出力の `? enforcement:` の行がいま決まっている等級を示します（[検査と等級](../concepts/grades-and-checks.md)）。

3. **承認。** `.strata/kit/proposal.yaml` を開いて読み、いちばん下の `approved: false` を `approved: true` に変えます。この一行が、ガイダンスに何を入れるかを人が決めたという記録になります。承認する前に生成しようとすると、ウィザードは拒否します。

4. **生成。** 承認した提案書のとおりに、ガイダンスファイルと設定ファイルを書きます。作られるファイルは下の表にまとめました。

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" generate . --apply
   ```

5. **点検。** 作ったガイダンスが予算内に収まっていて、スキルに正しくつながるかを確かめます。読むだけのコマンドです。

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" verify .
   ```

出力の全体と各行の意味は、[ツアーのガイダンスを作るレッスン](../tour/common/03-guidance.md)で実例として見られます。

### 新しくできたファイル

| ファイル | すること |
|---|---|
| `AGENTS.md` | 契約です。承認した must カードの一行要約、should カードの一覧、レイヤーと検査の等級、記録の置き場所が入っていて、Claude Code・Codex やほかのエージェントがすべてこのファイルを読みます |
| `CLAUDE.md` | Claude Code のための索引です。「まず `AGENTS.md` を読め」、知識ベースと最新のハンドオフの場所、インストールされたフックの表だけを載せます |
| `.strata/profile.yaml` | 配置マニフェスト。プロジェクト id、配置（embedded・detached）、プロファイル、業務か個人かの区分、`--enforce` で決めた検査の等級が書かれます |
| `.strata/kit/diagnosis.yaml` | 診断の結果。`diagnose --apply` が書きます |
| `.strata/kit/proposal.yaml` | あなたが承認した提案書。次に `recommend` を実行し直すと、これはそのままにして隣に `proposal.next.yaml` を作ります |
| `.strata/kit/registry.yaml` | このプロジェクトのスキルのルーティング層。キットとプロファイルのルートの上に、プロジェクトのルートを加えたり上書きしたりします |
| `.strata/kit/runtime/` | キットがこのプロジェクトで使う Python と環境変数を、シェル・Claude Code・MCP サーバーに貼り付けるための断片。ウィザードはホームディレクトリのファイルを直接書き換えません。いまは `runtime=uv-venv` を選ぶと断片の `STRATA_PYTHON` がキットフォルダの中の `.venv` を指しますが、プラグインでインストールした場合はそのフォルダがなく、キットの環境は `~/.strata/runtime/<id>` にあります。プラグインを使っているあいだはセッションが二つの値を渡すので、この断片を貼り付けなくてかまいません |
| `.gitignore` | マシンごとに違うセッションの状態（`.strata/local/`）がコミットされないよう、一行が加えられます |

`quilt-` で始まるファイルは、オプションのアダプターであるオーケストレーター Quilt 用です。使わなければ無視してかまいません。

`AGENTS.md` と `CLAUDE.md` は生成物です。手で直さず、変えたいときは `recommend` を実行し直して承認し、`generate` します。

## 終わったかを確認する

`verify` の出力で三つを見ます。

```text
budget: ok
approved_musts: 12
trigger_samples: 8/8
```

- `budget: ok` — 常に読み込まれる二つのファイルの合計が予算（12KB）内に収まっています。
- `approved_musts` — 承認した must カードの数です。選んだ答えによって変わります。
- `trigger_samples` — 「ハンドオフ」「終わった？」のようなサンプル文がすべて適切なスキルに振り分けられました。

そしてこのプロジェクトで Claude Code を開くと、インストール時に表示された「ガイダンスウィザードから実行するように」という案内の代わりに、プロジェクト名と must カードが載ったヘッダーが表示されます。

## 次に読むもの

- [最初のセッション](03-first-session.md) — ヘッダーを読み、作業を任せ、ハンドオフで閉じます。
- チームのリポジトリなら、まず[チームのリポジトリで一人で使う](../guides/use-in-a-team-repo-alone.md)を読んでください。
- プロファイルの選び方と採用型カードは、[プロジェクトに導入する](../guides/set-up-a-project.md)でさらに詳しく扱います。
