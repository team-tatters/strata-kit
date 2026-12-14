---
title: Cards and base rules
status: ready   # draft | ready — only ready pages are published
translated_from: 15e0b3720cb8
---

# Cards and base rules

> For anyone who wants to know how the rules the agent follows are written and how strong they are. After reading, you will understand which cards you can switch off when the wizard proposes them and which you cannot, and why the generated instructions carry only a one-line summary.

## Summary

strata-kit's rules are written not as prose but as **recommendation cards**. One card holds a claim, a strength, when it applies and when it does not, evidence, counter-examples and a way to verify it. There are three strengths. **must** is not negotiated, **should** is on by default but can be switched off with a recorded reason, and **may** is advice.

Eight of the must cards are the **base rules** (the constitution) that every project follows. The other must cards are either **opt-in**, chosen by the project, or **conditional**, switched on automatically when a condition holds. The instructions every session always reads carry only a one-line summary of each must card; the full text is read from the card file when it is needed.

## Why it is needed

If an instructions file says "always record decisions", the agent cannot tell how strong that sentence is, when it does not apply, or why. When things are busy it skips it ("this one is a small decision"), and people have no grounds for judging whether the rule still holds.

Cards fill those gaps with fixed fields. Because the strength is written down, rules that can be negotiated are told apart from rules that cannot; because the conditions and counter-examples are there, you can see how far the exceptions go; because there is evidence and a way to verify, you can check whether the rule is actually kept. The wizard does not propose a card without evidence.

## How it works

### What a card is made of

Cards live under `core/cards/`, one file per card, and there are 26 of them today. The fields people read are written in six languages. A card has these fields:

| Field | What it holds |
|---|---|
| Claim | The rule itself. must cards also carry a separate one-line summary for the instructions |
| Strength | must · should · may |
| When it applies and when it does not | The situations the rule fits and the ones it does not |
| Evidence | At least one reference, decision record or measurement. A card without evidence is not proposed |
| Counter-examples | Other views that clash with this rule. Objections users raise in the wizard collect here |
| Verification | How a project shows it keeps the rule (a command, a check, a review step) |

### must · should · may

- **must** is never switched off by the wizard. If you try to switch off a must card, the wizard records the request as a problem and keeps your objection as a counter-example candidate for the card, to serve later as grounds for changing it. There are 16 must cards today.
- **should** is on by default. If it does not fit the project you can switch it off with `--waive card=reason`, and the reason stays in the proposal and in the session header. There are 10 should cards today.
- **may** is advice. The core has no may cards today.

### The eight base rules

`core/constitution/constitution.yaml` sets the list of base rules and its version. They apply to every project, and the wizard never switches them off.

1. Before changing state (files, commits, deployments, deletions, external calls), show the purpose, the impact and how to roll back, and get confirmation. Reading is exempt.
2. Record architecture decisions in the same session with the decision-record command. Never edit the index by hand.
3. Depend only in the declared layer direction, and never work around a checker's block.
4. Names follow the profile's naming rules; when they depart from them, write down why.
5. A session that changes state keeps its progress and handoff in files, not in the conversation.
6. Deploy only to check something that reproduces only in that environment. Before deploying, report the purpose, the facts and the assumptions, and how to roll back.
7. Each pending item in a handoff states both what blocks it and what will unblock it.
8. Report done only with evidence (test output, exit codes, paths), and say so for anything you could not verify.

Changing the base rules is a decision too. It needs a decision record that adds, replaces or withdraws a card and raises the version, together with a reason, the user's approval and a migration note for the projects it affects.

### Opt-in and conditional

Of the 16 must cards, the eight that are not base rules come into a project in one of two ways.

- **Opt-in**: the wizard asks whether to adopt the card, and once adopted it is a must in that project. It is proposed already switched on when it is in the user's default adopt list or the profile's default cards, or when a set fact holds (for example, the project uses the vault). Declining it records a reason. There are five today: use soft deletes only; changed code has an owning document; session records live in the vault; the code repository holds only what the team runs; working trees are created only with consent.
- **Conditional**: switched on as a must without asking when its condition holds. The conditions are facts about the project, such as whether it uses the vault or an orchestrator. There are three today: with the vault, do not edit generated views by hand and links point to current documents; with an orchestrator, decisions made there are recorded too.

### Why only one line goes into the instructions

Every session reads `AGENTS.md` and `CLAUDE.md` before it starts working. Putting the full text of every card there would make the instructions large. The agent would miss the rules that matter and lose context to work with (the amount of conversation and files an agent can hold at once). That is why a should card sets the rule that the always-read set stays under 12KB, and the wizard's `verify` measures it.

To fit within that budget, only a one-line summary of each must card and only the ids of the should cards go into the instructions. The full text is in `$STRATA_KIT/core/cards/`, and a skill opens the cards it needs when it needs them.

## Example

The rules the agent actually reads every session are this part of the generated `AGENTS.md`. Must cards appear as one-line summaries and should cards as ids only (abridged):

```text
## Must cards (never waived; full text in `$STRATA_KIT/core/cards/`)

- **rec.process.confirm-before-state-change** — Before any state change (files, commits, deploys, deletes, external calls) show purpose, impact and rollback and get confirmation; reads are exempt.
- **rec.handoff.pending-has-blocker** — Every pending handoff item carries blocker and unblocked_by.
…

## Should cards (on by default; full text in `$STRATA_KIT/core/cards/`)

`rec.context.entry-view-budget` · `rec.decision.extract-constraint` · `rec.kb.document-roles` · …
```

To see the full text behind a one-line summary, open the card file. The `rec.handoff.pending-has-blocker` card holds this (the verification field and the other languages are left out):

| Field | Content |
|---|---|
| Claim | A handoff's pending item carries what blocks it and what unblocks it. Writing only "waiting" is forbidden: if the next session cannot tell what it is waiting for, the item just rolls over |
| Strength | must (base rule) |
| When it applies | Every handoff and every closing of a session record |
| Evidence | An outside reference saying that plans are written for a reader with no context, and the decision record that set this rule |

## Common misunderstandings

- **"A must card can be switched off too if you write a reason."** Only should cards can be switched off. A request to switch off a must card is not accepted; only the objection stays, as a counter-example candidate.
- **"The eight base rules are all there is."** The base rules are the eight cards that apply to every project; depending on the project, opt-in and conditional must cards are added. That is why the number of must cards differs from project to project.
- **"The instructions only have summaries, so the agent does not know the full cards."** The summary is the part always visible at session start; skills read the full cards they need at that point. A short summary that is always seen in full was chosen over the alternative.
- **"With the check at advisory, the card need not be kept."** A grade only decides whether the checking tool stops the work. What a card asks of the agent is the same at every grade ([Checks and grades](grades-and-checks.md)).

## Related pages

This page expands the second principle of [The big picture](overview.md). How cards lead to actual checks is on the next page.

- [Checks and grades](grades-and-checks.md) — how hard the tools stop work for a card
- [Bring it into a project](../guides/set-up-a-project.md) — choosing and switching off cards with the wizard
- [Card list](../reference/cards.md) — every card there is today
- The source of the base rules: [constitution.yaml](../../core/constitution/constitution.yaml)
