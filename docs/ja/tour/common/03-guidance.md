---
title: "3. ガイダンスを作る"
sidebar: { order: 3 }
status: ready   # draft | ready — ready のページだけが公開されます
translated_from: 7c980f09e6b6
---

# 3. ガイダンスを作る

## このレッスンですること

レッスン 1・2 でキットと vault を用意しました。ここではサンプルリポジトリ `shop-docs` を作り、エージェントがセッション
ごとに読む**ガイダンスファイル**（`AGENTS.md`、`CLAUDE.md`）を入れます。ガイダンスファイルは「このプロジェクトで
エージェントが守るルール」を書いた契約書です。

ガイダンスは**ガイダンスウィザード**（`tools/wizard.py`）が作ります。ウィザードはプロジェクトを診断し、ルールを一枚ずつ
書いた**推奨カード**の中からこのプロジェクトに合うものを選んで提案します。カードには強度があり、must は必ず守るもの、
should は理由を書けばオフにできるものです。ファイルは**あなたが提案を読んで承認した後にだけ**作られます。承認なしに
ガイダンスが変わることはありません。

このレッスンを終えると、ウィザードの四つの段階（診断 → 提案 → 承認 → 生成と点検）を自分で動かしてみて、提案書の各行が
何を問うているのかを読めるようになります。

## やってみる

まずサンプルリポジトリを作ります。README が一つと、中身が空の返金案内文書が一つあるだけの小さなリポジトリです。

```sh
$ mkdir -p ~/workspace/shop-docs && cd ~/workspace/shop-docs && git init
$ printf '# shop-docs\n\n주문·결제·환불 안내 문서.\n' > README.md
$ mkdir docs && printf '# 환불 정책\n' > docs/refund.md
$ git add -A && git commit -m init
```

コマンドの中の韓国語は、README の説明文（「注文・決済・返金の案内文書」）と返金案内文書の見出し（「返金ポリシー」）です。

ふだんはエージェントに次のように任せれば十分です。

```text
> このプロジェクトに strata のガイダンスを設定して
```

エージェントは次の四つの段階を代わりに進め、決めることが出てくるたびにあなたに尋ねます。このレッスンでは、各段階で何が
起きるのかを見るために自分で実行します。

### 1 段階目: 診断

ウィザードがリポジトリを見渡し、ルールを選ぶのに必要なのにまだ分かっていない事実を質問として返します。質問ごとに英語（`en:`）と
韓国語（`ko:`）の文言が一緒に出ますが、下には韓国語の行だけを載せました（抜粋）。

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" diagnose . --apply
```

```text
matched_profiles: {}
always_loaded_total: 0
budget_ok: true
open_questions:
- key: domain
  ko: 업무(회사) 프로젝트입니까, 개인 프로젝트입니까? 핸드오프와 지식이 갈 곳이 정해집니다.
- key: team_size
  ko: 이 프로젝트에 몇 명이 함께 일합니까?
- key: lifetime
  ko: 예상 수명은 몇 달, 몇 년, 아니면 일회성입니까?
- key: cross_domain_writes
  ko: 서로의 데이터를 쓰는 도메인 경계가 몇 개입니까?
- key: shared_envs
  ko: 공유 환경(dev·stage·prod)은 무엇이 있습니까?
- key: harnesses
  ko: 어떤 하네스를 씁니까(Claude Code, Codex, Quilt)?
- key: runtime
  ko: 'kit 이 모든 실행 경로에서 같은 python 으로 돌게 무엇을 쓸까요? …'

