---
title: 术语
status: ready   # draft | ready — 只有 ready 页面会公开
translated_from: 42ebb5684d8e
---

# 术语

## 摘要

这是阅读文档时遇到陌生词语时查阅的页面。中文术语按拼音顺序排列，其后是按字母顺序排列的英文术语，每个用一行定义。一行不够时，可以在右侧的文档中详细阅读。

## 表

| 术语 | 含义 | 详见 |
|---|---|---|
| 标记 | 写明文件所属层或领域的注释（`@strata:layer L2`）。目前用于人阅读和搜索 | [层与命名](concepts/layers-and-naming.md) |
| 采纳型卡片 | 由向导询问是否采纳、采纳后在该项目中成为 must 的卡片 | [卡片与基础规则](concepts/cards-and-constitution.md) |
| 层 | 按代码承担的职责划分的层次。层与层之间规定了可以引用的方向，由检查器来保证这一方向 | [层与命名](concepts/layers-and-naming.md) |
| 层映射 | 为项目的每条路径写明所属层的文件（`.strata/layer-map.yaml`）。钩子和检查器不是凭标记，而是凭这份映射和路径来判断层 | [层与命名](concepts/layers-and-naming.md) |
| 重新核对 | 已标为“已实现”的规划，其代码发生了变化，需要重新比对规划与代码的状态 | [判定规划与实现的偏离](guides/judge-a-divergence.md) |
| 等级 | 检查结果让工作停下来的强度。advisory（只提醒）、default（没有豁免则拦截）、block（始终拦截） | [检查与等级](concepts/grades-and-checks.md) |
| 订单（order） | 把已批准的规格按层、按执行者拆分成任务文件的工作指令 | [技能与工作流程](concepts/skills-and-flow.md) |
| 放置方式 | 把 Tier P 放在代码仓库内（embedded）还是 vault 内（detached）的选择 | [记录存放在哪里](concepts/where-records-live.md) |
| 放置清单 | 写明项目 id、放置方式、各检查族等级的 Tier P 文件 `profile.yaml` | [记录存放在哪里](concepts/where-records-live.md) |
| 覆盖率门禁 | 关闭会话时把改动的代码与其所属规格对应起来，统计既没有所属规格、也没有 `doc_change` 声明的改动的检查 | [规格与收敛](concepts/specs-and-convergence.md) |
| 钩子 | 在会话开始、上下文压缩之前、编辑文件等特定时刻由应用自动执行的命令 | [交接与继续](guides/handoff-and-resume.md) |
| 规划包 | 把外部规划来源分为原文、依据（事实清单、对照表）、整理稿存放的文件夹 | [编写功能规格](guides/write-a-spec.md) |
| 核心 | 与工具无关的方法论本身。包含基础规则、建议卡片、角色、层与命名规则、技能、文档，适配器从这里生成 | [全局概览](concepts/overview.md) |
| 活动文件 | 记录进行中会话状态的、每台机器各自的文件（`.strata/local/active/`）。头部信息中的“下一步要做的事”来自这里 | [交接与继续](guides/handoff-and-resume.md) |
| 豁免（override） | 写明理由和期限、让 default 等级的失败暂时通过的记录。过期后失效 | [检查与等级](concepts/grades-and-checks.md) |
| 基础规则 | 所有项目都要遵守的八张 must 卡片（constitution）。向导不会关闭它们 | [卡片与基础规则](concepts/cards-and-constitution.md) |
| 技能 | 智能体遵循的流程。每一步都有要留下的证据，验证项为真才算完成 | [技能与工作流程](concepts/skills-and-flow.md) |
| 基线 | 引入时已经存在的问题列表。基线内的问题不受等级约束，只统计新问题 | [检查与等级](concepts/grades-and-checks.md) |
| 检查族 | 一起接受等级约束的一组规则。有 `layers`、`naming`、`rules`、`coverage`、`links`、`stages`、`boundaries` | [检查与等级](concepts/grades-and-checks.md) |
| 建议卡片 | 把一条规则写成主张、强度、适用条件、依据、反例、验证的文件 | [卡片与基础规则](concepts/cards-and-constitution.md) |
| 交接 | 关闭会话时留在 vault 中的记录。包含已完成的事、进行中的事及其卡住的原因、决策和注意事项 | [交接与继续](guides/handoff-and-resume.md) |
| 节点 | 供人阅读的目录中的主题单位。是把规格、决策、会话记录汇集到一个页面上的钥匙 | [文档格式](reference/document-format.md) |
| 决策笔记 | 从决策记录生成、放在 vault 的 `decisions/` 中供人阅读的副本。不手工修改 | [记录存放在哪里](concepts/where-records-live.md) |
| 决策记录 | 记载一项架构决策的文件。只用决策记录命令写入，要改变时用新决策替代或撤回 | [记录决策](guides/record-a-decision.md) |
| 角色 | 分工承担工作的单位。有 builder、worker、reviewer、supporter、operator、librarian 六个 | [技能与工作流程](concepts/skills-and-flow.md) |
| 目标规格 | 想要构建之物的目标、范围、附有证据的验收标准、约束和差异清单 | [规格与收敛](concepts/specs-and-convergence.md) |
| 配置文件（profile） | 按技术栈打包的卡片选择、层映射、检查器模板和约定。分为 active 和 draft | [配置文件列表](reference/profiles.md) |
| 偏离判定 | 规划与代码不一致时由人选择的四种判定：一致、文档过时、规划遗漏、实现缺陷 | [判定规划与实现的偏离](guides/judge-a-divergence.md) |
| 认领 | 开始一份订单之前，在订单文件里写下“现在由这台机器的这个会话在做”。避免其他会话重复做同一件事 | [教程：任务与实现](tour/common/07-task-and-build.md) |
| 入口技能 | 所有会话都从它开始的技能 `using-strata`。显示头部信息，并把工作交给负责的技能 | [技能与工作流程](concepts/skills-and-flow.md) |
| 上下文压缩（compaction） | 应用缩减长对话的操作。在此之前，钩子会把进度保存到文件 | [交接与继续](guides/handoff-and-resume.md) |
| 生成视图 | 索引、决策笔记、节点页面、搜索索引这类从原始记录生成的文档。不手工修改 | [记录存放在哪里](concepts/where-records-live.md) |
| 适配器 | 从核心生成、供特定应用读取的文件。Claude Code 插件、Codex 包、`AGENTS.md`·`CLAUDE.md` | [全局概览](concepts/overview.md) |
| 实现核对 | 规划文档末尾的一节及 `implementation` 块。逐项写明规划在代码中是如何实现的 | [规格与收敛](concepts/specs-and-convergence.md) |
| 收敛 | 目标规格与现状规格变得一致。这是 strata-kit 中“完成”的含义 | [规格与收敛](concepts/specs-and-convergence.md) |
| 条件卡片 | 当“是否使用 vault”之类的项目事实成立时，不经询问就以 must 启用的卡片 | [卡片与基础规则](concepts/cards-and-constitution.md) |
| 头部信息 | 会话开始时显示的几行。显示项目、must 卡片、下一步要做的事和最近一次交接 | [第一次会话](getting-started/03-first-session.md) |
| 现状规格 | 记录当前代码实际行为的知识文档（as-built）。每当代码变化时就地修改 | [规格与收敛](concepts/specs-and-convergence.md) |
| 向导 | 诊断项目、提议卡片，获得批准后生成指引文件的工具（`tools/wizard.py`） | [为第一个项目生成指引](getting-started/02-first-project.md) |
| 压力场景 | 每个技能都配备的测试。确认不带技能运行时智能体会跳过步骤，而带上技能时是否遵循流程 | [技能与工作流程](concepts/skills-and-flow.md) |
| 验收标准 | 工作完成时必须为真的条件。在目标规格中逐项连同证据一起写明 | [编写功能规格](guides/write-a-spec.md) |
| 运行环境 | Claude Code、Codex 这类运行智能体的应用 | [在其他应用中使用](guides/other-harnesses.md) |
| 知识库引擎 | 读写 vault 的命令行工具 `kb`，以及功能相同的 MCP 服务器。包含搜索、门禁、决策记录命令 | [全局概览](concepts/overview.md) |
| `covers` | 现状规格写明自己作为权威版本的代码表面（路径、符号、端点、表）的字段。一个表面只有一个所有者 | [规格与收敛](concepts/specs-and-convergence.md) |
| detached | 把 Tier P 放在 vault 中、不向代码仓库提交任何东西的放置方式 | [在团队仓库中独自使用](guides/use-in-a-team-repo-alone.md) |
| `doc_change: none` | 会话的一项声明：代码改了但形态没变，因此没有修改文档。必须写明理由 | [规格与收敛](concepts/specs-and-convergence.md) |
| embedded | 把 Tier P 放在代码仓库的 `.strata/` 中的默认放置方式 | [记录存放在哪里](concepts/where-records-live.md) |
| frontmatter | 文档最顶部的 YAML 区域。写明文档的类型和状态。与打开会话时显示的头部信息是两回事 | [文档格式](reference/document-format.md) |
| ledger | 多个会话依次追加的进度记录文件（台账）。关闭时指定下一个会话 | [交接与继续](guides/handoff-and-resume.md) |
| MCP | 应用调用外部工具的标准方式。知识库引擎也以 MCP 服务器的形式提供同样的功能 | [在其他应用中使用](guides/other-harnesses.md) |
| must · should · may | 卡片的强度。must 不可协商，should 可以附上理由关闭，may 是建议 | [卡片与基础规则](concepts/cards-and-constitution.md) |
| no-go | 覆盖率门禁的等级未解决、无法把会话以“完成”关闭的状态 | [规格与收敛](concepts/specs-and-convergence.md) |
| Tier L · P · V | 文件存放的三个位置。L 是每台机器各不相同的易失状态，P 是项目的指引，V 是 vault 中的历史和产出 | [记录存放在哪里](concepts/where-records-live.md) |
| vault | 积累会话记录、任务、知识文档和度量的普通 Markdown 文件夹。引擎通过 `STRATA_VAULT` 找到它 | [记录存放在哪里](concepts/where-records-live.md) |
