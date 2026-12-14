---
title: 记录存放在哪里
status: ready   # draft | ready — 只有 ready 页面会公开
translated_from: e98fb4ce9082
---

# 记录存放在哪里

> 本文写给想在把工具包引入项目之前，先了解工具包生成的文件会堆在哪里、哪些会进入 git 的人。读完后，你能判断自己的仓库里会提交什么，以及在团队仓库中该选择哪种放置方式。

## 摘要

strata-kit 留下的文件按性质分为三处，每一处称为一个 Tier。因机器而异、随时可以重建的东西放在 **Tier L**（项目的 `.strata/local/`，不纳入 git）；像该项目的决策和规则这样需要与代码一起评审的东西放在 **Tier P**；会话记录、任务、知识文档这类工作历史和协作产出放在 **Tier V**（vault）。

Tier P 放在两处之一。默认是放在代码仓库内 `.strata/` 的 **embedded**；在团队仓库这类不应提交 `.strata` 的地方，使用放在 vault 内的 **detached**。无论哪种，代码仓库里都只留最少的东西。

## 为什么需要

在开发工具包的早期，为了在会话之间共享记录，交接和任务都被提交到代码仓库。结果出现了三个问题：每个会话都在变的记录导致提交过多；同样的内容在仓库和 vault 两处各留一份；不同工具把不同位置当作原件。

解决办法是把工作历史移出代码仓库（放进 vault），仓库里只留下与该项目绑定的指引。历史通过 vault 的同步来共享，代码仓库只在代码和指引变化时才提交。

## 如何运作

### 三处位置

下表列出每一处文件存放的位置、是否进入 git，以及存放什么。初次见到的词（放置清单、层映射、豁免、基线）在[术语](../glossary.md)中各有一行定义。

| 位置 | 路径 | git | 存放的内容 |
|---|---|---|---|
| Tier L | `<项目>/.strata/local/` | 排除 | 进行中的任务状态、上下文压缩前的快照、会话记录日志——与机器绑定、可以重建的东西 |
| Tier P | embedded: `<项目>/.strata/` · detached: `$STRATA_VAULT/projects/<项目>/strata/` | 跟踪 | 放置清单（`profile.yaml`）、决策记录与索引、约束清单、层映射、豁免与基线 |
| Tier V | `$STRATA_VAULT/projects/<项目>/` | vault 的 git | 交接与会话记录、任务与订单、知识文档、规划、决策笔记与节点页面（生成物）、度量记录 |

一句话概括：随时可以重建的放 L，与项目绑定的指引放 P，工作历史或协作产出放 V。

### vault

vault 是普通的 Markdown 文件夹，建议作为 git 仓库管理。也可以用 Obsidian 打开查看。多个项目共用一个 vault，每个项目在 `projects/<名称>/` 下有 `knowledge-base/`、`sessions/`、`tasks/` 等文件夹。引擎只通过 `STRATA_VAULT` 环境变量查找 vault，不猜测位置。

决策的原件是 Tier P 的记录。vault 中 `decisions/` 下的决策笔记，是为了方便人阅读和链接而从记录生成的副本，所以不手工修改。

### embedded 与 detached

Tier P 放在哪里，称为**放置方式**。两种放置方式的区别在于代码仓库里会留下什么。

| 放置方式 | Tier P 位置 | 代码仓库中留下的东西 | 适用场合 |
|---|---|---|---|
| embedded（默认） | `<项目>/.strata/` | `.strata/` 中的 Tier P 文件，以及排除 `.strata/local/` 的一行 | 个人仓库或团队已采纳工具包的仓库——Tier P 与代码在同一个 PR 中评审 |
| detached | `$STRATA_VAULT/projects/<项目>/strata/` | 0 次提交。只有被 git 忽略的 `.strata/local/` | 团队仓库这类不应提交 `.strata` 的地方 |

采用哪种放置方式由 `profile.yaml` 清单决定。这个文件在 embedded 时位于仓库的 `.strata/profile.yaml`，在 detached 时位于 vault 的 `projects/<项目>/strata/profile.yaml`。因此 detached 项目在新机器上只要拉取 vault，配置就回来了。要在 detached 下彻底不在仓库中留痕迹，就把 `.strata/` 写进个人全局 gitignore（`~/.config/git/ignore`），而不是团队仓库的 `.gitignore`。

