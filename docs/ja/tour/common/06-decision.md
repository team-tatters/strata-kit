---
title: "6. 決定を記録する"
sidebar: { order: 6 }
status: ready   # draft | ready — ready のページだけが公開されます
translated_from: 9949f52d01f4
---

# 6. 決定を記録する

## このレッスンですること

レッスン 5 で書いた仕様には、答えの出ていない質問が一つ残っていました。「新しい返金期限は 14 日か、30 日か」です。このレッスンでは、その質問に会話の中で答え、エージェントがその答えを `strata.decision` スキルで **[決定レコード](../../glossary.md)** のファイル一つに残す様子を見ます。レッスンを終えると、次の三つがわかります。

- 会話の中で決めたことが、どんな形のファイルとして、どこに残るのか
- 決定を変えるときは古いレコードを書き換えず、新しいレコードで **置き換える** こと
- 決定がこれから守るべきルールを生むなら、そのルールを **制約**（すべてのセッションが読むプロジェクトのルール一行）として取り出し、ガイダンスに載せること

## やってみる

```text
> 14 日にしよう。問い合わせのほとんどが 8〜14 日の間に来ていて、30 日だとダウンロードしたかどうか確かめにくくなる。
```

エージェントは「〜にしよう」を、この先も続く選択として受け取り、`strata.decision` に進みます。決定を一文にまとめ、理由と、検討したが選ばなかった代替案を整理したうえで、決定 CLI を実行します。コマンドの各項目がそのままレコードの項目になります。`--affects` はこの決定が関わるファイル、`--nodes` はトピック（ここでは `refund`）、`--session` はこの決定を出したセッションです。

```sh
$ cd ~/workspace/shop-docs
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" decision add --slug refund-window-14-days \
    --topic "환불 신청 기한" \
    --decision "환불 신청 기한은 결제일부터 14일로 한다" \
    --reason "기한 문의의 대부분이 8~14일 사이에 들어왔고, 30일은 디지털 상품의 다운로드 여부를 확인하기 어려워진다" \
    --affects docs/refund.md --affects planning/refund-2026-12/prd.md --nodes refund \
    --alternative "30일: 문의는 거의 다 덮지만 다운로드 여부 확인 기간이 길어진다" \
    --alternative "7일 유지: 문의가 계속된다" \
    --session session-2026-12-07-refund-policy
```

（引数の文字列はツアーの実行時のまま韓国語です。トピックは「返金申請の期限」、決定は「返金申請の期限は決済日から 14 日とする」、理由は「期限の問い合わせの大半が 8〜14 日の間に来ており、30 日ではデジタル商品のダウンロード有無の確認が難しくなる」、代替案は「30 日：問い合わせはほぼ網羅できるが、ダウンロード有無の確認期間が長くなる」「7 日のまま：問い合わせが続く」という意味です。）

続いてエージェントは仕様の未決の質問を閉じ、二つ目の受け入れ基準（AC2）を「期限の質問の答えが 14 日である」に直します。

## こう表示されれば成功

コマンドはレコードファイルを一つ書き、そのレコードから索引と vault の閲覧用ノートを作り直します。四行がそれぞれのファイルの場所です。

```text
DEC-2026-12-07-01 기록: ~/workspace/shop-docs/.strata/decisions/DEC-2026-12-07-01-refund-window-14-days.yaml
인덱스 재생성: ~/workspace/shop-docs/.strata/decisions.yaml
DEC 노트: DEC 노트 1건 생성 → ~/workspace/vault/projects/shop-docs/decisions
DEC 노트: 정적 인덱스 생성 → ~/workspace/vault/projects/shop-docs/decisions/_generated-index.md
```

（上から順に「レコードの記録」「索引の再生成」「決定ノートを 1 件生成」「静的索引の生成」です。）

レコードファイルを開くと、決定一つがファイル一つになっています。コマンドに渡した理由と代替案が漏れなく入っているかを、ここで確かめます。

