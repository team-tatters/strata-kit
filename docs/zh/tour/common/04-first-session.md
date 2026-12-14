---
title: "4. 第一次会话"
sidebar: { order: 4 }
status: ready   # draft | ready — 只有 ready 页面会公开
translated_from: 0c4cab754660
---

# 4. 第一次会话

## 本课要做的事

第 3 课生成了指引文件，现在在 `shop-docs` 中打开 Claude Code，交出第一项工作。学完本课，你会知道会话打开时要确认什么，也能自己判断智能体是否在按规则行事。要看的有三样：

- **头部信息** — 会话一打开就显示的几行。告诉你现在在哪个项目、按什么规则、正在做什么工作
- **入口技能 `using-strata`** — 第一道关口，把你说的话送到负责那项工作的技能（智能体遵循的流程）
- **修改前先询问** — 智能体在写文件之前先说明目的和影响，得到你的确认

从本课到第 10 课，会把一项工作一直做到底：拿到一份关于修订退款政策的会议记录，修改说明文档 `docs/refund.md`。

## 动手试试

```sh
$ cd ~/workspace/shop-docs
$ claude
```

会话打开时，插件的启动钩子会输出头部信息，智能体在第一次回答之前读取它。直接运行钩子调用的命令也能得到相同内容，想在会话外确认时可以用：`"$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" header .`

现在交出第一项工作。会议记录不加整理，原样粘贴。已定的、未定的、实现层面的讨论混在一起，这才是常见的会议记录；把它们筛分开正是下一课的主题。

```text
> 환불 정책을 바꾸기로 했어. 회의 메모를 정리해서 안내 문서까지 고치고 싶어.
  - 환불 신청 기한이 7일이라 짧다는 문의가 많다. 14일이나 30일로 늘리자. 어느 쪽인지는 아직.
  - 다운로드한 디지털 상품은 환불하지 않는다. 다운로드 전이면 기한 안에 환불한다.
  - 카드 결제는 결제 취소로, 계좌이체는 고객 계좌 입금으로 돌려준다.
  - 환불은 신청을 받은 날부터 영업일 3일 안에 처리한다.
  - 안내 문서(docs/refund.md)를 자주 묻는 질문 형식으로 다시 쓴다.
  - refund_request 테이블에 reason 컬럼을 추가하자는 의견도 나왔다.
```

这段话的意思是：“我们决定修改退款政策。想把会议记录整理一下，一直改到说明文档。”

- 很多人反映 7 天的退款申请期限太短。延长到 14 天或 30 天，具体哪个还没定。
- 已下载的数字商品不退款。下载前则在期限内退款。
- 刷卡支付通过取消支付退回，银行转账通过汇入客户账户退回。
- 退款在收到申请之日起 3 个工作日内处理。
- 把说明文档（docs/refund.md）改写成常见问题的形式。
- 也有人提议给 refund_request 表加一个 reason 列。

## 看到这些就对了

### 头部信息

头部信息是每次打开会话时最先要读的地方。上一次会话停在哪里、这次会话受哪些规则约束，都在这里。

```text
strata · project shop-docs · profile core.generic · domain personal · locale ko
must cards (12): rec.process.confirm-before-state-change, rec.decision.record-immediately, rec.architecture.no-layer-violation, rec.naming.follow-convention, rec.session.state-in-files, rec.deploy.only-for-env-specific-verification, rec.handoff.pending-has-blocker, rec.verify.evidence-not-impression, rec.kb.generated-views, rec.kb.link-currency, rec.kb.covers-owner, rec.kb.session-records-in-vault · adopted: rec.kb.covers-owner, rec.kb.session-records-in-vault · conditional: rec.kb.generated-views, rec.kb.link-currency
waived should cards: none
restart signal: past about 400K tokens (limit 600K), or two failures on one hypothesis → wrap up, hand off, new session (rec.session.split-at-task-boundary)
core revision: <hash> · adapter revision: <hash> (kit now: <hash>)
next action: (no active task file — read-only, or a state-changing session that has not written one)
machine: <machine> (registered) — records and pending items carry this alias
resume: no handoff at ~/workspace/vault/projects/shop-docs/sessions/latest.md and no active file — before asking, look in this repository: NOTES/HANDOFF/TODO-like files, git log -10, git branch
skill registry: core ok(16 routes) · profile core.generic absent · user absent · project ok(0 routes, .strata/kit/registry.yaml)
```

| 行 | 怎么读 |
|---|---|
| `strata · project …` | 在哪个项目、用哪个配置文件（profile）工作。可以看到第 3 课选的 `core.generic`，末尾的 `locale ko` 是第 3 课给出的 `--locale ko` |
| `must cards (12)` | 这次会话不能违反的规则。`adopted` 是在向导中采纳的卡片，`conditional` 是因为使用 vault 而自动打开的卡片 |
| `restart signal` | 对话长到这个程度，或同一个假设失败两次时，就整理、交接，然后转到新会话的基准 |
| `core revision` | 生成指引时工具包的版本。如果工具包之后有变化，它会和括号里的当前版本不同 |
| `next action` | 这次会话在做的工作。还没开始任何工作，所以是空的 |
| `machine` | 这台机器的别名（第 1 课确定的 `STRATA_ENV`）。用来记录交接中的未决事项需要在哪台机器上解决 |
| `resume` | 要接着做的交接（上一次会话留下的记录）。现在还没有，所以写着在问人之前先看仓库里的痕迹（笔记文件、`git log`） |
| `skill registry` | 把话语送往技能的路由表是从哪几层读取的 |

