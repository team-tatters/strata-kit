---
name: strata.handoff
description: Use when a session ends, when the task boundary is reached, before a context split or compaction, or when the user says handoff, wrap up, end session, save state. Keywords - handoff, ledger close, wrap up, end of session, pending, blocker.
---

# strata.handoff

```yaml
skill:
  id: strata.handoff
  version: '0.4'
  owner: builder
  triggers:
  - the session is ending or splitting
  - a task boundary is reached
  - the user asks for a handoff
  inputs:
  - this session's completed work, pending items, decisions, changed files
  - the latest ledger and active-task file
  outputs:
  - handoff document with completed, in_progress (blocker + unblocked_by), decisions_made, warnings, next_session
  - 'spine edges: orders, kb_updates'
  - distillation candidates (ids or none with reason)
  - publish step with explicit path list
  required_context:
  - rec.handoff.pending-has-blocker
  - rec.session.state-in-files
  allowed_tools:
  - read
  - write(handoff)
  - bash(handoff script, ledger close)
  validation:
  - every pending item has blocker and unblocked_by (`kb ledger validate <handoff file>` exits 0)
  - decisions_made lists DEC ids recorded this session
  - the publish step staged only the listed paths
  - distillation candidates or 'none' with a reason are present
  - where the manifest's revision lists carryover, the carry-over summary was rewritten whole and `kb carryover check <file>` exits 0
  - progress-state facts this session wrote to memory were proposed for the handoff; any removal was approved per fact and archived, not deleted
  - under an orchestrator (Quilt relays, approvals, flows), decisions_made cites the relay or approval id as each record's source, or says none (rec.decision.orchestrator-decisions-flow-to-records)
  failure_modes:
  - 'uncommitted decision records exist in an embedded project: warn and list them'
  - 'the coverage gate reports new divergence: fix or declare doc_change before closing'
  - 'the coverage gate grade is unresolved (FAIL or BLOCK): no-go — write the specification or a reasoned, dated override before closing'
```
<!-- strata-kit adapter | core_revision: e2e576f34255 | locale: all | 2026-12-18 -->

> Language: the session header names the locale (`locale xx`). When it is not `en`, read `i18n/<xx>.md` in this skill's folder and follow it in place of the body below — the same steps, translated.

## Overview

Writes the handoff that lets the next session continue without this conversation: what was done with evidence, what is pending and why, which decisions were recorded, what to watch, and what to distil into the personal core. Then records, verifies and publishes as three separate steps.

## When to use

At the end of a session, at a task boundary, before a split or compaction, or on request. How much to write depends on the work mode (using-strata): read-only writes no handoff; single-session writes one only when pending items remain; multi-session and orchestration write one at every session end.

## Process

