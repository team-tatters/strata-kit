---
title: "9. ハンドオフ"
sidebar: { order: 9 }
status: ready   # draft | ready — ready のページだけが公開されます
translated_from: a5244e4aacdb
---

# 9. ハンドオフ

## このレッスンですること

レッスン 8 で、今日の作業が証拠とともに確かめられました。ここでセッションを閉じます。「handoff」と言うと、`strata.handoff` スキルが **[ハンドオフ](../../glossary.md)** を vault に書きます。ハンドオフは、次のセッションが **この会話なしで** 続けられるように残す記録で、次の四つを含みます。

- 何を終えたか、その証拠は何か
- 何が残っているか、なぜ止まっているか、何があれば進められるか
- どんな決定をしたか
- 次の人が何に注意すべきか

最後に `sessions/latest.md` がこの記録を指すようにして、次のセッションがどこから読めばよいかをすぐ見つけられるようにします。レッスンを終えると、セッションをきちんと閉じられたかを自分で確かめられるようになります。

## やってみる

```text
> handoff
```

エージェントはまずハンドオフの骨組みを作ります。このコマンドは空の節を持つファイルを作りながら、レッスン 6 の決定レコードがコミットされているかと、レッスン 8 のカバレッジゲートをあわせて実行し直し、ゲートが見つけたトピックノードをファイルのフロントマターにあらかじめ埋めます。

```sh
$ cd ~/workspace/shop-docs
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" handoff refund-policy "환불 정책 개정 — 기획·명세·결정·안내 문서"
```

（二つ目の引数はセッションのトピックで、「返金ポリシー改定 — 企画・仕様・決定・案内文書」という意味です。）

エージェントは各節を埋め、レッスン 7 のオーダーの `status` を `done` に変えたうえで、次のセッションがすること（`--next`）とその理由を書いてセッションを閉じます。

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" ledger close "$STRATA_VAULT/projects/shop-docs/sessions/session-2026-12-07-refund-policy.md" \
    --next "기획 묶음 refund-2026-12 를 strata.review 로 새 컨텍스트에서 검사하고, 사유 칸 건을 alice 에게 묻는다" \
    --reason "진행 중 두 항목이 남음"
```

（`--next` は「企画バンドル refund-2026-12 を strata.review で新しいコンテキストから検査し、理由欄の件を alice に尋ねる」、`--reason` は「進行中の項目が二つ残っている」という意味です。）

## こう表示されれば成功

### 骨組み

骨組みコマンドの出力です。上から順に、決定レコードのコミット確認、カバレッジゲート、ハンドオフファイルの作成、リンク検査、vault のコミットが表示されます。最後に `✅ 핸드오프 준비 완료`（ハンドオフの準備完了）が出れば成功です。リンク検査の `새 위반 0건`（新しい違反 0 件）は、このセッションが新たに壊したリンクはないという意味です。

```text
clean — ~/workspace/shop-docs/.strata/decisions 미커밋 레코드 없음
커버리지 게이트 — shop-docs (since 2026-12-07)
  명세 없는 변경 코드 0 · 후보 0
  변경 파일 21 · 소유 명세 1 · 미소유 소스 0 · 유도 노드 1
  소유: [[refund-guide]] refund — 갱신됨 (updated 2026-12-07)
  WARN[advisory]: nodes 누락: refund — 세션 frontmatter nodes 에 추가
📝 핸드오프 생성: ~/workspace/vault/projects/shop-docs/sessions/session-2026-12-07-refund-policy.md
핸드오프는 vault(Tier V)에 작성됩니다 — 프로젝트 repo 커밋 불필요.
Builder가 내용을 채운 뒤 vault 동기화가 실행됩니다.
링크 검사: 전체 위반 1건 (broken 1) · 참고(생성 문서·원문 불변 문서·대체 문서 참조) 1건 · 기준선 0건 · 새 위반 0건 · 고쳐짐 0건
vault commit: session shop-docs 2026-12-07: 환불 정책 개정 — 기획·명세·결정·안내 문서 ( 13 files changed, 395 insertions(+), 2 deletions(-))
vault-git 경고: push 실패 (오프라인?) — 다음 동기화 때 재시도됨
✅ 핸드오프 준비 완료
```

### 埋めたハンドオフ（抜粋）

エージェントが埋めたハンドオフです。特に `## 진행 중`（進行中）の節を見てください。残った作業ごとに、止まっている理由（`blocker`）と、それを解く条件（`unblocked_by`）が対になって書かれています。