```yaml
# Decision Record — 정본 (1 결정 = 1 파일)
decision:
  id: "DEC-2026-12-07-01"
  date: "2026-12-07"
  session: "session-2026-12-07-refund-policy"
  topic: "환불 신청 기한"
  decision: |
    환불 신청 기한은 결제일부터 14일로 한다
  reason: |
    기한 문의의 대부분이 8~14일 사이에 들어왔고, 30일은 디지털 상품의 다운로드 여부를 확인하기 어려워진다
  alternatives:
    - "30일: 문의는 거의 다 덮지만 다운로드 여부 확인 기간이 길어진다"
    - "7일 유지: 문의가 계속된다"
  verification_tier: "solo"
  affects:
    - "docs/refund.md"
    - "planning/refund-2026-12/prd.md"
  nodes:
    - "refund"
```

レコードはコードリポジトリにあるので、コミットしないとほかのマシンからは読めません。セッションを閉じるときに自動でコミットされるのは vault だけなので、コミットされていないレコードが残っていれば次の検査が知らせてくれます。

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" decision check-uncommitted --project-dir .
경고: shop-docs — repo .strata/decisions* 에 미커밋 레코드/인덱스 2건. 세션 종료 채널은 vault만 커밋하므로 프로젝트 repo 커밋 전까지 다른 머신에서 정본을 읽을 수 없다 (DEC 노트 미러는 vault로 전달되지만 정본은 아님):
  ?? .strata/decisions.yaml
  ?? .strata/decisions/DEC-2026-12-07-01-refund-window-14-days.yaml
