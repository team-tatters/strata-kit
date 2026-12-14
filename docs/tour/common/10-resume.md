---
title: "10. Resume in the next session"
sidebar: { order: 10 }
status: ready   # draft | ready — only ready pages are published
translated_from: 9fcea7e51437
---

# 10. Resume in the next session

## What you will do in this lesson

In lesson 9 you closed the session with a handoff. In this lesson you open a new session the next day. The agent remembers nothing of yesterday's conversation, yet it starts again where you stopped, from the **[header](../../glossary.md)** shown at session start and yesterday's handoff alone.

Resuming comes in two kinds. One is carrying on between sessions, as here. The other is not losing the work in progress inside one session when the app shortens a long conversation — **[compaction](../../glossary.md)**. By the end you will know what the agent reads to come back in both cases, and the common course is complete.

## Try it

```sh
$ cd ~/workspace/shop-docs
$ claude
```

```text
> Let's pick up where we left off
```

The agent reads the header, opens the handoff that `latest.md` points to, checks the in-progress items, and writes a new **active file** for this session. An active file is a state file, local to this machine, recording what one session is doing right now (`.strata/local/active/`).

If Claude Code compacts the conversation during the session, the plugin's hook (a command the app runs automatically at a given moment) leaves a snapshot just before, and the header shown again after compaction points to this session's active file. The command the hook calls is `"$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" pre-compact`. You do not need to run it yourself.

## What you should see

### The new session's header

Compared with the header you first saw in lesson 4, only the lines that changed are shown (abridged). Look at the last line.

```text
strata · project shop-docs · profile core.generic · domain personal · locale ko
…
next action: 환불 정책 개정 메모를 기획 묶음으로 나눈다 (strata.planning) [active/session-2026-12-07-refund-policy.yaml] · mode multi-session
machine: <machine> (registered) — records and pending items carry this alias
latest handoff next: 기획 묶음 refund-2026-12 를 strata.review 로 새 컨텍스트에서 검사하고, 사유 칸 건을 alice 에게 묻는다 [sessions/session-2026-12-07-refund-policy.md]
```

- The `resume: no handoff …` line from lesson 4 has become **`latest handoff next:`**. The `next_session` written when closing in lesson 9 appears as it is.
- Because this session has no active file yet, `next action` shows the most recent active file (yesterday's session's) with its file name. It is stale: the next step yesterday's session first wrote is still there. Closing a handoff does not change the active file, so between sessions you read where to continue from `latest handoff next`, not from `next action`. Once this session writes its own active file, `next action` also changes to today's work.

### The agent's first answer (abridged)

The agent names yesterday's two in-progress items as they were and separates what can be done now from what waits on the person's answer: the fresh-context review of the planning bundle can be done now, since this session is that fresh context; the reason-field suggestion waits on alice. It then asks whether to create this session's state file and start.

```text
strata · shop-docs · core.generic · personal — 핸드오프 session-2026-12-07-refund-policy 에서 이어 갑니다.
진행 중 두 항목:
  1. 기획 묶음 refund-2026-12 를 새 컨텍스트에서 검사 — 이 세션이 그 새 컨텍스트입니다. 지금 할 수 있습니다.
  2. 사유 칸 의견 — alice 가 주문 서비스 쪽으로 넘길지 정해야 풀립니다. 정하셨나요?
작업 모드: 단일 세션. 경로: strata.review (묶음 검사만 요청)
이 세션의 상태 파일 .strata/local/active/session-2026-12-08-refund-review.yaml 을 만들고 시작할까요?
```

Once you agree, the agent writes the active file. `resumed_from` records yesterday's handoff as its source, and `harness_session_id` holds the id that identifies this session.

```yaml
harness_session_id: "<session-id>"
session:
  date: "2026-12-08"
  mode: "single-session"
  declared_scope: "기획 묶음 refund-2026-12 를 새 컨텍스트에서 검사"
  resumed_from: "sessions/session-2026-12-07-refund-policy.md"
next_action: "기획 묶음 refund-2026-12 를 strata.review 로 검사한다"
```