```markdown
---
title: "session 2026-12-07 refund-policy"
type: session
project: shop-docs
machine: <machine>
created: 2026-12-07
topic: "환불 정책 개정 — 기획·명세·결정·안내 문서"
nodes: ["refund"]
orders: ["[[projects/shop-docs/tasks/2026.12.07/01-refund-faq/_order]]"]
kb_updates: ["[[refund-guide]]", "constraint-registry CON-shop-docs-001"]
next_session: "기획 묶음 refund-2026-12 를 strata.review 로 새 컨텍스트에서 검사하고, 사유 칸 건을 alice 에게 묻는다"
---

> 커버리지: 명세 없는 변경 코드 0 · 후보 0

## 완료
completed:
  - description: "오더 2026.12.07-01 task-01·02 — 안내 문서 검사와 자주 묻는 질문 형식의 안내 문서"
    files_created: ["tests/check_refund_doc.py"]
    files_modified: ["docs/refund.md"]
    tests_passed: true
    evidence: ".strata/local/verify/session-2026-12-07-refund-policy.yaml — passed · fresh"
  # … 企画バンドル、所有する仕様の項目

## 진행 중
in_progress:
  - description: "기획 묶음 refund-2026-12 를 새 컨텍스트에서 검사 (strata.review)"
    blocker: "묶음을 쓴 이 세션은 자기 글을 검사할 수 없다"
    unblocked_by: "새 세션이 묶음을 읽고 kb planning check 와 리뷰를 돌림"
  - description: "환불 요청에 사유 칸을 더하자는 의견 (대조표 9행, 코드 행선지)"
    blocker: "안내 문서 저장소 밖(주문 서비스)의 일이라 이 프로젝트에서 할 수 없다"
    unblocked_by: "alice 가 주문 서비스 쪽 기획으로 넘길지 정함"

## 결정 사항
decisions_made:
  - "DEC-2026-12-07-01"

## 판단 과정
judgement:
  - asked: "새 환불 기한은 14일인가 30일인가"
    answered: "alice — 14일. 문의 대부분이 8~14일에 몰렸고 30일은 다운로드 확인이 어려움"
  - reversed: "안내 문서에 '어디서 신청하나요' 질문을 넣었다가 뺌"
    why: "PRD 에 없는 내용이라 명세 밖의 추가였다"

## 주의 사항
warnings:
  - "기한을 바꾸려면 DEC-2026-12-07-01 을 먼저 대체한다 (CON-shop-docs-001). 문서와 검사를 같이 고친다"
```

節の見出しは韓国語版キットが書いたもので、`완료` が「完了」、`진행 중` が「進行中」、`결정 사항` が「決定事項」、`판단 과정` が「判断の過程」、`주의 사항` が「注意事項」です。進行中の二項目は、「企画バンドルを新しいコンテキストで検査する — この企画を書いたセッションは自分の文章を検査できないので、新しいセッションが読んで `kb planning check` とレビューを行えば進む」と、「返金リクエストに理由欄を加えるという意見 — 案内文書のリポジトリの外（注文サービス）の作業なのでこのプロジェクトではできず、alice が注文サービス側の企画に回すかを決めれば進む」です。

実際のファイルでは、各節の内容が ```` ```yaml ```` ブロックの中に入っています。節の見出しは手で変えません。

### 閉じる

`ledger close` の出力です。閉じる直前にゲートをもう一度実行し、最後の行で次のセッションがすることを繰り返し示します。

```text
커버리지 게이트 — shop-docs (since 2026-12-07)
  명세 없는 변경 코드 0 · 후보 0
  변경 파일 21 · 소유 명세 1 · 미소유 소스 0 · 유도 노드 1
  소유: [[refund-guide]] refund — 갱신됨 (updated 2026-12-07)
  통과 — 경고 없음
