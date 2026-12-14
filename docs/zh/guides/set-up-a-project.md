---
title: 引入到项目中
status: ready   # draft | ready — 只有 ready 页面会公开
translated_from: 37c1f81224a9
---

# 引入到项目中

## 摘要

本文面向安装工具包之后，想把 strata-kit 引入自己项目（无论是新项目还是已有大量代码的项目）的人。读完后，项目中会生成指引文件，所有检查开始以只记录的状态运行。如果你是第一次接触，建议先用练习文件夹跟着做一遍[为第一个项目生成指引](../getting-started/02-first-project.md)。

把 strata-kit 引入项目，就是把向导的四个阶段（诊断 → 提案 → 批准 → 生成与检查）走一遍。无论是新项目还是已有大量代码的项目，步骤都相同，区别只有两点：对已有项目，向导会查看文件为你找到合适的配置文件（profile）；而且需要把引入前就存在的缺口保存为基线（[术语](../glossary.md)），这样检查才不会从第一天起就拦下工作。无论哪种情况，所有检查都从 `advisory`（只记录、不拦截）开始，看过数字之后再[提升等级](promote-a-grade.md)。

## 准备

- 完成[安装](../getting-started/01-install.md)的机器。`STRATA_KIT`·`STRATA_VAULT` 已设置，并且有 vault。
- vault 中为这个项目留出的位置。没有的话用 `"$STRATA_PYTHON" "$STRATA_KIT/kb" vault-init "$STRATA_VAULT" --project <名称>` 创建。已有的文件不会被覆盖。
- 是否可以把 strata 文件提交到这个仓库的答案。如果是团队尚未采纳的共享仓库，请不要按本文操作，而是按照[在团队仓库中独自使用](use-in-a-team-repo-alone.md)进行。

本页的套件命令写作 `"$STRATA_PYTHON" "$STRATA_KIT/…"`。在 Claude Code 会话中，插件会设置这两个值；在会话之外，`sh <plugin>/hooks/run.sh where` 会显示它们（[安装](../getting-started/01-install.md)）。

## 步骤

对智能体说“帮我给这个项目设置 strata 指引”，`strata.init-wizard` 技能就会替你执行下面的步骤，每当有需要决定的事项时都会询问你。自己直接运行，结果也一样。

1. **诊断。** 向导根据仓库中的文件找出配置文件，测量智能体每次会话都会读取的指引大小，并提出选择规则所需的问题。

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" diagnose <project> --apply
   ```

   对已有的 Next.js 仓库，输出如下。`matched_profiles` 是匹配到的配置文件及其依据。这里因为 `package.json` 中有 `next`，所以匹配到了 `frontend.next-web`。下面两行是当前始终会被读取的指引大小，以及它是否在限额之内。

   ```text
   matched_profiles:
     frontend.next-web:
     - content:package.json~"next"
   always_loaded_total: 0
   budget_ok: true
   open_questions:
   # … 以下省略
   ```

2. **选择配置文件。** 在新项目或只有文档的仓库中，会输出 `matched_profiles: {}`。这时选择只使用通用指引的 `core.generic`，或者选择今后要用的技术栈的配置文件。如果匹配到多个配置文件，选一个主技术栈。配置文件会一并带来卡片集合、层规则和检查器模板。现有的配置文件及其状态（检查器已在实际项目中跑过的 `active`，尚未如此的 `draft`）见[配置文件列表](../reference/profiles.md)。

3. **生成提案并回答问题。** 一开始把用到的检查族全部写成 `advisory`。向导接受的检查族名称是 `layers`、`naming`、`rules`、`coverage`、`links`、`stages`。

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" recommend <project> \
       --profile frontend.next-web --uses-vault yes --domain personal --harness claude --locale zh \
       --answer team_size=1 --answer lifetime=years --answer shared_envs=none --answer runtime=uv-venv \
       --enforce layers=advisory --enforce naming=advisory --enforce rules=advisory \
       --apply
   ```

   没有声明的检查族会成为 `block`。只有 `coverage`·`stages`·`boundaries` 即使不声明也是 `advisory`。为了不让已有项目中原本就在运行的检查器在引入第一天拦下工作，请把用到的检查族全部写上。其余选项（`--uses-vault`、`--domain`、`--answer` 等）是对诊断所提问题的回答。

