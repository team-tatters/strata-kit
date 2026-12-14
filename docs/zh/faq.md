---
title: 常见问题
status: ready   # draft | ready — 只有 ready 页面会公开
translated_from: 60b0d8bf393e
---

# 常见问题

这里汇集了想试用 strata-kit 的人和正在评估是否引入的人实际提出的问题。回答尽量简短，详细说明交给每个回答末尾链接的文档。陌生的词可以在[术语](glossary.md)中查找。

## 安装与环境

**没有 Claude Code 也能用吗？**
能。指引是 `AGENTS.md`、流程是 `SKILL.md` 这样的普通文件，知识库引擎既是命令行工具也是 MCP 服务器。对于 Codex，安装脚本会安装同样的技能（在有 `codex` 时；包由 `tools/gen_codex_bundle.py` 生成）。只有依赖钩子的部分（会话开始时显示的头部信息、上下文压缩前保存的进度快照）因应用而异。请看[在其他应用中使用](guides/other-harnesses.md)。

**安装会改动我的 Python 或 shell 配置吗？**
不会。安装插件不会触碰系统 Python、全局 pip、`PATH`、shell 配置文件和默认 Python 版本。工具包借用已有的 uv，在 `~/.strata/runtime/` 下建立自己专用的环境；没有合适的 Python 时，uv 会把它下载到自己的存储区。没有 uv 时什么都不安装，头部信息会提示你安装 uv，或用 `STRATA_PYTHON` 指定要使用的 Python。工具包的位置和 Python 只在会话中传给 Claude Code 运行的 Bash 命令，不会留在你的 shell 中。删除时，运行 `claude plugin uninstall strata-kit@strata-kit` 并删掉 `~/.strata/runtime` 文件夹即可。如果用安装脚本安装了 Codex 技能，也删掉 `~/.strata/codex`。详见[安装](getting-started/01-install.md)中的“会对电脑做哪些改动”。

**需要为每种语言安装不同的插件吗？**
不需要。插件只有一个，包含全部六种语言。指引和技能的语言在为项目生成指引时用向导的 `--locale` 选择，整台机器的默认值放在 `~/.strata/config.yaml` 的 `locale:` 中。只想改变一次会话时，使用环境变量 `STRATA_LOCALE`。当前会话的语言显示在头部信息第一行末尾，如 `· locale zh`。

**打开会话后看不到头部信息。**
先确认 `claude plugin list` 中有 `strata-kit@strata-kit`。如果是第一次会话，可能不显示头部信息，而是显示一行正在准备工具包 Python 环境的提示，这时头部信息从下一次会话开始显示。如果插件在却没有头部信息，或头部信息报错，大多是钩子没能得到运行工具包的 Python。头部信息说找不到 uv 时就安装 uv；如果自己指定了 `STRATA_PYTHON`，请确认那个 Python 是 3.11 或更高版本，并且具备工具包的依赖（PyYAML、numpy、mcp）。运行失败的头部信息末尾会带上 `run: sh <plugin>/hooks/run.sh sync, or set STRATA_PYTHON`，而 `sh <plugin>/hooks/run.sh where` 会显示当前使用的是哪个引擎、哪个 Python。使用开发用克隆的人还要确认 `STRATA_KIT` 是否指向克隆的位置。[安装](getting-started/01-install.md)的“确认是否完成”一节里有按症状排查的表。

**vault 一定要是 git 仓库吗？**
不是必须，但推荐这样做。交接和决策笔记写在 vault 中，而把这些记录传到另一台机器或下一次会话的通道，就是 vault 的 git 同步。即使不是 git 仓库，记录也会写入，但关闭会话时会出现跳过同步的警告。

**搜索需要 GPU 或嵌入模型吗？**
不需要。知识库中没有嵌入时，搜索会用按词语是否出现在文档中来查找的全文搜索（FTS）。要使用混合了语义搜索的混合搜索，用 `uv sync --extra embed` 安装可选依赖（插件的 MCP 服务器用 `STRATA_KB_EMBED=1` 打开），再用 `"$STRATA_PYTHON" "$STRATA_KIT/kb" embed` 预先计算文档的嵌入。没有嵌入时只使用全文搜索，每条搜索结果都会注明是用哪种方式找到的。

## 引入

**能在团队还没使用的仓库里自己试用吗？**
能。使用 detached 放置方式（把记录存放的位置选在 vault 而不是代码仓库）时，指引和记录都在 vault 中，不会向团队仓库提交任何东西。请看[在团队仓库中独自使用](guides/use-in-a-team-repo-alone.md)。

**放进老项目里，不会警告满天飞吗？**
正因如此，所有检查都从只提醒的 advisory 等级开始，引入当天已经存在的问题放进基线。只统计基线以外的新问题，看过数字后再把等级一级一级提升。请看[检查与等级](concepts/grades-and-checks.md)和[提升等级](guides/promote-a-grade.md)。

**没有适合我技术栈的配置文件。**
可以从只用通用指引的 `core.generic` 开始。在真实项目中验证过的 active 配置文件有五个（`core.generic`、`frontend.next-web`、`backend.kotlin-spring-cqrs`、`frontend.swiftui`、`cli.go`），其余三个是有文档和规则、但检查器尚未在项目中验证的 draft。Python 没有配置文件，只有[约定提案](reference/conventions/python.md)。

**must 卡片不适合我们的项目，可以关掉吗？**
基础规则和条件 must 卡片不能关闭。采纳型 must 卡片可以在引入时附上理由拒绝，should 卡片可以附上理由关闭。“不适合”的意见会作为卡片的反例候选记录下来，成为日后修改卡片的依据。请看[卡片与基础规则](concepts/cards-and-constitution.md)。

## 规格与检查

**每次改动都要写规格吗？**
不用。改了某个规格所拥有的代码但行为没有变（比如纯重构），在会话记录里写上 `doc_change: none` 和理由即可。行为变了的时候，就地修改规格。请看[规格与收敛](concepts/specs-and-convergence.md)。

**需要新装层检查器吗？**
不需要。工具包用 `kb enforce run` 包装已在使用的检查器（ArchUnit、dependency-cruiser、depguard、lint），为其加上等级，并在每次运行时留下记录。检查器本身不做改动。请看[包装已有检查器](guides/wrap-an-existing-checker.md)。

**规划和代码不一致时，智能体会自己去改吗？**
不会。哪一边错了由人来判定。智能体收集证据、留下判定请求，再按人选定的判定去做下一步。请看[判定规划与实现的偏离](guides/judge-a-divergence.md)。

## 与其他工具的比较

**和从规格生成代码的工具有什么不同？**
从规格重新生成代码的方式，可以假设规格与代码始终一致。strata-kit 的做法是在已有代码库中，就地改写记录当前代码行为的规格，因此不做这种假设。取而代之的是，关闭会话时由覆盖率门禁把改动的代码与负责它的规格对应起来，找出既没有负责的规格、也没有“文档无需修改”声明的改动并报告。

**和在仓库里安装智能体指引的其他技能合集有什么不同？**
那类工具通常为所有贡献者把指引放在仓库根目录。strata-kit 在别人也会提交的仓库里，默认做法恰恰相反：在团队采用之前，指引、钩子和记录都放在仓库之外，仓库里只留 CI 运行的检查和 `.strata/profile.yaml`。

**有依据表明这种方法更好吗？**
目前只有一个人在几个项目中得到的依据。每个技能都有压力场景（检验没有技能时智能体会跳过步骤、有技能时是否照做的测试），但没有度量表明它比其他工作方式更高效。