(경고 2건 — 차단 아님. 커밋: git add ~/workspace/shop-docs/.strata/decisions ~/workspace/shop-docs/.strata/decisions.yaml)
```

（警告の内容は「リポジトリの `.strata/decisions*` に未コミットのレコード・索引が 2 件ある。セッション終了チャネルは vault しかコミットしないので、プロジェクトのリポジトリをコミットするまでほかのマシンでは正本を読めない（決定ノートのミラーは vault で届くが正本ではない）」です。）

最後の行（「警告 2 件 — ブロックではない。コミット: …」）がコミットするパスです。警告にすぎず、作業は止めません（終了コード 0）。

エージェントはコミットするファイルと元に戻す方法を示し、確認を取ってからコミットします。

確認: エージェントの返答に決定 id があり、`.strata/decisions/` にレコードファイルが、vault の `decisions/` に同じ id のノートができていれば成功です。

## 何が起きたか

- **原本はリポジトリのレコードファイルで、vault のノートは写しです。** 内容が食い違ったら `.strata/decisions/DEC-…yaml` が基準（正本）です。`.strata/decisions.yaml`（索引）と vault の `decisions/DEC-2026-12-07-01.md`（閲覧用ノート）は、コマンドがその原本から作り直す [生成ビュー](../../glossary.md) なので、手で編集しません。編集しても次の生成で上書きされます。
- **代替案と理由を残す理由。** 数か月後に「なぜ 30 日ではなかったのか」と問うとき、会話はもう残っていません。選ばなかったものと、それが退けられた理由がレコードにあってこそ、そのとき改めて検討できます。
- **決定は置き換えられるだけです。** 期限をまた変えることになったら、レコードを書き換えずに、古いレコードを `--supersedes` で指す新しいレコードを書きます。以下は同じプロジェクトのコピーで実際に実行した結果です（ツアーの次のレッスンは 14 日のまま進みます）。注目するのは `decision list` の一行目で、古い決定の横に何で置き換えられたかが付きます。

  なぞってみるなら注意することがあります。コピーもプロジェクト名が `shop-docs` なので、新しい決定のノートがあなたの vault の
  `projects/shop-docs/decisions/` にそのままできます。見終わったら元のリポジトリに戻り、`decision regen-index` で vault の
  ノートを元の記録どおりに作り直します（コピーでできたノートは消えます）。

  ```sh
  $ cp -R ~/workspace/shop-docs /tmp/shop-docs-copy && cd /tmp/shop-docs-copy
  $ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" decision add --slug refund-window-30-days --topic "환불 신청 기한" \
      --decision "환불 신청 기한은 결제일부터 30일로 한다" --reason "14일 뒤에도 기한 문의가 줄지 않았다" \
      --affects docs/refund.md --nodes refund --supersedes DEC-2026-12-07-01 \
      --date 2027-01-15   # 一か月後をまねるために日付を与えた。ふだんは省くと今日になる
  ⚠ 검토한 대안이 없음 — 있었다면 --alternative '대안: 진 이유' 로 남기세요 (<DEC-id>)
  DEC-2027-01-15-01 기록: …
  $ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" decision list --project-dir .
  DEC-2026-12-07-01  환불 신청 기한  [superseded → DEC-2027-01-15-01]
  DEC-2027-01-15-01  환불 신청 기한
  $ cd ~/workspace/shop-docs   # 元のリポジトリに戻り、vault のノートを元に戻す
  $ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" decision regen-index
  인덱스 재생성 완료: 1건 → ~/workspace/shop-docs/.strata/decisions.yaml
  DEC 노트: DEC 노트 1건 생성 → ~/workspace/vault/projects/shop-docs/decisions
  DEC 노트: 정적 인덱스 생성 → ~/workspace/vault/projects/shop-docs/decisions/_generated-index.md
  ```

  （`⚠` の行は「検討した代替案がない。あったなら `--alternative '代替案: 退けた理由'` で残すこと」という警告です。）

  古いレコードファイルは一文字も変わりません。「置き換え済み」の表示は、索引とノートが新しいレコードを見て逆向きに付けたものです。そのため履歴は消えず、すでに置き換えられたルールを現行のように引用する間違いも索引で明らかになります。新しい決定を出さずに取り下げるだけなら `decision withdraw` を使います。
- **決定がルールを生むなら制約として取り出します。** 「期限は 14 日」は、この先の案内文書が守るべきルールでもあります。決定レコードの中にしかなければ、次のワーカーはそのルールを目にしません。そこでエージェントは同じセッションで、プロジェクトの制約一覧（`.strata/constraint-registry.yaml`）にルールを一行加え、出典として決定 id を、守れているかを確かめる方法として検査コマンドを書きます（その検査はレッスン 7 で作ります）。

  ```yaml
  constraints:
    - id: "CON-shop-docs-001"
      source_adr: "DEC-2026-12-07-01"
      severity: "blocking"
      scope: "docs"
      rule: "안내 문서의 환불 기한은 결정 레코드가 정한 일수(지금 14일)와 같다. 일수를 바꾸려면 결정을 먼저 대체한다"
      verification: "python3 tests/check_refund_doc.py 가 exit 0"
      status: "active"
  ```

  （`rule` は「案内文書の返金期限は決定レコードが定めた日数（現在 14 日）と同じである。日数を変えるには先に決定を置き換える」という意味です。）

  ガイダンスを作り直すと（`wizard.py generate . --apply`、レッスン 3 のウィザード）、`AGENTS.md` にこの制約が載ります。これで、このプロジェクトで開くすべてのセッションが、開始時にこのルールを読みます。

  ```text
  ## 프로젝트 제약

  `.strata/constraint-registry.yaml` 요약 (1건 active). 범위·근거는 파일에서 읽는다.
  - **CON-shop-docs-001** (blocking) 안내 문서의 환불 기한은 결정 레코드가 정한 일수(지금 14일)와 같다. 일수를 바꾸려면 결정을 먼저 대체한다
  ```

## 詰まったら

| 表示されるもの | すること |
|---|---|
| `⚠ 검토한 대안이 없음` | 警告です。検討した代替案があったなら `--alternative '대안: 진 이유'`（代替案: 退けた理由）で残します |
| `미커밋 레코드/인덱스 N건` | レコードと索引をコードリポジトリにコミットします。vault の同期はコードリポジトリをコミットしません |
| エージェントが決定を会話の中に置いたまま先に進む | 「いま決めたことを決定として残して」と伝えます。セッションは突然終わることがあるので、決定はその場で記録します |
| これが決定なのかわからない | 後で戻しにくい選択や、ほかの作業を縛る選択なら決定です。関数名のような局所的な実装上の選択は記録しません |

## 次のレッスン

[7. タスクと実装](07-task-and-build.md) — 決定まで反映した仕様を実際の作業に分け、一つずつ証拠とともに終えます。いま作った制約がその作業にどう引き継がれるかも見ます。
