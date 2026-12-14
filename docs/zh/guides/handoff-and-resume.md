---
title: 交接与继续
status: ready   # draft | ready — 只有 ready 页面会公开
translated_from: d01c864bfe87
---

# 交接与继续

## 摘要

本文面向要结束与智能体的会话，或想在第二天继续已结束会话的人。读完后，你能留下一份下一次会话可以直接接着做的交接，并能确认新会话回到了原来的位置。

结束会话时，把交接留在 vault 里。交接是写给不了解这段对话的下一次会话、让它能直接接着做的文档，内容包括：做了什么及其证据、没做完的事及其卡在哪里、记录的决策、下次需要注意的事项。对没做完的事，必须同时写明**卡住的原因**和**解除的条件**。下一次会话开始时，从头部信息中读取最近一次交接和下一步行动，从那里开始。当对话变长、应用压缩对话（上下文压缩）时，钩子会在压缩前一刻把进度状态写入文件，所以也能用同样的方式回到原处。

## 准备

- 已生成指引的项目和 `STRATA_VAULT`。
- 本次会话所做工作的证据（测试输出、改动的文件）以及所记录决策的 id。

本页的套件命令写作 `"$STRATA_PYTHON" "$STRATA_KIT/…"`。在 Claude Code 会话中，插件会设置这两个值；在会话之外，`sh <plugin>/hooks/run.sh where` 会显示它们（[安装](../getting-started/01-install.md)）。

## 步骤

1. **请求交接。** 对智能体说“交接”或“整理一下会话”，`strata.handoff` 技能就会接手。技能先生成交接骨架（只有各节标题的空文件），同时运行会话结束检查。同样的事也可以直接用命令完成。

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" handoff refund-partial "部分退款计算"
   ```

   ```text
   clean — ~/workspace/shop-api/.strata/decisions 미커밋 레코드 없음
   커버리지 게이트 — shop-api (since 2026-12-07)
     명세 없는 변경 코드 0 · 후보 0
     …
   📝 핸드오프 생성: $STRATA_VAULT/projects/shop-api/sessions/session-2026-12-07-refund-partial.md
   핸드오프는 vault(Tier V)에 작성됩니다 — 프로젝트 repo 커밋 불필요.
   Builder가 내용을 채운 뒤 vault 동기화가 실행됩니다.
   링크 검사: 전체 위반 0건 (없음) · … · 새 위반 0건 · 고쳐짐 0건
   ✅ 핸드오프 준비 완료
   ```

   第一个参数是 kebab-case 名称，第二个是主题。第一行告诉你有没有尚未提交的决策记录（`clean` 表示没有），之后的输出中要看三处：覆盖率门禁那一行告诉你有没有在没有规格的情况下改动的代码，生成那一行告诉你骨架写在了哪里，链接检查那一行告诉你本次会话有没有弄坏文档链接。“Tier V”表示这是 vault 一侧的记录，所以后面补充说明不需要提交到代码仓库（[术语](../glossary.md)）。骨架写在 `sessions/` 下，`sessions/latest.md` 指向这个文件。

2. **填写各节。** 骨架共有七节，每节都是一个 YAML 块。

   | 节 | 填写内容 |
   |---|---|
   | 完成 | 做完的事、新建和修改的文件、测试是否通过 |
   | 进行中 | 每件没做完的事的 `blocker`（卡住的原因）、`unblocked_by`（解除的条件）和下一步 |
   | 决策事项 | 只写本次会话记录的决策 id。内容以记录本身为权威版本 |
   | 判断过程 | 问过人的问题和回答，被推翻的判断及其原因 |
   | 事实与假设 | 已确认的事实（用什么确认的）、未能确认的推测、放弃的假设及放弃的原因 |
   | 注意事项 | 下一次会话需要知道的警告。如果改了代码却没改规格，也写明原因 |
   | next_session | 下一次会话的文件名，或 `none` 及其原因。不要留空就结束 |

   不要写只有“等待”的未决项。如果不知道在等什么，未决项只会一次次顺延到下一个会话。

   ```yaml
   in_progress:
     - description: "运费退款规则"
       blocker: "不知道支付服务商是否支持部分取消运费"
       unblocked_by: "alice 拿到服务商的答复后"
       next_steps: ["根据答复记录决策", "添加退款计算测试"]
   ```

   如果因为对话超过了 token 警戒线，或者在同一个假设上卡住两次而结束会话，必须填写“事实与假设”一节。这样下一次会话才不会重新抓住已经放弃的假设。

3. **处理会话结束检查。** 如果覆盖率检查报告了没有规格就改动的代码，要么修改负责这段代码的规格，要么在交接的 frontmatter 中写上 `doc_change: none` 和 `doc_change_reason`，说明“形态没有改变，所以没有改文档”。如果该检查的等级是 `default` 或 `block` 并出现了失败行，交接最上方会标上“no-go”，会话不会以完成状态结束。这时要么编写规格，要么留下写明原因和期限的豁免，然后在交接中写明选了哪一种。等级与豁免见[提升等级](promote-a-grade.md)。

4. **发布。** 技能只挑出本次会话写过的路径提交到 vault，并如实告知 push 是否成功。embedded 项目的决策记录需要在代码仓库一侧另行提交。

5. **（如果有多个会话共用的记录）关闭台账（ledger）。** 当一个订单（order）由多个会话分工完成时，进度写在共享的会话台账里（多个会话依次追加的进度记录文件）。关闭时必须指定下一次会话，并用 `validate` 确认没有遗漏的字段。

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" ledger close <ledger 文件> --next <下一次会话文件|none> --reason "<理由>"
   "$STRATA_PYTHON" "$STRATA_KIT/kb" ledger validate <ledger 文件>
   ```

