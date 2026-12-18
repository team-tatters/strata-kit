# strata.handoff

## 概述

写出让下一个会话无需本次对话也能继续的交接：做了什么（附证据）、什么尚待处理及原因、记录了哪些决策、需要留意什么，以及哪些内容要提炼进个人核心。然后将记录、验证和发布作为三个独立步骤来完成。

## 适用场景

会话结束时、任务边界处、拆分或压缩之前，或应要求时。写多少由工作模式（using-strata）决定：只读不写交接；单会话仅在仍有待处理事项时写；多会话和编排在每次会话结束时都写。

## 流程

1. 记录：写下 completed（附文件和证据）、in_progress（每项的 blocker 和 unblocked_by；只有某一台机器能解除的项再写 machine——env-config.yaml 中的 alias；MB-strata-kit-2026-049）、decisions_made（DEC id）、判断过程（问过用户什么、怎么答的，被推翻的判断及原因，几行即可，写在同名一节 — DEC-2026-10-30-03）、deviations（未经指示自行决定的事和与指示不同的做法，逐项写明指示和经过；没有则写 "无" — 写在同一节。宪章 1.3.0，DEC-2026-12-13-03）、事实与假设（已确认的事实及用什么确认、未确认的推测、已放弃的假设及放弃理由 — 因对话超过令牌警戒线或同一假设的尝试两次受阻而以重启信号结束的会话必须填写；DEC-2026-10-31-11，session-splitting 5.1）、warnings、next_session。证据：交接文件。 在 warnings 下还要写明本会话新增或计数加一的间歇失败清单行（`.strata/flaky-tests.yaml`，DEC-2026-12-16-05），以及运行过执行者或批处理时其运行文件夹和机器别名（`~/.strata/runs/<project>/<order-id>/<task-id>-<n>/`）；不要指向会随 job 一起删除的工具 job 临时文件夹或 scratch 文件夹（DEC-2026-12-16-04）。 运行 `"$STRATA_PYTHON" "$STRATA_KIT/kb" worktree list`：仍未清理的工作树连同工单、任务和拉取请求状态写在 in_progress 下（未跟踪的写在 warnings 下），`kb worktree cleanup` 删除的行写在 completed 下（DEC-2026-12-17-01）。
2. 主线：填写 orders 和 kb_updates 链接。其中列出的每个工单都应写明本次会话对其任务所做的事（状态、日期、提交、不同之处）；会话期间从未写入的工单文件，`ledger validate` 会给出警告。证据：frontmatter。
3. 提炼：列出要提炼进个人核心的候选，或写“无”并附理由。证据：候选部分。
4. 记忆：运行 `"$STRATA_PYTHON" "$STRATA_KIT/kb" hygiene --memory`，查看本会话写入或修改的记忆条目。对进行状态类条目（手头的工作、下一步、未提交、受阻之处），提议移到本交接的 in_progress 或 warnings；对人确认仍然正确的条目，把 `verified` 改为今天。从记忆中移除是移动之后另行询问的问题：只针对人逐条批准的条目，方式是把文件移到 `_archive/`、写上 `retired` 和 `retired_reason` 并删去索引行，绝不直接删除（context-protocol 第 7 节，DEC-2026-10-31-16·17）。证据：提议和人的回答，或“本会话未写入记忆”。
5. 承接摘要（仅当项目清单的 `revision` 列有 `carryover` 时）：把承接摘要整篇重写。文件由头部信息给出，五个栏目由 `"$STRATA_PYTHON" "$STRATA_KIT/kb" carryover template` 给出。不要追加：保留仍然有效的，去掉已经了结的，每一条都注明出处（决策编号、会话日期、文件路径）或标为假设。“当前有效的值”是代码中两处以上依赖的值；仅通过指示得到的规则，一旦写入仓库文档就从清单中去掉，并说明写在哪里；假设在得到人的确认或成为决策记录后去掉。然后运行 `"$STRATA_PYTHON" "$STRATA_KIT/kb" carryover check <文件>`，直到退出码为 0。证据：检查的输出。
6. 验证：运行覆盖率关卡、链接检查、未提交记录检查，并对刚写好的交接运行 `"$STRATA_PYTHON" "$STRATA_KIT/kb" ledger validate <handoff file>`——它会拒绝缺少 blocker 和 unblocked_by 的进行中项目（DEC-2026-12-08-02）；修改这些项目直到退出码为 0。证据：输出。把关卡输出的“无规格的变更代码 N · 候选 M · 需要新规格 K”（连同需要自身规格的模块）一行写进交接；这些 covers 候选在 projects/<project>/_meta/covers-candidates.yaml（source: impact）中等待，经人批准并运行 `"$STRATA_PYTHON" "$STRATA_KIT/kb" hygiene --covers-apply` 后才写入。若本会话改的是知识（概念、政策、决定）而不是代码，关卡还会列出“需复查的代码（advisory）”——同一主题节点下规格的 covers 和被取代决定的 affects；在交接中写明复查了什么，或为何没有复查。 关卡等级未解决时（FAIL·BLOCK 行——脚本会在交接开头和 stderr 留下“no-go”行），不以完成关闭会话：编写规格（strata.kb-update），或在 Tier P 的 gate-overrides.yaml 中留下理由和期限，并在交接中写明做了哪一项（DEC-2026-10-29-08）。
7. 发布：只暂存列出的路径（交接、ledger、镜像），并通过会话结束通道提交；如实报告推送成功或失败。 若远端已前进，绝不在本会话未写的文件上执行 rebase 或 autostash：在临时克隆中把本会话的提交放到远端最新之上再推送，或停下并报告重叠。 提交前先阅读项目的提交规则：列出项目根目录，阅读 AGENTS.md、CLAUDE.md 以及那里的规则或笔记文件（README、CONTRIBUTING、名称形如 *NOTES*、*RULES* 的文件）；若项目或用户的规则与 harness 的默认指示（如署名 trailer 等 attribution）不同，则遵循项目或用户的规则。 当 vault 与远端分叉而 push 被拒时，带路径的 `commit-push` 会通过 `"$STRATA_PYTHON" "$STRATA_KIT/kb" vault-git publish MSG PATH...` 自行完成这一步：不动检出，只把所列路径已提交的内容放到远端最新提交之上；若远端也改了其中某个文件，就什么都不推送，并列出需与其所属会话一起解决的文件（工单 2026.12.16-01）。

## 借口与反驳

| 想法 | 反驳 |
|---|---|
| “待办项写‘等待用户’就够了。” | 等什么，什么能解除阻塞？两者都要写，否则这一项会永远滚动下去。 |
| “我把 vault 里所有改动都提交。” | 只提交本会话的路径。其他会话的改动不该由你发布。 |
| “这次没什么可提炼的。” | 写“无”并说明原因。没有也是一种信息。 |

## 警示信号

- 待办项没有 blocker。
- 发布时暂存了不是你写的文件。
- 交接没有 next_session 的值。
- 执行者日志指向 job 临时文件夹或 scratch 文件夹，而不是运行文件夹。

## 验证

- 待办项完整：`"$STRATA_PYTHON" "$STRATA_KIT/kb" ledger validate <handoff file>` 退出码为 0。
- 关卡输出在回复中。
- 已列出发布的路径；推送状态属实。
