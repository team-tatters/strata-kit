---
title: Checks and grades
status: ready   # draft | ready — only ready pages are published
translated_from: f67ad6130260
---

# Checks and grades

> For anyone about to switch on rule checks in a project that is already running. After reading, you can judge when a check result stops the work, how to handle violations that existed before adoption, and in what order to raise the grades.

## Summary

Every check result in strata-kit carries a grade. **advisory** only reports and never stops the work. **default** stops the work by default, but lets it through when an override with a reason and an expiry date covers it. **block** always stops the work and takes no override.

A project sets the grade per rule family (a group of rules such as layers, naming or coverage). Gaps that existed before adoption go into a **baseline** and are left out of the grading, so only new problems count. Checkers you already use are not changed: `kb enforce run` wraps them, gives them a grade and records every run. A grade only decides whether the tool stops the work; the rules the agent must keep are the same at every grade.

## Why it is needed

When you first switch on a rule check in a project that is already running, hundreds of violations usually pour out. Switch that on as a blocking check and nobody can work from that day on, so the check ends up switched off. A check that only warns, on the other hand, is read by no one, and nobody notices the violations growing.

Grades put steps in between. Start at advisory to gather a record of how many violations actually appear, look at the numbers, then move to default and later to block. Each step up is recorded as a decision, so you can still tell later why the strength is what it is.

## How it works

### The three grades

| Grade | When the check finds something | Override |
|---|---|---|
| advisory | Shows the result and passes | Not needed |
| default | Fails (exit code 2 — CI or the hook stops) | Passes when an override with a reason and an expiry date covers it |
| block | Fails | Not accepted |

### Where a project sets its grades

Grades go per family in the `enforcement` field of the project's placement manifest (`profile.yaml`, see [Where records live](where-records-live.md)). Passing `--enforce family=grade` to the wizard's `recommend` fills this in.

```yaml
enforcement:
  layers: advisory     # record only, never stop the work
  naming: default      # fail unless an override covers it
  rules: block         # fail
```

The families the wizard knows are `layers`, `naming`, `rules`, `coverage`, `links` and `stages`, and there is also `boundaries` for the three boundary checks. A family not listed is treated as block: a checker that already existed keeps stopping the work as it does now until the project decides otherwise. The exceptions are `coverage`, `stages` and `boundaries`, which are advisory when not listed. The coverage gate (the check that counts code changed without an owning document; see [Specifications and convergence](specs-and-convergence.md)) counts every gap that predates adoption, so blocking from day one would make work impossible.

### Overrides

To let a default-grade failure through for a while, write an override in the Tier P `gate-overrides.yaml`. It takes effect only with both a reason (`reason`) and an expiry date (`until`); past that date it loses its effect and is shown as an expired override.

```yaml
overrides:
- {check: enforce, key: naming, reason: cleaning up the baseline, until: 2026-12-31, by: alice}
```

### Baselines

A baseline is the list of "problems that already existed on the day of adoption". Problems inside the baseline receive no grade; only new problems outside it count. `kb coverage-gate --write-baseline` writes the coverage baseline to the Tier P `coverage-baseline.yaml`, and `kb link-check --write-baseline` writes the link baseline to the vault's `.kb/link-baseline.json`. The baseline shrinks each time a gap is fixed.

### Wrapping existing checkers

The kit does not build layer checkers of its own; it uses the tools each language already has (ArchUnit, dependency-cruiser, depguard and the like). `kb enforce run` wraps such a checker without changing it, runs it, sets the exit code by the grade and appends one line per run to the vault's `projects/<project>/measurements/violations.yaml`. Runs without violations are recorded too, so "it ran and found nothing" can be told apart from "it never ran".

The wrapper tells a checker that found violations apart from a checker that broke. Only an exit with the agreed code (1 by default) counts as violations. A checker that could not start or failed on a broken configuration fails at every grade, so advisory never hides a broken checker. A run that checked nothing is not counted as clean either; it is handled by the grade like a violation. Usage is covered in [Wrap an existing checker](../guides/wrap-an-existing-checker.md).

### Grades bind only the tools

What a grade decides is whether the checking tool stops the work. The cards the agent follows are the same whatever the grade. For example, even with the layer check at advisory, the agent must not write a new violation, and must report one if it does. advisory does not mean "keep it or not, as you like"; it means "the machine does not block it yet".

## Example

Let us see how the same violation ends differently by grade. Say the `shop-docs` project sets `layers` to advisory and does not list `naming`. We wrap a fake checker that reports violations and exits with code 1 under the two families. `echo $?` shows the exit code the wrapped command returned — in other words, whether CI would stop:

```text
$ "$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family layers --count-regex '(\d+) violations' -- sh -c 'echo "2 violations: order -> payment"; exit 1'
note   enforce layers — layers 위반 (exit 1, 2건) — 기록: ~/workspace/vault/projects/shop-docs/measurements/violations.yaml
2 violations: order -> payment
$ echo $?
0

$ "$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family naming -- sh -c 'echo "1 violations"; exit 1'
BLOCK  enforce naming — naming 위반 (exit 1) — 기록: ~/workspace/vault/projects/shop-docs/measurements/violations.yaml
1 violations
$ echo $?
2
```

`layers` is advisory, so it recorded two violations and passed; `naming` is not listed, so it was blocked. (Some of the tool's messages are still in Korean: "위반" means violation and "기록" means recorded at.) Both runs are in the record, so a few weeks later you can look at the numbers with `kb enforce show` and `tools/doctor.py` and decide whether to raise the grade ([Promote a grade](../guides/promote-a-grade.md)).

Kit commands on this page are written `"$STRATA_PYTHON" "$STRATA_KIT/…"`. A Claude Code session with the plugin sets both; outside a session, `sh <plugin>/hooks/run.sh where` shows them ([Install](../getting-started/01-install.md)).

## Common misunderstandings

- **"An override is a way to allow a violation for good."** An override must have an expiry date, and after it the failure comes back. If something has to be allowed for a long time, change the rule with a decision instead of an override.
- **"If the checker fails, there are violations."** A run counts as violations only when it matches the agreed exit code and output pattern. Other failures are recorded separately as checker errors.
- **"Rules are kept only if you start at block."** Blocking without knowing the numbers tends to end with the check switched off. New teams are advised to start every check at advisory and raise it one step at a time after seeing the numbers.

## Related pages

What a card asks for is in [Cards and base rules](cards-and-constitution.md); the layer rules that receive grades are in [Layers and names](layers-and-naming.md). To try it yourself, follow the guides below in order.

- [Wrap an existing checker](../guides/wrap-an-existing-checker.md) — add a grade and a record to a checker you already use
- [Promote a grade](../guides/promote-a-grade.md) — look at the collected records and move from advisory to default and block
