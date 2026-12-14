---
title: "4. 選択式のルール: ソフトデリート"
sidebar: { order: 4 }
status: ready   # draft | ready — ready のページだけが公開されます
translated_from: edda84c5230c
---

# 4. 選択式のルール: ソフトデリート

## このレッスンですること

前の二つのレッスンは、検査器が守ってくれるルール（レイヤー）でした。このレッスンでは、採用するかどうかをプロジェクトが選ぶルールを
一つ扱います。**ソフトデリート** とは、行を消さずに「削除済み」の印だけを残し、既定のクエリから除外するやり方です。終えると、
プロファイルが決めておいた既定値に自分の答えを残す方法と、専用の検査器がないルールをレビュー前に確認する方法が分かります。

まず、1 レッスンでプロファイルが最初から採用しておいたカード「削除はソフトデリートのみ」に **明示的に答えます**。次に返金取り消しの
機能を作りながら、行を消すコードをどう見つけ出すか、そしてそれを削除の印を残して既定のクエリから除外するコードにどう変えるかを
見ていきます。

## やってみる

### カードに答える

このカードは **採用型カード**、つまりプロジェクトが選ぶと must になるカードです（[用語集](../../glossary.md)）。すべてのプロジェクトに
当てはまるわけではないので（キャッシュだけを持つサービス、データベースのない CLI）プロジェクトが選びますが、いったん選ぶとほかの must と
同じようにオフにはできません。`shop-api` は注文と返金を自ら保存するサービスなので、採用すると答えます。

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" recommend . \
    --profile backend.kotlin-spring-cqrs --uses-vault yes --domain personal --harness claude --locale ko \
    --adopt rec.data.soft-delete-only --apply
```

```text
proposal: 21 cards (13 must), 0 waived, 0 problems → .strata/kit/proposal.next.yaml — .strata/kit/proposal.yaml is approved and kept; review proposal.next.yaml, then replace it and set approved: true
…
  ? rec.data.soft-delete-only: adopted — “삭제는 소프트 삭제만” 카드를 이 프로젝트의 must 로 채택합니까? 도메인 데이터는 물리 삭제하지 않고 삭제 표시로 남겨 기본 조회에서 뺀다.
…
```

すでに承認した提案書はそのまま残り、`proposal.next.yaml` ができました（カードの問いかけは `--locale ko` のため韓国語で出ています）。
何が変わったかを見てみます。

```sh
$ diff .strata/kit/proposal.yaml .strata/kit/proposal.next.yaml
```

```text
275c275
<   answered: false
---
>   answered: true
```

（末尾の `approved` の差分は省略しました。）カードの数は変わりません。変わったのは `answered` の一つだけで、「プロファイルが決めた既定値」
から「このプロジェクトが選んだもの」に変わったという記録です。次の人が提案書を読むときに、誰が決めたのかが残ります。
差し替えて承認し、生成し直します。

```sh
$ mv .strata/kit/proposal.next.yaml .strata/kit/proposal.yaml   # そして approved: true
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" generate . --apply
```

（コメントの「그리고」は「そして」の意味です。差し替えたあと `approved: true` に変えます。）

### 行を消す返金取り消し

返金の取り消しはユースケース一つなので L3 にユースケースを置き、レッスン 2 の注文作成と同じように L3 が `TransactionPort` でトランザクションを
開きます。

```kotlin
// composite/refund/RefundCommandCompositeService.kt — 환불 취소
@Service
class RefundCommandCompositeService(
    private val tx: TransactionPort,
    private val refunds: RefundCommandService,
) {
    fun cancel(refundId: Long) = tx.inTransaction { refunds.cancel(refundId) }
}
```

L2 には、そのトランザクションの中で動くコマンドを加えます。最初は一番簡単な方法で書きます。

```kotlin
// data/refund/RefundCommandService.kt (package·import 줄은 줄임)
@Service
class RefundCommandService(private val repository: RefundRepository) {
    @Transactional(propagation = Propagation.MANDATORY)
    fun cancel(refundId: Long) = repository.deleteById(refundId)
}
```

（コード中のコメントは原文のままです。「환불 취소」は「返金の取り消し」、「package·import 줄은 줄임」は「package・import の行は省略」という意味です。）

このカードには専用の検査器がありません。カードに書かれた確認方法は「リポジトリ・マイグレーションにエンティティテーブルの削除がない」で、
レビューのときに見るチェックリストの項目です。レビューの前に、行を消す呼び出しを一行で探せます。

```sh
$ grep -rnE "\.delete(ById|All|AllInBatch)?\(|DELETE FROM|@Modifying" src/main || echo "(없음)"
```

```text
src/main/kotlin/com/example/shop/data/refund/RefundCommandService.kt:10:    fun cancel(refundId: Long) = repository.deleteById(refundId)
```

いま書いた `deleteById` が引っかかりました。このコードを削除の印に変えます。

### 削除の印に変える

削除の印はすべてのエンティティが共有するので、エンティティの共通の親がある LM1 の `BaseEntity` に置きます。

```kotlin
// inherite/BaseEntity.kt
@MappedSuperclass
abstract class BaseEntity {
    @Column(nullable = false, updatable = false)
    var createdAt: Instant = Instant.now()

    /** 삭제 표시. null 이면 살아 있는 행이다 — 행을 지우지 않는다(rec.data.soft-delete-only) */
    var deletedAt: Instant? = null

