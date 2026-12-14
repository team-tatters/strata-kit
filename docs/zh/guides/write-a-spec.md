---
title: 编写功能规格
status: ready   # draft | ready — 只有 ready 页面会公开
translated_from: 2e5e9d375632
---

# 编写功能规格

## 摘要

本文面向已经确定要做一个功能、并想把它转成智能体可以实现的规格的人。读完后，你能整理规划来源、编写附有证据的验收标准，并在实现完成后留下拥有这段代码的规格。为什么要分成三份文档，见[规格与收敛](../concepts/specs-and-convergence.md)。

一个功能要经过三份文档：整理外部规划来源而成的**规划文档**；写在该规划文档中的**目标规格**（目标、范围、附有证据的验收标准、约束、未决问题、与现状的差异清单）；以及实现完成后描述当前行为的**现状规格**（as-built 规格）。规划文档的 `implementation` 块指向 as-built 规格，as-built 规格则通过 `covers` 拥有它所描述的代码。有了这层关联，代码一旦改变，检查就能找出需要重新查看哪份规格和规划。

## 准备

- 规划来源：会议记录、工单、从规划工具导出的文档、想法笔记，什么都可以。
- vault 中的项目位置（`$STRATA_VAULT/projects/<p>/`）以及该项目的主题节点（[术语](../glossary.md)）列表（`_meta/toc.yaml`）。
- 如果这个功能涉及的领域已有 as-built 文档，准备好它的位置。没有的话，在最后一步新写。

本页的套件命令写作 `"$STRATA_PYTHON" "$STRATA_KIT/…"`。在 Claude Code 会话中，插件会设置这两个值；在会话之外，`sh <plugin>/hooks/run.sh where` 会显示它们（[安装](../getting-started/01-install.md)）。

## 步骤

1. **如果来源是原始材料，就整理成规划包。** 对智能体说“把这个整理成规划文档”，`strata.planning` 技能就会接手。结果是一个 `planning/<规划包>/` 文件夹。

   | 位置 | 内容 |
   |---|---|
   | `source/` | 来源原文。不做修改 |
   | `audit/facts.md` | 把来源按一行一个事实拆分的清单 |
   | `audit/coverage.md` | 每个事实的去向（整理稿中的第几条规则、缺陷、代码、背景、重复、范围外等） |
   | 规划包下一级的 `*.md` | 整理稿（PRD、技术规格）。智能体只读这些 |

   整理稿中不使用表、类、API 路径之类的代码表述。这类事实在对照表中归入 `코드`。全部写完后运行检查，确认没有无去向的事实，也没有重复计数的事实。

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" planning check "$STRATA_VAULT/projects/shop-api/planning/refund-v2"
   ```

   ```text
   refund-v2: 사실 2행 · 대조표 2행
     묶음 전체에서 답하지 않은 축: 동일성, 소멸, 충돌 (참고)
     문제 없음
   ```

   最后一行是 `문제 없음`（没有问题）即为通过。中间一行列出的维度，是规则应当回答的五个问题（同一性、时间、派生、消亡、冲突）中，整个规划包里没有任何事实回答的那些。它只作参考提示，不会让检查失败。

   `"$STRATA_PYTHON" "$STRATA_KIT/kb" planning impact <规划包>` 会把挂在同一主题节点上的规格、代码、决策和其他规划写入 `audit/impact.md`，显示这份规划是否与已有工作冲突。如果来源已经是一份整理好的规划文档，就跳过这一步。

2. **编写目标规格。** 说“帮我写验收标准”，`strata.spec` 技能就会读取规划文档和相关的 as-built 文档，并在规划文档中写下以下内容。

   - 目标与范围（包含什么、排除什么）
   - 验收标准。每条标准都要同时写明用什么来证明它（测试名称、命令输出、界面）。说不出证据的标准还不能算标准。
   - 来自卡片和约束注册表的约束
   - 未决问题以及每个问题的回答人

3. **写下与现状的差异。** 把期望与当前行为不同的地方逐行写出来。即使没有差异，也要保留清单并写上“无”。需要新的架构决策才能确定的标准，不在这里决定，先做标记，再交给[记录决策](record-a-decision.md)。

4. **填写实现核对块。** 对本次会话写过或改过的每份规划文档，填写 frontmatter 中的 `implementation`。

   ```yaml
   implementation:
     status: partial              # implemented · partial · diverged · not-implemented · superseded
     reviewed: 2026-12-07         # 评审日期
     spec: "[[kb-shop-api-refund]]"   # 拥有这个功能代码的现状规格
   ```

   不要把 `status` 留作 `unreviewed`。如果还没有拥有这段代码的规格，不要悄悄把 `spec` 留空，而要在差异清单中写一行“没有拥有这段代码的规格”。覆盖率检查会从改动的代码沿 `spec` 反向查找规划，所以没有 `spec` 的规划在检查中是看不到的。在正文末尾的 `## 구현 검토` 表中，逐项写明规划所说的、实现所做的、差异（无·不同·未实现）以及依据。

5. **实现。** 目标规格获得批准后，`strata.order` 把它拆分成任务，`strata.build-task` 逐个实现任务。验收标准中写明的证据，直接成为完成的证据。

6. **编写 as-built 规格。** 实现完成后，把当前行为写进知识文档。不要把未来的需求写得好像已经实现了一样。这份文档是 `knowledge-base/` 下的 `type: specification` 文档，用 `covers` 声明自己作为权威版本所对应的代码范围。

   ```yaml
   ---
   title: "部分退款"
   id: kb-shop-api-refund
   type: specification
   project: shop-api
   status: active
   nodes: ["orders.refund"]
   sources: ["[[session-2026-12-07-refund-partial]]"]
   covers:
     paths: ["src/main/kotlin/com/example/order/refund/"]
     symbols: ["RefundCalculationService"]
     endpoints: ["POST /v1/orders/{id}/refunds"]
     tables: ["refund_items"]
   created: 2026-12-07
   ---
   ```

   `covers` 的四个键分别是路径前缀、类·函数名、`METHOD 路径` 前缀和表名。写的不是一个个文件，而是包、模块这类移动后也稳定的单位；一个代码范围只由一份文档拥有。只是提及的文档用 `related` 而不是 `covers`。之后这段代码改变时，`strata.kb-update` 会在原处修改这份文档；如果形态没有改变，就在会话记录中留下 `doc_change: none` 和原因。

## 确认完成

- 目标规格的每条验收标准都写有证据，并且有差异清单和未决问题（包括回答人）。
- 规划文档的 `implementation.status` 不是 `unreviewed`，`spec` 指向 as-built 规格，或者差异清单中有一行说明没有所属规格。
- 如果写了规划包，`kb planning check` 输出 `문제 없음`。
- 结束会话时，覆盖率检查（`kb coverage-gate`，由交接一并运行）的摘要行是 `명세 없는 변경 코드 0`。

## 接下来读什么

- [规格与收敛](../concepts/specs-and-convergence.md) — 为什么要分成三份文档，以及它们如何趋于一致
- [判定规划与实现的偏离](judge-a-divergence.md) — 实现核对中出现差异时
- [文档格式](../reference/document-format.md) — frontmatter 的全部字段
