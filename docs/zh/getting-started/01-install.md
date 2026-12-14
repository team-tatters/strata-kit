---
title: 安装
status: ready   # draft | ready — 只有 ready 页面会公开
translated_from: 62ef9af06303
---

# 安装

## 摘要

strata-kit 以 Claude Code 插件的形式安装。两行命令即可完成；打开新会话，若开头出现以 `strata` 开头的头部信息，就说明安装好了。插件不会改动你的 Python 或 shell 配置。工具包使用的环境只建在主目录下的 `~/.strata/runtime/` 一处，删除时也只需删掉这个文件夹和插件。存放记录的 [vault](../glossary.md) 和 Codex 用的技能用安装脚本添加。从下一章开始需要 vault，所以要跟着那些章节做的人，也用安装脚本把 vault 建好。安装完成后，接下来是[为第一个项目生成指引](02-first-project.md)。

## 准备

- Claude Code。在其他应用中使用的方法见[在其他应用中使用](../guides/other-harnesses.md)
- [uv](https://docs.astral.sh/uv/) — 工具包建立自己的 Python 环境时借用它。没有它插件也能安装，头部信息会告诉你该怎么做（见下文“会对电脑做哪些改动”）

## 步骤

1. 在 Claude Code 中添加 strata-kit 市场。市场是下载插件的地方，strata-kit 的公开仓库就是这个市场。

   ```sh
   claude plugin marketplace add team-tatters/strata-kit
   ```

2. 安装插件。

   ```sh
   claude plugin install strata-kit@strata-kit
   ```

   插件会注册：会话开始时显示头部信息的钩子、在上下文压缩前保存进度的钩子、16 个技能、六个角色智能体，以及知识库 MCP 服务器。工具包的工具和引擎也都装在插件里，无需另行下载。

3. 打开新会话并阅读头部信息。在任意文件夹中重新启动 Claude Code，会话开头会出现以 `strata` 开头的一行。在第一次打开的会话中，工具包会建立自己的 Python 环境。如果 15 秒内准备好（通常几秒即可），这次会话就会直接显示头部信息。如果是还没有生成指引的文件夹，头部信息如下。

   ```text
   strata: no .strata/profile.yaml here → run strata.init-wizard first · locale en
   ```

   意思是这个文件夹没有 strata 设置，请先运行向导（`strata.init-wizard`）；末尾的 `locale en` 是阅读指引和技能所用的语言（见下文“选择语言”）。如果环境准备超过 15 秒，就会显示下面这一行而不是头部信息，准备工作在后台继续进行。头部信息从下一次会话开始显示。

   ```text
   strata: preparing the kit's Python environment (first run) in ~/.strata/runtime/<id> with uv — the header appears in the next session (log: ~/.strata/runtime/<id>.log)
   ```

   如果没有 uv，就什么都不安装，而是显示一行提示：安装 uv，或用 `STRATA_PYTHON` 指定要使用的 Python。

   ```text
   strata: the kit needs Python 3.11+ and uv is not installed — install uv (https://docs.astral.sh/uv/getting-started/installation/) and open a new session; or set STRATA_PYTHON to a Python 3.11+ that has PyYAML, numpy and mcp
   ```

更新工具包时，运行 `claude plugin marketplace update strata-kit` 和 `claude plugin update strata-kit@strata-kit`。

### 会对电脑做哪些改动

这次安装的原则是：不动你已经在用的 Python 和 uv。

- 不触碰系统 Python、全局 pip、`PATH`、shell 配置文件（如 `~/.zshrc`）以及默认 Python 版本。
- 插件本身位于 Claude Code 的插件缓存（`~/.claude/plugins/cache/strata-kit/`）中，安装、更新和卸载都由 Claude Code 负责。工具包的引擎也在其中。
- 工具包借用已经安装的 `uv`，在 `~/.strata/runtime/<id>/` 建立自己专用的环境，并把建立过程记录在 `~/.strata/runtime/<id>.log`。`<id>` 由工具包的依赖列表得出，所以更新后依赖变化时会生成新的文件夹。工具包的工具和钩子只在这个环境中运行。
- 如果没有合适版本的 Python，uv 会把一个下载到它自己的存储区（`~/.local/share/uv/python`）。这个 Python 不会被注册为你的默认 `python`。
- 打开会话时，插件只把 `STRATA_KIT`（工具包引擎的位置）和 `STRATA_PYTHON`（工具包环境的 Python）传给该会话中 Claude Code 运行的 Bash 命令。因此智能体可以直接运行技能中写的工具包命令，而你的终端和 shell 配置中不会多出任何东西。如果你已经设置了这两个值，就照原样使用。
- 没有 uv 时什么都不安装。头部信息会告诉你如何安装 uv，或如何用 `STRATA_PYTHON` 环境变量指向你自己选的 Python。那个 Python 必须是 3.11 或更高版本，并装有 PyYAML、numpy 和 mcp。

工具包使用哪个引擎、哪个 Python，由插件文件夹中的运行脚本告诉你。下面的 `<plugin>` 是插件缓存中的插件文件夹（`~/.claude/plugins/cache/strata-kit/strata-kit/<版本>/`）；在 Claude Code 会话中，`"$STRATA_KIT"` 指向同一位置（不使用开发用克隆时）。

```sh
sh <plugin>/hooks/run.sh where   # 引擎位置、Python，以及该 Python 从何而来
sh <plugin>/hooks/run.sh sync    # 现在就建立工具包环境（不必等到下一次会话）
```

要全部删除，就卸载插件并删掉工具包的环境文件夹。

```sh
claude plugin uninstall strata-kit@strata-kit
rm -rf ~/.strata/runtime
```

如果用安装脚本安装了 Codex 技能，也一并运行 `rm -rf ~/.strata/codex`，并删除复制到 `~/.codex/skills` 中的工具包技能文件夹（名称以 `strata.` 开头的文件夹和 `using-strata`）。如果连市场也要删除，再加上 `claude plugin marketplace remove strata-kit`。uv 下载的 Python 属于 uv，用 `uv python uninstall` 另行管理。你的 vault 以及项目中生成的指引文件是你的记录，这些命令不会删除它们。

### 直接运行工具包命令时

文档中的工具包命令写作 `"$STRATA_PYTHON" "$STRATA_KIT/kb" …` 这样的形式。在 Claude Code 会话中，插件会设置这两个值，所以交给智能体就能直接运行。要在会话之外的终端中直接运行，就把 `sh <plugin>/hooks/run.sh where` 显示的引擎位置和 Python 分别设为 `STRATA_KIT` 和 `STRATA_PYTHON`。使用开发用克隆的人也可以不用 `STRATA_PYTHON`，而用克隆中的 `"$STRATA_KIT/.venv/bin/python"`。

### 选择语言

插件只有一个，包含全部六种语言（`en` `ko` `ja` `zh` `es` `fr`）。指引和技能用哪种语言，不是在安装时决定，而是通过设置选择（只有用安装脚本装入的 Codex 技能，会在安装时由脚本的 `--locale` 决定语言）。为项目生成指引时给向导加上 `--locale zh` 这样的语言参数，或者交给智能体时说一句“用中文”即可。整台机器的默认值以 `locale: zh` 这样的形式放在用户设置文件 `~/.strata/config.yaml` 中。

会话使用的语言显示在头部信息第一行末尾，如 `· locale zh`。决定顺序如下：有环境变量 `STRATA_LOCALE` 时用它；没有时用为该项目生成指引时给向导的 `--locale`；再没有就用 `~/.strata/config.yaml` 的 `locale:`；都没有则为 `en`。

### 可选设置：安装脚本

插件之外需要的东西由安装脚本 `install.sh` 负责。一开始可以没有，需要时再添加。脚本也会一并完成上面两条命令所做的插件安装（已安装时则更新）并建立工具包环境，所以也可以不用那两条命令，直接用这一个脚本开始。

- **创建 vault。** vault 是积累交接、任务、知识文档和度量记录的普通 Markdown 文件夹。下一次会话和其他机器都会读取这个文件夹来继续工作，因此建议把它作为 git 仓库。引擎不会猜测 vault 的位置，所以 `STRATA_VAULT` 环境变量必须指向 vault。插件的知识库 MCP 服务器也要有这个值才能读取 vault。插件不会代为设置 `STRATA_VAULT`，请自己写进 shell 配置，或给脚本加上 `--write-rc`。
- **Codex 技能。** 如果有 `codex`，就把同样的技能也安装到 Codex（[在其他应用中使用](../guides/other-harnesses.md)）。
- **开发用克隆。** 为想修改工具包、或想在终端中直接运行文档中命令的人，下载一份工具包仓库（`--dev`）。

一行运行命令写在仓库的 README 中。常用选项如下。

| 选项 | 作用 |
|---|---|
| `--project 名称` | 同时在 vault 中创建一个项目位置 |
| `--detached` | 把该项目的设置放在 vault 而不是代码仓库中（与 `--project` 一起使用） |
| `--dev` | 把工具包克隆到 `~/workspace/strata-kit`（用 `--dir` 更改），并安装从这个克隆生成的插件 |
| `--no-plugin` | 跳过插件安装 |
| `--write-rc` | 把所需的环境变量追加到 shell 配置文件（zsh 是 `~/.zshrc`，bash 是 `~/.bashrc`，其他是 `~/.profile`）中。只有给出这个选项时才会改动 shell 配置 |
| `--dry-run` | 不执行，只显示命令 |

脚本会显示所执行的每一条命令，已有的文件不会被删除或覆盖。全部选项用 `--help` 查看。

### 面向贡献者的手动安装

修改工具包本身的人，不用市场，而是从克隆生成插件来使用。设置了 `STRATA_KIT` 时，钩子和 MCP 服务器会使用那个克隆，而不是插件里的引擎。安装脚本的 `--dev` 会代为完成下面的步骤，这里写的是手动完成同样工作的顺序。

1. 获取工具包并建立 Python 环境。有克隆时，Claude Code 会话会把这个环境的 Python（`"$STRATA_KIT/.venv/bin/python"`）作为 `STRATA_PYTHON` 传入；在会话之外，则像下面的步骤一样直接用这个路径调用。系统自带的 `python3` 常常没有工具包需要的 PyYAML，用它运行会因为找不到 `yaml` 模块而中止。

   ```sh
   git clone https://github.com/team-tatters/strata-kit.git ~/workspace/strata-kit
   export STRATA_KIT=~/workspace/strata-kit
   cd "$STRATA_KIT" && uv sync
   ```

2. 创建 vault。这条命令会列出新建的文件，以及因已存在而保持不变的文件。如果不想向团队仓库提交任何东西，再加上 `--detached`（[在团队仓库中独自使用](../guides/use-in-a-team-repo-alone.md)）。

   ```sh
   "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" vault-init ~/workspace/vault --project my-app
   export STRATA_VAULT=~/workspace/vault
   ```

3. 从克隆生成并安装插件。如果已经装有从市场获取的插件，先卸载它。

   ```sh
   "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/gen_claude_plugin.py"
   claude plugin marketplace add "$STRATA_KIT/dist/claude"
   claude plugin install strata-kit@strata-kit
   ```

4. 把 `STRATA_KIT` 和 `STRATA_VAULT` 写入 shell 配置文件。Claude Code 启动的钩子和 MCP 服务器也要读取这些值，所以如果用 zsh，最好写在非交互式 shell 也会读取的 `~/.zshenv` 中。安装脚本的 `--write-rc` 写入的是 `~/.zshrc`，所以开发用途时要手动移到 `~/.zshenv`。

## 确认是否完成

新会话开头出现以 `strata` 开头的头部信息，说明插件的会话开始钩子已经运行了工具包。在还没有生成指引的文件夹中，会提示先运行向导；在已生成指引的项目中，同一位置会显示项目、must 卡片和下一步要做的事。无论哪种情况，第一行末尾都会带上会话的语言（如 `· locale en`）。

看到下面这些，就说明有地方需要修正。

| 看到的内容 | 该做的事 |
|---|---|
| 头部信息说找不到 uv | [安装 uv](https://docs.astral.sh/uv/getting-started/installation/)，然后打开新会话。如果不想用 uv，就把 `STRATA_PYTHON` 指定为装有 PyYAML、numpy 和 mcp 的 Python 3.11 或更高版本 |
| 头部信息说正在准备环境 | 第一次出现是正常的。稍后打开新会话。如果下一次会话仍然如此，查看那一行中写明的日志文件，或用 `sh <plugin>/hooks/run.sh sync` 现在就建立环境，看看是什么卡住了 |
| 头部信息以 `wizard header failed` 说运行失败 | 那一行末尾写着所用的 Python、该 Python 从何而来，以及 `run: sh <plugin>/hooks/run.sh sync, or set STRATA_PYTHON`。如果是工具包环境，就用 `sync` 重新建立。如果自己指定了 `STRATA_PYTHON`，多数情况是那个 Python 缺少工具包的依赖，取消这个指定、让工具包使用自己的环境即可 |
| 不清楚用的是哪个 Python | `sh <plugin>/hooks/run.sh where` 会用一行显示引擎位置、Python，以及该 Python 从何而来 |
| 什么都没有显示 | 确认 `claude plugin list` 中有 `strata-kit@strata-kit` |

## 接下来读什么

- [为第一个项目生成指引](02-first-project.md) — 对项目运行向导，生成指引文件。
- 如果对本文中的词语感到陌生，请查看[术语](../glossary.md)。
