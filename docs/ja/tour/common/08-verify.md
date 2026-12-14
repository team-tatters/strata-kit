---
title: "8. 検証"
sidebar: { order: 8 }
status: ready   # draft | ready — ready のページだけが公開されます
translated_from: 214c6a448fe3
---

# 8. 検証

## このレッスンですること

レッスン 7 で検査が `exit=0` で通りました。だからといって、すぐに「終わった」とは言いません。このレッスンでは、「終わった？」という問いに `strata.verify` スキルが証拠で答える過程を見ます。確かめることは二つです。

- **証拠はまだ有効か。** 検査結果を **証拠ファイル** として残し、その後ファイルが変わっていないかを比べます。
- **変わったファイルごとに、受け持つ仕様があるか。** **カバレッジゲート**（変わったファイルと、そのファイルを受け持つ仕様を突き合わせる検査）を実行します。受け持つ仕様のないファイルが一つ見つかり、仕様を書いて埋めます。

レッスンを終えると、エージェントの「完了」報告がどんな証拠でできているかを読めるようになります。

## やってみる

```text
> 終わった？
```

エージェントは「終わった」と答える前に `strata.verify` に進みます。まずレッスン 7 の検査を **記録器**（`verify_evidence.py record`）で実行し直します。記録器はコマンドをそのまま実行し、終了コードと出力の末尾、そして触ったファイルの内容ハッシュ（ファイルの内容から計算した指紋）を `.strata/local/verify/<セッション>.yaml` に残します。続いて `check` で、その証拠がいまのファイルと一致するかを見ます。

```sh
$ cd ~/workspace/shop-docs
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/verify_evidence.py" record \
    --files docs/refund.md tests/check_refund_doc.py -- python3 tests/check_refund_doc.py
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/verify_evidence.py" check
```

次に、変わったファイルごとに受け持つ仕様があるかを見ます。ゲートは vault の検索索引を読むので、先に索引を作り直します。

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" build-index --project shop-docs
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" coverage-gate --project-dir .
```

## こう表示されれば成功

### 証拠

`record` の出力です。一行目が証拠ファイルの場所と終了コードで、その下は検査の出力そのままです。

```text
evidence: ~/workspace/shop-docs/.strata/local/verify/session-2026-12-07-refund-policy.yaml (exit 0)
ok   AC1 질문 제목 다섯 개 이상
…
5/5 통과
```

`check` の出力は一行です。

```text
passed · fresh · 2026-12-07T13:46:53+00:00 · python3 tests/check_refund_doc.py
```

`passed · fresh` は、検査が通り、記録してからそのファイルが変わっていないという意味です。試しに `docs/refund.md` の末尾に一行書き足して `check` し直すと、証拠が古くなったと出ます（終了コード 1）。

```text
passed · stale: docs/refund.md · 2026-12-07T13:46:53+00:00 · python3 tests/check_refund_doc.py
```

`stale` の後に、どのファイルが変わったかが表示されます。書き足した行を消すと内容ハッシュが記録と同じになり、再び `fresh` になります。ファイルを本当に変えたなら、`record` で検査を実行し直します。証拠が古いかどうかはコミットではなく内容で判定します。コミットしただけでは古くならず、内容が変われば古くなります。

### カバレッジゲート — 一回目

索引ビルドの終わりの部分です。エラーが 0 なら問題ありません。

```text
  검증: 경고 0 / 에러 0
```

```text
커버리지 게이트 — shop-docs (since 2026-12-07)
  명세 없는 변경 코드 1 · 후보 0 · 새 명세 필요 1
  새 명세 필요 — tests/check_refund_doc.py 1
  변경 파일 21 · 소유 명세 0 · 미소유 소스 1 · 유도 노드 0
  WARN[advisory]: 미소유 표면 1건 (소유 명세 없음): tests/check_refund_doc.py — 명세 생성 또는 covers 확장
```

ゲートの最初の結果です。見るのは `새 명세 필요`（新しい仕様が必要）の行です。今日変わったソースのうち、`tests/check_refund_doc.py` を受け持つ仕様がありません。レッスン 5 の差分リストに書いておいた「受け持つ仕様なし」が、ここで表に出たわけです。`WARN[advisory]` は知らせるだけで作業は止めない等級です（[検査と等級](../../concepts/grades-and-checks.md)）。最後の行は「所有者のいない対象が 1 件ある。仕様を作るか covers を広げること」という意味です。

### 受け持つ仕様を書く

エージェントは `strata.kb-update` スキルで **[現状仕様（as-built）](../../glossary.md)**（いま作られている形を記した知識文書）を vault に書きます。フロントマターの `covers` 欄が、この仕様が受け持つパスです。ここに `tests/` が入ってはじめて、ゲートが上のファイルの所有者を見つけられます。

```yaml
---
title: "환불 안내 문서"
type: specification
project: shop-docs
status: active
nodes: ["refund"]
created: 2026-12-07
sources:
  - "planning/refund-2026-12/spec.md (바라는 명세)"
  - "[[DEC-2026-12-07-01]]"
  - "오더 2026.12.07-01 (tasks/2026.12.07/01-refund-faq/)"
covers:
  paths: ["docs/", "tests/"]
