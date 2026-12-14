---
title: "3. 生成指引"
sidebar: { order: 3 }
status: ready   # draft | ready — 只有 ready 页面会公开
translated_from: 7c980f09e6b6
---

# 3. 生成指引

## 本课要做的事

第 1、2 课准备好了工具包和 vault。现在创建示例仓库 `shop-docs`，放入智能体每次会话都会读取的**指引文件**（`AGENTS.md`、`CLAUDE.md`）。指引文件是一份契约，写明“在这个项目里智能体要遵守的规则”。

指引由**向导**（`tools/wizard.py`）生成。向导会诊断项目，从**卡片**（每张卡片写一条规则）中挑出适合这个项目的提出建议。卡片有强度：must 必须遵守，should 可以写明理由后关闭。文件**只有在你读过建议并批准之后**才会生成。没有批准，指引不会改变。

学完本课，你将亲手跑一遍向导的四个步骤（诊断 → 建议 → 批准 → 生成与检查），并能读懂建议书每一行在问什么。

## 动手试试

先创建示例仓库。这是一个很小的仓库，只有一个 README 和一个内容为空的退款说明文档。

```sh
$ mkdir -p ~/workspace/shop-docs && cd ~/workspace/shop-docs && git init
$ printf '# shop-docs\n\n주문·결제·환불 안내 문서.\n' > README.md
$ mkdir docs && printf '# 환불 정책\n' > docs/refund.md
$ git add -A && git commit -m init
```

命令中的韩语是 README 的说明文字（“订单、支付、退款说明文档”）和 `docs/refund.md` 的标题（“退款政策”）。

平时这样交给智能体就行：

```text
> 为这个项目设置 strata 指引
```

智能体会替你执行下面四个步骤，每当有需要决定的事就来问你。本课为了看清每一步发生了什么，由你亲手执行。

### 第 1 步：诊断

向导扫描仓库，把挑选规则所需、但目前还不知道的事实以问题形式返回。每个问题都同时给出英语（`en:`）和韩语（`ko:`）的措辞，下面只摘录了韩语行（有省略）。

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" diagnose . --apply
```

```text
matched_profiles: {}
always_loaded_total: 0
budget_ok: true
open_questions:
- key: domain
  ko: 업무(회사) 프로젝트입니까, 개인 프로젝트입니까? 핸드오프와 지식이 갈 곳이 정해집니다.
- key: team_size
  ko: 이 프로젝트에 몇 명이 함께 일합니까?
- key: lifetime
  ko: 예상 수명은 몇 달, 몇 년, 아니면 일회성입니까?
- key: cross_domain_writes
  ko: 서로의 데이터를 쓰는 도메인 경계가 몇 개입니까?
- key: shared_envs
  ko: 공유 환경(dev·stage·prod)은 무엇이 있습니까?
- key: harnesses
  ko: 어떤 하네스를 씁니까(Claude Code, Codex, Quilt)?
- key: runtime
  ko: 'kit 이 모든 실행 경로에서 같은 python 으로 돌게 무엇을 쓸까요? …'

wrote ~/workspace/shop-docs/.strata/kit/diagnosis.yaml
```

- `matched_profiles: {}` — **配置文件（profile）**是按技术栈（Next.js、Kotlin · Spring 等）预先打包好的卡片选择和检查设置。这个仓库只有 Markdown，没有匹配的技术栈配置文件。这种情况下选择只使用通用指引的 `core.generic`。
- `always_loaded_total: 0` — 每次会话都会读取的指引大小（字节）。现在还没有指引，所以是 0。
- `open_questions` — 挑选规则所需的事实。问题（因为 `--locale ko` 所以是韩语）依次问：这是工作项目还是个人项目、有几个人一起工作、预计寿命多长、有几个互相写对方数据的领域边界、有哪些共享环境、使用哪些运行环境、工具包用什么方式运行 Python。这里的运行环境指运行智能体的应用（Claude Code、Codex 等）。下一步回答这些问题。

### 第 2 步：建议

一边回答问题一边生成建议书。大部分用 `--answer 键=值` 回答，几个常用事实有专用选项（`--uses-vault`、`--domain`、`--harness`）。这里回答为：单人个人项目、使用 vault、用 Claude Code 工作、文档会用上好几年。

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" recommend . \
    --profile core.generic --uses-vault yes --domain personal --harness claude --locale ko \
    --answer team_size=1 --answer lifetime=years --answer shared_envs=none --answer runtime=uv-venv \
    --apply
```

```text
proposal: 19 cards (12 must), 0 waived, 0 problems → ~/workspace/shop-docs/.strata/kit/proposal.yaml
  facts: uses_vault True, uses_quilt False, domain_work False
  = rec.decision.orchestrator-decisions-flow-to-records: not loaded (condition uses_quilt)
  = rec.kb.generated-views: loaded (condition uses_vault)
  = rec.kb.link-currency: loaded (condition uses_vault)
  ? rec.data.soft-delete-only: not adopted — “삭제는 소프트 삭제만” 카드를 이 프로젝트의 must 로 채택합니까? …
  ? rec.kb.covers-owner: adopted (default from fact:uses_vault) — “바뀐 코드에는 소유 문서가 있다” …
  ? rec.kb.session-records-in-vault: adopted (default from fact:uses_vault) — “세션 기록은 코드 저장소가 아니라 vault 에 둔다” …
  ? rec.placement.minimal-strata-in-code-repo: not adopted — “코드 저장소에는 팀이 실행하는 것만 둔다” …
  ? rec.workflow.worktree-only-with-consent: not adopted — “작업 트리는 사용자 동의가 있을 때만” …
  ? enforcement: none declared — undeclared families are block (coverage, stages: advisory) …
  = answer team_size: 1 (no reason given: --because)
  …
  ? cross_domain_writes: not answered (--answer cross_domain_writes=…)
```

