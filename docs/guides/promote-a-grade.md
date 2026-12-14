---
title: Promote a grade
status: ready   # draft | ready — only ready pages are published
translated_from: 11d4cec1db94
---

# Promote a grade

## Summary

This page is for anyone who wants a check that has only been reporting for a while to start actually stopping work. By
the end you can set the existing gaps aside as a baseline, raise the grade one step on the evidence of the run records,
and carry violations you cannot fix right away with an expiry date. What grades and rule families are is explained in
[Checks and grades](../concepts/grades-and-checks.md).

A rule family's grade is raised one step at a time: `advisory` (recorded only) → `default` (fails unless an override
with a reason and an expiry date covers it) → `block` (always fails). Two things come first. The gaps that existed
before adoption are saved as a **baseline** and kept out of the grade, and whether to promote is decided from the
**numbers in the run records** that `kb enforce run` accumulated in the vault. After promotion, a violation you cannot
fix right away is carried with an **override** that has a reason and an expiry date. An override past its expiry date
has no effect.

## What you need

- A rule family you have been running for a while wrapped in `kb enforce run`, as in
  [Wrap an existing checker](wrap-an-existing-checker.md).
- A project that has guidance. Grades are written in the project's placement manifest (`profile.yaml`): the
  repository's `.strata/profile.yaml` in the embedded placement, which keeps guidance in the code repository, and the
  vault's `projects/<p>/strata/profile.yaml` in the detached placement, which keeps it in the vault
  ([glossary](../glossary.md)).

Kit commands on this page are written `"$STRATA_PYTHON" "$STRATA_KIT/…"`. A Claude Code session with the plugin sets both; outside a session, `sh <plugin>/hooks/run.sh where` shows them ([Install](../getting-started/01-install.md)).

## Steps

1. **Save the baseline.** The baseline is the list of "gaps that already existed on the day of adoption". Items in it
   receive no grade and are counted separately. Each check has its own baseline.

   | Check | Command that saves it | Where it is saved |
   |---|---|---|
   | Coverage (source with no owning specification) | `"$STRATA_PYTHON" "$STRATA_KIT/kb" coverage-gate --project-dir <project> --write-baseline` | `coverage-baseline.yaml` in the project's guidance folder |
   | Links (broken links, links to superseded documents) | `"$STRATA_PYTHON" "$STRATA_KIT/kb" link-check --write-baseline` | `$STRATA_VAULT/.kb/link-baseline.json` |

   Each command reports in one line where it saved and how many entries. That number is the size of the "old gaps that
   will still receive no grade after promotion".

   ```text
   기준선 저장: <project>/.strata/coverage-baseline.yaml — 소유 명세 없는 소스 1개
   기준선 기록: 0건 → $STRATA_VAULT/.kb/link-baseline.json
   ```

   When a file in the coverage baseline gets a specification, it drops out of the list at the next save. The link
   baseline is one for the whole vault, not one per project (it cannot be used with `--project`), and fixed entries are
   removed with `link-check --shrink-baseline`. External tools such as layer checkers keep that tool's own baseline
   mechanism (for example ArchUnit's allowed number of violations).

2. **Read the numbers.** `kb enforce run` leaves one line per run in the vault's
   `projects/<p>/measurements/violations.yaml`. Each line has the time, the family, the kind of result (`violation`,
   `clean`, `checker_error`), the grade at the time, the exit code, the number of violations and the kit revision. The
   two lines below are two runs of the same family: the first with two violations, the second a clean run.

   ```text
   - {"at": "2026-12-07T13:49:24+00:00", "family": "layers", "kind": "violation", "grade": "advisory", "kit_revision": "<hash>", "command": "./lint.sh", "exit_code": 1, "count": 2, …}
   - {"at": "2026-12-07T13:49:24+00:00", "family": "layers", "kind": "clean", "grade": "advisory", "kit_revision": "<hash>", "command": "true", "exit_code": 0}
   ```

   Three things matter when deciding to promote: whether there are recent runs regularly (a check that does not run
   blocks nothing even when promoted), whether the number of violations is 0 or falling, and whether there are no
   checker failures or judgement-impossible runs. `"$STRATA_PYTHON" "$STRATA_KIT/kb" enforce show` shows the current grades and
   where the records are, and `"$STRATA_PYTHON" "$STRATA_KIT/tools/doctor.py" <project>` shows the last run and the number of
   records.

3. **Raise it one step.** Build the proposal again with the wizard's `--enforce family=grade`.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" recommend <project> --profile <id> --uses-vault yes \
       --enforce layers=default --apply
   ```

   The proposal you already approved is kept, and the new proposal appears beside it as
   `.strata/kit/proposal.next.yaml`. After reading it, rename it to `proposal.yaml`, approve it with `approved: true`,
   then run `generate --apply`, and `enforcement:` in the manifest changes. The wizard's propose, approve and generate
   flow is the same as in [Bring it into a project](set-up-a-project.md).

   ```yaml
   enforcement:   # per rule family: advisory | default | block; undeclared = block
     layers: default
     naming: advisory
   ```

   Raising a grade changes how the team works, so [record it as a decision](record-a-decision.md). Go to `block` only
   after a while at `default` without overrides.

4. **Use overrides.** At `default`, a violation you cannot fix right away is left in `gate-overrides.yaml` in the
   project's guidance folder (`.strata/gate-overrides.yaml` for embedded). `check` and `key` name the target, and
   `reason` and `until` are required. An override for a wrapped checker is `check: enforce`, `key: <family>`.

   ```yaml
   overrides:
   - {check: enforce, key: naming, reason: "renaming the old packages", until: 2026-12-31, by: alice}
   ```

   When the override takes effect, the check output shows that family as `pass` with the reason and expiry instead of a
   failure, like this.

   ```text
   pass   enforce naming — 덮어씀: renaming the old packages (~2026-12-31)
   ```

   Once the expiry date passes, the override loses its effect, the failure reappears, and the output marks it as
   "기한 지난 덮어쓰기" (expired override). An override without a reason or an expiry date has no effect from the start
   and is marked "무효 덮어쓰기(사유·기한 필수)" (invalid override: reason and expiry required). `key` also accepts
   patterns such as `*`. Overrides do not apply at the `block` grade.

## Check that it worked

- `enforcement:` in the manifest shows the raised grade, and `kb enforce show` shows the same grade.
- The next run record after the promotion carries the new grade (`"grade": "default"` and so on).
- Every live override has a reason and an expiry date, and the expired ones have been deleted or written again with a
  new date and reason.
- doctor's "사유와 기한이 필요한 것(default)" (needs a reason and an expiry date) section has no item left without an
  override.

## Read next

- [Checks and grades](../concepts/grades-and-checks.md) — the three grades and why a baseline is needed
- [Wrap an existing checker](wrap-an-existing-checker.md) — the step before promotion: wrap the checker and build up
  records
- [Record a decision](record-a-decision.md) — recording the decision to raise a grade
- [Handoff and resuming](handoff-and-resume.md) — when the coverage grade blocks the session from closing
