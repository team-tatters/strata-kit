---
title: Handoff and resuming
status: ready   # draft | ready — only ready pages are published
translated_from: d01c864bfe87
---

# Handoff and resuming

## Summary

This page is for anyone closing a session with an agent, or picking a closed session up again the next day. By the end
you can leave a handoff the next session can carry on from as it is, and check that the new session came back to the
same place.

When you close a session, leave a handoff in the vault. A handoff is written so that the next session, which does not
know this conversation, can carry on as it is: what was done and its evidence, what is unfinished and what blocks it,
the decisions recorded, and what to watch out for next. Every unfinished item always carries **what blocks it** and
**what will unblock it**. When the next session starts, it reads the last handoff and the next action in the header and
starts from there. When the conversation grows long and the app compacts it (shortens the conversation), a hook has
written the progress to a file just before, so the session comes back the same way.

## What you need

- A project that has guidance, and `STRATA_VAULT`.
- The evidence of what was done this session (test output, changed files) and the ids of the decisions recorded.

Kit commands on this page are written `"$STRATA_PYTHON" "$STRATA_KIT/…"`. A Claude Code session with the plugin sets both; outside a session, `sh <plugin>/hooks/run.sh where` shows them ([Install](../getting-started/01-install.md)).

## Steps

1. **Ask for a handoff.** Say "handoff" or "wrap up the session" to the agent and the `strata.handoff` skill takes it.
   The skill first creates the handoff skeleton (a file with only the section headings) and runs the session-end checks
   with it. You can also do the same with the command yourself.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" handoff refund-partial "partial refund calculation"
   ```

   ```text
   clean — ~/workspace/shop-api/.strata/decisions 미커밋 레코드 없음
   커버리지 게이트 — shop-api (since 2026-12-07)
     명세 없는 변경 코드 0 · 후보 0
     …
   📝 핸드오프 생성: $STRATA_VAULT/projects/shop-api/sessions/session-2026-12-07-refund-partial.md
   핸드오프는 vault(Tier V)에 작성됩니다 — 프로젝트 repo 커밋 불필요.
   Builder가 내용을 채운 뒤 vault 동기화가 실행됩니다.
   링크 검사: 전체 위반 0건 (없음) · … · 새 위반 0건 · 고쳐짐 0건
   ✅ 핸드오프 준비 완료
   ```

   The first argument is a kebab-case name and the second the topic. The first line says whether any decision records
   are uncommitted (`clean` means none), and after it three things in the output are worth reading. The coverage gate line tells you whether any code changed without a specification, the creation line where the skeleton
   was written, and the link check line whether this session broke any document links. "Tier V" means a vault-side
   record, which is why the output adds that nothing needs committing to the code repository
   ([glossary](../glossary.md)). The skeleton is written to `sessions/`, and `sessions/latest.md` points to it.

2. **Fill in the sections.** The skeleton has seven sections, each a YAML block.

   | Section | What goes in it |
   |---|---|
   | Done | Finished work, files created and changed, whether tests passed |
   | In progress | For each unfinished item, `blocker` (what blocks it) and `unblocked_by` (what will unblock it), and the next steps |
   | Decisions | Only the ids of the decisions recorded this session. The records hold the content |
   | Judgement trail | What the person was asked and answered, judgements that were reversed and why |
   | Facts and hypotheses | Confirmed facts (and what confirmed them), assumptions not yet confirmed, discarded hypotheses and why they were discarded |
   | Cautions | Warnings the next session needs. If code changed and its specification was not updated, the reason too |
   | next_session | The next session's file name, or `none` with the reason. Never closed empty |

   Do not write a pending item that only says "waiting". If you do not know what it waits for, the item only rolls over
   from session to session.

   ```yaml
   in_progress:
     - description: "shipping refund rule"
       blocker: "we do not know whether the payment provider supports partial cancellation of shipping"
       unblocked_by: "alice brings back the provider's answer"
       next_steps: ["record a decision from the answer", "add refund calculation tests"]
   ```

   When the session ends because the conversation passed the token warning line or the same hypothesis was blocked twice,
   the facts and hypotheses section must be filled. That keeps the next session from picking up a hypothesis already
   discarded.

3. **Handle the session-end checks.** If the coverage check reports code that changed without a specification, update
   the specification that owns that code, or write `doc_change: none` and `doc_change_reason` in the handoff's
   frontmatter to state that the shape did not change so no document was updated. If the check's grade is `default` or
   `block` and a failing line appears, a "no-go" is put at the top of the handoff and the session does not close as
   done. Then write the specification, or leave an override with a reason and an expiry date, and say in the handoff
   which you chose. Grades and overrides are covered in [Promote a grade](promote-a-grade.md).

4. **Publish.** The skill commits to the vault only the paths this session wrote, and reports truthfully whether the
   push succeeded. In an embedded project the decision records have to be committed separately in the repository.

5. **(If several sessions share a record) close the ledger.** When several sessions split one order, the progress goes
   into a shared session ledger (a progress file several sessions append to in turn). When you close it, always name
   the next session, and use `validate` to check that no field is missing.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" ledger close <ledger file> --next <next session file|none> --reason "<reason>"
   "$STRATA_PYTHON" "$STRATA_KIT/kb" ledger validate <ledger file>
   ```

### How the next session carries on

When you open a new session, the header comes first. Two of its lines are about carrying on.

- `next action:` — the next action read from this session's active file (`.strata/local/active/`). Without an active
  file, it says so.
- `resume:` — where the last handoff (`sessions/latest.md`) is. Without a handoff or an active file, it says to look at
  the repository's note files, `git log` and branches before asking.

The entry skill (`using-strata`) shows this header as it is and sends the next piece of work to the right skill. All you
need to say is "carry on".

### When compaction happens

Just before the harness (an agent app such as Claude Code) shortens a long conversation, the plugin's pre-compaction hook (`kb pre-compact`) writes where
the current active file is and the decision index to `.strata/local/last-compaction.yaml`. The hook never blocks
compaction. After compaction, the header comes back as a short restore note ("restored after compaction" and the next
action), and the agent recovers the progress from that file. This is why state belongs in files, not in the
conversation. If the session has grown long enough for compaction to repeat, it is better to hand off at a task
boundary and open a new session.

## Check that it worked

- `$STRATA_VAULT/projects/<p>/sessions/latest.md` points to this handoff.
- Every in-progress item has `blocker` and `unblocked_by`, and `next_session` is not empty.
  `"$STRATA_PYTHON" "$STRATA_KIT/kb" ledger validate <handoff file>` prints `✅ valid 핸드오프`. If an in-progress item
  lacks either field, it prints `❌ invalid 핸드오프` and points to that item.
- The decisions section has the ids of all decisions recorded this session.
- When you open a new session, the header's `resume:` line points to this handoff.

## Read next

- [Your first session](../getting-started/03-first-session.md) — how to read the header
- [Where records live](../concepts/where-records-live.md) — why the active file is local and the handoff is in the vault
- [Record a decision](record-a-decision.md) — how to get the ids that go into the handoff's decisions
- [Promote a grade](promote-a-grade.md) — when the session-end check gives a no-go