### 下一次会话如何接着做

打开新会话时，头部信息会先出现。与继续相关的有两行。

- `next action:` — 从本会话的活动文件（`.strata/local/active/`）读到的下一步行动。没有活动文件时会如实写明。
- `resume:` — 最近一次交接（`sessions/latest.md`）的位置。如果既没有交接也没有活动文件，会提示你在提问之前先查看仓库里的笔记文件、`git log` 和分支。

入口技能（`using-strata`）会原样显示这段头部信息，并把接下来的工作交给合适的技能。你只要说“接着做”就行。

### 发生上下文压缩时

当对话变长、运行环境（像 Claude Code 这样的智能体应用）即将压缩对话之前，插件的压缩前钩子（`kb pre-compact`）会把当前活动文件的位置和决策索引写入 `.strata/local/last-compaction.yaml`。这个钩子不会阻止压缩。压缩结束后，头部信息会以简短的恢复提示（“restored after compaction”和下一步行动）重新出现，智能体再从那个文件找回进度状态。所以状态要放在文件里，而不是对话里。如果对话长到反复发生压缩，最好在工作边界处交接并打开新会话。

## 确认完成

- `$STRATA_VAULT/projects/<p>/sessions/latest.md` 指向本次交接。
- “进行中”的每一项都有 `blocker` 和 `unblocked_by`，`next_session` 不为空。`"$STRATA_PYTHON" "$STRATA_KIT/kb" ledger validate <交接文件>` 会输出 `✅ valid 핸드오프`。如果有缺少这两项的进行中条目，会输出 `❌ invalid 핸드오프` 并指出那一项。
- “决策事项”中列出了本次会话记录的全部决策 id。
- 打开新会话时，头部信息中的 `resume:` 行指向这份交接。

## 接下来读什么

- [第一次会话](../getting-started/03-first-session.md) — 如何阅读头部信息
- [记录存放在哪里](../concepts/where-records-live.md) — 为什么活动文件在本地，而交接在 vault
- [记录决策](record-a-decision.md) — 如何生成要写进交接“决策事项”的 id
- [提升等级](promote-a-grade.md) — 会话结束检查给出 no-go 时
