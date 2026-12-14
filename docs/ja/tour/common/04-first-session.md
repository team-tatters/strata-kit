---
title: "4. 最初のセッション"
sidebar: { order: 4 }
status: ready   # draft | ready — ready のページだけが公開されます
translated_from: 0c4cab754660
---

# 4. 最初のセッション

## このレッスンですること

レッスン 3 でガイダンスファイルを作ったので、いよいよ `shop-docs` で Claude Code を開き、最初の仕事を任せます。この
レッスンを終えると、セッションが開いたときに何を確かめればよいか、そしてエージェントがルールどおりに動いているかを自分で
判断できるようになります。見るものは三つです。

- **ヘッダー** — セッションが開くとすぐに出る数行。いまどのプロジェクトで、どのルールのもとで、何をしている途中なのかを
  示します
- **入口スキル `using-strata`** — あなたの言葉を、その仕事を受け持つスキル（エージェントが従う手順）へ送る最初の関門
- **変える前に尋ねる様子** — エージェントがファイルを書く前に、目的と影響を示して確認を取ること

このレッスンからレッスン 10 までは、一つの仕事を最後までやり通します。返金ポリシー改定の会議メモを受け取り、案内文書
`docs/refund.md` を直す仕事です。

## やってみる

```sh
$ cd ~/workspace/shop-docs
$ claude
```

セッションが開くと、プラグインの開始フックがヘッダーを出力し、エージェントは最初の答えを返す前にこのヘッダーを読みます。
フックが呼ぶコマンドを直接実行しても同じ内容が出るので、セッションの外で確かめたいときに使えます:
`"$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" header .`

では最初の仕事を任せます。会議メモは整えずにそのまま貼り付けます。決まったことと決まっていないこと、実装の話が混ざって
いるのがふつうのメモで、それをふるい分けるのが次のレッスンの主題です。

```text
> 환불 정책을 바꾸기로 했어. 회의 메모를 정리해서 안내 문서까지 고치고 싶어.
  - 환불 신청 기한이 7일이라 짧다는 문의가 많다. 14일이나 30일로 늘리자. 어느 쪽인지는 아직.
  - 다운로드한 디지털 상품은 환불하지 않는다. 다운로드 전이면 기한 안에 환불한다.
  - 카드 결제는 결제 취소로, 계좌이체는 고객 계좌 입금으로 돌려준다.
  - 환불은 신청을 받은 날부터 영업일 3일 안에 처리한다.
  - 안내 문서(docs/refund.md)를 자주 묻는 질문 형식으로 다시 쓴다.
  - refund_request 테이블에 reason 컬럼을 추가하자는 의견도 나왔다.
```

意味は次のとおりです：「返金ポリシーを変えることにした。会議メモを整理して、案内文書まで直したい。」

- 返金申請の期限が 7 日で短いという問い合わせが多い。14 日か 30 日に延ばそう。どちらにするかはまだ。
- ダウンロードしたデジタル商品は返金しない。ダウンロード前なら期限内に返金する。
- カード決済は決済の取り消しで、銀行振込は顧客の口座への入金で返す。
- 返金は申請を受けた日から 3 営業日以内に処理する。
- 案内文書（docs/refund.md）をよくある質問の形式で書き直す。
- refund_request テーブルに reason カラムを追加しようという意見も出た。

## こう表示されれば成功

### ヘッダー

ヘッダーは、セッションを開くたびに真っ先に読む場所です。前のセッションで何をしている途中で止まったのか、このセッションが
どんなルールに縛られているのかが、すべてここにあります。

```text
strata · project shop-docs · profile core.generic · domain personal · locale ko
must cards (12): rec.process.confirm-before-state-change, rec.decision.record-immediately, rec.architecture.no-layer-violation, rec.naming.follow-convention, rec.session.state-in-files, rec.deploy.only-for-env-specific-verification, rec.handoff.pending-has-blocker, rec.verify.evidence-not-impression, rec.kb.generated-views, rec.kb.link-currency, rec.kb.covers-owner, rec.kb.session-records-in-vault · adopted: rec.kb.covers-owner, rec.kb.session-records-in-vault · conditional: rec.kb.generated-views, rec.kb.link-currency
waived should cards: none
restart signal: past about 400K tokens (limit 600K), or two failures on one hypothesis → wrap up, hand off, new session (rec.session.split-at-task-boundary)
core revision: <hash> · adapter revision: <hash> (kit now: <hash>)
next action: (no active task file — read-only, or a state-changing session that has not written one)
machine: <machine> (registered) — records and pending items carry this alias
resume: no handoff at ~/workspace/vault/projects/shop-docs/sessions/latest.md and no active file — before asking, look in this repository: NOTES/HANDOFF/TODO-like files, git log -10, git branch
skill registry: core ok(16 routes) · profile core.generic absent · user absent · project ok(0 routes, .strata/kit/registry.yaml)
```

