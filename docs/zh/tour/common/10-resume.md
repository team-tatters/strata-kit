---
title: "10. 在下一次会话中继续"
sidebar: { order: 10 }
status: ready   # draft | ready — 只有 ready 页面会公开
translated_from: 9fcea7e51437
---

# 10. 在下一次会话中继续

## 本课要做的事

第 9 课用交接关闭了会话。本课在第二天打开一个新会话。智能体完全不记得昨天的对话，但仅凭会话开始时显示的
**[头部信息](../../glossary.md)**和昨天的交接，就能从停下的地方重新开始。

继续有两种情况。一种是像这样把会话与会话衔接起来；另一种是在一个会话之内，即使应用为缩短长对话而进行了
**[上下文压缩](../../glossary.md)**，也不丢失手头的工作。学完本课，你会知道这两种情况下智能体读了什么才回到原处，通用课程也到此结束。

## 动手试试

```sh
$ cd ~/workspace/shop-docs
$ claude
```

```text
> 接着做吧
```

智能体读取头部信息，打开 `latest.md` 指向的交接，确认进行中事项，然后为本会话新写一个**活动文件**。
活动文件是记录某个会话此刻在做什么的、仅限本机的状态文件（`.strata/local/active/`）。

会话进行中如果 Claude Code 做了上下文压缩，插件的钩子（在应用的特定时刻自动运行的命令）会在压缩前留下快照，
压缩后重新显示的头部信息会指向本会话的活动文件。钩子调用的命令是
`"$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" pre-compact`，不需要另外运行。

## 看到这些就对了

### 新会话的头部信息

与第 4 课第一次看到的头部信息相比，这里只摘出了变化的行（节选）。要看的是最后一行。

```text
strata · project shop-docs · profile core.generic · domain personal · locale ko
…
next action: 환불 정책 개정 메모를 기획 묶음으로 나눈다 (strata.planning) [active/session-2026-12-07-refund-policy.yaml] · mode multi-session
machine: <machine> (registered) — records and pending items carry this alias
latest handoff next: 기획 묶음 refund-2026-12 를 strata.review 로 새 컨텍스트에서 검사하고, 사유 칸 건을 alice 에게 묻는다 [sessions/session-2026-12-07-refund-policy.md]
```

- 第 4 课的 `resume: no handoff …` 一行变成了 **`latest handoff next:`**。第 9 课关闭时写下的 `next_session`
  原样显示在这里。
- `next action` 因为本会话还没有活动文件，所以显示最近的活动文件（昨天会话的那份）及其文件名。
  这是昨天会话最初写下的下一步原样留着，内容已经过时。关闭交接并不会改变活动文件，所以会话之间要接着做的地方，
  读的是 `latest handoff next` 而不是 `next action`。写好本会话的活动文件之后，`next action` 也会变成今天的工作。

### 智能体的第一个回答（节选）

智能体原样点出昨天的两个进行中事项，并把现在就能做的和需要等人回答的分开说明：在新上下文中检查规划包现在就能做，
因为本会话就是那个新上下文；原因栏的意见要等 alice 决定。然后它询问是否创建本会话的状态文件并开始。

```text
strata · shop-docs · core.generic · personal — 핸드오프 session-2026-12-07-refund-policy 에서 이어 갑니다.
진행 중 두 항목:
  1. 기획 묶음 refund-2026-12 를 새 컨텍스트에서 검사 — 이 세션이 그 새 컨텍스트입니다. 지금 할 수 있습니다.
  2. 사유 칸 의견 — alice 가 주문 서비스 쪽으로 넘길지 정해야 풀립니다. 정하셨나요?
작업 모드: 단일 세션. 경로: strata.review (묶음 검사만 요청)
이 세션의 상태 파일 .strata/local/active/session-2026-12-08-refund-review.yaml 을 만들고 시작할까요?
```

得到确认后，智能体写下活动文件。`resumed_from` 里记下昨天的交接作为来源，`harness_session_id` 里写入识别本会话的 ID。

```yaml
harness_session_id: "<session-id>"
session:
  date: "2026-12-08"
  mode: "single-session"
  declared_scope: "기획 묶음 refund-2026-12 를 새 컨텍스트에서 검사"
  resumed_from: "sessions/session-2026-12-07-refund-policy.md"
next_action: "기획 묶음 refund-2026-12 를 strata.review 로 검사한다"
```

### 压缩前的快照

会话中发生上下文压缩时，钩子会留下这样几行（`Compaction 스냅샷 저장`，即已保存压缩快照；恢复时参照活动文件）。

```text
📸 Strata: Compaction 스냅샷 저장 — <시각>
   복원 시 .strata/local/active/session-2026-12-08-refund-review.yaml 참조
```

