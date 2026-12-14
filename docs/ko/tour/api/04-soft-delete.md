---
title: "4. 선택형 규칙: 소프트 삭제"
sidebar: { order: 4 }
status: ready   # draft | ready — ready 만 공개된다
---

# 4. 선택형 규칙: 소프트 삭제

## 이 레슨에서 할 일

앞의 두 레슨은 검사기가 지켜 주는 규칙(레이어)이었습니다. 이 레슨은 프로젝트가 채택 여부를 고르는 규칙 하나를 다룹니다.
**소프트 삭제**는 행을 지우지 않고 "삭제됨" 표시만 남겨, 기본 조회에서 빼는 방식입니다. 마치면 프로필이 정해 둔 기본값에
여러분의 답을 남기는 법, 그리고 전용 검사기가 없는 규칙을 리뷰 전에 확인하는 법을 알게 됩니다.

먼저 1 레슨에서 프로필이 기본으로 채택해 둔 카드 "삭제는 소프트 삭제만" 에 **명시적으로 답합니다**. 그다음 환불 취소
기능을 만들면서, 행을 지우는 코드를 어떻게 찾아내는지, 삭제 표시를 남기고 기본 조회에서 빼는 코드로 어떻게 바꾸는지
봅니다.

## 해 보기

### 카드에 답하기

이 카드는 **채택형 카드**, 곧 프로젝트가 고르면 must 가 되는 카드입니다([용어](../../glossary.md)). 모든 프로젝트에
맞지는 않아서(캐시만 두는 서비스, 데이터베이스가 없는 CLI) 프로젝트가 고르지만, 일단 고르면 다른 must 처럼 끌 수 없습니다. `shop-api` 는 주문과 환불을 직접 저장하는 서비스이니 채택한다고
답합니다.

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

이미 승인한 제안서는 그대로 두고 `proposal.next.yaml` 이 생겼습니다. 무엇이 달라졌는지 봅니다.

```sh
$ diff .strata/kit/proposal.yaml .strata/kit/proposal.next.yaml
```

```text
275c275
<   answered: false
---
>   answered: true
```

(맨 아래의 `approved` 차이는 줄였습니다.) 카드 수는 그대로입니다 — 바뀐 것은 `answered` 하나, "프로필이 정해 준 기본값"
에서 "이 프로젝트가 고른 것" 으로 바뀌었다는 기록입니다. 다음 사람이 제안서를 읽을 때 누가 정했는지가 남습니다.
바꿔 놓고 승인한 뒤 다시 생성합니다.

```sh
$ mv .strata/kit/proposal.next.yaml .strata/kit/proposal.yaml   # 그리고 approved: true
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" generate . --apply
```

### 행을 지우는 환불 취소

환불 취소는 쓰임새 하나이므로 L3 에 유스케이스를 두고, 2 레슨의 주문 생성처럼 L3 가 `TransactionPort` 로 트랜잭션을
엽니다.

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

L2 에는 그 트랜잭션 안에서 도는 명령을 더합니다. 처음에는 가장 쉬운 방법으로 씁니다.

```kotlin
// data/refund/RefundCommandService.kt (package·import 줄은 줄임)
@Service
class RefundCommandService(private val repository: RefundRepository) {
    @Transactional(propagation = Propagation.MANDATORY)
    fun cancel(refundId: Long) = repository.deleteById(refundId)
}
```

이 카드에는 전용 검사기가 없습니다. 카드에 적힌 확인 방법은 "리포지토리·마이그레이션에 엔티티 테이블 삭제가 없다" 이고,
리뷰 때 보는 체크리스트 항목입니다. 리뷰 전에 행을 지우는 호출을 한 줄로 찾아볼 수 있습니다.

```sh
$ grep -rnE "\.delete(ById|All|AllInBatch)?\(|DELETE FROM|@Modifying" src/main || echo "(없음)"
```

```text
src/main/kotlin/com/example/shop/data/refund/RefundCommandService.kt:10:    fun cancel(refundId: Long) = repository.deleteById(refundId)
```

방금 쓴 `deleteById` 가 걸렸습니다. 이 코드를 삭제 표시로 바꿉니다.

### 삭제 표시로 바꾸기

삭제 표시는 모든 엔티티가 같이 쓰므로, 엔티티의 공통 부모가 있는 LM1 의 `BaseEntity` 에 둡니다.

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

기본 조회에서 빼는 일은 엔티티가 맡습니다. Hibernate 의 `@SQLRestriction` 은 이 엔티티를 읽는 모든 조회에 조건을 붙입니다.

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

