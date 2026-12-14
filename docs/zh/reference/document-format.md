---
title: 文档格式
status: ready   # draft | ready — 只有 ready 页面会公开
translated_from: 288878ad74a2
---

# 文档格式

## 摘要

这是为直接在 vault 里写文档、或想确认智能体写的文档 frontmatter 是否正确的人准备的查阅页。vault 中的每个 Markdown 文档顶部都有一段 YAML 区块，即 frontmatter。它与会话开始时看到的[头部信息](../glossary.md)不是一回事，用来记录文档的类型和状态。所有文档都必须有 `title`、`type`、`created` 这三项，其余必填项由 `type` 决定。本页整理了最常用的三类文档的 frontmatter。

- **知识文档**（规格 `specification`、概念 `concept` 等）记录“现在是什么样”，并原地修改。规格和概念用 `covers` 指定自己作为权威版本所对应的代码。
- **规划文档**（`planning`）是从外部引入的规划原文。原文不改，只更新末尾的 `## 구현 검토` 一节和 frontmatter 中的 `implementation` 块。
- **决策笔记**（`decision`）是由决策记录生成的、供人阅读的副本，不手写。决策的权威版本是 `decision add` 写入的 YAML 记录。

必填项由 `_meta/taxonomy.yaml` 规定，取值格式由工具包的[文档格式权威版本](../../../core/docs/zh/knowledge-base/document-format.md)规定。

## 表

**所有文档共有的字段**

| 字段 | 必填 | 含义 |
|---|---|---|
| `title` | 所有文档 | 文档标题 |
| `type` | 所有文档 | 文档类型。必填项和正文结构由它决定 |
| `created` | 所有文档 | 创建日期，`YYYY-MM-DD` |
| `id` | 建议 | 移动、改名都不变的文档 id |
| `project` | 项目文档 | 项目名 |
| `status` | 视类型而定 | 文档状态。默认流程为 `draft → active → review-needed → superseded → archived` |
| `nodes` | 规格、概念、决策、会话等 | 本文档所属主题[节点](../glossary.md)的 id 列表 |
| `sources` | 修改知识文档时 | 指向作为依据的会话、任务的链接 |
| `updated` | 可选 | 最后修改日期。如果安装了 `kb stamp` 钩子，由该钩子填写（插件不安装这个钩子） |
| `superseded_by` | `status: superseded` 时 | 替代本文档的文档 |
| `related` | 可选 | 提及关系的链接。归属关系写在 `covers` 中 |
| `tags` | 可选 | 建议用 `namespace/value` 格式（`project/shop-api`、`domain/refund`） |

**各类型额外必填字段**

| `type` | 额外必填字段 |
|---|---|
| `specification` | `status`, `nodes` |
| `concept` | `nodes` |
| `planning` | `project`, `status`, `nodes`, `source`, `implementation` |
| `decision` | `project`, `status`, `nodes` |
| `session` | `project`, `machine`, `nodes` |

**`covers` 的四个键**——只有规格和概念使用。

| 键 | 内容 | 例 |
|---|---|---|
| `paths` | 相对仓库根的路径，按子串匹配 | `service/order-api/src/main/kotlin/com/example/order/refund/` |
| `symbols` | 类、函数名 | `RefundCalculationService` |
| `endpoints` | HTTP 方法和路径前缀 | `POST /v1/orders/{id}/refunds` |
| `tables` | 表名 | `refund_items` |

**规划文档的 `implementation` 块**

| 键 | 含义 |
|---|---|
| `status` | 实现核对结果。取 `unreviewed`、`implemented`、`partial`、`diverged`、`not-implemented`、`superseded` 之一 |
| `reviewed` | 最后核对日期。`unreviewed` 时省略 |
| `spec` | 反映本规划的知识文档（现状规格）的链接。仅在存在时填写 |

**决策记录的字段**——`decision add` 写入的 YAML 中 `decision:` 下的字段。

| 字段 | 填写它的选项 | 含义 |
|---|---|---|
| `id`, `date` | 自动 | `DEC-<日期>-<序号>` 和记录日期 |
| `topic` | `--topic` | 主题 |
| `decision` | `--decision` | 决定了什么 |
| `reason` | `--reason` | 理由 |
| `alternatives` | `--alternative`（可重复） | 考虑过但没选的备选方案及落选理由 |
| `background` | `--background`（可重复） | 参考的概念和资料 |
| `affects` | `--affects`（可重复） | 本决策影响到的对象 |
| `session`, `summary` | `--session`, `--summary` | 做出决策的会话和一行摘要 |
| `nodes` | `--nodes` | 主题节点 id |
| `supersedes` | `--supersedes` | 本决策替代的旧决策 |
| `verification_tier` | `--tier` | 验证等级：`solo`、`self_verified`、`cross_verified` |
| `status`, `withdrawn_reason` | `decision withdraw` | 仅在撤回时填写 `withdrawn` 和原因 |

## 补充

**`covers` 表示归属，而不是提及。** 一块代码表面恰好由一个文档拥有，重叠时验证会发出警告。不要逐个文件列出，而要按模块、包、路由前缀这类在移动时也稳定的单位来写。仅仅提及的关系放在 `related` 中。这个区分一旦模糊，一个文件就会被多个文档拥有，用来查找变更代码所属文档的检查就会变成噪音。写的是代码路径，并不是把代码搬进 vault。

**改了代码却不改文档时。** 在会话或任务文档里同时写上 `doc_change: none` 和 `doc_change_reason`。不允许没有原因的 `none`。如果两者都没写、也没有更新所属文档，关闭会话时检查会把它记为该节点的负债。

**规划文档的两种状态。** frontmatter 的 `status` 是规划本身的状态（`requested`、`planned`、`in-progress`、`realized`、`on-hold`、`archived`），`implementation.status` 则是与代码对照的结果。两者是不同的维度。已经上线（`realized`）的规划也可能与代码不同，这就是 `diverged`。为 `diverged` 或 `partial` 时，`## 구현 검토` 表中必须有差异行。表的列为 `항목 | 기획 | 구현 | 차이 | 근거`。如何判定差异，见[判定规划与实现的偏离](../guides/judge-a-divergence.md)。

**决策笔记是生成物。** `decision add`、`supersede`、`withdraw` 在写入记录的同一次执行中，会重新生成 vault 的 `projects/<项目>/decisions/` 下的笔记。笔记的 frontmatter 包含 `title`、`id`、`type: decision`、`project`、`status`、`created`、`aliases`、`source_record`。被替代决策的 `status: superseded` 不保存在记录里，而是从其他记录的 `supersedes` 推导出来。手动修改笔记，下次生成时就会消失。笔记与记录不一致时用 `decision regen-index` 重新生成；如果决策内容本身有误，就用新决策替代或撤回它。记录决策的步骤见[记录决策](../guides/record-a-decision.md)。

**正文规则。** 正文标题从 `##` 开始，因为 `#` 会与 frontmatter 的 `title` 重复。各类型正文的小节名由 taxonomy 的 `body_sections` 规定，交接骨架之类的生成器也从那里取标题。
