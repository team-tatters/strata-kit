---
name: strata.order
description: Use when an approved specification must become an order and tasks for workers; when the user says plan, break it down, split the work, order, task list; when a change touches more than one layer or more than one worker. Keywords - plan, tasks, order, breakdown, who does what.
---

# strata.order

```yaml
skill:
  id: strata.order
  version: '0.3'
  owner: builder
  triggers:
  - a specification is approved and work must be split
  - the user asks for a plan or task list
  - a change spans layers or workers
  inputs:
  - desired specification
  - layer-map and profile
  - constraint registry filtered to the scope
  outputs:
  - _order.yaml with goals, acceptance, task list and dependencies
  - task-NN.yaml per task with layer, files, constraints, verification
  - inline mode note when the order is small
  required_context:
  - rec.structure.prepaid
  - the profile's layer-map
  allowed_tools:
  - read
  - write(order and task files)
  validation:
  - each task is one layer and names its files, constraints and verification command
  - each task whose change is used through an entry point (socket, CLI, screen) names that entry point in its acceptance, and a wiring task exists when the task's own layer does not reach it
  - dependencies form no cycle
  - small orders (two or three tasks, one concern) use inline mode and say so
  failure_modes:
  - 'the specification has unresolved open questions that block a task: stop and list them'
  - 'a task would need two layers: split it or stop'
```
<!-- strata-kit adapter | core_revision: 2a6b5162f30b | locale: all | 2026-12-18 -->

> Language: the session header names the locale (`locale xx`). When it is not `en`, read `i18n/<xx>.md` in this skill's folder and follow it in place of the body below — the same steps, translated.

## Overview

Turns an approved specification into an order and self-contained tasks a worker can execute without the conversation: one layer each, explicit files, constraints from the registry, and the command that proves completion.

## When to use

After strata.spec, when work must be split. Also when the user asks for a plan. Small orders (two or three tasks, one concern) use inline mode: the order is written, the task ceremony is reduced to a checklist in the same file.

## Process

1. Read the specification and the layer-map. Evidence: paths.
2. Write the order: goal, acceptance criteria copied from the spec, task list with dependencies. Evidence: _order.yaml. When orders run in parallel, list under `shared_files` the files more than one of them will change (locale dictionaries, action lists, import blocks) and the order in which their branches merge. Then decide on parallel work. When two or more tasks can run in parallel (none depends on another, each has a complete specification and a verification command, and no file is changed by two of them unless `shared_files` gives the merge order), run `"$STRATA_PYTHON" "$STRATA_KIT/kb" worktree plan --order <_order.yaml>` and write a worktree proposal into the order — the number it gives, one branch name per task, and the cleanup plan (`kb worktree cleanup` once each pull request merges) — and show it to the person as one item. When the work cannot run in parallel, write `parallel_note:` with the one-line reason (DEC-2026-12-17-01).
3. Write each task: layer, files to touch, constraints filtered from the registry by scope, verification command, done criteria. Evidence: task files. A task that adds a release prerequisite — a signing key, a toolchain version, a credential — also writes, in the same order, the step that creates it and the check that proves it before release; an order that ends in a release starts with a preflight task that runs those checks (the profile names them, such as the release document of cli.go).
4. Name where each change is reached. For a task whose result is used through an entry point — a socket or API handler, a CLI command, a screen — put "reached from <entry point>" in its acceptance. When the task's own layer does not contain that entry point, write a separate wiring task in the layer that does, depending on the first; do not leave the connection to the worker's judgement (DEC-2026-12-16-02). Evidence: the entry point per task and the wiring tasks.
5. Decide inline mode if the order is small and say why. Evidence: the note in the order.
6. Check for cycles, for tasks spanning two layers, and for a change no task connects to its entry point. Evidence: the check result.

## Rationalizations

| Thought | Rebuttal |
|---|---|
| "The worker will figure out the files." | A plan is written for a reader with no context. Name the files. |
| "The constraints are in the registry anyway." | Filter them into the task. Workers read the task, not the registry. |
| "Small change, skip the order." | Use inline mode. Skipping the order loses the acceptance criteria. |
| "Wiring it up is obvious; the worker will do it." | The worker stays in its layer, so the wiring falls between tasks and every test still passes. Write the wiring task. |

## Red flags

- A task that names no verification command.
- A task touching two layers.
- An order with no acceptance criteria.
- A task that adds behaviour used from a socket, CLI or screen with no entry point in its acceptance and no wiring task.
- A change that adds a release prerequisite with no step that creates it and no preflight check.
- An order with tasks that can run in parallel and neither a worktree proposal nor a `parallel_note`.

## Verification

- Every task has layer, files, constraints, verification.
- Every change used through an entry point names it, and a wiring task covers each one its own layer does not reach.
- No dependency cycle.
- Inline mode, if used, is stated with its reason.
