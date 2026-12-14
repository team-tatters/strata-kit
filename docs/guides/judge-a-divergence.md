---
title: Judge a divergence between plan and build
status: ready   # draft | ready — only ready pages are published
translated_from: 1ad371225b15
---

# Judge a divergence between plan and build

## Summary

This page is for anyone who has to decide which side to trust when a planning document and the code say different
things. By the end you can queue a request for judgement, judge it as one of four kinds, and open the work that follows
from the judgement.

When a planning document and the code disagree, a person decides which side is wrong. The agent only gathers the
evidence and queues a request for judgement. Requests collect in one file per project
(`$STRATA_VAULT/projects/<p>/_meta/divergence-inbox.yaml`), and the person picks one of four judgements. Recording a
judgement moves the plan's review date to today, so a change already judged does not bring another request to recheck.

## What you need

- The path inside the vault of the planning document (`type: planning`) that diverged. For example
  `projects/shop-api/planning/refund/partial-refund.md`.
- Evidence of the divergence: a code location, a test result, a screen.
- The person who judges. For a gap in the plan it is the `owner` in the planning document's frontmatter, or you if there
  is none.

Kit commands on this page are written `"$STRATA_PYTHON" "$STRATA_KIT/…"`. A Claude Code session with the plugin sets both; outside a session, `sh <plugin>/hooks/run.sh where` shows them ([Install](../getting-started/01-install.md)).

## Steps

1. **Queue the request.** When a difference turns up while writing the specification (the implementation review in
   [Write a feature specification](write-a-spec.md)), the agent leaves a request. You can leave one yourself.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" divergence add --project shop-api \
       --planning projects/shop-api/planning/refund/partial-refund.md \
       --diff "Shipping is never refunded" \
       --evidence "RefundCalculationService has no shipping step"
   ```

   ```text
   추가: DV-1
   ```

   `DV-1` in the output is this request's number; you use it when you judge. If there is a specification of what that
   code does now (an as-built specification — "as-built specification" in the [glossary](../glossary.md)), add
   `--spec <path>`.

   Requests also come from the coverage check at session end. When code owned by an already implemented plan changes,
   the check emits a "recheck" row, and running it as `kb coverage-gate --divergence-inbox` queues that row as a
   request in the same file.

2. **Look at the pending requests.**

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" divergence list --project shop-api
   ```

   ```text
   DV-1 [pending] projects/shop-api/planning/refund/partial-refund.md ↔ -: Shipping is never refunded
   대기 1 · 전체 1 — $STRATA_VAULT/projects/shop-api/_meta/divergence-inbox.yaml
   ```

   One line is one request. Left of `↔` is the planning document, right of it the linked specification, and `-` means no
   specification was attached. The count on the last line is how many requests are not judged yet. `--all` also shows
   the judged requests, and `"$STRATA_PYTHON" "$STRATA_KIT/kb" divergence count --project shop-api` prints
   only the number pending.

3. **Judge.** Pick one of four and name who judged.

   | Judgement | Meaning | What to do next |
   |---|---|---|
   | `consistent` | The file changed, but the behaviour the plan describes did not | Nothing. Only the review date changes |
   | `doc_stale` | The code is right | Bring the planning document or the as-built specification up to the code (`strata.kb-update`, `strata.spec`) |
   | `plan_gap` | The plan missed this case | Ask the plan's owner to fill it in, and once answered, fix the plan with `strata.spec` |
   | `impl_defect` | The code is wrong | Open a bug task that brings the implementation into line with the plan (`strata.order`) |

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" divergence judge --project shop-api DV-1 \
       --as impl_defect --by alice --note "open a bug task for the shipping refund"
   ```

   ```text
   DV-1 판정: 구현 결함 (alice, 2026-12-07) — 다음: 구현을 기획에 맞추는 버그 태스크를 연다 — strata.order
   ```

   The "다음" (next) at the end of the output is the last column of the table above. The judgement alone does not finish
   the work, so open what it names next.

4. **Fix the planning document's implementation status.** A judgement only sets the planning document's
   `implementation.reviewed` to today. `implementation.status` (implemented, partial, diverged and so on) is updated by
   the agent to match the judgement, in the implementation review step of `strata.spec`. In the example above,
   `diverged` is right until the defect is fixed.

### How a judgement clears the request to recheck

One judgement keeps the same question from coming back because of the review date.

- For a plan marked implemented (`implementation.status: implemented`), when code owned by its specification changes
  within the check's period (by default, from the day the session started), the coverage check emits a row
  "구현됨인데 코드가 바뀜 — 재대조" (implemented, but the code moved — recheck).
- A plan whose review date (`implementation.reviewed`) is on or after the start of that period, however, is taken as
  already compared with these changes and is left out. Because a judgement moves this date to today, the next session
  asks only about changes made after it.
- Recheck rows follow the project's `coverage` grade. When that grade is `default` or `block`, an unjudged recheck
  blocks the session from closing.
- Judgements stay in the request file as they are. When the check adds new requests to the same file, it never erases a
  judgement a person wrote.

## Check that it worked

- `kb divergence count --project <p>` is 0, or every remaining request has someone named to judge it.
- The judged planning document's `implementation.reviewed` is the day of the judgement, and its
  `implementation.status` matches the judgement.
- For an implementation defect there is a bug task; for a gap in the plan, a request sent to the owner; for a stale
  document, the corrected document.

## Read next

- [Specifications and convergence](../concepts/specs-and-convergence.md) — how the plan, the desired specification and
  the as-built specification come to agree
- [Write a feature specification](write-a-spec.md) — the implementation review step, where divergences are first found
- [Promote a grade](promote-a-grade.md) — deciding whether unjudged requests should block the session from closing
