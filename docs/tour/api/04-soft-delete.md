---
title: "4. Optional rule: soft delete"
sidebar: { order: 4 }
status: ready   # draft | ready — only ready pages are published
translated_from: edda84c5230c
---

# 4. Optional rule: soft delete

## What you will do in this lesson

The previous two lessons were about a rule a checker enforces (layers). This lesson takes up a rule whose adoption the
project chooses. **Soft delete** means not removing a row but leaving a "deleted" mark and excluding it from default
queries. By the end you know how to record your own answer over the default a profile set, and how to check a rule that
has no dedicated checker before review.

First you **answer explicitly** the card "soft delete only", which the profile adopted by default in lesson 1. Then,
while building refund cancellation, you see how to find code that deletes rows and how to change it into code that
leaves a deletion mark and drops it from default queries.

## Try it

### Answer the card

This card is an **opt-in card**: one that becomes a must once the project adopts it ([glossary](../../glossary.md)).
It does not fit every project (a cache-only service, a CLI with no database), so the project chooses — but once chosen,
it cannot be turned off, like any other must. `shop-api` stores orders and refunds itself, so answer that you adopt it.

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

The already approved proposal is left alone and `proposal.next.yaml` has appeared. See what changed.

```sh
$ diff .strata/kit/proposal.yaml .strata/kit/proposal.next.yaml
```

```text
275c275
<   answered: false
---
>   answered: true
```

(The `approved` difference at the bottom is trimmed.) The card count is the same — the only change is `answered`, a
record that the choice moved from "a default the profile set" to "what this project chose". When the next person reads
the proposal, who decided is on record. Swap it in, approve it, and generate again.

```sh
$ mv .strata/kit/proposal.next.yaml .strata/kit/proposal.yaml   # then approved: true
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" generate . --apply
```

### Refund cancellation that deletes the row

Cancelling a refund is one use case, so put the use case in L3, and, like order creation in lesson 2, L3 opens the transaction through `TransactionPort`.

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

In L2, add the command that runs inside that transaction. At first, write it the easiest way.

```kotlin
// data/refund/RefundCommandService.kt (package·import 줄은 줄임)
@Service
class RefundCommandService(private val repository: RefundRepository) {
    @Transactional(propagation = Propagation.MANDATORY)
    fun cancel(refundId: Long) = repository.deleteById(refundId)
}
```

This card has no dedicated checker. The check written on the card is "no deletion of entity tables in repositories or
migrations", an item on the review checklist. Before review you can search for row-deleting calls in one line.

```sh
$ grep -rnE "\.delete(ById|All|AllInBatch)?\(|DELETE FROM|@Modifying" src/main || echo "(없음)"
```

```text
src/main/kotlin/com/example/shop/data/refund/RefundCommandService.kt:10:    fun cancel(refundId: Long) = repository.deleteById(refundId)
```

The `deleteById` you just wrote is caught. Change this code to leave a deletion mark.

### Switch to a deletion mark

Every entity shares the deletion mark, so put it in `BaseEntity` in LM1, where the entities' common parent lives.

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

(The doc comment reads "deletion mark; null means a live row — rows are not deleted".) Excluding marked rows from default
queries is the entity's job. Hibernate's `@SQLRestriction` adds the condition to every query that reads this entity.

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

Cancellation only leaves the mark. The entity read inside the transaction L3 opened was modified, so saving happens when L3's transaction commits. Nothing in the L3 code needs to change.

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

After the fix, run the same search again.

```sh
$ grep -rnE "\.delete(ById|All|AllInBatch)?\(|DELETE FROM|@Modifying" src/main || echo "(없음)"
```

## What you should see

```text
(없음)
```

(`없음` means "none".) The naming hook and the edit hook also say nothing about the four changed files.

> The environment this tour was written in had no Gradle, so this code was neither built nor tested. In your environment,
> confirm it with one repository test: create a refund and cancel it with `RefundCommandCompositeService.cancel` (calling L2 directly fails with an exception saying there is no open transaction, because of `MANDATORY`); `RefundRepository.findByOrderId` must not return
> that refund, and the database must still hold the row with `deleted_at` filled in.

## What happened

- **Queries follow on their own.** Lesson 2's `RefundQueryService.refundedAmount` adds up refunds through
  `findByOrderId`. Thanks to `@SQLRestriction`, cancelled refunds drop out of the total, and the `refunded` value of the
  order lookup (`OrderQueryCompositeService`) becomes correct without any change. If every caller had to exclude marked
  rows itself, one place would surely forget.
- **Why not delete**: the fact that a refund was cancelled is itself a record for settlement and customer support. A
  deleted row cannot be brought back, and who cancelled it when is lost too. That record is worth more than the storage.
- **must versus should**: the layer card (should) can be turned off with a reason, but an adopted must cannot. To change
  it, revisit the adoption of the card itself (below).
- Other entities (`Order`) get `@SQLRestriction` the same way. If an admin screen needs to see deleted rows as well,
  give that query its own path.

## If you get stuck

| What you see | What to do |
|---|---|
| It does not fit this service | Decline it with a reason. A decline is a record too — see the output below |
| Some data really must be erased, such as personal data | Legal erasure is not an everyday path in application code. Keep it as a separate procedure and record it as a decision |
| A unique key collides with deleted rows | Include `deleted_at` in the unique constraint, or use a partial index that applies only to live rows |

A decline looks like this. To leave the current proposal untouched, a review copy was written to another folder with
`--out` (the reason reads "order data's source of truth is the external payment system; this service keeps only a
copy").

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

The proposal keeps `adopted: false` and `answered: true`, along with the reason you gave in `declined_reason`.

## Next lesson

This is the end of the API course. You have gone once through choosing a profile, dividing commands and queries into
six layers, tying layer direction into tests, and answering and keeping an optional rule.

- If you also build screens, go to the [web course](../web/01-profile.md). It runs the same flow in a Next.js repository.
- Card strengths (must, should, may) and why opt-in cards exist are covered in
  [Cards and base rules](../../concepts/cards-and-constitution.md); the procedure for raising a check grade in a real
  project is in [Promote a grade](../../guides/promote-a-grade.md).
- How to record a judgement like this lesson's "legal erasure is a separate procedure" is in
  [Record a decision](../../guides/record-a-decision.md).
