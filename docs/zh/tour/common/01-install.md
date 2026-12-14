---
title: "1. 安装"
sidebar: { order: 1 }
status: ready   # draft | ready — 只有 ready 页面会公开
translated_from: 462e6ea4e161
---

# 1. 安装

## 本课要做的事

这是教程的第一课，目标是让第一次使用 strata-kit 的人完成跟随教程所需的准备。学完本课，你的机器上会多出三样东西：

- **Claude Code 的 strata-kit 插件**——每次打开会话时加载工具包的连接。工具包的工具和引擎也一并装在里面
- **vault**（`~/workspace/vault`）——积累会话记录和文档的 Markdown 文件夹
- **工具包克隆**（`~/workspace/strata-kit`）——为了让你看清发生了什么，教程会在终端中直接运行工具包的命令，所以要下载一份工具包仓库

插件用两行命令安装，vault 和工具包克隆用一行安装脚本建立。需要准备 Claude Code、git 和 [uv](https://docs.astral.sh/uv/)。

## 动手试试

先安装插件。第一条命令把 strata-kit 的公开仓库添加为获取插件的市场，第二条命令从这个市场安装插件。

```sh
$ claude plugin marketplace add team-tatters/strata-kit
$ claude plugin install strata-kit@strata-kit
```

接着下载并运行安装脚本，建立 vault 和工具包克隆。`--project shop-docs` 会在 vault 中一并建好教程示例项目 `shop-docs` 的位置，`--dev` 会克隆工具包并在其中建立 Python 环境。插件刚刚已经装好，所以用 `--no-plugin` 让脚本不再重复安装插件。`--write-rc` 会把所需的环境变量追加到 shell 配置文件中。只有给出这个选项时 shell 配置才会改变。

```sh
$ curl -fsSL https://raw.githubusercontent.com/team-tatters/strata-kit/main/install.sh | sh -s -- --project shop-docs --dev --no-plugin --write-rc
```

如果想不用脚本、手动完成，请按照[安装](../../getting-started/01-install.md)中的“面向贡献者的手动安装”操作，结果是一样的。

接下来确定这台机器的**别名**。安装脚本建立 vault 时，已经根据机器名起了一个别名，登记在 vault 的 `env-config.yaml` 中。读出这个别名，以 `STRATA_ENV` 追加到 shell 配置中。会话记录和订单认领会用这个别名记下是哪台机器写的。打开一个已设置好 `STRATA_VAULT` 的新终端，然后运行。

```sh
$ grep -A1 '^environments:' "$STRATA_VAULT/env-config.yaml"
environments:
  <machine>:
$ echo 'export STRATA_ENV=<machine>' >> ~/.zshrc   # 把 <machine> 换成上面显示的别名。bash 的话用 ~/.bashrc
```

最后，在任意文件夹中重新打开 Claude Code，阅读会话开头的头部信息。

## 看到这些就对了

两条插件命令会告诉你市场已添加、插件已安装。安装脚本会在每一步原样显示自己执行的命令，所以你可以在屏幕上直接确认什么东西建在了哪里。第一次运行时大致是这样的流程。

```text
==> 1. requirements
  uv 0.11.8 (<hash> <date> aarch64-apple-darwin): ok

==> 2. Claude Code plugin
  developer mode → kit clone at ~/workspace/strata-kit
  $ git clone --quiet --branch main https://github.com/team-tatters/strata-kit.git ~/workspace/strata-kit
  $ uv sync --quiet --directory ~/workspace/strata-kit
  plugin skipped (--no-plugin)

==> 3. the kit's Python environment
  the clone's .venv: ~/workspace/strata-kit/.venv

==> 4. vault → ~/workspace/vault
  $ ~/workspace/strata-kit/.venv/bin/python ~/workspace/strata-kit/kb vault-init ~/workspace/vault --project shop-docs
created  .gitignore
created  _meta/taxonomy.yaml
created  env-config.yaml
created  _index/projects.md
created  projects/
created  projects/shop-docs/overview.md
created  projects/shop-docs/_meta/taxonomy.yaml
created  projects/shop-docs/_meta/toc.yaml
created  projects/shop-docs/knowledge-base/domain/_index.md
created  projects/shop-docs/knowledge-base/architecture/_index.md
created  projects/shop-docs/knowledge-base/guides/_index.md
created  projects/shop-docs/knowledge-base/references/_index.md
created  projects/shop-docs/knowledge-base/_index.md
created  projects/shop-docs/sessions/
created  projects/shop-docs/tasks/

vault: ~/workspace/vault
next: export STRATA_VAULT=~/workspace/vault — and `git init` there if you want history and sync

==> 5. Codex skills
  skipped: codex is not on PATH

==> 6. environment
  appending to ~/.zshrc

==> done
  next: open a new Claude Code session in your project — the strata header appears at the top
  (the very first session may say the kit's Python environment is being prepared; the next one shows the header).
  then ask the agent: "set up strata guidance for this project".
  uninstall: claude plugin uninstall strata-kit@strata-kit, then rm -rf ~/.strata/runtime (and ~/.strata/codex if this script installed the Codex skills)
```

如果机器上装有 `codex`，第 5 步也会一并安装 Codex 技能。shell 配置中会追加这两行。

```sh
# strata-kit
export STRATA_KIT="~/workspace/strata-kit"
export STRATA_VAULT="~/workspace/vault"
```

值得留意的是 vault 步骤中的 `projects/shop-docs/…` 几行，表示示例项目的位置已经建好。

新会话开头会出现以 `strata` 开头的一行。如果新终端中设置了 `STRATA_KIT`，钩子会使用工具包克隆及其中的 Python 环境，所以会直接显示头部信息。如果没有克隆、只安装了插件，工具包会在第一次打开的会话中建立自己的 Python 环境。15 秒内准备好时（实测约 7 秒），这次会话就直接显示头部信息；超过时会显示下面这一行而不是头部信息。准备工作在后台继续，头部信息从下一次会话开始显示。

```text
strata: preparing the kit's Python environment (first run) in ~/.strata/runtime/<id> with uv — the header appears in the next session (log: ~/.strata/runtime/<id>.log)
```

因为这是还没有生成指引的文件夹，头部信息会说这个文件夹没有 strata 设置，请先运行向导。末尾的 `locale en` 是会话的语言，在第 3 课生成指引时选择。看到这一行，就说明插件的会话开始钩子找到并运行了工具包。

```text
strata: no .strata/profile.yaml here → run strata.init-wizard first · locale en
```

最后确认追加到 shell 配置中的变量是否真的生效。打开一个新终端，如果显示出工具包克隆和 vault 两个路径，并且别名显示为 `registered`，安装就完成了。

```sh
$ echo $STRATA_KIT $STRATA_VAULT
~/workspace/strata-kit ~/workspace/vault
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" machine show
machine: <machine> (registered) — records and pending items carry this alias
  fingerprint here: <hash> · registry: ~/workspace/vault/env-config.yaml
```

## 发生了什么

- **插件**向 Claude Code 注册五样东西：会话打开时显示当前状态的头部信息钩子、在对话被压缩之前把进度保存到文件的钩子、16 个技能、6 个角色智能体，以及知识库 MCP 服务器。插件只有一个，包含全部六种语言，所以指引和技能的语言在第 3 课生成指引时选择。教程中的输出是用韩语（`--locale ko`）录制的。选择其他语言时只是措辞不同。
- **你的 Python 保持原样。** 工具包借用已有的 uv，在 `~/.strata/runtime/` 下建立自己专用的环境。系统 Python、全局 pip、`PATH`、默认 Python 版本都不会改变；没有合适的 Python 时，uv 会把它下载到自己的存储区。打开会话时，插件只把 `STRATA_KIT` 和 `STRATA_PYTHON` 传给该会话中 Claude Code 运行的 Bash 命令，不会向 shell 配置写入任何东西。删除方法见[安装](../../getting-started/01-install.md)中的“会对电脑做哪些改动”。
- **vault** 是一个普通的 Markdown 文件夹。会话记录、任务、决策、知识文档都积累在这里。它与代码仓库分开存放，所以即使搬移仓库或更换智能体，记录也原样保留。
- **工具包克隆**里有方法论（写着规则的卡片、智能体遵循的流程即技能、分担工作的角色）、为项目生成指引的向导，以及读写 vault 的知识库引擎。它和插件里的是同一个工具包，教程用它直接运行命令给你看。工具包不会被复制到你的项目里。项目拥有的只是工具包为它生成的指引文件（第 3 课）。
- **`--write-rc`** 把 `STRATA_KIT`、`STRATA_VAULT` 追加到了 shell 配置中。引擎不会去猜 vault 的位置，没有 `STRATA_VAULT` 就既读不了也写不了记录。设置了 `STRATA_KIT` 时，插件的钩子也会使用这个克隆，而不是插件里的引擎。
- **`STRATA_ENV`** 是你自己追加的机器别名。安装脚本只把别名登记到 vault，不会写进 shell 配置。没有别名时，头部信息会显示 `machine: (none) — WARN no machine alias`，订单认领会把机器记为 `unknown`。
- **教程中的命令**把克隆的 Python 写作 `"$STRATA_KIT/.venv/bin/python"`。不用克隆、只用插件的人，在同一位置写 `"$STRATA_PYTHON"`。在 Claude Code 会话中由插件设置它，在会话之外由 `sh <plugin>/hooks/run.sh where` 显示它的值。

初次见到的词在[术语](../../glossary.md)中各有一行解释。

## 遇到问题时

| 看到的内容 | 该做什么 |
|---|---|
| 头部信息说找不到 uv | [安装 uv](https://docs.astral.sh/uv/getting-started/installation/)，然后打开新会话 |
| 下一次会话仍说正在准备环境 | 打开那一行中写明的日志文件，看看 uv 为什么停下 |
| 头部信息以 `wizard header failed` 说运行失败 | 按那一行的建议，用 `sh <plugin>/hooks/run.sh sync` 重新建立环境，或指定 `STRATA_PYTHON`。用的是哪个 Python，`sh <plugin>/hooks/run.sh where` 会显示 |
| 打开会话也没有头部信息 | 确认 `claude plugin list` 中有 `strata-kit@strata-kit` |
| 安装脚本因缺少 uv 或 git 而停止 | 安装缺少的东西，然后重新运行同一条命令。已经完成的步骤会被跳过 |
| 安装脚本因工具包位置上有一个不是 git 克隆的文件夹而停止 | 用 `--dir` 另选位置 |
| `machine show` 显示 `(none) — WARN no machine alias` | 没有追加 `STRATA_ENV`，或者没有打开新终端。重新做一遍上面的别名步骤 |

安装脚本可以放心地重复运行。已有的文件不会被删除或覆盖。在第 3 课为项目生成指引之后，随时可以用 `"$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/doctor.py" <项目文件夹>` 检查 strata 在该项目中是否正常运行。

## 下一课

[2. 浏览 vault](02-vault.md)——打开刚建好的 vault，看看哪个文件夹积累哪类记录。
