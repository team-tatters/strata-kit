---
title: "教程"
status: ready   # draft | ready — 只有 ready 页面会公开
translated_from: f92103af7ef6
---

# 教程

教程是一门课程，让初次使用 strata-kit 的人带着一个示例项目从头走到尾，亲身掌握这套方法论。每一课讲一个概念，每一课都有要亲手执行的命令或要对智能体说的话，并用实际运行的输出展示看到什么就算成功。学完通用课程，就相当于亲手走完了一圈：一页会议记录经过规格、决策、实现、验证，一直延续到下一次会话。

如果想先读概念，请看[全局概览](../concepts/overview.md)；如果想直接用在自己的项目上，请先看[入门](../getting-started/01-install.md)。教程是把同样的内容做成可以用示例项目跟着做的形式。

## 课程

| 课程 | 示例项目 | 学到什么 | 准备 |
|---|---|---|---|
| [通用课程](common/01-install.md) | `shop-docs` — 订单、支付、退款说明文档 | 从安装开始，经过规划 → 规格 → 决策 → 实现 → 验证 → 交接 → 下一次会话的整套方法论 | Claude Code、git、uv |
| [Web 课程](web/01-profile.md) | `shop-web` — Next.js 订单页面 | 选择配置文件（profile）、前端分层、层检查器、设计契约 | 通用课程 + Node.js |
| [API 课程](api/01-profile.md) | `shop-api` — Kotlin·Spring 订单服务 | CQRS 分层、ArchUnit 检查、软删除这类可选规则 | 通用课程 + JDK、Gradle |

如果是第一次，请从通用课程开始。Web 和 API 课程默认你已学完通用课程，只讲随技术栈而不同的部分。

## 通用课程目录

1. [安装](common/01-install.md) — 插件用两行命令，vault 和工具包克隆用安装脚本
2. [浏览 vault](common/02-vault.md) — 记录积累的地方和三种记录
3. [生成指引](common/03-guidance.md) — 向导的四个步骤和人的批准
4. [第一次会话](common/04-first-session.md) — 阅读头部信息，把工作交给入口技能
5. [从规划到规格](common/05-plan-to-spec.md) — 把原文拆成事实，再写规格
6. [记录决策](common/06-decision.md) — 把对话中定下的事变成决策记录
7. [任务与实现](common/07-task-and-build.md) — 把规格拆成工作，连同证据一起完成
8. [验证](common/08-verify.md) — 用证据代替“应该没问题”
9. [交接](common/09-handoff.md) — 如何关闭会话
10. [在下一次会话中继续](common/10-resume.md) — 没有记忆的智能体如何回到同一个位置

## Web 课程目录

1. [选择配置文件](web/01-profile.md) — 适合 Next.js 仓库的指引，以及配置文件额外带来的东西
2. [前端分层](web/02-layers.md) — 把一个页面分成若干层，并编写层映射
3. [层检查器](web/03-layer-check.md) — 用 dependency-cruiser 抓出越层
4. [设计契约](web/04-design-contract.md) — 设计值来自 token，例外要附期限

## API 课程目录

1. [选择配置文件](api/01-profile.md) — 适合 Kotlin·Spring 仓库的指引，以及配置文件额外带来的东西
2. [CQRS 分层](api/02-cqrs-layers.md) — 把命令和查询分到不同的层和包
3. [ArchUnit 检查](api/03-archunit.md) — 用 JUnit 测试锁定层的方向
4. [可选规则：软删除](api/04-soft-delete.md) — 需要选择是否采纳的规则，以及没有检查器的规则如何确认

## 如何阅读每一课

- 每一课都按同样的顺序排列：本课要做的事 → 动手试试 → 看到这些就对了 → 发生了什么 → 遇到问题时 → 下一课。
- **动手试试**中以 `$` 开头的行在终端输入，以 `>` 开头的行对智能体输入。
- **看到这些就对了**中的输出是实际运行的结果。路径、机器名、版本哈希在你的机器上会不一样；智能体的回答措辞可能略有不同，但包含的内容相同。
- 本教程用韩语的技能和指引（`--locale ko`）运行并录制。因此在其他语言版本中，输出也保持韩语原样，其含义由输出前后的正文说明。
- 第一次见到的词可以在[术语](../glossary.md)中查找。
- 一课结束后，通过下一课的链接继续。中途停下也没关系。让你准确回到停下的位置，正是 strata-kit 要解决的问题，你会在第 9 课和第 10 课中亲眼看到它的做法。
