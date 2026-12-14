---
title: 在其他应用中使用
status: ready   # draft | ready — 只有 ready 页面会公开
translated_from: e0c3c0aaaf84
---

# 在其他应用中使用

## 摘要

本文面向想在 Claude Code 以外的智能体应用（Codex，或其他读取 `AGENTS.md` 的应用）中使用 strata-kit 的人。读完后，你能在该应用中接入技能和引擎，并用手动操作或 git 钩子、CI 代替钩子原本做的事。

strata-kit 通过四个部分接入智能体应用：**指引**（`AGENTS.md`）、**技能**（`SKILL.md`）、读写 vault 的**引擎**（命令行工具和 MCP 服务器 — 应用调用外部工具的标准方式），以及在应用的特定时刻自动运行的**钩子**。前三者是普通的文件和命令，只要应用能读取或执行它们，在哪里都能工作。只有钩子因应用而异，目前工具包安装钩子的地方只有 Claude Code。在没有钩子的应用里，手动调出会话开始时的头部信息，把确定性的检查移到 git 钩子和 CI。

| 部分 | Claude Code | Codex | 读取 `AGENTS.md` 的其他应用 |
|---|---|---|---|
| 指引 | `AGENTS.md` + `CLAUDE.md`（由向导生成） | `AGENTS.md` + 一节 Codex 专用内容 | `AGENTS.md` |
| 技能 | 由插件注册 | 安装到 `.codex/skills/`，用 `$<技能>` 调用 | 让它直接读取 `SKILL.md` 文件 |
| 引擎 | 插件注册 MCP 服务器，命令行 | 命令行；应用支持 MCP 时直接注册服务器 | 命令行；应用支持 MCP 时直接注册服务器 |
| 钩子 | 会话开始头部信息、压缩前快照 | 无 — git 钩子和 CI | 无 — git 钩子和 CI |

## 准备

- 完成[安装](../getting-started/01-install.md)的机器，以及用向导生成了指引的项目（[为第一个项目生成指引](../getting-started/02-first-project.md)）。
- 确认要用的应用是否读取仓库根目录的 `AGENTS.md`、是否能注册 MCP 服务器。这一点请查阅该应用的文档。

本页的套件命令写作 `"$STRATA_PYTHON" "$STRATA_KIT/…"`。在 Claude Code 会话中，插件会设置这两个值；在会话之外，`sh <plugin>/hooks/run.sh where` 会显示它们（[安装](../getting-started/01-install.md)）。

## 步骤

### Codex