引号里的韩语是各卡片的主张：“删除只做软删除”“改动的代码有所属文档”“会话记录放在 vault 而不是代码仓库”“代码仓库里只放团队要运行的东西”“工作树只在用户同意时使用”。

第一行是摘要：建议了 19 张卡片，其中 12 张是 must，建议书保存在 `.strata/kit/proposal.yaml`。下面各行按行首的符号来读。

| 符号 | 含义 | 在本例中 |
|---|---|---|
| `=` | 已由你的回答或事实确定的内容 | 你回答使用 vault，所以两张 vault 相关卡片打开了；没有使用 Quilt，所以编排者卡片被排除 |
| `?` | 你可以修改的内容 | 由你选择是否采纳的五张 must 卡片、检查等级声明、还没回答的问题 |

要修改是否采纳，在同一条命令后加上 `--adopt rec.data.soft-delete-only` 或 `--decline rec.kb.covers-owner=理由` 再运行一次。拒绝时一定要写明理由——好让后来的人知道为什么这样决定。回答也可以用 `--because team_size=理由` 附上理由；不附理由时会像上面那样显示 `no reason given`。

### 第 3 步：批准

打开 `.strata/kit/proposal.yaml` 读一遍，把最下面的 `approved: false` 改成 `approved: true`。这一行就是“有人读过并接受了”的标记。批准之前就想生成文件，向导会拒绝。

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" generate . --apply
proposal.yaml is not approved (set approved: true after the user reviews it); use --out <dir> for a review copy
```

### 第 4 步：生成与检查

批准后生成指引文件（`generate`），再检查生成的指引是否符合标准（`verify`）。

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" generate . --apply
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" verify .
```

## 看到这些就对了

`generate` 会逐行列出写入的文件：仓库顶层的 `AGENTS.md`、`CLAUDE.md`，以及 `.strata/` 下的设置文件。第一行表示把本会话的本地状态文件夹（`.strata/local/`）加进了 `.gitignore`。`runtime/` 下文件的大小因为包含路径，每台机器会略有不同。

```text
updated .gitignore: .strata/local/ (session state stays untracked)
wrote AGENTS.md (3718 B)
wrote CLAUDE.md (1664 B)
wrote .strata/profile.yaml (136 B)
wrote .strata/kit/registry.yaml (1139 B)
wrote .strata/kit/quilt-charter.ko.md (1279 B)
wrote .strata/kit/quilt-piece.ko.md (863 B)
wrote .strata/kit/runtime/env.sh (608 B)
wrote .strata/kit/runtime/claude-settings.json (768 B)
wrote .strata/kit/runtime/mcp.json (686 B)
wrote .strata/kit/runtime/launchd-environment.plist.xml (950 B)
wrote .strata/kit/runtime/README.ko.md (964 B)
```

`verify` 确认指引是否真正可用。只摘要点如下（有省略）：

```text
always_loaded_total: 5382
budget_bytes: 12288
budget: ok
…
approved_musts: 12
sample:set up guidance for this project: strata.init-wizard (expected strata.init-wizard)
sample:write the acceptance criteria: strata.spec (expected strata.spec)
sample:handoff: strata.handoff (expected strata.handoff)
sample:is it done? verify: strata.verify (expected strata.verify)
```

看到 `budget: ok`、`approved_musts: 12`，并且每一行 `sample:` 前面的技能和括号里期望的技能相同，就对了。

## 发生了什么

- **`AGENTS.md` 是契约。** 里面有批准的 12 张 must 卡片、should 卡片和项目事实，Claude Code、Codex 等任何智能体都会读这个文件。**`CLAUDE.md`** 是给 Claude Code 的简短索引，只写“先读 `AGENTS.md`”、知识库的位置和钩子列表。
- **有大小预算。** 两个文件每次会话都会读取，所以合起来不超过 12KB（`budget_bytes: 12288`）。较长的规则正文放在链接后面，需要时才读。本例是 5382 字节。
- **`sample:` 行测试的是话语能否到达正确的技能。** 它确认“交接”“做完了吗？”这样的话能否连到负责那项工作的技能。下一课你就通过这条路径交出真正的工作。
- **`.strata/kit/runtime/`** 里是工具包在这个项目中使用的 Python 和环境变量设置，是按第 2 步的 `--answer runtime=uv-venv` 生成的。
- **已批准的建议书不会被覆盖。** 以后工具包的卡片有变化、你再次运行 `recommend` 时，已批准的 `proposal.yaml` 保持不动，新建议另存为旁边的 `proposal.next.yaml`。对比两者、搬过需要的部分后再次批准。

卡片和强度的详细说明见[卡片与基础规则](../../concepts/cards-and-constitution.md)。

## 遇到问题时

| 看到的现象 | 要做的事 |
|---|---|
| `proposal.yaml is not approved` | 回到第 3 步，读建议书并改成 `approved: true` |
| `budget: FAIL`（`AGENTS.md+CLAUDE.md … B > 12,288 B`） | 指引超过了 12KB。用 `--waive 卡片=理由` 关闭这个项目不需要的 should 卡片，再重新建议 |
| 提示多个配置文件匹配的问题 | 用 `--profile` 选择一个主要技术栈 |
| 只想审阅，暂时不想写入仓库 | 用 `--out /tmp/review` 代替 `--apply`，在另一个文件夹里生成 |

## 下一课

[4. 第一次会话](04-first-session.md) — 在 `shop-docs` 中打开 Claude Code，读头部信息，交出第一项工作。
