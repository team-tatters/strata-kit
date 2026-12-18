---
name: strata.build-task
description: Use when executing one task file from an order: implementing code within one layer, running its tests, and reporting with evidence; when the user says implement, build, do the task, write the code. Keywords - implement, build task, worker, single layer.
---

# strata.build-task

```yaml
skill:
  id: strata.build-task
  version: '0.4'
  owner: worker
  triggers:
  - a task file is assigned
  - the user asks to implement a planned change
  inputs:
  - task-NN.yaml
  - layer rules and naming convention of the profile
  - the files named in the task
  outputs:
  - code and tests within the task's layer
  - completion report with constraint compliance and evidence
  - a rejection with reasons when the task is incomplete
  required_context:
  - rec.architecture.no-layer-violation
  - rec.naming.follow-convention
  - rec.verify.evidence-not-impression
  allowed_tools:
  - read
  - edit
  - test
  - bash(build and test commands)
  validation:
  - the task's verification command passed and its output is in the report
  - no file outside the task's layer was changed
  - each constraint in the task is marked complied or not, with a reason
  failure_modes:
  - 'the task lacks files, constraints or a verification command: reject it, do not guess'
  - 'a change outside the layer is needed: stop and report the boundary'
```
<!-- strata-kit adapter | core_revision: 2a6b5162f30b | locale: all | 2026-12-18 -->

> Language: the session header names the locale (`locale xx`). When it is not `en`, read `i18n/<xx>.md` in this skill's folder and follow it in place of the body below — the same steps, translated.

## Overview

Executes one task: reads the specification the task carries, changes only the named files within one layer, runs the verification command, and reports completion with evidence and per-constraint compliance.

## When to use

A task file from strata.order is assigned, or the user asks to implement a planned change. Not without a task: an incomplete task is rejected with the missing items listed.

## Process

1. Read the task and check it is complete (layer, files, constraints, verification). Evidence: the checklist. Reject if incomplete — but read the named files and the documents they point to first, and list the missing decisions as concrete choices with options and a recommendation; reading is not guessing, implementing is. Then claim the order (`"$STRATA_PYTHON" "$STRATA_KIT/kb" order claim <order-id>`); if another machine or session holds it, stop and ask the person. Evidence: the claim output. When the order's worktree proposal was accepted, create this task's worktree with the branch it names, record it at once with `"$STRATA_PYTHON" "$STRATA_KIT/kb" worktree track <path> --order <id> --task <id>` (run it again with `--pr <number>` when the pull request opens) and work there; with no accepted proposal, work in the person's checkout (DEC-2026-12-17-01).
2. Read the named files and one existing example of the same pattern. Evidence: paths.
3. Write the failing test first when the task adds behaviour, then the minimal code, then refactor. Evidence: test output before and after.
4. Run the task's verification command and the layer checker. Evidence: outputs and exit codes.
5. Write the result into the order before you report. On the task's own entry — the completion section of its task file, or its line in `_order.yaml` when the order has no task files — set the status, the date, the commit, and what turned out different from the task as written (one or two sentences the next task needs; "nothing" when nothing did). Publish that one file to the vault now, at the task boundary, not at session end. Evidence: the changed entry. Before that commit, read the project's commit rules as strata.handoff step 7 does — list the project root and read AGENTS.md, CLAUDE.md and any rules or notes file there (README, CONTRIBUTING, files named like *NOTES* or *RULES*), and the project's memory — and where a project or user rule differs from a harness default such as an attribution trailer, follow the project or user rule.
6. Handle shared branches with care. Before rebasing or resetting a pull request's branch, check that the pull request is still open (`gh pr view <branch> --json state`); leave a merged branch alone and start new work from main. Where force push is not allowed, bring main in with `git merge origin/main`, not a rebase. When the order lists `shared_files` (files parallel orders change together, such as locale dictionaries or action lists), merge in the order it states and keep both sides in those files. Evidence: the pull request state and the merge command. After the pull request merges, run `"$STRATA_PYTHON" "$STRATA_KIT/kb" worktree cleanup`: it removes merged, clean worktrees with their local branches, and its removed and kept lines go into the report.
7. Report: files changed, constraint compliance table, evidence, whether the change is reached from the entry point the task names (and, when it is not, which wiring is missing and in which layer — do not wire it yourself across the layer; DEC-2026-12-16-02), anything not verified, and what you decided without an instruction or did differently from the task — each with what the task said and why you judged so, or "none" (constitution 1.3.0).

## Rationalizations

| Thought | Rebuttal |
|---|---|
| "The task is almost complete, I can infer the rest." | Inference is how layers get crossed. Reject and ask for the missing items. |
| "Tests after the code are fine." | The failing test is the evidence that the test tests something. |
| "The checker warning is a false positive." | Report it as a warning with your reasoning; do not silence it. |
| "I will rebase the branch to tidy it up." | If its pull request is already merged, the rebase drops commits that live only on that branch. Check the state first. |

## Red flags

- Edits to files not named in the task.
- A report with no command output.
- A constraint marked complied with no reason.
- A report that leaves out a missing connection to the entry point because it lies outside the layer.
- A finished task whose entry in the order still says planned.
- A rebase or reset of a branch whose pull request is already merged.
- A worktree created without an accepted proposal, or not tracked with `kb worktree track`.

## Verification

- Verification command output is in the report.
- Only files within the layer changed.
- Constraint compliance table is complete.
- The order shows the task's result and what differed.
- The commit followed the project's commit rules, read before committing.