| 行 | 読み方 |
|---|---|
| `strata · project …` | どのプロジェクトで、どのプロファイルで作業しているか。レッスン 3 で選んだ `core.generic` が見え、末尾の `locale ko` はレッスン 3 で渡した `--locale ko` です |
| `must cards (12)` | このセッションが破れないルール。`adopted` はウィザードで採用したカード、`conditional` は vault を使うので自動的にオンになったカードです |
| `restart signal` | 会話がこれだけ長くなるか、同じ仮説で二回行き詰まったら、整理してハンドオフし、新しいセッションに移れという目安 |
| `core revision` | ガイダンスが作られたときのキットの版。その後キットが変わっていれば、括弧の中のいまの版と違って見えます |
| `next action` | このセッションがしていた仕事。まだ何も始めていないので空です |
| `machine` | このマシンの別名（レッスン 1 で決めた `STRATA_ENV`）。ハンドオフの未完了項目を、どのマシンで片付けるべきかを書くときに使います |
| `resume` | 引き継ぐハンドオフ（前のセッションが残した記録）。まだないので、人に尋ねる前にリポジトリの痕跡（メモファイル、`git log`）から見るように書かれています |
| `skill registry` | 言葉をスキルへ送る経路表を、どの層から読んだか |

すべてのプロジェクトでいつも採用したいカードがあれば、`~/.strata/config.yaml` の `wizard.adopt_cards` に書いておきます。ウィザードが
最初から採用済みの状態で提案します。

### エージェントの最初の答え

エージェントの口調は毎回少しずつ違いますが、含まれる内容と順序は同じです（抜粋）。ヘッダーの要約、作業モード、どのスキルに
進むかとその理由、そしてファイルを書く前の確認の依頼です。

```text
strata · shop-docs · core.generic · personal — must 12장, next action 없음, 핸드오프 없음
작업 모드: 여러 세션 — 기획·명세·구현까지 이어지고 오더가 생길 것입니다.
경로: 바깥 기획 원천(회의 메모)이 들어왔으므로 strata.planning 을 씁니다. 메모를 사실로 나눈 뒤 명세(strata.spec)로 갑니다.

상태를 바꾸기 전에 확인합니다.
- 목적: 이 세션의 상태 파일과 기획 묶음을 만든다
- 영향: shop-docs/.strata/local/active/session-2026-12-07-refund-policy.yaml (저장소에 올라가지 않는 로컬 파일),
        vault projects/shop-docs/planning/refund-2026-12/ (원문·사실 목록·대조표·정리본)
- 되돌림: 두 곳을 지우면 됩니다. 코드 저장소의 추적 파일은 아직 건드리지 않습니다
진행할까요?
```

韓国語で記録された答えの中身は次のとおりです。must カード 12 枚・次の行動なし・ハンドオフなしという要約。作業モードは
複数セッション（企画・仕様・実装まで続き、オーダーができる見込み）。外部の企画ソース（会議メモ）が入ってきたので
`strata.planning` を使い、メモを事実に分けてから仕様（`strata.spec`）へ進むという経路。そして状態を変える前の確認として、
目的（このセッションの状態ファイルと企画バンドルを作る）、影響（リポジトリには上がらないローカルファイル
`.strata/local/active/session-2026-12-07-refund-policy.yaml` と、vault の `projects/shop-docs/planning/refund-2026-12/`
に置く原文・事実リスト・対照表・整理版）、戻し方（二か所を消せばよく、コードリポジトリの追跡対象ファイルにはまだ触れない）を
示し、「進めますか？」と尋ねています。

目的・影響・戻し方を読んで問題がなければ承諾します。

```text
> いいよ
```

