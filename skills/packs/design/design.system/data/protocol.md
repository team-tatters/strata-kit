# Looking and judging — the protocol

design.system reads this file at the capture, check and judge steps.

## The project's files

A product keeps its own half of the system in Tier P (`<project>/.strata/design/` for an embedded project,
`$STRATA_VAULT/projects/<p>/strata/design/` for a detached one):

- `system.md` — the values (three or four, each with what it pulls against, in the person's words), the moves
  (tokens, ramps, and the rule for choosing each value), the exceptions (which principle gave way, where, why).
- `checks.yaml` — what a script can read: where the styles are, the ramps, the token pairs whose contrast must
  hold, the states to capture and the command that captures them.

`data/example-checks.yaml` shows the shape of `checks.yaml`.

## States to look at

| Axis | Values |
|---|---|
| Agent | idle · planning · running (streaming) · awaiting approval · error · done · cancelled |
| Data | empty · usual · too much (long names, a 1,000-line diff, 20 agents) · offline |
| Theme | light · dark · increased contrast |
| Window | smallest · default · wide · split in two or three · full screen |
| Input and access | focus ring showing (keyboard) · text at 125% and 150% · reduced motion |
| Platform | each one the product ships to |

Not every combination: pairs of values (each value of one axis meets each value of every other at least once),
which comes to 20 to 40 captures. A change to one screen needs that screen's states, not the whole set.

## What a script decides and what a reader decides

| A script | A reader |
|---|---|
| Raw colours and off-ramp sizes outside the tokens | Hierarchy: is the first job seen first |
| Contrast ratios of token pairs (WCAG) | Noise: standing borders, fills, badges |
| Missing accessibility names and roles | Consistency: the same pattern on every screen |
| Duplicate or missing shortcuts | The agent-tool principles |
| Text cut off or overflowing | Whether motion and feedback do a job |
| Pixel difference from a baseline | Copy: brevity, capitalisation, one word per thing |

`scripts/lint_tokens.py <checks.yaml>` covers the first two rows. Its output goes into the report as it is; a
reader does not re-judge what a script already decided, and does not guess what a script could measure.

## Severity

| Level | When | Example |
|---|---|---|
| blocking | The job cannot be done, work or data is lost, or a risky action is hidden | An approval request shown only inside a folded panel |
| misleading | The state is misread, or a core platform convention is broken | Failed and done told apart by colour alone; a command missing from the menu bar |
| inconsistent | Consistency or hierarchy is weakened | Dialogs with different radii and spacing |
| polish | Finish | A one-pixel misalignment; the tone of secondary text |

## The report

One observation per row, most severe first. The order inside a row is fixed: the feeling, the screen and its
state, the principle, the move that fixes it, and the value last.

```markdown
## Design review — <build or commit> — <date>

| Severity | Screen · state | Feeling | Principle | Move (fix) | Value | Evidence |
|---|---|---|---|---|---|---|
| blocking | Session panel · awaiting approval · dark | Easy to miss | An approval request is never buried / Responsibility | Pin the approval banner to the top of the panel and add an app-wide badge | — | captures/session-approval-dark.png |
| inconsistent | Settings row · default | No focus | Simplicity: a hierarchy | Help text takes the secondary text token | text.secondary | captures/settings-default.png |
```

Rules:

- Conformance over novelty: no new visual direction is proposed. A direction is the person's, through
  design.brief and design.taste.
- A row without evidence (a capture path and its state, or a script's line) is not reported.
- Only a difference that breaks a named principle or move is reported; "could be nicer" is not a finding.
- A capture is compared with a baseline — the same screen from the current release, or a reference the person
  chose — and the difference is what is judged, not the screen in the abstract.
- Each finding says which theme, size and motion setting it shows in.
- A conflict between principles is written as an exception for the person to accept, not settled by the reader.

## Measuring the skill itself

- Seeded defects: captures broken on purpose (spacing, contrast, state display, a buried approval) with the
  answers — how many are found.
- Agreement with a person: how much of a designer's review of the same screens the report shares.
- Noise: the share of findings the person dismisses as meaningless — the main way a taste-driven review fails.
