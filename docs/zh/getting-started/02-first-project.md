---
title: 为第一个项目生成指引
status: ready   # draft | ready — 只有 ready 页面会公开
translated_from: bd3916ca9d70
---

# 为第一个项目生成指引

## 摘要

本文面向完成了[安装](01-install.md)、准备第一次把 strata-kit 用在自己项目上的人。全部做完后，项目里会出现智能体读取的指引文件，你也会了解每个文件的作用。

指引由[向导](../glossary.md)（`tools/wizard.py`）生成。向导诊断项目，挑选适合这个项目的[建议卡片](../glossary.md)（写有一条工作规则的文件），生成一份提议。人阅读并批准提议后，向导生成指引文件（`AGENTS.md`、`CLAUDE.md`）和设置文件，最后检查生成的结果。顺序是诊断 → 提议 → 批准 → 生成 → 检查，没有批准就不会生成任何指引。

## 准备

- 已完成[安装](01-install.md)（插件已安装，`STRATA_VAULT` 指向 vault）
- 要生成指引的项目。必须是 git 仓库
- vault 中的项目位置。给安装脚本加上 `--project <名称>` 就会创建。已有的文件不会被改动

最简单的办法是在那个项目中打开会话，对智能体说“为这个项目配置 strata 指引”。插件的向导技能会按同样的顺序走完下面五个步骤，每当有需要选择的地方都会问你。指引的语言也在这时决定——加一句“用中文”，指引和技能就会用中文生成。本文为了让你看清发生了什么，把每一步写成了命令。命令写作 `"$STRATA_PYTHON" "$STRATA_KIT/…"`：在 Claude Code 会话中由插件设置这两个值，在会话之外由 `sh <plugin>/hooks/run.sh where` 显示它们（见[安装](01-install.md)中的“直接运行工具包命令时”）。

## 步骤

下面的命令假定在项目文件夹中执行，因此使用 `.`。不加 `--apply` 时，向导只显示结果，不写入任何东西。

1. **诊断。** 向导查看文件，找出匹配的[配置文件](../glossary.md)（profile：按技术栈打包好的卡片选择和层映射），测量当前始终会被读取的指引的大小，并列出挑选卡片所需的问题。看这段输出，是为了知道下一步需要选择什么。

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" diagnose . --apply
   ```

   `matched_profiles` 为空，表示没有匹配的技术栈配置文件，这时选择只用通用指引的 `core.generic`。`open_questions` 中的各项在下一步回答。

2. **提议。** 选好配置文件并回答诊断提出的问题后，就会生成提议 `.strata/kit/proposal.yaml`。下面的例子假定是一个人独自使用多年的个人项目时的回答，检查等级按最初建议的那样全部设为 `advisory`。

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" recommend . \
       --profile core.generic --uses-vault yes --domain personal --harness claude --locale zh \
       --answer team_size=1 --answer lifetime=years --answer cross_domain_writes=0 \
       --answer shared_envs=none --answer runtime=uv-venv \
       --enforce layers=advisory --enforce naming=advisory --enforce rules=advisory --enforce links=advisory \
       --apply
   ```

   `--locale` 是指引和技能的语言（`en` `ko` `ja` `zh` `es` `fr`）。输出逐行显示哪些卡片因何启用或关闭。读这段输出是为了知道自己将要批准什么，可以通过每行开头的符号区分判定。

   - `=` 表示由事实决定的项。例如，回答使用 vault，与 vault 相关的条件卡片就会启用；不使用编排器，对应的卡片就会被排除。
   - `?` 表示可以由你决定的项。采纳型 must 卡片、检查等级、尚未回答的问题会出现在这里。

   要修改选择，就在同一条命令上加上 `--adopt <卡片>`、`--decline <卡片>=<理由>`、`--waive <should 卡片>=<理由>`、`--enforce <检查族>=<等级>` 后重新运行。关闭或拒绝时要一并写明理由，因为下一个人需要知道为什么这样决定。建议一开始把检查等级全部设为 `advisory`。没有用 `--enforce` 写明的检查族按 block 处理（只有 `coverage`·`stages` 是 advisory），输出中的 `? enforcement:` 一行会显示当前确定的等级（[检查与等级](../concepts/grades-and-checks.md)）。

