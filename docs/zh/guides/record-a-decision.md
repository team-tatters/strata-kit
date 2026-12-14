---
title: 记录决策
status: ready   # draft | ready — 只有 ready 页面会公开
translated_from: 073b36a8bf18
---

# 记录决策

## 摘要

本文面向在与智能体协作时做出“以后就这么做”这类决策的人。读完后，你能记录决策，之后替代或撤回已改变的决策，并确认记录是否正确留存。

约束今后代码的决策（层的划分、契约、数据位置、策略、工具选择）要在做出决定的那次会话中用 `kb decision add` 记录下来。一个决策就是一个文件，考虑过但没有选择的备选方案和参考过的背景也一起留存。决策一旦记录就不再修改。决策改变时，用新决策**替代**旧决策；没有替代决策而要收回时，就**撤回**。决策列表和 vault 中的决策笔记会从记录自动重新生成，所以不要手动修改。

## 准备

- 已生成指引的项目（[引入到项目中](set-up-a-project.md)）。命令在项目文件夹中运行，或加上 `--project-dir <project>`。
- 环境变量 `STRATA_VAULT` 必须指向 vault。因为供人阅读的决策笔记会同时生成在 vault 中。
- 能用一句话说清的决策、它的理由，以及考虑过的备选方案。

本页的套件命令写作 `"$STRATA_PYTHON" "$STRATA_KIT/…"`。在 Claude Code 会话中，插件会设置这两个值；在会话之外，`sh <plugin>/hooks/run.sh where` 会显示它们（[安装](../getting-started/01-install.md)）。

## 步骤

与智能体协作时，一旦出现“就这么定了”“以后就这样”之类的话，`strata.decision` 技能就会执行下面的步骤。自己直接记录也一样。

1. **记录决策。** 备选方案用 `--alternative '备选方案: 落选原因'` 逐个写，参考过的概念或资料用 `--background` 留下。日后回顾时，没有选择什么和选择了什么同样重要。

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" decision add --slug refund-partial --topic "退款计算" \
       --decision "部分退款按订单项计算" \
       --reason "支付服务商只支持按项取消" \
       --alternative "按金额比例拆分：四舍五入的差额与结算对不上" \
       --background "支付服务商的部分取消文档" \
       --tier solo
   ```

   如果不写备选方案，命令会警告“没有考虑过的备选方案”。运行后会生成或重新生成下面四样东西。权威版本是第一行的那份记录，其余三样都是从这份记录生成的副本。

   | 内容 | 位置 |
   |---|---|
   | 决策记录（权威版本） | `.strata/decisions/DEC-<日期>-<序号>-<slug>.yaml` |
   | 决策索引（生成） | `.strata/decisions.yaml` |
   | 决策笔记（生成，供人阅读的副本） | `$STRATA_VAULT/projects/<p>/decisions/` |
   | 笔记列表（生成） | `$STRATA_VAULT/projects/<p>/decisions/_generated-index.md` |

   如果是不向代码仓库提交任何东西的 detached 放置方式（[术语](../glossary.md)），记录和索引会写到 vault 的 `projects/<p>/strata/` 下，而不是仓库里。此外，还可以用 `--affects` 写明受影响的代码或领域，用 `--nodes` 写明相关的主题节点。

2. **决策改变时进行替代。** 记录新决策时加上 `--supersedes <旧决策 id>`。旧的记录文件不会被改动，列表和笔记中旧决策会标为 `superseded`。替代是否生效，用 `decision list` 查看。旧决策旁边出现指向新决策的箭头就说明成功了。

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" decision add --slug refund-partial-v2 --topic "退款计算" \
       --decision "部分退款按订单项计算，运费计入最后一项" \
       --reason "缺少运费退款规则" \
       --supersedes <旧决策 id>
   "$STRATA_PYTHON" "$STRATA_KIT/kb" decision list
   ```

   ```text
   DEC-…-01  退款计算  [superseded → DEC-…-02]
   DEC-…-02  退款计算
   ```

   **在替代的决策中，要把旧决策中仍然有效的内容重新写一遍。** 被替代的决策不再是现行决策，所以在上面的例子中，如果新决策没有重新写上“按订单项计算”，这条规则就会从现行记录中消失。要在两个已记录的决策之间事后补上替代关系，使用 `"$STRATA_PYTHON" "$STRATA_KIT/kb" decision supersede --id <新决策> --target <旧决策>`。

3. **没有替代对象而要收回时，进行撤回。**

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" decision withdraw --id <决策 id> --reason "运费规则推迟到下个季度"
   ```

   列表中该决策会标上 `[withdrawn]`。如果撤回的决策曾替代过其他决策，替代关系也会一起解除，被替代的旧决策重新显示为现行。只在决策正文里写“替代”或“撤回”并不会改变状态，所以一定要用命令来做。

4. **确定验证等级。** `--tier` 表示由谁确认了这项决策。

   | 值 | 含义 |
   |---|---|
   | `solo` | 由做决策的一方自行确认 |
   | `self_verified` | 由同一工具内的独立评审者确认 |
   | `cross_verified` | 由其他工具或其他系列的模型作为评审者确认 |

   难以撤销或影响多处的决策要接受交叉评审。说“帮我交叉评审”，`strata.review` 技能就会生成只包含决策、证据和待问问题的评审包，发给不了解这段对话的新会话中的评审者，并记录收到的答复是如何处理的。

5. **写入会话记录。** 把记录的决策 id 写进交接的“决策事项”（`decisions_made`）。如果是 embedded 放置方式（记录放在代码仓库 `.strata/` 中的默认方式），记录是仓库文件，需要提交，其他机器才能读到权威版本。有未提交的记录时，交接会发出警告。

## 确认完成

- `"$STRATA_PYTHON" "$STRATA_KIT/kb" decision list` 中能看到决策，替代·撤回标记符合预期。
- vault 的 `projects/<p>/decisions/` 中有同一决策的笔记。
- 索引（`.strata/decisions.yaml`）和笔记没有手动修改的痕迹。如果副本与记录不一致，用 `"$STRATA_PYTHON" "$STRATA_KIT/kb" decision regen-index` 重新生成；如果决策内容本身有误，就通过替代或撤回来更改。

## 接下来读什么

- [卡片与基础规则](../concepts/cards-and-constitution.md) — 为什么“架构决策立即记录”是基础规则
- [记录存放在哪里](../concepts/where-records-live.md) — 为什么记录在仓库里，而笔记在 vault 里
- [交接与继续](handoff-and-resume.md) — 把记录的决策接入会话记录并结束会话