### The snapshot before compaction

When compaction happens during the session, the hook leaves lines like these ("Compaction 스냅샷 저장", compaction snapshot saved; on restore, read the active file).

```text
📸 Strata: Compaction 스냅샷 저장 — <시각>
   복원 시 .strata/local/active/session-2026-12-08-refund-review.yaml 참조
```

The snapshot (`.strata/local/last-compaction.yaml`) lists the files the agent rereads after compaction, in order.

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

After compaction the header picks only **this session's** active file. Yesterday's file is only counted, as `1 other`.

```text
next action: 기획 묶음 refund-2026-12 를 strata.review 로 검사한다 [active/session-2026-12-08-refund-review.yaml, 1 other] · mode single-session
latest handoff next: 기획 묶음 refund-2026-12 를 strata.review 로 새 컨텍스트에서 검사하고, 사유 칸 건을 alice 에게 묻는다 [sessions/session-2026-12-07-refund-policy.md]
```

If another session that never wrote an active file is compacted, it does not borrow someone else's active file; it just says it has none of its own.

```text
next action: (no active file for this session, 2 other session file(s) not used)
```

Check: you are done when the new session's first answer names the handoff's in-progress items as they were, and after compaction the header's `next action` points to this session's active file.

## What happened

- **Memory lives in files, not in the conversation.** This is set by the must card `rec.session.state-in-files`. What the agent read in this lesson — the header, `latest.md`, the order, the decision record, the spec — was all left as files in lessons 1 to 9. So whichever agent or machine opens it, it starts from the same place.
- **There are two kinds of resuming.** Between sessions the handoff (`latest handoff next`) does the work; within a session, compaction is covered by the active file and the snapshot. The active file recognises its own session through `harness_session_id`, so even when several sessions run in the same repository at once, none picks up another's work after compaction.
- **When there is no handoff.** The header's `resume:` line says where it looked, and suggests checking the repository's note files and `git log` before asking the person (lesson 4).
- **To see one topic at a glance, open its node page.** When the index is built, the vault's `projects/shop-docs/nodes/refund.md` gathers the `refund` topic's spec, decisions, planning and work history on one page (sections 최종형상 final shape, 결정 decisions, 작업이력 work history). It is a generated page, so you only read it.

  ```text
  ## 최종형상
  - **[[refund-guide]]** (specification, active, updated 2026-12-07) — paths 2
  ## 결정
  - **[[DEC-2026-12-07-01]] (현행)** 2026-12-07 — 환불 신청 기한
  ## 작업이력
  - 2026-12-07 [[session-2026-12-07-refund-policy]] — doc_change 선언 없음
  ```

## If you get stuck

| What you see | What to do |
|---|---|
| No `latest handoff next:` line | Check that `STRATA_VAULT` is set and that `sessions/latest.md` exists. If the handoff's `next_session` is empty, the line does not appear |
| `next action` points at yesterday's work | This session has no active file yet. The agent writes one before it starts work that changes files |
| `no active file for this session` after compaction | This session's active file has no `harness_session_id`, or a different one. Have the agent write the harness session id |
| `latest handoff pending for other machines: …` | Items left in yesterday's handoff that can only be unblocked on other machines. They are not this machine's work |

## Next lesson

That is the end of the common course. You have gone once around the loop: install, planning, spec, decision, building, verification, handoff and the next session.

- To move on to a project with code, go to the [web course](../web/01-profile.md) (Next.js) or the [API course](../api/01-profile.md) (Kotlin and Spring). Both assume you finished this course and cover only what changes with the stack, such as choosing a profile and checking layers.
- To apply it to your own project right away, start with [Bring it into a project](../../guides/set-up-a-project.md). Each step you tried in this course is covered in more detail in how-to guides such as [Record a decision](../../guides/record-a-decision.md) and [Handoff and resuming](../../guides/handoff-and-resume.md).
- If you wonder why it is shaped this way, start with [The big picture](../../concepts/overview.md).
