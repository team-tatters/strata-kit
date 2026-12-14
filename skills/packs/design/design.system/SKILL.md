---
name: design.system
description: Use when a screen of a desktop app, a native app or an agent tool (ADE, IDE-like) is being built, changed or reviewed — panes, sidebars, agent sessions, diffs, terminals, approvals, settings; when the user says design system, design review, UI review, design QA, does this screen fit, tokens, spacing, radius, check the screens. Builds and judges against the product's own values and moves, design principles and platform conventions, from captures and scripts — conformance, not a new look. Not for landing or marketing pages (design.brief with an external design skill). Keywords - design system, design review, desktop app, native app, ADE, tokens, principles, state matrix, capture.
---

# design.system

```yaml
skill:
  id: design.system
  version: '0.1'
  owner: builder
  triggers:
  - a screen of a desktop app, a native app or an agent tool is about to be built or changed
  - a screen, a pull request or a release needs its design checked
  - the product's values, moves or states to capture must be written down or revisited
  inputs:
  - 'the project''s design/system.md and design/checks.yaml in Tier P (<project>/.strata/design/, or the vault''s strata/design/ for a detached project)'
  - data/principles.md, data/platform.md, data/protocol.md
  - captures of the states, and the output of scripts/lint_tokens.py
  outputs:
  - while building — the values, principles and moves the change leans on, named before the code
  - while reviewing — a report table, one observation per row with its evidence
  - 'proposals for system.md (a value, a move, an exception), written only after the person accepts them'
  required_context:
  - rec.process.confirm-before-state-change
  - rec.verify.evidence-not-impression
  allowed_tools:
  - read
  - 'bash(scripts/lint_tokens.py, the project''s capture command, "$STRATA_PYTHON" "$STRATA_KIT/kb" skills next)'
  - write(design/system.md and design/checks.yaml, only with the person's words or text they approved)
  validation:
  - every finding names a screen and its state, a principle or a move, and a capture path or a script line
  - nothing was judged from code alone; what could not be captured is listed as not looked at
  - the script's output is in the report as it is
  - no new visual direction was proposed; values and exceptions in system.md are the person's or approved by them
  failure_modes:
  - 'the project has no design/system.md: offer to draft it from what the code already does, marked as the agent''s draft; the values wait for the person'
  - 'nothing can be captured: ask the person for screenshots and say which states; do not review from the diff'
  - 'the person asks for a new look: that is design.brief and design.taste, not this skill'
```

## Overview

A tool people work in for hours is judged by how well it fits — its own system and its platform — not by how new it looks. This skill holds that fit in four layers. The product's values (three or four feelings, each with what it pulls against) and its moves (tokens, ramps, and the rule for choosing a value) are the product's own and live in the project: `design/system.md` for people, `design/checks.yaml` for scripts. Between them sit the questions in `data/principles.md` — design principles, system principles, and what an agent tool adds — and the platform conventions in `data/platform.md`. The pack carries those two; it never carries a product's values or tokens.

Looking comes before judging. A screen is rendered in its states, a script decides what a script can decide, and a reader compares the captures with a baseline and reports only a difference that breaks a named principle or move (`data/protocol.md`).

## When to use

Before building or changing a screen of a desktop app, a native app or an agent tool; when a change, a pull request or a release needs its screens checked; when the product's values, moves or states need writing. Not for a landing or marketing page, and not for choosing a look — a new direction starts from design.brief and the person's taste (design.taste). Reading and reviewing are read-only; writing `system.md` or `checks.yaml` raises the session to single-session.

## Process

1. **Find the system.** Open the project's `design/system.md` and `design/checks.yaml`. If they are missing, say so and offer a draft: moves measured from the code as it is, values left for the person. Evidence: the two paths, or what is missing.
2. **Read the layers.** The values and moves in `system.md`, then `data/principles.md`, then the section of `data/platform.md` for each platform the screen ships to. Evidence: the platforms named.
3. **Building — name it before the code.** Say which screen and states change, the job the screen is for, and the moves the change takes (tokens and ramp steps by name, the reveal-on-intent and state rules). A value the ramp does not have is not typed in: use the nearest step, or propose a new step to the person. Evidence: that list, in the task or the reply.
4. **Capture.** Run the capture command in `checks.yaml` for the states the change touches (every state for a release). What that path cannot see — the native window, the menu bar — is looked at in the running app or asked of the person. Evidence: the capture paths.
5. **Run the script.** `"$STRATA_PYTHON" <this skill>/scripts/lint_tokens.py <project>/.strata/design/checks.yaml`. Its lines go into the report unchanged. Evidence: its last line and exit code.
6. **Judge.** For each capture, against its baseline: the feeling first, then the screen and state, the principle it breaks, the move that fixes it, the value last. Severity is blocking, misleading, inconsistent or polish (`data/protocol.md`). A conflict between principles is put to the person as an exception. Evidence: the report table.
7. **Write back, with the person.** A value, a new ramp step, an exception or a state worth capturing goes into `system.md` or `checks.yaml` only after the person accepts the wording. Evidence: the lines added.
8. **Next.** `"$STRATA_PYTHON" "$STRATA_KIT/kb" skills next design.system`: strata.order when the findings become work, design.brief when a screen needs a direction and not a fix, strata.review, or nothing.

## Rationalizations

| Thought | Rebuttal |
|---|---|
| "The diff is small; I can see what it looks like." | A diff shows values, not hierarchy or noise. Render the state and look. |
| "This would look better bolder." | Better is not the question; fit is. A new direction is the person's, in a brief. |
| "13px is close enough to the ramp." | A value off the ramp is how a system drifts. Take the step, or propose a new one. |
| "The agent states are obvious from the colour." | Colour alone fails in light, in increased contrast and for many eyes. Icon, colour and words together. |
| "No baseline, so I'll judge the screen on its merits." | Then say there is no baseline and judge only against named principles and moves. |
| "The product has no values written; I'll use sensible ones." | Values are the person's. Draft, mark it yours, and ask. |

## Red flags

- A finding with no capture or script line behind it.
- A report that proposes a palette, a typeface or a layout concept.
- A review written from the code while the app could have been rendered.
- A raw colour or an off-ramp size in a change that claimed to follow the system.
- Values or exceptions in `system.md` the person never saw.

## Verification

- The report (or the build note) names screens and states, and every row has evidence.
- `scripts/lint_tokens.py` ran; its summary line and exit code are quoted.
- What was not captured is listed.
- Anything written to `system.md` or `checks.yaml` was accepted by the person first.