---
```

ファイルの場所は `projects/shop-docs/knowledge-base/domain/refund-guide.md` で、本文には質問ごとの答えと根拠（決定・PRD のルール）を表で書きます。企画の側でも `prd.md`・`spec.md` の `implementation` ブロックを `status: implemented`、`spec: knowledge-base/domain/refund-guide.md` に直し、企画がこの仕様として実装されたと記します。そのうえで索引を作り直し、ゲートを実行し直します。今度は `명세 없는 변경 코드 0`（仕様のない変更コード 0）が出るはずです。

```text
커버리지 게이트 — shop-docs (since 2026-12-07)
  명세 없는 변경 코드 0 · 후보 0
  변경 파일 21 · 소유 명세 1 · 미소유 소스 0 · 유도 노드 1
  소유: [[refund-guide]] refund — 갱신됨 (updated 2026-12-07)
  WARN[advisory]: nodes 누락: refund — 세션 frontmatter nodes 에 추가
```

残った警告は「このセッションのハンドオフにトピックノード `refund` を書くこと」という意味で、レッスン 9 でハンドオフが埋めます。ファイル一つひとつの所有者を直接尋ねることもできます。どちらのファイルも、いま書いた仕様が受け持っていると出ます。

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" coverage resolve docs/refund.md tests/check_refund_doc.py
docs/refund.md
  refund                               projects/shop-docs/knowledge-base/domain/refund-guide.md  [paths:docs/]  updated=2026-12-07
tests/check_refund_doc.py
  refund                               projects/shop-docs/knowledge-base/domain/refund-guide.md  [paths:tests/]  updated=2026-12-07
```

### エージェントの返答

エージェントは確かめた項目ごとに、根拠になったコマンドと結果を表で示し、進めてよいか（go）の判定で返答を締めくくります。

```text
| 항목 | 증거 | 상태 |
| AC1–AC5 | verify_evidence check: passed · fresh · python3 tests/check_refund_doc.py | 검증됨 |
| 바뀐 파일의 소유 명세 | coverage-gate: 명세 없는 변경 코드 0 | 검증됨 |
| 결정 레코드 커밋 | decision check-uncommitted: 미커밋 없음 | 검증됨 |
진행 가능(go). 남은 것: 기획 묶음의 새 컨텍스트 검사 — 핸드오프에 진행 중으로 남깁니다.
```

（表の三項目は「AC1〜AC5」「変わったファイルを受け持つ仕様」「決定レコードのコミット」で、いずれも検証済みです。最後の行は「進めてよい（go）。残りは企画バンドルの新しいコンテキストでの検査で、ハンドオフに進行中として残す」という意味です。）

確認: `check` が `passed · fresh` で、ゲートが「仕様のない変更コード 0」を示し、エージェントの返答が根拠の表と進めてよいかの判定で終わっていれば成功です。

## 何が起きたか

- **証拠は実行した瞬間に残し、主張する瞬間に比べます。** 「さっき通った」は、その後でファイルが変わっていれば嘘になります。`check` はその間の変化を内容ハッシュで捉えます。証拠ファイルは、[コンパクション](../../glossary.md)（アプリが長い会話を圧縮すること）の後の同じセッションも、次のセッションも読みます。
- **証拠はコミットされたテストでなければなりません。** 一度実行して捨てるコマンドは手動の確認にすぎません。そこでレッスン 7 では、検査スクリプトをタスクにしてリポジトリに入れました。一回限りの確認しかない項目は「未検証」で、判定は進行不可です。
- **変わったコードには、それを受け持つ文書が一つなければなりません。** これは must カード（このプロジェクトが必ず守るルール）`rec.kb.covers-owner` が定めていることです。仕様が `covers` でパスを受け持っていてこそ、後でそのパスが変わったときにゲートが「この仕様を直す必要がある」と知らせられます。受け持つ仕様がなければ、変わったコードは誰にも気づかれずに文書から離れていきます。
- **企画、仕様、コードが一本につながりました。** PRD の `implementation.spec` が仕様を、仕様の `covers` がファイルを指します。そのため変わったファイルから出発して、このつながりをさかのぼって企画までたどれます。
- 尋ねたいのがタスク一つではなく「このプロジェクトで strata がきちんと動いているか」なら、`"$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/doctor.py" .` を使います。止めるもの、理由が必要なもの、参考を分けて示す読み取り専用の点検です。

## 詰まったら

| 表示されるもの | すること |
|---|---|
| `stale: <ファイル>` | そのファイルが記録の後に変わりました。`record` で検査を実行し直します |
| `failed` または証拠なし (exit 2) | 失敗した項目があれば先に進めません。直してから `record` で実行し直します |
| `covers.paths 파일 단위 금지: '…'` | `covers.paths` にはファイルではなくフォルダを書きます（`tests/`）。ファイル一つだけを受け持たせるなら、そのファイルが入ったフォルダを書くか `symbols` を使います |
| 索引ビルドの `W …: type 'planning' 에 '…' 필드 필수` や `E …: status '…' 는 허용 집합 밖` | 企画文書のフロントマターに必要な欄が抜けているか、状態の値が間違っています。企画文書の状態は `requested`・`planned`・`in-progress`・`on-hold`・`realized`・`archived` のどれかです |
| `명세 없는 변경 코드 N` が 0 にならない | そのパスを受け持つ仕様を書くか（`strata.kb-update`）、既存の仕様の `covers` を広げます |

## 次のレッスン

[9. ハンドオフ](09-handoff.md) — 検証まで終わったので、今日したことと残ったことを次のセッションが読める記録として残し、セッションを閉じます。
