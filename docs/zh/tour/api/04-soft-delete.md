---
title: "4. 可选规则：软删除"
sidebar: { order: 4 }
status: ready   # draft | ready — 只有 ready 页面会公开
translated_from: edda84c5230c
---

# 4. 可选规则：软删除

## 本课要做的事

前两课讲的是由检查器守护的规则（层）。本课处理一条由项目决定是否采纳的规则。**软删除**是不删除行，只留下“已删除”标记，并把它从默认查询中排除的做法。学完后，你会知道如何在配置文件定好的默认值之上留下自己的回答，以及如何在评审前确认一条没有专用检查器的规则。

首先，对第 1 课中配置文件默认采纳的卡片“删除只做软删除”**明确作答**。接着在实现取消退款功能的过程中，看看如何找出删除行的代码，以及如何把它改成留下删除标记、并从默认查询中排除的代码。

## 动手试试

### 对卡片作答

这张卡片是**采纳型卡片**，即项目选择后就成为 must 的卡片（[术语](../../glossary.md)）。它并不适合所有项目（只做缓存的服务、没有数据库的 CLI），所以由项目选择，但一旦选择，就像其他 must 一样不能关闭。`shop-api` 是直接存储订单和退款的服务，所以回答采纳。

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

已批准的提案保持不变，生成了 `proposal.next.yaml`。看看有什么不同。

```sh
$ diff .strata/kit/proposal.yaml .strata/kit/proposal.next.yaml
```

```text
275c275
<   answered: false
---
>   answered: true
```

（末尾 `approved` 的差异已省略。）卡片数没有变——变的只有 `answered` 一项，它记录了从“配置文件给的默认值”变成了“本项目的选择”。下一个人阅读提案时，就能知道是谁做的决定。换上新提案、批准后重新生成。

```sh
$ mv .strata/kit/proposal.next.yaml .strata/kit/proposal.yaml   # 然后改为 approved: true
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" generate . --apply
```

### 删除行的取消退款

取消退款是一个用例，所以把用例放在 L3，并像第 2 课的创建订单那样，由 L3 通过 `TransactionPort` 开启事务。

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

在 L2 中添加在这个事务中运行的命令。一开始用最简单的写法。

```kotlin
// data/refund/RefundCommandService.kt (package·import 줄은 줄임)
@Service
class RefundCommandService(private val repository: RefundRepository) {
    @Transactional(propagation = Propagation.MANDATORY)
    fun cancel(refundId: Long) = repository.deleteById(refundId)
}
```

这张卡片没有专用检查器。卡片上写的确认方法是“仓库层·迁移中没有删除实体表的操作”，这是评审时查看的清单项。评审之前，可以用一行命令找出删除行的调用。

```sh
$ grep -rnE "\.delete(ById|All|AllInBatch)?\(|DELETE FROM|@Modifying" src/main || echo "(없음)"
```

```text
src/main/kotlin/com/example/shop/data/refund/RefundCommandService.kt:10:    fun cancel(refundId: Long) = repository.deleteById(refundId)
```

刚写的 `deleteById` 被抓到了。把这段代码改成删除标记。

### 改成删除标记

删除标记是所有实体共用的，所以放在实体公共父类所在的 LM1 的 `BaseEntity` 中。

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

（文档注释的意思是“删除标记。为 null 表示存活的行——不删除行”。）从默认查询中排除由实体负责。Hibernate 的 `@SQLRestriction` 会给读取这个实体的所有查询加上条件。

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

取消只留下标记。由于修改的是在 L3 开启的事务中读取的实体，保存会在 L3 的事务提交时发生。L3 一侧的代码不需要修改。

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

修改后再运行同样的搜索。

```sh
$ grep -rnE "\.delete(ById|All|AllInBatch)?\(|DELETE FROM|@Modifying" src/main || echo "(없음)"
```

## 看到这些就对了

```text
(없음)
```

（`없음` 意为“无”。）命名钩子和编辑钩子对修改过的四个文件也没有任何提示。

> 编写本教程的环境里没有 Gradle，所以没有构建或测试这段代码。在你的环境中，请用一个仓库测试来确认：创建一笔退款并用 `RefundCommandCompositeService.cancel` 取消之后（直接调用 L2 的话，由于 `MANDATORY`，会抛出没有已开启事务的异常），`RefundRepository.findByOrderId` 不应返回这笔退款，而数据库中应仍保留 `deleted_at` 已填写的行。

## 发生了什么

- **查询自动跟上。** 第 2 课的 `RefundQueryService.refundedAmount` 用 `findByOrderId` 累加退款。多亏 `@SQLRestriction`，已取消的退款会从合计中排除，订单查询（`OrderQueryCompositeService`）的 `refunded` 值也无需修改就是正确的。如果把从默认查询中排除的工作交给每个调用方，总会有一处漏掉。
- **为什么不删除**：退款被取消这件事，在结算和客户服务中也是一条记录。删掉的行无法恢复，谁在什么时候取消的也不会留下。那条记录比存储空间更值钱。
- **must 与 should 的区别**：层卡片（should）写明理由就可以关闭，但已采纳的 must 不能关闭。要改变，就得重新决定卡片是否采纳（见下文）。
- 其他实体（`Order`）也用同样的方式加上 `@SQLRestriction`。如果有需要看到已删除行的管理页面，就单独为它准备查询。

## 遇到问题时

| 看到的现象 | 怎么做 |
|---|---|
| 不适合这个服务 | 附上理由拒绝。拒绝也是一条记录——见下面的输出 |
| 有像个人信息那样确实必须删除的数据 | 法定删除不是应用代码的日常路径。把它作为单独的流程，并记录为决策 |
| 唯一键与已删除的行冲突 | 把 `deleted_at` 纳入唯一约束，或使用只作用于存活行的部分索引 |

拒绝时是这样的。为了不动当前的提案，用 `--out` 在另一个文件夹中生成了供审阅的副本（理由的意思是“订单数据的权威版本在外部支付系统，本服务只保存副本”）。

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

提案中会留下 `adopted: false`、`answered: true`，以及写在 `declined_reason` 中的理由。

## 下一课

API 课程到此结束。选择配置文件、把命令和查询分到六个层、把层方向绑定到测试、对可选规则作答并遵守，这一流程你都走了一遍。

- 如果也做界面，就去 [Web 课程](../web/01-profile.md)。在 Next.js 仓库中走同样的流程。
- 卡片的强度（must · should · may）以及为什么会有采纳型卡片，见[卡片与基础规则](../../concepts/cards-and-constitution.md)；在实际项目中提升检查等级的步骤，见[提升等级](../../guides/promote-a-grade.md)。
- 像本课“法定删除作为单独流程”这样的判断如何留存，见[记录决策](../../guides/record-a-decision.md)。