3. **批准。** 打开并阅读 `.strata/kit/proposal.yaml`，把最底部的 `approved: false` 改为 `approved: true`。这一行就是“指引里放入什么由人决定”的记录。在批准之前尝试生成，向导会拒绝。

4. **生成。** 按照已批准的提议写入指引文件和设置文件。生成的文件整理在下表中。

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" generate . --apply
   ```

5. **检查。** 确认生成的指引在预算之内，并且能正确衔接到技能。这是只读命令。

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" verify .
   ```

完整输出和每一行的含义，可以在[教程的生成指引课](../tour/common/03-guidance.md)中通过实际例子看到。

### 新生成的文件

| 文件 | 作用 |
|---|---|
| `AGENTS.md` | 契约。包含已批准 must 卡片的一行摘要、should 卡片列表、层和检查等级、记录存放的位置，Claude Code、Codex 和其他智能体都会读取这个文件 |
| `CLAUDE.md` | 面向 Claude Code 的索引。只包含“先读 `AGENTS.md`”、知识库和最新交接的位置，以及已安装钩子的表 |
| `.strata/profile.yaml` | 放置清单。写有项目 id、放置方式（embedded·detached）、配置文件、工作·个人区分，以及用 `--enforce` 确定的检查等级 |
| `.strata/kit/diagnosis.yaml` | 诊断结果。由 `diagnose --apply` 写入 |
| `.strata/kit/proposal.yaml` | 你批准的提议。下次重新运行 `recommend` 时，它保持不变，旁边另外生成 `proposal.next.yaml` |
| `.strata/kit/registry.yaml` | 这个项目的技能路由层。在工具包和配置文件的路由之上，追加或覆盖项目自己的路由 |
| `.strata/kit/runtime/` | 工具包在这个项目中要用的 Python 和环境变量，以片段形式准备好，供粘贴到 shell、Claude Code、MCP 服务器中。向导不会直接修改主目录下的文件。目前选择 `runtime=uv-venv` 时，片段中的 `STRATA_PYTHON` 指向工具包文件夹内的 `.venv`，但如果是通过插件安装的，那个文件夹并不存在，工具包环境在 `~/.strata/runtime/<id>` 中。使用插件期间，会话会传入这两个值，所以不必粘贴这个片段 |
| `.gitignore` | 追加一行，使每台机器各不相同的会话状态（`.strata/local/`）不会被提交 |

以 `quilt-` 开头的文件用于可选适配器——编排器 Quilt。不使用的话可以忽略。

`AGENTS.md` 和 `CLAUDE.md` 是生成物。不要手工修改；想改的话，重新运行 `recommend`、批准，然后 `generate`。

## 确认完成

在 `verify` 的输出中看三项。

```text
budget: ok
approved_musts: 12
trigger_samples: 8/8
```

- `budget: ok` — 始终会被读取的两个文件加起来在预算（12KB）之内。
- `approved_musts` — 已批准的 must 卡片数量。会随所选的回答而变化。
- `trigger_samples` — “交接”“都好了吗？”之类的样本语句全部被送到了合适的技能。

此外，在这个项目中打开 Claude Code 时，安装时看到的“请先运行向导”的提示会换成包含项目名和 must 卡片的头部信息。

## 接下来读什么

- [第一次会话](03-first-session.md) — 阅读头部信息、交代工作，并用交接关闭会话。
- 如果是团队仓库，请先读[在团队仓库中独自使用](../guides/use-in-a-team-repo-alone.md)。
- 选择配置文件和采纳型卡片，在[引入到项目中](../guides/set-up-a-project.md)中有更详细的说明。
