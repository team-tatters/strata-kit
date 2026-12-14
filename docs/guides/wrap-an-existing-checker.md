---
title: Wrap an existing checker
status: ready   # draft | ready — only ready pages are published
translated_from: 83e7fde33b14
---

# Wrap an existing checker

## Summary

This page is for anyone whose project already has a checker and who wants its results tied to strata-kit's grades and
records. By the end you can run the checker wrapped without changing it, record violations, clean runs and checker
failures as different things, and correct a record that was left by mistake.

A checker you already use (layer tests, dependency-cruiser, a linter, the project's check script) is not changed; it is
wrapped with `kb enforce run`. The wrapped checker runs as before, but every run appends one line to a record file in
the vault (`projects/<p>/measurements/violations.yaml`), and whether a violation stops the work is decided by the grade
the project set. Clean runs are recorded too, so "it ran and found nothing" can be told apart from "it never ran", and
these numbers become the grounds for [promoting the grade](promote-a-grade.md) later.

## What you need

- A project that has guidance, and `STRATA_VAULT`. The records are written to the vault.
- The checker command to wrap. You need to know what exit code it gives and what it prints when there are violations.
- The name of the rule family ([glossary](../glossary.md)) the checker belongs to. Usually one of `layers` (layer dependencies), `naming` (names),
  `rules` (other lint rules), `boundaries` (data boundaries) and `stages` (checks of stages such as planning and design).

Kit commands on this page are written `"$STRATA_PYTHON" "$STRATA_KIT/…"`. A Claude Code session with the plugin sets both; outside a session, `sh <plugin>/hooks/run.sh where` shows them ([Install](../getting-started/01-install.md)).

## Steps

1. **Run it wrapped.** Write the original command after `--` as it is. With `--count-regex`, the number of violations is
   read from the output: the first group is the number, and without a group the matching lines are counted.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family layers --count-regex '(\d+) violations' -- ./lint.sh
   ```

   At the `advisory` grade it ends with 0 even when there are violations, and the result is recorded. The first line is
   the summary the wrapper adds (family, exit code, number of violations, where it was recorded); below it the original
   checker's output appears as it is.

   ```text
   note   enforce layers — layers 위반 (exit 1, 2건) — 기록: $STRATA_VAULT/projects/shop-api/measurements/violations.yaml
   src/order/RefundController.kt -> order/infra: forbidden
   src/order/OrderView.kt -> order/infra: forbidden
   2 violations
   ```

   At the `block` grade, or for a family that is not declared, the same result becomes a `BLOCK` line and exit code 2.
   At `default` it becomes a `FAIL` line and 2, and passes only when an override with a reason and an expiry date covers
   it.

2. **Say what counts as a violation.** A checker does not fail only because of violations. It may fail to start, have a
   wrong configuration, or crash halfway. So `kb enforce run` counts a run as violations only when the exit code is in
   `--violation-exit` (default `1`). It accepts a range such as `1-255` or a list such as `1,3`. With
   `--violation-pattern`, the output must also match that regular expression to count as violations. Any other failure
   is recorded as a "검사 실패" (checker failure) and fails, whatever the grade. `advisory` does not hide a broken
   checker as a pass.

3. **Catch warning-mode checkers with a pattern.** For a checker that prints violations and still ends with 0 (such as
   ArchUnit run in warning mode), give `--violation-exit 0` together with `--violation-pattern`. A run that ended with 0
   is a violation if its output matches the pattern, and clean if not. `0` without a pattern would count every clean run
   as a violation, so the command refuses it.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family layers \
       --violation-exit 0 --violation-pattern 'WARNING:' --count-regex 'WARNING:' -- ./gradlew archCheck
   ```

4. **Filter out runs that checked nothing.** When an option such as `-q` hides the output, a checker may end with 0
   without having evaluated anything. Give the summary line the checker prints at the end of every run as
   `--expect-pattern`, and a run without that line is recorded not as clean but as "판정 불가" (judgement impossible).

   ```text
   note   enforce layers — layers 판정 불가 — 선언이 코드와 맞지 않음 (깨끗함이 아님): 출력에 기대한 표식 'archCheck:' 이 없음 …
   ```

   Judgement impossible follows the grade like a violation: `advisory` passes with a warning, `default` and `block`
   fail.

5. **Put it straight into hooks, CI and scripts.** Wherever the checker is called today (a git hook, a CI step, the
   project's run script), just put `"$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family <family> … --` in front of the original
   command. The profile's `enforcement/README.md` has example commands that wrap that profile's checkers.

6. **Correct a record left by mistake.** The record file is append-only. A wrong record, such as a trial run, is not
   edited or deleted; you append a correction that names the record by its time and family. Use the record's `at` value
   from the file as the time.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" enforce correct --family layers --at 2026-12-07T13:49:24+00:00 \
       --as void --reason "a trial run with a fake checker"
   ```

   `--as` is one of `violation` (then with the number in `--count`), `clean` and `void`, and `--reason` is required.
   Readers of the record see the values with corrections applied.

7. **Look at the results.** To see whether the wrapped checker runs at the grade you meant, use
   `"$STRATA_PYTHON" "$STRATA_KIT/kb" enforce show`. It shows this project's grade declarations and where the record file is.

   ```text
   enforcement: layers advisory · undeclared families: block (coverage: advisory)
   ledger: $STRATA_VAULT/projects/shop-api/measurements/violations.yaml
   ```

   To see whether the checker actually runs, use `"$STRATA_PYTHON" "$STRATA_KIT/tools/doctor.py" <project>`. It shows the last
   checker run and its result, the number of records, and whether the checker is installed, alongside its other checks.

   ```text
   - [enforcement] 마지막 검사기 실행 2026-12-07 — violation (layers)
       근거: projects/shop-api/measurements/violations.yaml 기록 7건, kit <hash>
   ```

## Check that it worked

- After one run of the checker, `violations.yaml` has a line for that run. For a clean run its `kind` is `clean`.
- Wrapping a deliberately broken command (a path that does not exist, say) ends as a checker failure whatever the
  grade.
- doctor's enforcement item shows the date of the last run.

## Read next

- [Checks and grades](../concepts/grades-and-checks.md) — why checkers are wrapped rather than changed
- [Promote a grade](promote-a-grade.md) — the next step: raising the grade with the numbers that accumulated
- [Commands](../reference/cli.md) — every option of `kb enforce`