취소는 표시만 남깁니다. L3 가 연 트랜잭션 안에서 읽은 엔티티를 고쳤으니, 저장은 L3 의 트랜잭션이 커밋될 때
일어납니다. L3 쪽 코드는 바꿀 것이 없습니다.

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

고친 뒤 같은 검색을 다시 돌립니다.

```sh
$ grep -rnE "\.delete(ById|All|AllInBatch)?\(|DELETE FROM|@Modifying" src/main || echo "(없음)"
```

## 이렇게 보이면 된 것

```text
(없음)
```

이름 훅과 편집 훅도 바뀐 네 파일에서 아무 말이 없습니다.

> 이 투어를 쓴 환경에는 Gradle 이 없어 이 코드를 빌드하거나 테스트하지 않았습니다. 여러분의 환경에서는 저장소
> 테스트 하나로 확인하세요: 환불을 하나 만들고 `RefundCommandCompositeService.cancel` 로 취소한 뒤(L2 를 바로 부르면 `MANDATORY` 때문에 열린 트랜잭션이 없다는 예외가 납니다), `RefundRepository.findByOrderId` 가 그 환불을 돌려주지
> 않고, 데이터베이스에는 `deleted_at` 이 채워진 행이 남아 있어야 합니다.

## 무슨 일이 일어났나

- **조회가 저절로 따라옵니다.** 2 레슨의 `RefundQueryService.refundedAmount` 는 `findByOrderId` 로 환불을 더합니다.
  `@SQLRestriction` 덕분에 취소된 환불은 합계에서 빠지고, 주문 조회(`OrderQueryCompositeService`)의 `refunded` 값도
  고칠 것 없이 맞아집니다. 기본 조회에서 빼는 일을 호출하는 쪽마다 맡기면 한 곳은 꼭 빠뜨립니다.
- **왜 지우지 않나**: 환불이 취소된 사실도 정산과 고객 응대에서는 기록입니다. 지운 행은 되살릴 수 없고, 누가 언제
  취소했는지도 남지 않습니다. 저장 공간보다 그 기록이 비쌉니다.
- **must 와 should 의 차이**: 레이어 카드(should)는 이유를 적으면 끌 수 있지만, 채택한 must 는 끌 수 없습니다. 바꾸려면
  카드 채택 자체를 다시 정합니다(아래).
- 다른 엔티티(`Order`)도 같은 방식으로 `@SQLRestriction` 을 답니다. 삭제된 행까지 봐야 하는 관리 화면이 있다면
  그 조회만 따로 둡니다.

## 막히면

| 보이는 것 | 할 일 |
|---|---|
| 이 서비스에는 맞지 않는다 | 이유와 함께 거절합니다. 거절도 기록입니다 — 아래 출력을 봅니다 |
| 개인정보처럼 정말로 지워야 하는 데이터가 있다 | 법적 삭제는 애플리케이션 코드의 일상 경로가 아닙니다. 별도 절차로 두고 결정으로 기록합니다 |
| 유일 키가 삭제된 행과 부딪친다 | 유일 조건에 `deleted_at` 을 넣거나, 살아 있는 행에만 거는 부분 인덱스를 씁니다 |

거절하면 이렇게 보입니다. 지금 제안서를 건드리지 않으려고 `--out` 으로 다른 폴더에 검토용 사본을 만들었습니다.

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

제안서에는 `adopted: false`, `answered: true` 와 함께 `declined_reason` 에 적은 이유가 남습니다.

## 다음 레슨

API 코스는 여기까지입니다. 프로필을 고르고, 명령과 조회를 여섯 층에 나누고, 레이어 방향을 테스트로 묶고, 선택형 규칙에
답해 지키는 흐름을 한 번씩 해 봤습니다.

- 화면도 만든다면 [웹 코스](../web/01-profile.md)로 갑니다. 같은 흐름을 Next.js 저장소에서 합니다.
- 카드의 강도(must·should·may)와 채택형 카드가 왜 있는지는 [카드와 기본 규칙](../../concepts/cards-and-constitution.md)에,
  검사 등급을 실제 프로젝트에서 올리는 절차는 [등급 올리기](../../guides/promote-a-grade.md)에 있습니다.
- 이번 레슨의 "법적 삭제는 별도 절차로" 같은 판단을 남기는 법은 [결정 기록하기](../../guides/record-a-decision.md)에 있습니다.