1. **生成并安装技能包。** 如果 `codex` 在 PATH 中，安装脚本会替你完成这一步。

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/gen_codex_bundle.py" --locale zh --out ~/.strata/codex/strata-kit
   mkdir -p ~/.codex/skills
   cp -R ~/.strata/codex/strata-kit/.codex/skills/. ~/.codex/skills/
   ```

   如果只想把技能放在一个项目里，就复制到该项目的 `.codex/skills/`。

2. **在指引中加入 Codex 一节。** 把 `~/.strata/codex/strata-kit/AGENTS.snippet.md` 的内容追加到项目根目录 `AGENTS.md` 的末尾。这一节告诉智能体：用 `$using-strata`、`$strata.spec` 这样的名称调用技能，每个线程都以 `$using-strata` 开始，不依赖钩子，检查器在 CI 和 git pre-commit 中运行。向导重新生成 `AGENTS.md` 时，要把这一节重新加上。

3. **以 `$using-strata` 开始线程。** 因为没有头部信息钩子，入口技能会直接读取项目清单、注册表和最近一次交接，生成头部信息。

### 读取 `AGENTS.md` 的其他应用

1. **指引直接使用。** 向导生成的 `AGENTS.md` 就是契约，must 卡片摘要、文件位置和入口技能名称都在里面。
2. **用文件指向技能。** 如果应用没有技能功能，就在会话开始时让它读取并遵循 `$STRATA_KIT/skills/using-strata/SKILL.md`。入口技能会告诉它适合当前工作的下一个技能（`$STRATA_KIT/skills/<技能>/SKILL.md`）。韩语正文在各技能的 `i18n/ko.md` 中。
3. **接入引擎。** 如果应用支持 MCP，就把向导生成的 `.strata/kit/runtime/mcp.json` 中的服务器定义移到应用的 MCP 设置里。服务器是通过标准输入输出运行的 `knowledge-base`，以环境变量形式接收 `STRATA_KIT` 和 `STRATA_VAULT`。

   ```json
   {"mcpServers": {"knowledge-base": {"type": "stdio", "command": "uv",
     "args": ["run", "--directory", "~/workspace/strata-kit", "strata-kb-mcp"],
     "env": {"STRATA_KIT": "~/workspace/strata-kit", "STRATA_VAULT": "~/workspace/vault"}}}}
   ```

   实际的 `mcp.json` 里是这台机器的绝对路径。即使没有 MCP，命令行（`"$STRATA_PYTHON" "$STRATA_KIT/kb" search …`、`decision add`、`handoff` 等）在任何能执行 shell 的应用中都一样。

### 没有钩子时的替代办法

Claude Code 插件安装的钩子有两个：会话开始时显示头部信息的钩子，以及在应用压缩长对话（上下文压缩）之前把进度状态写入 `.strata/local/` 的钩子（[交接与继续](handoff-and-resume.md)）。在其他应用中这样替代：

- **头部信息**：会话开始时自己调出，或让智能体执行。头部信息是让智能体一开始就知道在这个项目里要遵守什么、从哪里接着做的几行内容。下面是还没有交接的新项目的样子，项目与配置文件（profile）、启用的 must 卡片、下一步行动、要继续的交接位置各占一行。

  ```sh
  "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" header <project>
  ```

  ```text
  strata · project shop-api · profile core.generic · domain personal · locale zh
  must cards (12): rec.process.confirm-before-state-change, …
  …
  next action: (no active task file — read-only, or a state-changing session that has not written one)
  …
  resume: no handoff at …/projects/shop-api/sessions/latest.md and no active file — …
  …
  ```

- **压缩前快照**：没有可替代的钩子。“进度状态始终放在文件（活动文件和交接）里”这条规则填补了这个空缺。对话变长时，在工作边界处[交接](handoff-and-resume.md)并打开新会话。
- **层·命名检查**：Claude Code 插件也不会为这类检查安装钩子（`kb check-layer`·`kb validate-naming` 是需要时自己注册的钩子）。检查的权威版本是在 CI 中运行的各语言检查器。在其他应用中，用 `kb enforce run` 包装同一个检查器，在 git pre-commit 钩子和 CI 步骤中运行。例如，要在提交前运行 Next.js 配置文件的 dependency-cruiser 检查，就在 `.git/hooks/pre-commit` 中这样写：

  ```sh
  #!/bin/sh
  exec "$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family layers -- pnpm run depcruise:layers
  ```

  如果 CI 中没有 `STRATA_VAULT`，`kb enforce run` 会按等级给出退出码，但不留下记录（`STRATA_VAULT 없음, 기록 안 함`）。需要记录的话，在本地钩子一侧运行的结果会累积到 vault 中。包装方法见[包装已有检查器](wrap-an-existing-checker.md)。
- **会话结束**：即使没有钩子，只要说“交接”，`strata.handoff` 技能就会运行同样的检查并写出交接。

## 确认完成

- 在新会话中，智能体的第一个回答以头部信息（项目、配置文件、must 卡片、下一步行动）开头。
- 说“交接”后，vault 的 `sessions/` 下会生成交接。
- 如果接入了 MCP，应用中能看到 `knowledge-base` 服务器的 `search_docs` 等工具。
- 如果装了 git 钩子，提交后 vault 的 `measurements/violations.yaml` 中会多出一行运行记录。

## 接下来读什么

- [全局概览](../concepts/overview.md) — 核心、适配器、工具三层
- [技能与工作流程](../concepts/skills-and-flow.md) — 入口技能如何把工作交给其他技能
- [检查与等级](../concepts/grades-and-checks.md) — 移到 git 钩子和 CI 的检查获得的等级