    fun markDeleted(at: Instant = Instant.now()) {
        if (deletedAt == null) deletedAt = at
    }
}
```

（コード中のコメントは原文のままです。`deletedAt` のコメントは「削除の印。null なら生きている行 — 行は消さない」という意味です。）

既定のクエリから除外する仕事はエンティティが受け持ちます。Hibernate の `@SQLRestriction` は、このエンティティを読むすべてのクエリに条件を
付けます。

```kotlin
// data/refund/Refund.kt
@Entity
@SQLRestriction("deleted_at IS NULL")   // 기본 조회에서 삭제 표시된 행을 뺀다
class Refund(
    var orderId: Long,
    var amount: Long,
    @Id @GeneratedValue var id: Long? = null,
) : BaseEntity()
```

取り消しは印を残すだけです。L3 が開いたトランザクションの中で読んだエンティティを変更したので、保存は L3 のトランザクションがコミットされるときに
行われます。L3 側のコードは変えるところがありません。

```kotlin
// data/refund/RefundCommandService.kt
@Service
class RefundCommandService(private val repository: RefundRepository) {
    /** 환불 취소 — 행을 지우지 않고 삭제 표시만 남긴다 */
    @Transactional(propagation = Propagation.MANDATORY)
    fun cancel(refundId: Long) {
        val refund = repository.findById(refundId).orElseThrow { NoSuchElementException("환불 없음: $refundId") }
        refund.markDeleted()
    }
}
```

直したあと、同じ検索をもう一度実行します。

```sh
$ grep -rnE "\.delete(ById|All|AllInBatch)?\(|DELETE FROM|@Modifying" src/main || echo "(없음)"
```

## こう表示されれば成功

```text
(없음)
```

`(없음)` は「なし」という意味で、行を消す呼び出しが一つも見つからなかったということです。命名フックと編集フックも、変更した四つの
ファイルについて何も言いません。

> このツアーを書いた環境には Gradle がなく、このコードはビルドもテストもしていません。ご自身の環境では、リポジトリのテストを一つ
> 書いて確認してください。返金を一つ作って `RefundCommandCompositeService.cancel` で取り消したあと（L2 を直接呼ぶと、`MANDATORY` のため開かれたトランザクションがないという例外が出ます）、`RefundRepository.findByOrderId` がその返金を返さず、データベースには
> `deleted_at` が埋まった行が残っていなければなりません。

## 何が起きたか

- **クエリが自然についてきます。** 2 レッスンの `RefundQueryService.refundedAmount` は `findByOrderId` で返金を合計します。
  `@SQLRestriction` のおかげで取り消された返金は合計から外れ、注文の照会（`OrderQueryCompositeService`）の `refunded` の値も、
  何も直さずに正しくなります。既定のクエリから除外する仕事を呼び出し側ごとに任せると、どこか一か所は必ず漏れます。
- **なぜ消さないのか**: 返金が取り消されたという事実も、精算や顧客対応では記録です。消した行は元に戻せず、誰がいつ取り消したかも
  残りません。保存領域より、その記録のほうが高くつきます。
- **must と should の違い**: レイヤーのカード（should）は理由を書けばオフにできますが、採用した must はオフにできません。変えるには、
  カードを採用するかどうか自体を決め直します（下記）。
- ほかのエンティティ（`Order`）にも同じ方法で `@SQLRestriction` を付けます。削除された行まで見る必要がある管理画面があるなら、
  そのクエリだけを別に用意します。

## 詰まったら

| 表示されるもの | すること |
|---|---|
| このサービスには当てはまらない | 理由を添えて断ります。断ったことも記録になります。下の出力を見てください |
| 個人情報のように本当に消さなければならないデータがある | 法的な削除は、アプリケーションコードの日常的な経路ではありません。別の手順として用意し、決定として記録します |
| 一意キーが削除された行とぶつかる | 一意制約に `deleted_at` を含めるか、生きている行だけにかける部分インデックスを使います |

断るとこう表示されます。いまの提案書に触れないよう、`--out` で別のフォルダに検討用のコピーを作りました。

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" recommend . \
    --profile backend.kotlin-spring-cqrs --uses-vault yes --domain personal --harness claude --locale ko \
    --decline "rec.data.soft-delete-only=주문 데이터는 외부 결제 시스템이 정본이고 이 서비스는 사본만 둔다" \
    --out /tmp/review
```

```text
proposal: 20 cards (12 must), 0 waived, 0 problems → /tmp/review/proposal.yaml
  ? rec.data.soft-delete-only: not adopted — “삭제는 소프트 삭제만” 카드를 이 프로젝트의 must 로 채택합니까? 도메인 데이터는 물리 삭제하지 않고 삭제 표시로 남겨 기본 조회에서 뺀다.
```

`--decline` に書いた理由は「注文データは外部の決済システムが正本で、このサービスはコピーだけを持つ」という意味です（ご自身で実行するときは
日本語で書いてかまいません）。提案書には `adopted: false`、`answered: true` とともに、`declined_reason` に書いた理由が残ります。

## 次のレッスン

API コースはここまでです。プロファイルを選び、コマンドとクエリを六つの層に分け、レイヤーの方向をテストで縛り、選択式のルールに答えて
守るという流れを一通りやってみました。

- 画面も作るなら [Web コース](../web/01-profile.md) に進みます。同じ流れを Next.js のリポジトリで行います。
- カードの強度（must・should・may）と採用型カードがなぜあるのかは [カードと基本ルール](../../concepts/cards-and-constitution.md) に、
  検査の等級を実際のプロジェクトで上げる手順は [等級を上げる](../../guides/promote-a-grade.md) にあります。
- このレッスンの「法的な削除は別の手順で」のような判断を残す方法は [決定を記録する](../../guides/record-a-decision.md) にあります。
