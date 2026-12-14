---
title: 判定规划与实现的偏离
status: ready   # draft | ready — 只有 ready 页面会公开
translated_from: 1ad371225b15
---

# 判定规划与实现的偏离

## 摘要

本文面向在规划文档与代码说法不一致时，需要决定相信哪一方的人。读完后，你能登记判定请求、在四种判定中选定一种，并根据判定开启下一步工作。

规划文档与代码不一致时，由人来决定哪一方错了。智能体只负责收集证据、登记判定请求。请求按项目汇集在一个文件（`$STRATA_VAULT/projects/<p>/_meta/divergence-inbox.yaml`）里，人从四种判定中选一种。记录判定后，该规划的核对日期会改为今天，因此不会因为已经判定过的变更再次产生重新核对的请求。

## 准备

- 发生偏离的规划文档（`type: planning`）在 vault 中的路径。例如：`projects/shop-api/planning/refund/partial-refund.md`。
- 显示偏离的证据：代码位置、测试结果、界面截图。
- 做判定的人。如果是规划遗漏，就是规划文档 frontmatter 中的 `owner`，没有的话就是你自己。

本页的套件命令写作 `"$STRATA_PYTHON" "$STRATA_KIT/…"`。在 Claude Code 会话中，插件会设置这两个值；在会话之外，`sh <plugin>/hooks/run.sh where` 会显示它们（[安装](../getting-started/01-install.md)）。

## 步骤

1. **登记请求。** 编写规格时（[编写功能规格](write-a-spec.md)中的实现核对）如果发现差异，智能体会留下请求。你也可以自己登记。

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" divergence add --project shop-api \
       --planning projects/shop-api/planning/refund/partial-refund.md \
       --diff "运费不退" \
       --evidence "RefundCalculationService 中没有运费处理"
   ```

   ```text
   추가: DV-1
   ```

   输出中的 `DV-1` 是这个请求的编号，判定时要用到它。如果有记录这段代码当前行为的规格（as-built 规格，即[术语](../glossary.md)中的“现状规格”），再加上 `--spec <路径>`。

   请求也会在会话结束的覆盖率检查中产生。当已实现规划所负责的代码发生变化时，检查会给出“需要重新核对”的行；用 `kb coverage-gate --divergence-inbox` 运行时，这些行会作为判定请求追加到同一个文件里。

2. **查看待处理的请求。**

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" divergence list --project shop-api
   ```

   ```text
   DV-1 [pending] projects/shop-api/planning/refund/partial-refund.md ↔ -: 运费不退
   대기 1 · 전체 1 — $STRATA_VAULT/projects/shop-api/_meta/divergence-inbox.yaml
   ```

   每行是一个请求。`↔` 左边是规划文档，右边是关联的规格，`-` 表示没有关联规格。最后一行的“待处理”数量就是尚未判定的请求数。`--all` 会连已判定的请求一起显示，`"$STRATA_PYTHON" "$STRATA_KIT/kb" divergence count --project shop-api` 只输出待处理数量。

3. **做出判定。** 从四种中选一种，并写上判定人。

   | 判定 | 含义 | 接下来要做的事 |
   |---|---|---|
   | `consistent` 一致 | 文件变了，但规划所描述的行为没变 | 无。只更新核对日期 |
   | `doc_stale` 文档过时 | 代码是对的 | 让规划文档或 as-built 规格与代码一致（`strata.kb-update`、`strata.spec`） |
   | `plan_gap` 规划遗漏 | 规划漏掉了这种情况 | 请规划负责人补充，得到答复后用 `strata.spec` 修改规划 |
   | `impl_defect` 实现缺陷 | 代码是错的 | 开一个让实现符合规划的缺陷修复任务（`strata.order`） |

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" divergence judge --project shop-api DV-1 \
       --as impl_defect --by alice --note "转为运费退款的缺陷任务"
   ```

   ```text
   DV-1 판정: 구현 결함 (alice, 2026-12-07) — 다음: 구현을 기획에 맞추는 버그 태스크를 연다 — strata.order
   ```

   输出末尾的 `다음`（下一步）与上表最后一栏相同。判定本身并不意味着工作结束，要接着开启这里写的工作。

4. **修改规划文档的实现状态。** 判定只会把规划文档的 `implementation.reviewed` 改为今天的日期。`implementation.status`（已实现、部分实现、与规划不符等）由智能体在 `strata.spec` 的实现核对阶段根据判定修改。以上面的例子来说，在实现缺陷修好之前，`diverged` 是正确的状态。

### 判定如何解除重新核对请求

一次判定之后同样的问题不再反复出现，原因在于核对日期。

- 对于标为已实现（`implementation.status: implemented`）的规划，如果其规格所负责的代码在检查期间（默认从会话开始当天起）内发生变化，覆盖率检查会给出“已实现但代码有变化 — 重新核对”的行。
- 但核对日期（`implementation.reviewed`）等于或晚于该期间起始日的规划，会被视为已经与这些变更核对过而被排除。判定会把这个日期移到今天，所以下一次会话只会再问之后出现的新变更。
- 重新核对行遵循项目的 `coverage` 等级。如果该等级是 `default` 或 `block`，未判定的重新核对会阻止会话结束。
- 判定会原样保留在请求文件中。检查向同一个文件追加新请求时，也不会删除人写下的判定。

## 确认完成

- `kb divergence count --project <p>` 为 0，或者剩下的每个请求都已确定判定人。
- 已判定规划文档的 `implementation.reviewed` 是判定当天，`implementation.status` 与判定一致。
- 如果是实现缺陷，有对应的缺陷修复任务；如果是规划遗漏，有发给负责人的请求；如果是文档过时，有修改后的文档。

## 接下来读什么

- [规格与收敛](../concepts/specs-and-convergence.md) — 规划、目标规格与 as-built 规格趋于一致的过程
- [编写功能规格](write-a-spec.md) — 最先发现偏离的实现核对阶段
- [提升等级](promote-a-grade.md) — 决定未判定的请求是否阻止会话结束