### 代码仓库里只放最少的东西

如果是别人也在提交的仓库，工具包在仓库里留下的东西最多两样：CI 运行的检查配置和测试，以及写明项目 id 和放置方式的 `.strata/profile.yaml`。智能体指引（`AGENTS.md`、`CLAUDE.md`）、钩子、技能、决策记录、交接，在整个团队采纳工具包并记录这一决策之前，都放在仓库之外。这是为了不让一个人的指引混进别人的 PR。

这条规则是一张采纳型 must 卡片（向导会询问是否采纳的卡片，[卡片与基础规则](cards-and-constitution.md)），在向导中回答是工作（公司）项目时，会以开启状态被建议。独自使用的仓库可以用 embedded，并提交生成的文件。

## 示例

用两种放置方式分别建立同一个 `shop-api`，文件会这样分布。对比左右两边可以看出，detached 下没有任何东西被提交到代码仓库。

```text
embedded (个人领域)                        detached
~/workspace/shop-api/                      ~/workspace/shop-api/
  .strata/profile.yaml        (提交)          .strata/local/            (被 git 忽略)
  .strata/decisions/…         (提交)
  .strata/local/              (被 git 忽略)  ~/workspace/vault/projects/shop-api/
~/workspace/vault/projects/shop-api/          strata/profile.yaml
  sessions/  tasks/  knowledge-base/          strata/decisions/…
  decisions/  (决策笔记，生成物)              sessions/  tasks/  knowledge-base/
                                              decisions/  (决策笔记，生成物)
```

左边是个人领域（`--domain personal`）的样子。在工作领域（默认值）中，向导会写入 `.gitignore`，让代码仓库里只提交 `.strata/profile.yaml` 一个文件。见上面的“代码仓库里只放最少的东西”。

开始一个 detached 项目时，要先在 vault 中建立 Tier P 的位置。给 `kb vault-init` 加上 `--detached`，就会生成这个位置和清单。

```text
$ "$STRATA_PYTHON" "$STRATA_KIT/kb" vault-init ~/workspace/vault --project shop-web --detached
…
created  projects/shop-web/strata/profile.yaml
```

本页的套件命令写作 `"$STRATA_PYTHON" "$STRATA_KIT/…"`。在 Claude Code 会话中，插件会设置这两个值；在会话之外，`sh <plugin>/hooks/run.sh where` 会显示它们（[安装](../getting-started/01-install.md)）。

## 常见误解

- **“vault 是决策的原件。”** 原件始终是 Tier P 的记录。在 detached 项目中，只是那个 Tier P 恰好位于 vault 内；`decisions/` 中的决策笔记无论哪种放置方式都是生成的副本。
- **“embedded 项目的决策一记录，其他机器上马上就能看到。”** 记录在代码仓库里，所以要提交到仓库并 push，其他机器才能读到。为了填补这段空档，会同时在 vault 中生成决策笔记，并在关闭会话时若有未提交的记录就发出警告。
- **“用了 detached 就无法与团队共享任何东西。”** 需要与团队共享的决策，可以独立于 vault 搬到仓库的文档中。CI 要运行的检查配置也可以放在仓库里。
- **“交接必须提交到仓库，才能在其他机器上继续。”** 交接写在 vault 中，通过 vault 同步转移过去。不需要提交到代码仓库。

## 相关文档

如果先读过[全局概览](overview.md)，就能明白本文的定位。确定了放置方式后，转到下面的操作文档。

- [在团队仓库中独自使用](../guides/use-in-a-team-repo-alone.md) — 用 detached 放置方式在团队仓库中不留痕迹地引入
- [交接与继续](../guides/handoff-and-resume.md) — 借助留在 vault 中的记录，在其他会话、其他机器上继续
- [引入到项目中](../guides/set-up-a-project.md) — 选择放置方式并配置项目的完整步骤
- 放置规则原件：[数据放置边界](../../../core/docs/zh/environment/data-placement.md)
