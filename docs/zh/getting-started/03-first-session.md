---
title: 第一次会话
status: ready   # draft | ready — 只有 ready 页面会公开
translated_from: 0f85efaa472b
---

# 第一次会话

## 摘要

本文面向完成了[为第一个项目生成指引](02-first-project.md)、第一次与智能体一起工作的人。全部做完后，你会亲身走完打开并关闭一次会话的完整一圈。

在已生成指引的项目中打开会话，开头会显示[头部信息](../glossary.md)，其中包含项目、需要遵守的 must 卡片和下一步要做的事。用平常的话说出想做的事，[入口技能](../glossary.md)就会把它交给负责的技能。本文会依次走过：阅读头部信息、交代一件工作、记录一条决策、用交接关闭会话，直到下一次会话从那里接着做。

## 准备

- 已完成[为第一个项目生成指引](02-first-project.md)的项目
- Claude Code 和 strata-kit 插件

示例是编写订单、支付、退款说明文档的 `shop-docs` 项目。

本页的套件命令写作 `"$STRATA_PYTHON" "$STRATA_KIT/…"`。在 Claude Code 会话中，插件会设置这两个值；在会话之外，`sh <plugin>/hooks/run.sh where` 会显示它们（[安装](01-install.md)）。

## 步骤

### 1. 阅读头部信息

在项目文件夹中打开 Claude Code。会话开始钩子会显示这样的头部信息（卡片列表和部分行已省略）。这次会话需要遵守什么、应该从哪里接着做，全都在这里，所以在交代工作之前先读一遍。

```text
strata · project shop-docs · profile core.generic · domain personal · locale zh
must cards (12): rec.process.confirm-before-state-change, rec.decision.record-immediately, … · adopted: rec.kb.covers-owner, rec.kb.session-records-in-vault · conditional: rec.kb.generated-views, rec.kb.link-currency
waived should cards: none
restart signal: past about 400K tokens (limit 600K), or two failures on one hypothesis → wrap up, hand off, new session (rec.session.split-at-task-boundary)
core revision: <hash> · adapter revision: <hash> (kit now: <hash>)
next action: (no active task file — read-only, or a state-changing session that has not written one)
resume: no handoff at ~/workspace/vault/projects/shop-docs/sessions/latest.md and no active file — before asking, look in this repository: NOTES/HANDOFF/TODO-like files, git log -10, git branch
```

| 行 | 怎么读 |
|---|---|
| 第一行 | 项目 id、配置文件（profile）、工作与个人的区分、会话的语言 |
| `must cards` | 这次会话不能违反的卡片。后面单独标出采纳型（`adopted`）和条件（`conditional`）卡片 |
| `waived should cards` | 附理由关闭的 should 卡片 |
| `restart signal` | 出现这个信号时，收尾、交接，然后打开新会话 |
| `core revision` | 生成指引时的工具包修订版本和当前工具包的修订版本。两者不同时，就该重新生成指引了 |
| `next action` | 从进行中的任务文件读出的下一步要做的事 |
| `resume` 或 `latest handoff` | 最近一次交接。因为是第一次会话，目前还没有 |

头部信息的存在，是为了让智能体和你从同样的事实出发。智能体在第一次回复中复述头部信息，并说明这次会话的工作方式（只读、在本次会话内完成的改动，还是跨越多次会话的工作），也是出于同样的理由。

### 2. 用话语交代工作

不需要记住技能名称。说出想做的事即可。

```text
> 在退款说明文档中加一节部分退款的内容吧
```

入口技能 `using-strata` 会在路由表中找到匹配的技能，告知“using <技能> because <理由>”，然后按该技能的流程进行。在修改文件或提交之前，它会给你看要改什么、为什么改、如何撤销，并取得你的确认。这是基础规则之一。

### 3. 记录一条决策

工作中会出现约束今后工作的选择。这类选择如果只留在对话里，下一次会话的智能体就会错过，所以在做出决定的当下立刻记录。

```text
> 部分退款就定为按订单项计算吧。支付服务商只支持按项取消，按金额比例拆分的话，四舍五入的差额会和结算对不上
```

“就定为……吧”这类说法会被送到 `strata.decision`。智能体整理出决策、理由以及考虑过又放弃的备选方案给你看，取得确认后运行决策记录命令。

```sh
"$STRATA_PYTHON" "$STRATA_KIT/kb" decision add --slug refund-partial --topic "退款计算" \
    --decision "部分退款按订单项计算" \
    --reason "支付服务商只支持按项取消" \
    --alternative "按金额比例拆分：四舍五入的差额与结算对不上"
```

对话中说出的理由放进 `--reason`，放弃的备选方案及其理由放进 `--alternative`。每条决策作为一个文件保存在 `.strata/decisions/` 中，决策列表和 vault 中的决策笔记会从这些记录自动重新生成。详细内容见[记录决策](../guides/record-a-decision.md)。

### 4. 用交接关闭会话

到了该停下的时候，这样说。下一次会话的智能体不记得这次对话，所以要现在就把继续工作所需的东西留成文件。

```text
> 交接
```

`strata.handoff` 会在 vault 的 `projects/shop-docs/sessions/` 中创建并填写交接文件。其中包括已完成的事及其证据、进行中的事、本次会话的决策、判断过程，以及下一次会话需要知道的注意事项。对于未完成的事，会同时写明它卡在哪里、什么能让它解开。

```yaml
in_progress:
  - description: "编写退款说明文档中的部分退款一节"
    blocker: "运费退款规则尚未确定"
    unblocked_by: "负责支付的 alice 确认规则后"
```

关闭之前，技能会运行覆盖率门禁（检查改动的代码是否有负责它的规格）和链接检查，并把结果写进交接。`sessions/latest.md` 会指向刚写好的交接。最后，技能会在交接开头的 `next_session` 中填入下一次会话的文件名或 `none`——不会留空就关闭。

决策记录在项目仓库的 `.strata/decisions/` 中，所以如果有尚未提交的决策记录，交接会发出警告。vault 会在关闭会话时同步，但项目仓库不会，因此要提交决策记录，让其他机器也能读到决策。

### 5. 在下一次会话中继续

打开新会话，头部信息中的 `resume:` 行会变成 `latest handoff next:` 行。这一行在交接的 `next_session` 已填写时出现，看它是否指向刚写好的交接，就能知道记录是否延续到了下一次会话。

```text
latest handoff next: none [sessions/session-2026-12-09-refund-guide.md]
```

智能体读取这份交接，连同头部信息一起显示进行中的工作及其卡住的原因，然后接着做。即使不记得之前的对话，它也从同一份记录出发，因此会回到同一个位置。

## 确认完成

- 项目的 `.strata/decisions/` 中有一个决策文件，`"$STRATA_PYTHON" "$STRATA_KIT/kb" decision list` 中能看到这条决策。
- vault 中的 `projects/shop-docs/sessions/latest.md` 指向本次会话的交接。
- 新会话的头部信息中显示这份交接。

## 接下来读什么

- [全局概览](../concepts/overview.md) — 说明刚才看到的这些为什么会这样运作。
- [交接与继续](../guides/handoff-and-resume.md) — 交接的各个部分，以及上下文压缩时的行为。
- 想把同样的流程延续到规划、规格、实现和验证，请看[教程](../tour/index.md)。