如果有想在所有项目里都一直采纳的卡片，就写进 `~/.strata/config.yaml` 的 `wizard.adopt_cards`。向导会一开始以已采纳的状态提出建议。

### 智能体的第一次回答

智能体的措辞每次略有不同，但包含的内容和顺序相同（有省略）：头部信息摘要、工作模式、要走哪个技能及理由，以及写文件前的确认请求。

```text
strata · shop-docs · core.generic · personal — must 12장, next action 없음, 핸드오프 없음
작업 모드: 여러 세션 — 기획·명세·구현까지 이어지고 오더가 생길 것입니다.
경로: 바깥 기획 원천(회의 메모)이 들어왔으므로 strata.planning 을 씁니다. 메모를 사실로 나눈 뒤 명세(strata.spec)로 갑니다.

상태를 바꾸기 전에 확인합니다.
- 목적: 이 세션의 상태 파일과 기획 묶음을 만든다
- 영향: shop-docs/.strata/local/active/session-2026-12-07-refund-policy.yaml (저장소에 올라가지 않는 로컬 파일),
        vault projects/shop-docs/planning/refund-2026-12/ (원문·사실 목록·대조표·정리본)
- 되돌림: 두 곳을 지우면 됩니다. 코드 저장소의 추적 파일은 아직 건드리지 않습니다
진행할까요?
```

用韩语记录的回答，意思是：“must 12 张，没有 next action，没有交接。工作模式：多会话——会一路贯穿规划、规格到实现，并会产生订单（order）。路径：进来的是外部规划来源（会议记录），所以使用 strata.planning；把记录拆成事实后再进入规格（strata.spec）。修改状态前先确认——目的：创建这次会话的状态文件和规划包；影响：一个不提交到仓库的本地文件，以及 vault 中的一个文件夹（原文、事实清单、对照表、整理稿）；回退：删掉这两处即可，代码仓库中被跟踪的文件暂时不动。要继续吗？”

读过目的、影响、回退，没问题就同意：

```text
> 好
```

智能体写好这次会话的状态文件（即下文“发生了什么”中的活动文件）后，头部信息的 `next action` 就会被填上。要确认智能体是否真的把状态留在了文件里，重新调出头部信息，只看那一行。

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" header . | grep "next action"
next action: 환불 정책 개정 메모를 기획 묶음으로 나눈다 (strata.planning) [active/session-2026-12-07-refund-policy.yaml] · mode multi-session
```

（`next action` 的韩语意思是“把退款政策修订记录拆成规划包”。）

确认：第一次回答以头部信息摘要开头，带理由说出了工作模式和技能名，并且在写任何文件之前展示了目的、影响、回退并询问，就对了。

## 发生了什么

- **入口技能先运行。** `AGENTS.md` 的第一条规则是“所有会话都从 `using-strata` 开始”。这个技能不亲自做事，只做两件事：用头部信息显示当前所处位置，把请求送到负责那项工作的技能。像会议记录这样未经整理的来源送到 `strata.planning`，编写验收标准（完成时必须成立的条件）送到 `strata.spec`，“做完了吗？”送到 `strata.verify`。
- **工作模式决定留下多少记录。** 只读的会话不留下任何文件。一旦修改文件，就升到单会话模式并写活动文件；像这次这样跨多个会话、会产生订单（order，把规格拆成工作单元的指示，第 7 课）的工作，就成为多会话模式，每次会话都留下交接。
- **活动文件**（`.strata/local/active/<名称>.yaml`）是记录这次会话在做什么的本地文件。智能体会把应用的会话 ID 写进 `harness_session_id`，所以即使对话被压缩或中断，头部信息也会重新找到同一个文件（第 10 课会确认）。内容很短：

  ```yaml
  harness_session_id: "<session-id>"
  session:
    date: "2026-12-07"
    mode: "multi-session"
    declared_scope: "환불 정책 개정 메모 → 기획 묶음 → 명세 → 안내 문서 수정"
    order_ref: null
  next_action: "환불 정책 개정 메모를 기획 묶음으로 나눈다 (strata.planning)"
  ```

  `declared_scope` 的意思是“退款政策修订记录 → 规划包 → 规格 → 修改说明文档”。

- **先问再改。** 因为 must 卡片 `rec.process.confirm-before-state-change` 是这样规定的。在写文件、提交、删除、外部调用等修改状态的操作之前，先展示目的、影响、回退并得到确认。只读时不询问。

从入口技能到各技能之间的完整流程见[技能与工作流程](../../concepts/skills-and-flow.md)。

## 遇到问题时

| 看到的现象 | 要做的事 |
|---|---|
| 看不到头部信息 | 检查插件是否已安装（`claude plugin list`）、`STRATA_KIT` 是否已设置。`STRATA_KIT` 指向没有工具包的位置时，会出现一行 `strata: no kit engine at … — unset STRATA_KIT to use the plugin's own, or point it at a strata-kit clone` |
| `strata: wizard header failed — …No module named 'yaml'` | 钩子用的不是工具包虚拟环境里的 python。在工具包文件夹中执行 `uv sync`，或把 `STRATA_PYTHON` 设为工具包的 `.venv/bin/python`。在这个项目里，也可以按第 3 课 `--answer runtime=uv-venv` 生成的 `.strata/kit/runtime/README.ko.md` 来设置 |
| 智能体不显示头部信息就直接回答 | 说“先 using-strata”。如果还是一样，确认你是否在有 `AGENTS.md`、`CLAUDE.md` 的文件夹中打开会话 |

## 下一课

[5. 从规划到规格](05-plan-to-spec.md) — 把粘贴的会议记录拆成事实清单，并把完成时必须成立的内容写成规格。
