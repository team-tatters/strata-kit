---
title: Write a feature specification
status: ready   # draft | ready — only ready pages are published
translated_from: 2e5e9d375632
---

# Write a feature specification

## Summary

This page is for anyone who has settled on a feature to build and wants to turn it into a specification an agent can
implement. By the end you can tidy the planning source, write acceptance criteria with evidence, and, once the
implementation is done, leave the specification that owns the code. Why there are three separate documents is
explained in [Specifications and convergence](../concepts/specs-and-convergence.md).

A feature passes through three documents. The **planning document** organises a planning source that came from outside;
the **desired specification** is written inside that planning document (goals, scope, acceptance criteria with their
evidence, constraints, open questions, and the list of differences from today); and the **as-built specification**
describes the current behaviour once the implementation is done. The planning document's `implementation` block points
to the as-built specification, and the as-built specification owns the code it describes through `covers`. Because of
this chain, when code changes, the checks can find which specification and which plan need another look.

## What you need

- A planning source: meeting notes, a ticket, a document exported from a planning tool, an idea note — any of them.
- The project's place in the vault (`$STRATA_VAULT/projects/<p>/`) and the project's list of topic nodes
  ([glossary](../glossary.md)) (`_meta/toc.yaml`).
- The location of the as-built documents for the area this feature touches, if there are any. If there are none, you
  write a new one in the last step.

Kit commands on this page are written `"$STRATA_PYTHON" "$STRATA_KIT/…"`. A Claude Code session with the plugin sets both; outside a session, `sh <plugin>/hooks/run.sh where` shows them ([Install](../getting-started/01-install.md)).

## Steps

1. **If the source is raw, organise it into a planning bundle.** Tell the agent "turn this into a planning document" and
   the `strata.planning` skill takes it. The result is one folder, `planning/<bundle>/`.

   | Place | What it holds |
   |---|---|
   | `source/` | The source text. Never edited |
   | `audit/facts.md` | The source split into one fact per row |
   | `audit/coverage.md` | Where each fact went (which rule of a refined document, a defect, code, background, a duplicate, out of scope, and so on) |
   | `*.md` directly in the bundle | The refined documents (PRD, technical specification). These are the only ones the agent reads |

   Refined documents carry no code expressions such as tables, classes or API paths. Such facts are sent to `code` in the
   crosswalk. When you are done, run the check to see that no fact is left without a destination or counted twice.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" planning check "$STRATA_VAULT/projects/shop-api/planning/refund-v2"
   ```

   ```text
   refund-v2: 사실 2행 · 대조표 2행
     묶음 전체에서 답하지 않은 축: 동일성, 소멸, 충돌 (참고)
     문제 없음
   ```

   A last line of "문제 없음" (no problems) means it passed. The axes on the middle line are those of the five
   questions a rule must answer (identity, time, derivation, expiry, conflict) that no fact in the whole bundle answers;
   they are reported for reference only and do not fail the check.

   `"$STRATA_PYTHON" "$STRATA_KIT/kb" planning impact <bundle>` writes the specifications, code, decisions and other planning on
   the same topic nodes into `audit/impact.md`, showing whether this plan collides with work that already exists. If the
   source is already a single organised planning document, skip this step.

2. **Write the desired specification.** Say "write the acceptance criteria" and the `strata.spec` skill reads the
   planning document and the related as-built documents and writes into the planning document:

   - the goals and the scope (what is in and what is left out);
   - the acceptance criteria. Each criterion states what proves it (a test name, a command's output, a screen). A
     criterion whose evidence you cannot name is not a criterion yet;
   - the constraints that come from the cards and the constraint registry;
   - the open questions, and who answers each.

3. **Write the differences from today.** Write one line for each point where what you want differs from what the system
   does now. Keep the list even when there is no difference, saying "none". A criterion that can only be settled by a
   new architecture decision is not settled here; mark it and hand it to [Record a decision](record-a-decision.md).

4. **Fill in the implementation review block.** For every planning document written or changed in this session, fill
   in `implementation` in its frontmatter.

   ```yaml
   implementation:
     status: partial              # implemented · partial · diverged · not-implemented · superseded
     reviewed: 2026-12-07         # the day it was reviewed
     spec: "[[kb-shop-api-refund]]"   # the as-built specification that owns this feature's code
   ```

   Never leave `status` as `unreviewed`. If no specification owns the code yet, do not silently leave `spec` empty;
   write one line in the difference list saying "no specification owns this code". The coverage check follows `spec`
   backwards from changed code to find the plan, so a plan without `spec` is invisible to the check. In the `## 구현 검토`
   (implementation review) table at the end of the body, write for each item what the plan said, what the
   implementation does, the difference (none, different, not implemented) and the evidence.

5. **Implement.** Once the desired specification is approved, `strata.order` splits it into tasks and
   `strata.build-task` implements them one task at a time. The evidence written in the acceptance criteria becomes the
   evidence of completion as it is.

6. **Write the as-built specification.** When the implementation is done, write the current behaviour into a knowledge
   document. Do not write future requirements as if they were implemented. This document is a `type: specification`
   document under `knowledge-base/`, and declares through `covers` the code surfaces it is the source of truth for.

   ```yaml
   ---
   title: "Partial refund"
   id: kb-shop-api-refund
   type: specification
   project: shop-api
   status: active
   nodes: ["orders.refund"]
   sources: ["[[session-2026-12-07-refund-partial]]"]
   covers:
     paths: ["src/main/kotlin/com/example/order/refund/"]
     symbols: ["RefundCalculationService"]
     endpoints: ["POST /v1/orders/{id}/refunds"]
     tables: ["refund_items"]
   created: 2026-12-07
   ---
   ```

   The four keys of `covers` are path prefixes, class and function names, `METHOD path` prefixes, and table names. Write
   units that stay stable when moved, such as packages and modules, not individual files, and let one document alone own
   each surface. A document that merely mentions the code uses `related` instead of `covers`. When this code changes
   later, `strata.kb-update` edits this document in place, or, if the shape did not change, leaves `doc_change: none`
   and a reason in the session record.

## Check that it worked

- Every acceptance criterion of the desired specification has its evidence, and there is a difference list and a list
  of open questions (with who answers each).
- The planning document's `implementation.status` is not `unreviewed`, and `spec` points to the as-built specification
  or the difference list has a line saying no specification owns the code.
- If you wrote a planning bundle, `kb planning check` says "문제 없음" (no problems).
- When the session closes, the summary line of the coverage check (`kb coverage-gate`, which the handoff runs) reads
  "명세 없는 변경 코드 0" (unowned changed code 0).

## Read next

- [Specifications and convergence](../concepts/specs-and-convergence.md) — why the three documents are separate and how
  they come to agree
- [Judge a divergence between plan and build](judge-a-divergence.md) — when the implementation review finds a difference
- [Document format](../reference/document-format.md) — all the frontmatter fields
