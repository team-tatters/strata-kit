---
title: 在团队仓库中独自使用
status: ready   # draft | ready — 只有 ready 页面会公开
translated_from: 947d613f5e92
---

# 在团队仓库中独自使用

## 摘要

本文面向这样的人：在团队共用的仓库里，团队还没有使用 strata-kit，但你想自己先用起来。读完后，你能在不向仓库提交任何东西的情况下使用工具包，并在之后团队采纳时把指引移进仓库。

在团队尚未采纳 strata-kit 的仓库中，使用 **detached** 放置方式。项目指引（决策记录、放置清单、生成的指引的原本）和工作日志（交接、任务）全部放在 vault 中，仓库里不提交任何东西。工作所用机器的仓库文件夹中会生成指引文件，但只在本地排除，git 看不到它们。之后团队采纳时，把 vault 中的指引移到仓库的 `.strata/`，改为 **embedded** 放置方式。

## 准备

- 完成[安装](../getting-started/01-install.md)的机器和 vault。
- 团队仓库的本地克隆。**文件夹名称必须与 vault 中的项目名称相同。** 工具包根据仓库文件夹名称查找 `$STRATA_VAULT/projects/<名称>/strata/profile.yaml`，由此判断这是一个 detached 项目。
- 这个仓库中没有提交过任何 strata 文件。

本页的套件命令写作 `"$STRATA_PYTHON" "$STRATA_KIT/…"`。在 Claude Code 会话中，插件会设置这两个值；在会话之外，`sh <plugin>/hooks/run.sh where` 会显示它们（[安装](../getting-started/01-install.md)）。

## 步骤

