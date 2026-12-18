---
title: 卡片
status: ready
generated: true
---

# 卡片

> 本页由源文件生成 — 不要手工编辑。

全部推荐卡片。must 不可协商，should 记录理由后可以关闭，may 是建议。

| 卡片 | 强度 | 主张 | 适用场景 |
|---|---|---|---|
| `rec.architecture.no-layer-violation` | must | 只按声明的层方向依赖；不要绕过检查器的拦截。 | 项目配置文件声明了层映射 |
| `rec.data.soft-delete-only` | must | 不物理删除领域数据；打上删除标记并在默认查询中排除。 | 持久化领域实体 |
| `rec.decision.orchestrator-decisions-flow-to-records` | must | 经由编排器（中继、审批、流程）做出的决定，也由负责项目的会话记成记录，并以中继或审批 id 为出处。 | 在 Quilt 或其他编排器下运行的会话；跨模型评审 |
| `rec.decision.record-immediately` | must | 架构决定一经作出，就在同一会话中记录：`"$STRATA_PYTHON" "$STRATA_KIT/kb" decision add --slug … --topic … --decision … --reason …`。不要手工修改索引。 | 任何约束未来代码的选择：分层、契约、数据放置、策略 |
| `rec.deploy.only-for-env-specific-verification` | must | 本地能确认的事不靠部署确认；部署前报告目的、事实与推测、回滚方式。 | 共享环境：dev、stage、prod |
| `rec.handoff.pending-has-blocker` | must | 交接中的每个待办项都写明 blocker 和 unblocked_by。 | 每次交接与 ledger close |
| `rec.kb.covers-owner` | must | 契约所依赖的代码有且只有一份所属文档（covers）；改动时更新它，或附理由声明 doc_change: none。 | 拥有知识库和 covers 声明的项目 |
| `rec.kb.generated-views` | must | 生成视图（索引、DEC 笔记、节点页、检索索引）不手改；有误就改来源或生成器。 | 共享策略的 generated_paths 与索引清单中列出的所有生成路径 |
| `rec.kb.link-currency` | must | 链接用文件名，只指向现行文档；超出基准线的新链接违规会阻止会话结束。 | 所有含 wikilink 的 vault 文档 |
| `rec.kb.session-records-in-vault` | must | 交接、ledger、任务、订单、中继包写入 vault，绝不写进代码仓库。 | 每个项目的每个会话 |
| `rec.naming.follow-convention` | must | 文件和符号的命名遵循本指引中写明的规范；规范未涉及之处，按相邻代码的命名方式。偏离时写明理由。 | 配置文件附带命名约定文件 |
| `rec.placement.minimal-strata-in-code-repo` | must | 代码仓库只放 CI 执行的约束配置和 .strata/profile.yaml 指针；团队未采用 kit 时，指南、钩子和记录都放在仓库外。 | 共享代码仓库（工作领域）以及任何有他人提交的仓库 |
| `rec.process.confirm-before-state-change` | must | 任何状态变更（文件、提交、部署、删除、外部调用）之前，先说明目的、影响和回滚方式并取得确认；读取除外。 | 每个会话、每种执行模式 |
| `rec.session.state-in-files` | must | 改变状态的会话把活动任务、进度和交接放在文件中（本地 active、vault），而非对话里；只读会话不留文件。 | 改变文件或外部状态的会话（单会话、多会话或编排模式） |
| `rec.verify.evidence-not-impression` | must | 只有附上证据（测试输出、退出码、路径）才报告完成；写明未能验证的内容，以及自行决定或与指示不同的做法及其经过。 | 每份任务完成报告 |
| `rec.workflow.worktree-only-with-consent` | must | 在单个检出中工作；能并行时总是提议工作树（数量取自 kb worktree plan，最多 4 个），接受后才创建，跟踪它们，拉取请求合并后删除并报告。 | 包括自动模式在内的所有模式 |
| `rec.backend.cqrs-layers` | should | 代码只沿 L1 → LM1 → L2 → LM2 → L3 → Route 向下依赖；命令和查询是独立路径。 | 在 Spring 上具有多个聚合的 Kotlin 或 Java 服务 |
| `rec.context.entry-view-budget` | should | 每个会话行动前读取的内容保持在 12KB 以下。 | 每个项目 |
| `rec.decision.extract-constraint` | should | 当记录的决策产生代码必须遵守的规则（禁止调用、必需模式、层边界）时，同一会话将其提取到项目的 constraint-registry，并以决策 id 作为 source，使规则到达任务规格和评审，而不是留在决策正文里。 | 决策正文包含代码规则的决策记录 |
| `rec.frontend.design-contract` | should | 颜色、排版、间距、圆角、动效通过设计令牌引用。 | 存在设计系统或共享 UI 包 |
| `rec.frontend.layered-surfaces` | should | UI 代码按 Foundation → … → App Shell 分层，每层只引用表中允许的层(该表是图而非一条线)。数据获取位于 DataState；路由面只组合功能块、可在服务器端预取，不拥有其他东西。 | 拥有多个界面或共享组件集的应用 |
| `rec.kb.document-roles` | should | 知识文档描述现状形态并就地更新；规划文档保存目标形态及其实现评审；归档文档（会话、任务、中继）是证据，事后不编辑；索引是生成物。文档绝不混合角色。 | 每份 vault 文档 |
| `rec.kb.update-in-place` | should | 知识文档在原处修正：修改相关小节，设置 updated 与 sources，先前状态保存在 git 历史中。带日期的新副本、文档内追加的变更日志、未经内容检查的日期戳都不算更新。 | 知识文档（现状） |
| `rec.session.split-at-task-boundary` | should | 会话在任务完成或形态改变、写完交接后拆分；整理从上下文约 75% 处开始，保留任务、当前错误和正在编辑的文件，失败的尝试只留结论。两个信号在不把单元切成两半的前提下提前拆分：对话超过警戒线（默认约 40 万令牌，上限线约 60 万，没有实测依据的起始值，用户配置 session.restart_tokens、session.restart_limit）时，完成手头的单元并在下一个任务边界拆分，最迟在上限线之前；尝试两次受阻时，不要寻找第三种绕行办法，而是停下来报告实测事实和可选方案。同一假设失败两次，指基于同一原因推测的两次修复以相同症状失败。此时交接分别记录已确认的事实、未确认的推测和已放弃的假设。 | 长会话与多任务工作 |
| `rec.spec.desired-vs-as-built` | should | 需求与验收标准放在目标规格中，当前行为放在知识文档中；完成意味着两者收敛。 | 所有有规划文档的功能工作 |
| `rec.structure.prepaid` | should | 抵消变更成本的结构从一开始就建立；不因当前规模小而减少层级。 | 预期寿命一年以上，或有多个领域写入数据 |