wrote ~/workspace/shop-docs/.strata/kit/diagnosis.yaml
```

質問の文面は `ko:` の行に韓国語で出ています。順に、業務（会社）のプロジェクトか個人のプロジェクトか、何人で一緒に働くか、
想定する寿命（数か月か、数年か、一回限りか）、互いのデータを書き込むドメイン境界がいくつあるか、共有環境（dev・stage・prod）に
何があるか、どのハーネスを使うか、キットがすべての実行経路で同じ python で動くように何を使うか、を尋ねています。

- `matched_profiles: {}` — **プロファイル**は、スタック（Next.js、Kotlin・Spring など）ごとにあらかじめまとめておいた
  カードの選択と検査の設定です。Markdown しかないリポジトリなので、合うスタックのプロファイルがありません。このような
  ときは共通のガイダンスだけを使う `core.generic` を選びます。
- `always_loaded_total: 0` — セッションごとに必ず読まれるガイダンスの大きさ（バイト）です。まだガイダンスがないので 0 です。
- `open_questions` — ルールを選ぶのに必要な事実です。質問にあるハーネスとは、エージェントを動かすアプリ（Claude Code、
  Codex など）のことです。次の段階でこれらの質問に答えます。

### 2 段階目: 提案

質問に答えながら提案書を作ります。ほとんどは `--answer キー=値` で答え、よく使ういくつかの事実には専用のオプションが
あります（`--uses-vault`、`--domain`、`--harness`）。ここでは、一人で進める個人プロジェクトで、vault を使い、Claude Code で
作業し、数年使う文書だと答えます。

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" recommend . \
    --profile core.generic --uses-vault yes --domain personal --harness claude --locale ko \
    --answer team_size=1 --answer lifetime=years --answer shared_envs=none --answer runtime=uv-venv \
    --apply
```

```text
proposal: 19 cards (12 must), 0 waived, 0 problems → ~/workspace/shop-docs/.strata/kit/proposal.yaml
  facts: uses_vault True, uses_quilt False, domain_work False
  = rec.decision.orchestrator-decisions-flow-to-records: not loaded (condition uses_quilt)
  = rec.kb.generated-views: loaded (condition uses_vault)
  = rec.kb.link-currency: loaded (condition uses_vault)
  ? rec.data.soft-delete-only: not adopted — “삭제는 소프트 삭제만” 카드를 이 프로젝트의 must 로 채택합니까? …
  ? rec.kb.covers-owner: adopted (default from fact:uses_vault) — “바뀐 코드에는 소유 문서가 있다” …
  ? rec.kb.session-records-in-vault: adopted (default from fact:uses_vault) — “세션 기록은 코드 저장소가 아니라 vault 에 둔다” …
  ? rec.placement.minimal-strata-in-code-repo: not adopted — “코드 저장소에는 팀이 실행하는 것만 둔다” …
  ? rec.workflow.worktree-only-with-consent: not adopted — “작업 트리는 사용자 동의가 있을 때만” …
  ? enforcement: none declared — undeclared families are block (coverage, stages: advisory) …
  = answer team_size: 1 (no reason given: --because)
  …
  ? cross_domain_writes: not answered (--answer cross_domain_writes=…)
```

最初の行が要約です。カードを 19 枚提案し、そのうち 12 枚が must で、提案書は `.strata/kit/proposal.yaml` に保存されました。
その下の行は、先頭の記号で読みます。韓国語の引用はカードの主張です（「削除はソフトデリートのみ」「変更したコードには所有
文書がある」「セッションの記録はコードリポジトリではなく vault に置く」「コードリポジトリにはチームが実行するものだけを置く」
「作業ツリーはユーザーの同意があるときだけ」）。

| 記号 | 意味 | この例では |
|---|---|---|
| `=` | あなたの答えや事実ですでに決まったもの | vault を使うと答えたので vault 関連のカード二枚がオンになり、Quilt を使わないのでオーケストレーターのカードは外れました |
| `?` | あなたが変えられるもの | 採用するかを選ぶ must カード五枚、検査の等級の宣言、まだ答えていない質問 |

採用するかどうかを変えるには、同じコマンドに `--adopt rec.data.soft-delete-only` や `--decline rec.kb.covers-owner=理由` を
加えてもう一度実行します。断るときは必ず理由を書きます。次の人が、なぜそう決めたのかを分かるようにするためです。答えにも
`--because team_size=理由` で理由を付けられ、付けなければ上のように `no reason given` と表示されます。

### 3 段階目: 承認

`.strata/kit/proposal.yaml` を開いて読み、いちばん下の `approved: false` を `approved: true` に変えます。この一行が
「人が読んで受け入れた」という印です。承認する前にファイルを作ろうとすると、ウィザードは拒否します。

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" generate . --apply
proposal.yaml is not approved (set approved: true after the user reviews it); use --out <dir> for a review copy
```

### 4 段階目: 生成と点検

承認したら、ガイダンスファイルを作り（`generate`）、できたガイダンスが基準を満たしているかを点検します（`verify`）。

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" generate . --apply
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" verify .
```