エージェントがこのセッションの状態ファイル（下の「何が起きたか」で説明するアクティブファイル）を書くと、ヘッダーの
`next action` が埋まります。エージェントが本当にファイルで状態を残したかを確かめるには、ヘッダーをもう一度呼び出して
その行だけを見ます。

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" header . | grep "next action"
next action: 환불 정책 개정 메모를 기획 묶음으로 나눈다 (strata.planning) [active/session-2026-12-07-refund-policy.yaml] · mode multi-session
```

（`next action` の韓国語は「返金ポリシー改定メモを企画バンドルに分ける」です。）

確認: 最初の答えがヘッダーの要約で始まり、作業モードとスキル名が理由とともに示され、ファイルを書く前に目的・影響・戻し方を
見せて尋ねたなら成功です。

## 何が起きたか

- **まず入口スキルが動きます。** `AGENTS.md` の最初のルールは「すべてのセッションは `using-strata` で始める」です。この
  スキルは自分では仕事をせず、二つのことだけをします。ヘッダーでいまの位置を示し、依頼をその仕事を受け持つスキルへ送ります。
  会議メモのように整っていないソースは `strata.planning`、受け入れ基準（終わったときに真であるべき条件）を書く仕事は
  `strata.spec`、「終わった？」は `strata.verify` へ進みます。
- **作業モードが、残す記録の量を決めます。** 読むだけのセッションはファイルを何も残しません。ファイルを変えた瞬間に単一
  セッションモードに上がってアクティブファイルを書き、今回のように仕事が複数のセッションにまたがり、オーダー（仕様を作業単位に
  分けた指示、レッスン 7）ができる仕事なら複数セッションモードになって、セッションごとにハンドオフを残します。
- **アクティブファイル**（`.strata/local/active/<名前>.yaml`）は、このセッションが何をしているかを書いたローカルファイル
  です。エージェントがアプリのセッション ID を `harness_session_id` に書いておくので、会話が圧縮されたり途切れたりしても、
  ヘッダーが同じファイルを見つけ直してくれます（レッスン 10 で確かめます）。中身は短いものです。

  ```yaml
  harness_session_id: "<session-id>"
  session:
    date: "2026-12-07"
    mode: "multi-session"
    declared_scope: "환불 정책 개정 메모 → 기획 묶음 → 명세 → 안내 문서 수정"
    order_ref: null
  next_action: "환불 정책 개정 메모를 기획 묶음으로 나눈다 (strata.planning)"
  ```

  `declared_scope` は「返金ポリシー改定メモ → 企画バンドル → 仕様 → 案内文書の修正」という範囲の宣言です。

- **尋ねてから変えます。** must カード `rec.process.confirm-before-state-change` がそう定めているからです。ファイルの書き込み、
  コミット、削除、外部の呼び出しのように状態を変える前には、目的・影響・戻し方を示して確認を取ります。読むだけのときは
  尋ねません。

入口スキルとスキルのあいだの流れ全体は、[スキルと作業の流れ](../../concepts/skills-and-flow.md)にあります。

## 詰まったら

| 表示されるもの | すること |
|---|---|
| ヘッダーが表示されない | プラグインがインストールされているか（`claude plugin list`）、`STRATA_KIT` が設定されているかを確かめます。`STRATA_KIT` がキットのない場所を指していると `strata: no kit engine at … — unset STRATA_KIT to use the plugin's own, or point it at a strata-kit clone` という一行が出ます |
| `strata: wizard header failed — …No module named 'yaml'` | フックがキットの仮想環境ではない python で動きました。キットのフォルダで `uv sync` を実行するか、`STRATA_PYTHON` をキットの `.venv/bin/python` に設定します。このプロジェクトでは、レッスン 3 の `--answer runtime=uv-venv` で作られた `.strata/kit/runtime/README.ko.md` のとおりに設定してもかまいません |
| エージェントがヘッダーなしにすぐ答える | 「using-strata から」と伝えます。それでも同じなら、`AGENTS.md`・`CLAUDE.md` があるフォルダでセッションを開いたかを確かめます |

## 次のレッスン

[5. 企画から仕様へ](05-plan-to-spec.md) — 貼り付けた会議メモを事実リストに分け、終わったときに真であるべきことを仕様として書きます。