vault commit: session shop-docs 2026-12-07: 환불 정책 개정 — 기획·명세·결정·안내 문서 ( 2 files changed, 40 insertions(+), 32 deletions(-))
vault-git 경고: push 실패 (오프라인?) — 다음 동기화 때 재시도됨
closed → next=기획 묶음 refund-2026-12 를 strata.review 로 새 컨텍스트에서 검사하고, 사유 칸 건을 alice 에게 묻는다
```

閉じた後に `sessions` フォルダを見ると、`latest.md` が今日のハンドオフを指しています。次のセッションはこのリンクで今日の記録を見つけます。

```sh
$ ls "$STRATA_VAULT/projects/shop-docs/sessions"
latest.md
session-2026-12-07-refund-policy.md
$ readlink "$STRATA_VAULT/projects/shop-docs/sessions/latest.md"
session-2026-12-07-refund-policy.md
```

確認: ゲートが「통과 — 경고 없음」（通過 — 警告なし）を示し、進行中の項目ごとに `blocker` と `unblocked_by` があり、`latest.md` が今日のハンドオフを指していれば成功です。

## 何が起きたか

- **ハンドオフは次のセッションのためのものです。** 次のセッションのエージェントは今日の会話を知りません。読むのはこのファイルと、そこに張られたリンク（オーダー、仕様、決定）だけです。そのため「完了」には変更したファイルと証拠を書き、「決定事項」には決定 id だけを書きます。決定の内容はレッスン 6 のレコードファイルが基準なので、ここに書き写しません。
- **残った作業には、止まっている理由と解ける条件が一緒にあります。** これは must カード `rec.handoff.pending-has-blocker` が定めていることです。「ユーザー待ち」の一行では何を待っているのか誰にもわからず、そういう項目はセッションごとに先送りされるだけです。特定のマシンでしか解けない項目なら、`machine:` にそのマシンの別名を書きます。
- **「判断の過程」は振り返りの材料です。** 人に尋ねたこととその答え、覆した判断とその理由を数行残します。後で「なぜこうなったのか」を振り返るとき、決定レコードにするほど大きくない判断がここにあります。
- **閉じるときにゲートを実行し直します。** 骨組みのときに出た「nodes 누락」（nodes の欠落）の警告は、ハンドオフのフロントマターに `nodes: ["refund"]` が入ったことで、閉じるときには「통과」（通過）に変わりました。ゲートが作業を止める等級の結果を出したら、セッションを完了として閉じず、仕様を書くか、理由と期限を残してから閉じます。
- **コミットするのはこのセッションが書いたものだけ。** どちらのコマンドも vault の `projects/shop-docs/` だけをコミットします（自動生成されるノードページは除く）。ほかのセッションが書いたファイルを一緒に上げることはなく、コードリポジトリには触れません。
- このセッションが進行状況をエージェントのメモリに書いていたなら、エージェントはそれをハンドオフに移すよう提案します（`kb hygiene --memory`）。今回のセッションはメモリを使っていません。

## 詰まったら

| 表示されるもの | すること |
|---|---|
| `오류: 이미 존재 — …` | 同じ日に同じ名前のハンドオフがあります（「エラー: すでに存在」）。別の名前（slug）を使います |
| `vault-git 경고: push 실패 (오프라인?)` | vault にリモートがなければ必ず出ます。コミットはローカルで済んでいます |
| 閉じる処理が exit 4 で終わる | ベースライン外の新しいリンク違反です。`kb link-check --project shop-docs` で確認してリンクを直し、もう一度閉じます（閉じ直してかまいません） |
| `next_session: null` のまま閉じようとしている | 次にすることを書くか、本当にないなら `--next none --reason "<理由>"` で閉じます |
| `미커밋 레코드/인덱스` の警告 | レッスン 6 と同じように、コードリポジトリの決定レコードをコミットします |

## 次のレッスン

[10. 次のセッションで再開する](10-resume.md) — 翌日に新しいセッションを開き、今日の作業を覚えていないエージェントが、このハンドオフだけを頼りに止まった場所へ戻ってくる様子を見ます。