## こう表示されれば成功

`generate` は書いたファイルを一行ずつ表示します。リポジトリ直下の `AGENTS.md`・`CLAUDE.md` と、`.strata/` 以下の設定
ファイルです。
最初の行は、このセッションのローカル状態フォルダ（`.strata/local/`）を `.gitignore` に入れたという意味です。`runtime/` 以下のファイルの大きさは、
パスが含まれるのでマシンごとに少しずつ違います。

```text
updated .gitignore: .strata/local/ (session state stays untracked)
wrote AGENTS.md (3718 B)
wrote CLAUDE.md (1664 B)
wrote .strata/profile.yaml (136 B)
wrote .strata/kit/registry.yaml (1139 B)
wrote .strata/kit/quilt-charter.ko.md (1279 B)
wrote .strata/kit/quilt-piece.ko.md (863 B)
wrote .strata/kit/runtime/env.sh (608 B)
wrote .strata/kit/runtime/claude-settings.json (768 B)
wrote .strata/kit/runtime/mcp.json (686 B)
wrote .strata/kit/runtime/launchd-environment.plist.xml (950 B)
wrote .strata/kit/runtime/README.ko.md (964 B)
```

`verify` は、ガイダンスが実際に使えるものかを確かめます。要点だけを抜き出すと次のとおりです（抜粋）。

```text
always_loaded_total: 5382
budget_bytes: 12288
budget: ok
…
approved_musts: 12
sample:set up guidance for this project: strata.init-wizard (expected strata.init-wizard)
sample:write the acceptance criteria: strata.spec (expected strata.spec)
sample:handoff: strata.handoff (expected strata.handoff)
sample:is it done? verify: strata.verify (expected strata.verify)
```

`budget: ok`、`approved_musts: 12`、そしてすべての `sample:` 行で、前のスキルと括弧の中の期待したスキルが同じであれば成功です。

## 何が起きたか

- **`AGENTS.md` が契約です。** 承認した must カード 12 枚と should カード、プロジェクトの事実が入っていて、Claude Code・
  Codex などどのエージェントもこのファイルを読みます。**`CLAUDE.md`** は Claude Code のための短い索引で、「まず
  `AGENTS.md` を読むこと」と、知識ベースの場所、フックの一覧だけを収めています。
- **大きさの予算があります。** 二つのファイルはセッションごとに必ず読まれるので、合わせて 12KB（`budget_bytes: 12288`）を
  超えないように作られます。長いルールの本文はリンクにしておき、必要なときだけ読みます。この例は 5382 バイトです。
- **`sample:` の行は、言葉が適切なスキルに届くかの試験です。** 「ハンドオフ」「終わった？」といった言葉が、その仕事を受け持つ
  スキルにつながるかを確かめた結果です。次のレッスンでは、この経路で実際に仕事を任せます。
- **`.strata/kit/runtime/`** には、このプロジェクトでキットが使う Python と環境変数の設定があります。2 段階目の
  `--answer runtime=uv-venv` に従って作られました。
- **承認した提案書は上書きされません。** 後でキットのカードが変わってもう一度 `recommend` すると、承認済みの
  `proposal.yaml` はそのまま残し、新しい提案を隣に `proposal.next.yaml` として作ります。二つを見比べて移したうえで、
  もう一度承認します。

推奨カードと強度の詳しい説明は[カードと基本ルール](../../concepts/cards-and-constitution.md)にあります。

## 詰まったら

| 表示されるもの | すること |
|---|---|
| `proposal.yaml is not approved` | 3 段階目に戻って提案書を読み、`approved: true` に変えます |
| `budget: FAIL`（`AGENTS.md+CLAUDE.md … B > 12,288 B`） | ガイダンスが 12KB を超えました。このプロジェクトに要らない should カードを `--waive カード=理由` でオフにして、もう一度提案させます |
| 複数のプロファイルが合うという質問 | 主に使うスタックを一つ `--profile` で選びます |
| 確認だけして、まだリポジトリには書きたくない | `--apply` の代わりに `--out /tmp/review` で別のフォルダに作ってみます |

## 次のレッスン

[4. 最初のセッション](04-first-session.md) — `shop-docs` で Claude Code を開き、ヘッダーを読んで、最初の仕事を任せます。
