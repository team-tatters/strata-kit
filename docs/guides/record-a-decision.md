---
title: Record a decision
status: ready   # draft | ready — only ready pages are published
translated_from: 073b36a8bf18
---

# Record a decision

## Summary

This page is for anyone who, while working with an agent, has just settled on "from now on we do it this way". By the
end you can record the decision, later supersede or take back a decision that changed, and check that the record was
kept properly.

A decision that binds future code (layer placement, a contract, where data lives, a policy, a tool choice) is recorded
with `kb decision add` in the same session it is made. One decision becomes one file, and the alternatives you weighed
but did not choose, and the background you consulted, are kept with it. A recorded decision is never edited. When it
changes, a new decision **supersedes** the old one; when it is taken back with no decision to replace it, it is
**withdrawn**. The decision list and the vault's decision notes are regenerated from the records automatically, so they
are never edited by hand.

## What you need

- A project that has guidance ([Bring it into a project](set-up-a-project.md)). Run the commands in the project folder
  or add `--project-dir <project>`.
- The environment variable `STRATA_VAULT` must point at the vault, because the decision notes people read are created
  there at the same time.
- A decision you can state in one sentence, its reason, and the alternatives you weighed.

Kit commands on this page are written `"$STRATA_PYTHON" "$STRATA_KIT/…"`. A Claude Code session with the plugin sets both; outside a session, `sh <plugin>/hooks/run.sh where` shows them ([Install](../getting-started/01-install.md)).

## Steps

When "let's go with this" or "from now on, we do it this way" comes up while you work with an agent, the
`strata.decision` skill runs the steps below. Recording it yourself is the same.

1. **Record the decision.** Give each alternative as `--alternative 'option: why it lost'` and the concepts or sources
   you consulted as `--background`. In a later retrospective, what was not chosen matters as much as what was.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" decision add --slug refund-partial --topic "refund calculation" \
       --decision "A partial refund is calculated per order item" \
       --reason "The payment provider only supports cancelling per item" \
       --alternative "Split by amount ratio: rounding differences disagree with settlement" \
       --background "The payment provider's partial cancellation docs" \
       --tier solo
   ```

   If you leave out the alternatives, the command warns "검토한 대안이 없음" (no alternatives weighed). Running it
   creates or regenerates the four things below. The source of truth is the record in the first row; the other three
   are copies made from it.

   | What | Where |
   |---|---|
   | Decision record (source of truth) | `.strata/decisions/DEC-<date>-<seq>-<slug>.yaml` |
   | Decision index (generated) | `.strata/decisions.yaml` |
   | Decision note (generated, a copy for people to read) | `$STRATA_VAULT/projects/<p>/decisions/` |
   | Note list (generated) | `$STRATA_VAULT/projects/<p>/decisions/_generated-index.md` |

   In the detached placement, which commits nothing to the code repository ([glossary](../glossary.md)), the record
   and the index are written under the vault's `projects/<p>/strata/` instead of the repository. You can also name the
   affected code or area with `--affects` and the related topic nodes with `--nodes`.

2. **When a decision changes, supersede it.** Record the new decision with `--supersedes <old decision id>`. The old
   record file is not touched; in the list and the notes the old decision is shown as `superseded`. Check with
   `decision list` that the supersede took: an arrow next to the old decision pointing at the new one means it did.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" decision add --slug refund-partial-v2 --topic "refund calculation" \
       --decision "A partial refund is calculated per order item, and shipping goes with the last item" \
       --reason "The shipping refund rule was missing" \
       --supersedes <old decision id>
   "$STRATA_PYTHON" "$STRATA_KIT/kb" decision list
   ```

   ```text
   DEC-…-01  refund calculation  [superseded → DEC-…-02]
   DEC-…-02  refund calculation
   ```

   **Restate in the superseding decision what still holds from the old one.** A superseded decision is no longer
   current, so in the example above, if "calculated per order item" had not been written again in the new decision, that
   rule would disappear from the current record. To add a supersede relation later between two decisions that are
   already recorded, use `"$STRATA_PYTHON" "$STRATA_KIT/kb" decision supersede --id <new decision> --target <old decision>`.

3. **To take it back with nothing to replace it, withdraw it.**

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" decision withdraw --id <decision id> --reason "the shipping rule moves to next quarter"
   ```

   The list marks that decision `[withdrawn]`. Withdrawing a decision that superseded another also undoes the
   supersede relation, so the old decision it replaced shows as current again. Writing "superseded" or "withdrawn" in a
   decision's body does not change its status, so always use the commands.

4. **Set the verification level.** `--tier` says who checked this decision.

   | Value | Meaning |
   |---|---|
   | `solo` | Whoever made the decision checked it themselves |
   | `self_verified` | An independent reviewer within the same tool checked it |
   | `cross_verified` | A reviewer from another tool or another family of models checked it |

   Have decisions that are hard to undo or that reach many places cross-reviewed. Say "cross-review this" and the
   `strata.review` skill builds a review packet holding only the decision, the evidence and what you want to ask, sends
   it to a reviewer in a new session that does not know this conversation, and records how the answer was handled.

5. **Leave it in the session record.** Write the ids of the recorded decisions into the handoff's decisions
   (`decisions_made`). In the embedded placement (the default, which keeps records in the code repository's
   `.strata/`) the records are repository files, so they must be committed before other machines can read the source of
   truth. If uncommitted records remain, the handoff warns.

## Check that it worked

- `"$STRATA_PYTHON" "$STRATA_KIT/kb" decision list` shows the decision, and the superseded and withdrawn marks are as you expect.
- The vault's `projects/<p>/decisions/` has a note for the same decision.
- The index (`.strata/decisions.yaml`) and the notes show no hand edits. If a copy differs from the records, rebuild it
  with `"$STRATA_PYTHON" "$STRATA_KIT/kb" decision regen-index`; if the decision itself is wrong, supersede or withdraw it.

## Read next

- [Cards and base rules](../concepts/cards-and-constitution.md) — why "record architecture decisions immediately" is a
  base rule
- [Where records live](../concepts/where-records-live.md) — why the records are in the repository and the notes in the
  vault
- [Handoff and resuming](handoff-and-resume.md) — connecting the decisions to the session record and closing the
  session
