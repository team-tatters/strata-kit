---
title: "10. 次のセッションで再開する"
sidebar: { order: 10 }
status: ready   # draft | ready — ready のページだけが公開されます
translated_from: 9fcea7e51437
---

# 10. 次のセッションで再開する

## このレッスンですること

レッスン 9 で、セッションをハンドオフで閉じました。このレッスンでは翌日に新しいセッションを開きます。エージェントは昨日の会話を何一つ覚えていませんが、セッション開始時に表示される **[ヘッダー](../../glossary.md)** と昨日のハンドオフだけで、止まった場所から再開します。

再開には二つの場合があります。一つはこのようにセッションとセッションの間をつなぐこと、もう一つは、一つのセッションの中でアプリが長い会話を圧縮する **[コンパクション](../../glossary.md)** を経ても、進めていた作業を失わないことです。レッスンを終えると、どちらの場合にエージェントが何を読んで戻ってくるのかがわかります。このレッスンで共通コースは終わりです。

## やってみる

```sh
$ cd ~/workspace/shop-docs
$ claude
```

```text
> 続けよう
```

エージェントはヘッダーを読み、`latest.md` が指すハンドオフを開いて進行中の項目を確かめたうえで、このセッションの **アクティブファイル** を新しく書きます。アクティブファイルは、一つのセッションがいま何をしているかを書いておく、このマシン専用の状態ファイルです（`.strata/local/active/`）。

セッションの途中で Claude Code がコンパクションを行うと、その直前にプラグインのフック（アプリの決まった時点で自動的に実行されるコマンド）がスナップショットを残し、コンパクションの後に再び表示されるヘッダーがこのセッションのアクティブファイルを指します。フックが呼ぶコマンドは `"$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" pre-compact` です。別に実行する必要はありません。

## こう表示されれば成功

### 新しいセッションのヘッダー

レッスン 4 で初めて見たヘッダーと比べて、変わった行だけを載せました（抜粋）。見るのは最後の行です。

```text
strata · project shop-docs · profile core.generic · domain personal · locale ko
…
next action: 환불 정책 개정 메모를 기획 묶음으로 나눈다 (strata.planning) [active/session-2026-12-07-refund-policy.yaml] · mode multi-session
machine: <machine> (registered) — records and pending items carry this alias
latest handoff next: 기획 묶음 refund-2026-12 를 strata.review 로 새 컨텍스트에서 검사하고, 사유 칸 건을 alice 에게 묻는다 [sessions/session-2026-12-07-refund-policy.md]
```

- レッスン 4 の `resume: no handoff …` の行が **`latest handoff next:`** に変わりました。レッスン 9 で閉じるときに書いた `next_session` がそのまま表示されています。
- `next action` は、このセッションのアクティブファイルがまだないので、いちばん最近のアクティブファイル（昨日のセッションのもの）をファイル名とともに示します。昨日のセッションが最初に書いた次の行動がそのまま残っているので、古い内容です。ハンドオフを閉じてもアクティブファイルは変わらないため、セッションのあいだで続きの場所は `next action` ではなく `latest handoff next` で読みます。このセッションのアクティブファイルを書けば、`next action` も今日の作業に変わります。

### エージェントの最初の返答（抜粋）

エージェントは昨日の進行中の二項目をそのまま取り上げ、いますぐできることと、人の答えを待っていることを分けて伝えます。

```text
strata · shop-docs · core.generic · personal — 핸드오프 session-2026-12-07-refund-policy 에서 이어 갑니다.
진행 중 두 항목:
  1. 기획 묶음 refund-2026-12 를 새 컨텍스트에서 검사 — 이 세션이 그 새 컨텍스트입니다. 지금 할 수 있습니다.
  2. 사유 칸 의견 — alice 가 주문 서비스 쪽으로 넘길지 정해야 풀립니다. 정하셨나요?
작업 모드: 단일 세션. 경로: strata.review (묶음 검사만 요청)
이 세션의 상태 파일 .strata/local/active/session-2026-12-08-refund-review.yaml 을 만들고 시작할까요?
```

（返答の内容: ハンドオフ `session-2026-12-07-refund-policy` から再開する。進行中は二項目で、一つ目の企画バンドルの検査は「このセッションこそがその新しいコンテキストなので、いまできる」、二つ目の理由欄の意見は「alice が注文サービス側に回すかを決めれば進む。決まりましたか？」。作業モードは単一セッション、経路は `strata.review`。最後に、このセッションの状態ファイルを作って始めてよいかを尋ねています。）

確認を取ると、エージェントがアクティブファイルを書きます。`resumed_from` に昨日のハンドオフが出典として書かれ、`harness_session_id` にこのセッションを識別する ID が入ります。

```yaml
harness_session_id: "<session-id>"
session:
  date: "2026-12-08"
  mode: "single-session"
  declared_scope: "기획 묶음 refund-2026-12 를 새 컨텍스트에서 검사"
  resumed_from: "sessions/session-2026-12-07-refund-policy.md"
next_action: "기획 묶음 refund-2026-12 를 strata.review 로 검사한다"
```

### コンパクション前のスナップショット

セッションの途中でコンパクションが起きると、フックが次のような行を残します。

```text
📸 Strata: Compaction 스냅샷 저장 — <시각>
   복원 시 .strata/local/active/session-2026-12-08-refund-review.yaml 참조
```

（「コンパクションのスナップショットを保存。復元時は `.strata/local/active/session-2026-12-08-refund-review.yaml` を参照」という意味です。）

スナップショット（`.strata/local/last-compaction.yaml`）には、コンパクションの後にエージェントが読み直すファイルとその順序が書かれます。