4. **回答采纳型卡片。** 提案输出中以 `?` 开头的行是需要你决定的事项。其中询问“是否作为本项目的 must 采纳？”的卡片就是采纳型卡片（采纳后在本项目中成为 must 的卡片），目前有五张。

   | 卡片 | 询问内容 | 初始提议值 |
   |---|---|---|
   | `rec.data.soft-delete-only` | 领域数据是否不做物理删除，只做删除标记 | 后端配置文件（Kotlin·Spring、Go 服务、NestJS）则采纳 |
   | `rec.kb.covers-owner` | 每段改动的代码是否都有拥有它的文档 | 使用 vault 则采纳 |
   | `rec.kb.session-records-in-vault` | 会话记录是否放在 vault 而不是代码仓库 | 使用 vault 则采纳 |
   | `rec.placement.minimal-strata-in-code-repo` | 代码仓库中是否只放 CI 要运行的东西 | 工作项目（`--domain work`）则采纳 |
   | `rec.workflow.worktree-only-with-consent` | 是否只在获得同意后才创建工作树 | 不采纳 |

   要更改时，在同一条命令中加上 `--adopt <卡片>` 或 `--decline <卡片>=<原因>` 重新运行。拒绝时要写明原因，这是为了让后来的人知道为什么这样决定。想在所有项目中都采纳的卡片，写进 `~/.strata/config.yaml` 的 `wizard.adopt_cards`，提案时就会从一开始处于已采纳状态。八张基础规则卡片不会询问，始终启用；要关闭已启用的 should 卡片，使用 `--waive <卡片>=<原因>`。

5. **批准。** 打开 `.strata/kit/proposal.yaml` 阅读，把最下方的 `approved: false` 改为 `approved: true`。批准之前，`generate` 会拒绝执行。

6. **生成并检查。**

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" generate <project> --apply
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" verify <project>
   ```

   `generate` 会写出 `AGENTS.md`、`CLAUDE.md`、`.strata/profile.yaml`，以及 `.strata/kit/` 下的注册表和运行环境片段。如果是个人项目（`--domain personal`），还会在仓库的 `.gitignore` 中加上 `.strata/local/` 一行，使会话状态不会被提交（`updated .gitignore: .strata/local/`）。`verify` 会重新读取生成的指引，检查大小是否在限额之内、示例请求是否会交给正确的技能。如果已经有手写的 `AGENTS.md`·`CLAUDE.md`，不会覆盖，而是保留下来。各文件的作用在[为第一个项目生成指引](../getting-started/02-first-project.md)中说明。

7. **如果是已有项目，保存基线。** 把当前没有所属规格的源文件保存为基线后，这些文件在有规格之前不受等级约束，只计为“基线”。

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" coverage-gate --project-dir <project> --write-baseline
   ```

   ```text
   기준선 저장: <project>/.strata/coverage-baseline.yaml — 소유 명세 없는 소스 1개
   ```

   输出中的数字是纳入基线的文件数。如果 vault 的链接违规也需要基线，同时运行 `"$STRATA_PYTHON" "$STRATA_KIT/kb" link-check --write-baseline`。基线在[提升等级](promote-a-grade.md)中有更多说明。

8. **如果配置文件带有检查器，就安装它。** 配置文件的 `enforcement/` 文件夹中有检查器模板和安装说明。Next.js 是 dependency-cruiser，Kotlin·Spring 是 ArchUnit。按照[包装已有检查器](wrap-an-existing-checker.md)用 `kb enforce run` 包装检查器运行，每次运行都会留下记录。

## 确认完成

- `verify` 的输出中能看到 `budget: ok` 和已批准的 must 卡片数（`approved_musts`），`sample:` 行全部交给了预期的技能。
- `.strata/profile.yaml` 的 `enforcement:` 中，用到的检查族全部写为 `advisory`。
- 在项目中打开新会话时，头部信息第一行能看到项目名称和配置文件。
- 安装情况和检查记录随时可以用 `"$STRATA_PYTHON" "$STRATA_KIT/tools/doctor.py" <project>` 一次查看。这条命令只读取。

## 接下来读什么

- [检查与等级](../concepts/grades-and-checks.md) — 为什么从 `advisory` 开始
- [卡片与基础规则](../concepts/cards-and-constitution.md) — must·should 与采纳型卡片
- [提升等级](promote-a-grade.md) — 看着数字逐级提升的步骤