1. **在 vault 中创建 detached 项目。**

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" vault-init "$STRATA_VAULT" --project shop-web --detached
   ```

   除了普通的项目位置（会话记录、任务、知识文档文件夹）之外，还会生成 `projects/shop-web/strata/profile.yaml`。这个文件就是“本项目的指引在 vault 中”的声明。

   ```yaml
   profile: detached
   project: shop-web
   ```

2. **以工作项目运行向导。** 用 `--domain work` 回答，“代码仓库中只放团队要运行的东西”（`rec.placement.minimal-strata-in-code-repo`）这张卡片就会以已采纳状态被提议。

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" recommend ~/workspace/shop-web \
       --profile core.generic --uses-vault yes --domain work --harness claude --locale zh --apply
   ```

   阅读提案（`.strata/kit/proposal.yaml`），改为 `approved: true` 后生成。输出中要看的是：什么写进了 vault，什么只留在仓库文件夹中。

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" generate ~/workspace/shop-web --apply
   ```

   ```text
   updated detached manifest $STRATA_VAULT/projects/shop-web/strata/profile.yaml: kit_profile: core.generic, domain: work
   updated .git/info/exclude (local only): AGENTS.md, CLAUDE.md, .strata/* except profile.yaml
   wrote AGENTS.md (4216 B)
   wrote canonical $STRATA_VAULT/projects/shop-web/strata/AGENTS.md
   wrote CLAUDE.md (1769 B)
   wrote canonical $STRATA_VAULT/projects/shop-web/strata/CLAUDE.md
   …
   ```

   向导做了三件事：在放置清单中加上配置文件（profile）和领域，把 `AGENTS.md`·`CLAUDE.md` 的原本写进 vault，并把仓库文件夹中的副本和 `.strata/` 写入 `.git/info/exclude`。这个文件是不会被提交的本地排除列表，所以团队成员看不到任何痕迹。

3. **（可选）也写进全局排除。** 如果在多个仓库中用同样的方式使用，在 git 的全局排除文件 `~/.config/git/ignore` 中加一行 `.strata/`，就不用在每个仓库里操心了。不要修改团队仓库的 `.gitignore`，因为那也是一次提交。

4. **照常工作。** 记录决策时，记录写在 vault 的 `projects/shop-web/strata/decisions/` 中，交接和任务写在 `projects/shop-web/sessions/`·`tasks/` 中。仓库的 git 里什么都不会出现。在其他机器上，拉取 vault 并用同样的名称克隆仓库，决策和记录就能原样延续。仓库文件夹中的指引副本，从 vault 的原本复制过来，或在那台机器上重新运行向导生成。

各类内容的存放位置整理如下。

| 内容 | 存放位置 | 提交位置 |
|---|---|---|
| 放置清单 `profile.yaml` | vault `projects/<p>/strata/` | vault |
| 决策记录和索引 | vault `projects/<p>/strata/decisions/` | vault |
| `AGENTS.md`·`CLAUDE.md` 原本 | vault `projects/<p>/strata/` | vault |
| `AGENTS.md`·`CLAUDE.md` 副本、`.strata/kit/` | 仓库文件夹 | 无（本地排除） |
| 交接·任务·知识文档 | vault `projects/<p>/` | vault |

### 团队采纳后改为 embedded

如果团队决定使用工具包，就把指引移进仓库，让它和代码一起接受评审。这次迁移没有专用命令，按下面的顺序手动完成。

1. 把团队已采纳这一事实记录为决策。向导看到仓库中有被追踪的 strata 文件时，也会警告“团队采纳必须记录为决策”。
2. 把 vault 中 `projects/<p>/strata/` 下的 `decisions/`（不含其中的 `.lock` 文件）和 `decisions.yaml`，以及（如果有的话）`layer-map.yaml`·`constraint-registry.yaml`·`gate-overrides.yaml` 移到仓库的 `.strata/`。
3. 移除 vault 中的 `projects/<p>/strata/profile.yaml`。只要这个文件还在，工具包就会继续按 detached 读取。
4. 重新运行向导，并附上原因拒绝放置方式卡片。

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" recommend ~/workspace/shop-web \
       --profile core.generic --uses-vault yes --domain work --locale zh \
       --decline "rec.placement.minimal-strata-in-code-repo=团队已采纳工具包" \
       --enforce layers=advisory --enforce naming=advisory --enforce rules=advisory --apply
   ```

   去掉 `--enforce` 的话，新的 `.strata/profile.yaml` 中没有 `enforcement:`，`layers`·`naming`·`rules` 都会成为 `block`。把团队用到的检查族全部写上的理由，与[引入到项目中](set-up-a-project.md)的第 3 步相同。

   已批准的提案保持不变，`proposal.next.yaml` 会生成在旁边。阅读之后改名为 `proposal.yaml`，重新批准，再运行 `generate --apply`。这一次 `.strata/profile.yaml` 会写进仓库。
5. 从 `.git/info/exclude` 中删除向导写入的五行（`# strata-kit adapters stay local …`、`AGENTS.md`、`CLAUDE.md`、`.strata/*`、`!.strata/profile.yaml`），如果在全局排除中写了 `.strata/`，也一并删除。在工作项目中，`generate` 会把尚未被追踪的指引文件重新写入本地排除，所以这一步要在提交之前进行。
6. 在仓库的 `.gitignore` 中加上 `.strata/local/` 和 `.strata/cowork/`。它们是每台机器各不相同的运行时状态。`.strata/kit/runtime/` 中也有机器的绝对路径，最好不要提交。
7. 提交 `AGENTS.md`、`CLAUDE.md`、`.strata/`，接受团队评审。此后 `generate` 不会改动被追踪的文件，只会留下警告。

## 确认完成

- 以 detached 方式使用期间，在仓库中运行 `git status --short` 什么也看不到。这一行就是团队成员那边没有留下痕迹的确认。
- `"$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" header <仓库>` 的第一行能看到项目名称和配置文件。打开会话时，同样的一行会作为头部信息显示。
- 记录一个决策时，记录路径显示为 vault 的 `projects/<p>/strata/decisions/`。
- 改为 embedded 之后，生成的 `AGENTS.md` 中“文件位置”一节写的是放置方式 `embedded`。

## 接下来读什么

- [记录存放在哪里](../concepts/where-records-live.md) — 三个 Tier 以及 embedded·detached 的区别
- [引入到项目中](set-up-a-project.md) — 向导的各阶段与采纳型卡片
- [交接与继续](handoff-and-resume.md) — 只靠 vault 换一台机器继续工作