快照（`.strata/local/last-compaction.yaml`）里写着压缩后智能体要重新读取的文件及其顺序。

```yaml
compaction:
  occurred_at: "<시각>"
  warning: |
    Compaction이 발생했습니다.
    대화 내역이 요약되었을 수 있습니다.
    다음 파일을 참조하여 컨텍스트를 복원하세요:
    - .strata/local/active/session-2026-12-08-refund-review.yaml
    - .strata/local/session-plan.yaml
    - ~/workspace/shop-docs/.strata/decisions.yaml

recovery_steps:
  - ".strata/local/active/session-2026-12-08-refund-review.yaml 에서 현재 진행 중인 태스크 확인"
  - "session-plan.yaml 에서 세션 실행 계획 확인"
  - "decisions.yaml 에서 이번 세션의 결정 사항 확인"
  - "필요한 참조 파일만 최소한으로 다시 로드"
```

压缩后的头部信息只挑选**本会话的**活动文件。昨天的文件只以 `1 other` 计数。

```text
next action: 기획 묶음 refund-2026-12 를 strata.review 로 검사한다 [active/session-2026-12-08-refund-review.yaml, 1 other] · mode single-session
latest handoff next: 기획 묶음 refund-2026-12 를 strata.review 로 새 컨텍스트에서 검사하고, 사유 칸 건을 alice 에게 묻는다 [sessions/session-2026-12-07-refund-policy.md]
```

没有写活动文件的其他会话遇到上下文压缩时，不会拿别人的活动文件来用，只会说明自己没有活动文件。

```text
next action: (no active file for this session, 2 other session file(s) not used)
```

确认：新会话的第一个回答原样点出交接里的进行中事项，压缩后头部信息的 `next action` 指向本会话的活动文件，就算完成。

## 发生了什么

- **记忆不在对话里，而在文件里。** 这是 must 卡片 `rec.session.state-in-files` 规定的。本课中智能体读的是头部信息、
  `latest.md`、订单文件、决策记录、规格——都是第 1~9 课留成文件的东西。所以换一个智能体或换一台机器打开，也会从同一个地方开始。
- **继续有两种。** 会话与会话之间靠交接（`latest handoff next`），一个会话之内的上下文压缩靠活动文件和快照。
  活动文件用 `harness_session_id` 识别自己的会话，所以即使同一个仓库里同时运行多个会话，压缩后也不会接着做别人的工作。
- **没有交接时。** 头部信息会在 `resume:` 一行里说明找过哪里，并提示在问人之前先看仓库里的笔记文件和
  `git log`（第 4 课）。
- **想一眼看清一个主题，就打开节点页面。** 建立索引后，vault 的 `projects/shop-docs/nodes/refund.md` 会把
  `refund` 主题的规格、决策、规划、工作日志汇集到一页上。这是生成的页面，只读不改。

  ```text
  ## 최종형상
  - **[[refund-guide]]** (specification, active, updated 2026-12-07) — paths 2
  ## 결정
  - **[[DEC-2026-12-07-01]] (현행)** 2026-12-07 — 환불 신청 기한
  ## 작업이력
  - 2026-12-07 [[session-2026-12-07-refund-policy]] — doc_change 선언 없음
  ```

## 遇到问题时

| 看到的内容 | 怎么做 |
|---|---|
| 没有 `latest handoff next:` 这一行 | 检查是否设置了 `STRATA_VAULT`，以及 `sessions/latest.md` 是否存在。如果交接的 `next_session` 为空，这一行不会出现 |
| `next action` 指向昨天的工作 | 因为本会话还没有活动文件。智能体会在开始修改文件之前新写一份 |
| 压缩后出现 `no active file for this session` | 本会话的活动文件里没有 `harness_session_id`，或者与当前不符。让智能体写上运行环境的会话 ID |
| `latest handoff pending for other machines: …` | 这是昨天交接的剩余工作中只能在其他机器上解除的事项。不是这台机器的工作 |

## 下一课

通用课程到此结束。从安装开始，经过规划、规格、决策、实现、验证、交接，再到下一次会话，完整走了一圈。

- 想转到有代码的项目，就去 [Web 课程](../web/01-profile.md)（Next.js）或 [API 课程](../api/01-profile.md)（Kotlin · Spring）。
  这两门课程假定你已学完本课程，只讲选择配置文件、层检查这类随技术栈而不同的部分。
- 想直接用在自己的项目上，就从[引入到项目中](../../guides/set-up-a-project.md)开始。本课程里做过的每件事，
  在[记录决策](../../guides/record-a-decision.md)、[交接与继续](../../guides/handoff-and-resume.md)
  这样的方法文档里都有更详细的说明。
- 想知道为什么是这样的设计，就从[全局概览](../../concepts/overview.md)开始。
