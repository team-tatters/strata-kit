---
title: "2. 浏览 vault"
sidebar: { order: 2 }
status: ready   # draft | ready — 只有 ready 页面会公开
translated_from: af26042aa569
---

# 2. 浏览 vault

## 本课要做的事

第 1 课的安装脚本已经建好了 vault。本课打开它看看，熟悉 `shop-docs` 项目的记录会积累在哪个文件夹。弄清这个划分后，在之后的课程里，智能体说“要把什么写到哪里”时，你马上就能明白它的意思。本课不修改任何文件。

## 动手试试

进入 vault，把它初始化为 git 仓库，然后列出示例项目两层深度以内的文件夹。`git init` 不是必需的，但建议执行——记录的历史会保留下来，也能在不同机器之间同步 vault。

```sh
$ cd "$STRATA_VAULT"
$ git init
$ find projects/shop-docs -maxdepth 2 | sort
```

## 看到这些就对了

```text
Initialized empty Git repository in ~/workspace/vault/.git/
projects/shop-docs
projects/shop-docs/_meta
projects/shop-docs/_meta/taxonomy.yaml
projects/shop-docs/_meta/toc.yaml
projects/shop-docs/knowledge-base
projects/shop-docs/knowledge-base/_index.md
projects/shop-docs/knowledge-base/architecture
projects/shop-docs/knowledge-base/domain
projects/shop-docs/knowledge-base/guides
projects/shop-docs/knowledge-base/references
projects/shop-docs/overview.md
projects/shop-docs/sessions
projects/shop-docs/tasks
```

看到 `sessions`、`tasks`、`knowledge-base` 这三个文件夹就对了。它们现在都是空的，从下一课开始填充。

## 发生了什么

一个项目的位置把性质不同的三类记录分开存放。

| 位置 | 记录的类型 | 处理方式 |
|---|---|---|
| `sessions/`, `tasks/` | **工作日志**——当天发生的事 | 写一次就不再修改，只往上累积。日后它是回答“当时为什么那样做？”的依据 |
| `knowledge-base/` 的四个分类（领域、架构、指南、参考）、`overview.md` | **活文档**——现在是什么样 | 每个主题一个文档，原地修改。每次修改都把作为依据的工作日志标为出处 |
| `_index.md`、决策列表之类的索引 | **索引**——由上面两类生成的列表 | 不手改，由工具重新生成 |

这个划分是 strata-kit 的核心。智能体遇到“上次做了什么？”时读工作日志，遇到“现在的退款政策是什么？”时读活文档。两者互不混杂，过时的笔记就不会被当成当前事实来读。

剩下的两个文件现在不用动。`_meta/taxonomy.yaml` 规定本项目使用的分类和标签，`toc.yaml` 规定知识文档的目录（供人阅读的目录）。保持模板原样开始即可。`toc.yaml` 的第一个主题，会在第 5 课由智能体添加。

这三个位置为什么这样划分、代码仓库里留下什么，详见[记录存放在哪里](../../concepts/where-records-live.md)。

## 遇到问题时

- 如果没有 `projects/shop-docs`，说明第 1 课安装时没有带 `--project`。现在就可以创建，已有的文件不会被覆盖。

  ```sh
  $ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" vault-init "$STRATA_VAULT" --project shop-docs
  ```

## 下一课

[3. 生成指引](03-guidance.md)——创建 `shop-docs` 仓库，并生成智能体每次会话都会读取的指引文件。