```yaml
compaction:
  occurred_at: "<시각>"
  warning: |
    Compaction이 발생했습니다.
    대화 내역이 요약되었을 수 있습니다.
    다음 파일을 참조하여 컨텍스트를 복원하세요:
    - .strata/local/active/session-2026-12-08-refund-review.yaml
    - .strata/local/session-plan.yaml
    - ~/workspace/shop-docs/.strata/decisions.yaml

recovery_steps:
  - ".strata/local/active/session-2026-12-08-refund-review.yaml 에서 현재 진행 중인 태스크 확인"
  - "session-plan.yaml 에서 세션 실행 계획 확인"
  - "decisions.yaml 에서 이번 세션의 결정 사항 확인"
  - "필요한 참조 파일만 최소한으로 다시 로드"
```

（`warning` は「コンパクションが起きた。会話履歴は要約されているかもしれない。次のファイルを参照してコンテキストを復元すること」、`recovery_steps` は「アクティブファイルで進行中のタスクを確認」「session-plan.yaml でセッションの実行計画を確認」「decisions.yaml でこのセッションの決定事項を確認」「必要な参照ファイルだけを最小限読み直す」という手順です。）

コンパクション後のヘッダーは **このセッションの** アクティブファイルだけを選びます。昨日のファイルは `1 other` として数だけを数えます。

```text
next action: 기획 묶음 refund-2026-12 를 strata.review 로 검사한다 [active/session-2026-12-08-refund-review.yaml, 1 other] · mode single-session
latest handoff next: 기획 묶음 refund-2026-12 를 strata.review 로 새 컨텍스트에서 검사하고, 사유 칸 건을 alice 에게 묻는다 [sessions/session-2026-12-07-refund-policy.md]
```

アクティブファイルを書いていない別のセッションがコンパクションを経た場合は、ほかのセッションのアクティブファイルを代わりに使うことはせず、自分のファイルがないとだけ伝えます。

```text
next action: (no active file for this session, 2 other session file(s) not used)
```

確認: 新しいセッションの最初の返答がハンドオフの進行中の項目をそのまま取り上げ、コンパクション後のヘッダーの `next action` がこのセッションのアクティブファイルを指していれば成功です。

## 何が起きたか

- **記憶は会話ではなくファイルにあります。** これは must カード `rec.session.state-in-files` が定めていることです。このレッスンでエージェントが読んだのは、ヘッダー、`latest.md`、オーダー、決定レコード、仕様で、どれもレッスン 1〜9 でファイルとして残したものです。そのため、別のエージェントや別のマシンで開いても同じ場所から始められます。
- **再開には二種類あります。** セッションとセッションの間はハンドオフ（`latest handoff next`）が、一つのセッションの中のコンパクションはアクティブファイルとスナップショットが受け持ちます。アクティブファイルは `harness_session_id` で自分のセッションを識別するので、同じリポジトリで複数のセッションが同時に動いていても、コンパクションの後にほかのセッションの作業を続けてしまうことはありません。
- **ハンドオフがないとき。** ヘッダーは `resume:` の行で、どこを探したかを伝え、人に尋ねる前にリポジトリのノートファイルと `git log` から見るよう促します（レッスン 4）。
- **一つのトピックをひと目で見たいなら、ノードページを開きます。** 索引を作ると、vault の `projects/shop-docs/nodes/refund.md` に、`refund` トピックの仕様、決定、企画、作業ログが一ページにまとまります。生成されるページなので、読むだけにします。

  ```text
  ## 최종형상
  - **[[refund-guide]]** (specification, active, updated 2026-12-07) — paths 2
  ## 결정
  - **[[DEC-2026-12-07-01]] (현행)** 2026-12-07 — 환불 신청 기한
  ## 작업이력
  - 2026-12-07 [[session-2026-12-07-refund-policy]] — doc_change 선언 없음
  ```

  （見出しは順に「最終形状」「決定」「作業履歴」で、決定の `(현행)` は「現行」を意味します。）

## 詰まったら

| 表示されるもの | すること |
|---|---|
| `latest handoff next:` の行がない | `STRATA_VAULT` が設定されているか、`sessions/latest.md` があるかを確かめます。ハンドオフの `next_session` が空だと、この行は出ません |
| `next action` が昨日の作業を指している | このセッションのアクティブファイルがまだないためです。エージェントがファイルを変える作業を始める前に新しく書きます |
| コンパクション後に `no active file for this session` | このセッションのアクティブファイルに `harness_session_id` がないか、違っています。エージェントにハーネスのセッション ID を書かせます |
| `latest handoff pending for other machines: …` | 昨日のハンドオフの残り作業のうち、ほかのマシンでしか解けない項目です。このマシンの作業ではありません |

## 次のレッスン

共通コースはここまでです。インストールから企画、仕様、決定、実装、検証、ハンドオフ、次のセッションまで、ひと回りしました。

- コードのあるプロジェクトに進むなら、[Web コース](../web/01-profile.md)（Next.js）か [API コース](../api/01-profile.md)（Kotlin・Spring）へ進みます。二つのコースはこのコースを終えた前提で、プロファイルの選び方やレイヤー検査のように、スタックによって変わる部分だけを扱います。
- 自分のプロジェクトにすぐ適用したいなら、[プロジェクトに導入する](../../guides/set-up-a-project.md) から読みます。このコースで試した作業の一つひとつは、[決定を記録する](../../guides/record-a-decision.md)、[ハンドオフと再開](../../guides/handoff-and-resume.md) といったガイドにより詳しく書かれています。
- なぜこういう形なのかが気になるなら、[全体像](../../concepts/overview.md) から始めます。