1. Record: write completed (with files and evidence), in_progress (blocker and unblocked_by for each, and machine — the alias from env-config.yaml — when only one machine can unblock it; MB-strata-kit-2026-049), decisions_made (DEC ids), the judgement trail (what the person was asked and answered, judgements that were reversed and why, in a few lines, under the section of that name — DEC-2026-10-30-03), deviations (what the agent decided without an instruction or did differently from it, each with the instruction and why, or "none" — under the same section; constitution 1.3.0, DEC-2026-12-13-03), facts and hypotheses (confirmed facts with what confirmed them, assumptions not yet confirmed, discarded hypotheses with why — filled whenever the session ends on a restart signal: the conversation passed the token warning line, or attempts on one hypothesis were blocked twice; DEC-2026-10-31-11, session-splitting 5.1), warnings, next_session. Evidence: the handoff file. Under warnings, also name the flaky-list lines this session added or raised (`.strata/flaky-tests.yaml`, DEC-2026-12-16-05) and, when workers or batches ran, their run folders with the machine alias (`~/.strata/runs/<project>/<order-id>/<task-id>-<n>/`), never a harness job or scratch folder that goes with the job (DEC-2026-12-16-04). Run `"$STRATA_PYTHON" "$STRATA_KIT/kb" worktree list`: each worktree still open goes under in_progress with its order, task and pull request state (an untracked one under warnings), and the removed lines of `kb worktree cleanup` under completed (DEC-2026-12-17-01).
2. Spine: fill orders and kb_updates links. Every order named there carries what this session did on its tasks (status, date, commit, what differed) — `ledger validate` warns about an order whose file was not written during the session. Evidence: the frontmatter.
3. Distil: list distillation candidates for the personal core, or 'none' with the reason. Evidence: the candidates section.
4. Memory: run `"$STRATA_PYTHON" "$STRATA_KIT/kb" hygiene --memory` and look at the facts this session wrote or changed. Propose moving each progress-state fact (work at hand, what comes next, uncommitted changes, blockers) into in_progress or warnings of this handoff, and set `verified` to today on the facts the person confirms are still right. Removing a fact from memory is a separate question asked after the move: only for facts the person approves one by one, by moving the file to `_archive/` with `retired` and `retired_reason` and dropping its index line — never a plain delete (context-protocol §7, DEC-2026-10-31-16·17). Evidence: the proposal and the person's answers, or 'no memory written this session'.
5. Carry-over (only where the project manifest's `revision` lists `carryover`): rewrite the whole carry-over summary — the header names the file; `"$STRATA_PYTHON" "$STRATA_KIT/kb" carryover template` gives the five sections. Do not append: keep what still holds, drop what was settled, and give every item its source (decision id, session date, file path) or mark it as an assumption. Values in force are values two or more places in the code rely on; a rule given only by instruction leaves the list once a repository document states it (say where); an assumption leaves once the person confirmed it or a decision record carries it. Then run `"$STRATA_PYTHON" "$STRATA_KIT/kb" carryover check <file>` until it exits 0. Evidence: the check's output.
6. Verify: run the coverage gate, link check, uncommitted-record check, and `"$STRATA_PYTHON" "$STRATA_KIT/kb" ledger validate <handoff file>` on the handoff just written — it rejects an in_progress item without blocker and unblocked_by (DEC-2026-12-08-02); fix the item until it exits 0. Evidence: outputs. The gate's line 'unowned changed code N · candidates M · new spec needed K' (with the modules that need a specification of their own) goes into the handoff; its covers candidates wait in projects/<project>/_meta/covers-candidates.yaml (source: impact) until someone approves them and runs `"$STRATA_PYTHON" "$STRATA_KIT/kb" hygiene --covers-apply`. When the session changed knowledge rather than code (a concept, policy or decision), the gate also lists 'code to recheck (advisory)' — the covers of the specifications on the same topic nodes and the affects of superseded decisions; name in the handoff what was rechecked or why not. When the gate's grade is unresolved (a FAIL or BLOCK line; the script puts a 'no-go' line at the top of the handoff and on stderr), the session does not close as done: write the specification (strata.kb-update) or leave an override with reason and date in the Tier P gate-overrides.yaml, and name which one in the handoff (DEC-2026-10-29-08).
7. Publish: stage only the listed paths (handoff, ledger, mirrors) and commit through the session-end channel; report push success or failure truthfully. If the remote moved, never rebase or autostash over files this session did not write: publish this session's commits on top of the remote from a temporary clone, or stop and report the overlap. Before committing, read the project's commit rules: list the project root and read AGENTS.md, CLAUDE.md and any rules or notes file there (README, CONTRIBUTING, files named like *NOTES* or *RULES*); where a project or user rule differs from a harness default such as an attribution trailer, follow the project or user rule. When the push is refused because the vault diverged, `commit-push` with paths does this itself through `"$STRATA_PYTHON" "$STRATA_KIT/kb" vault-git publish MSG PATH...`: it puts the listed paths' committed content on the remote tip without touching the checkout, and when the remote changed one of those files too it pushes nothing and names the files to settle with their owner session (order 2026.12.16-01).

## Rationalizations

| Thought | Rebuttal |
|---|---|
| "'Waiting on user' is enough for the pending item." | Waiting for what, and what unblocks it? Write both or the item rolls over forever. |
| "I will commit everything in the vault." | Only this session's paths. Other sessions' changes are not yours to publish. |
| "Nothing to distil this time." | Say 'none' and why. The absence is information too. |

## Red flags

- A pending item without blocker.
- A publish that staged files you did not write.
- A handoff with no next_session value.
- Worker logs pointed at a job temp or scratch folder instead of the run folder.

## Verification

- Pending items complete: `"$STRATA_PYTHON" "$STRATA_KIT/kb" ledger validate <handoff file>` exits 0.
- Gate outputs in the reply.
- Published paths listed; push status truthful.
