---
title: Your first session
status: ready   # draft | ready — only ready pages are published
translated_from: 0f85efaa472b
---

# Your first session

## Summary

This page is for people who have finished [Set up guidance for your first project](02-first-project.md) and are working with the agent for the first time. When you have followed it, you will have gone once around opening and closing a session yourself.

When you open a session in a project with guidance, a [header](../glossary.md) at the very start shows the project, the must cards to keep and the next thing to do. Say what you want to do in everyday words, and the [entry skill](../glossary.md) sends it to the skill that owns that work. This page follows you through reading the header, handing over one piece of work, recording one decision, closing the session with a handoff, and the next session carrying on from there.

## What you need

- A project that has finished [Set up guidance for your first project](02-first-project.md)
- Claude Code with the strata-kit plugin

The example is a `shop-docs` project that writes guides on ordering, payment and refunds.

Kit commands on this page are written `"$STRATA_PYTHON" "$STRATA_KIT/…"`. A Claude Code session with the plugin sets both; outside a session, `sh <plugin>/hooks/run.sh where` shows them ([Install](01-install.md)).

## Steps

### 1. Read the header

Open Claude Code in the project folder. The session-start hook shows a header like this (the card list and some lines abridged). Everything this session must keep, and where it should carry on from, is here, so read it once before handing over any work:

```text
strata · project shop-docs · profile core.generic · domain personal · locale en
must cards (12): rec.process.confirm-before-state-change, rec.decision.record-immediately, … · adopted: rec.kb.covers-owner, rec.kb.session-records-in-vault · conditional: rec.kb.generated-views, rec.kb.link-currency
waived should cards: none
restart signal: past about 400K tokens (limit 600K), or two failures on one hypothesis → wrap up, hand off, new session (rec.session.split-at-task-boundary)
core revision: <hash> · adapter revision: <hash> (kit now: <hash>)
next action: (no active task file — read-only, or a state-changing session that has not written one)
resume: no handoff at ~/workspace/vault/projects/shop-docs/sessions/latest.md and no active file — before asking, look in this repository: NOTES/HANDOFF/TODO-like files, git log -10, git branch
```

| Line | How to read it |
|---|---|
| First line | The project id, the profile, whether it is work or personal, and the session's language |
| `must cards` | Cards this session must not break. Opt-in cards (`adopted`) and conditional cards (`conditional`) are marked separately after the list |
| `waived should cards` | should cards switched off, with their reasons |
| `restart signal` | When this signal comes, wrap up, hand off and open a new session |
| `core revision` | The kit revision the guidance was made from and the kit's current revision. If they differ, it is time to make the guidance again |
| `next action` | The next thing to do, read from the task file that was in progress |
| `resume` or `latest handoff` | The last handoff. There is none yet, as this is the first session |

The header is there so that the agent and you start from the same facts. For the same reason the agent repeats the header in its first reply and states how this session will work (read-only, a change that finishes in this session, or work that spans several sessions).

### 2. Hand over work in words

You do not need to memorise skill names. Say what you want to do:

```text
> Let's add a section on partial refunds to the refund guide
```

The entry skill `using-strata` finds the matching skill in the routing table, announces "using <skill> because <reason>", and follows that skill's procedure. Before editing files or committing, it shows what it will change and why, and how to undo it, and gets your confirmation. That is one of the base rules.

### 3. Record one decision

As you work, choices come up that bind future work. Left only in the conversation, such a choice passes the next session's agent by, so record it the moment it is made:

```text
> Let's calculate partial refunds per order item. The payment provider only supports cancelling per item, and splitting by amount ratio makes rounding differences that break settlement
```

Phrases like "let's go with" go to `strata.decision`. The agent sets out the decision, the reason and the alternatives considered and dropped, gets your confirmation, then runs the decision-record command:

```sh
"$STRATA_PYTHON" "$STRATA_KIT/kb" decision add --slug refund-partial --topic "refund calculation" \
    --decision "Partial refunds are calculated per order item" \
    --reason "The payment provider only supports cancelling per item" \
    --alternative "Split by amount ratio: rounding differences break settlement"
```

The reason given in the conversation goes into `--reason`, and the dropped alternative with its reason into `--alternative`. Each decision is one file in `.strata/decisions/`, and the decision list and the vault's decision notes are made again automatically from those records. The details are in [Record a decision](../guides/record-a-decision.md).

### 4. Close with a handoff

When it is time to stop, say the word below. The next session's agent will not remember this conversation, so what it needs to carry on is written to a file now:

```text
> handoff
```

`strata.handoff` creates a handoff file in the vault's `projects/shop-docs/sessions/` and fills it in: the work finished and its evidence, work in progress, this session's decisions, the judgement trail, and cautions the next session should know. For each unfinished item it writes both what blocks it and what will unblock it:

```yaml
in_progress:
  - description: "Write the partial-refund section of the refund guide"
    blocker: "The shipping-fee refund rule has not been decided yet"
    unblocked_by: "alice, who owns payments, confirms the rule"
```

Before closing, the skill runs the coverage gate (a check that the changed code has a specification that owns it) and the link check and writes their results into the handoff. `sessions/latest.md` now points to the handoff just written. Last, the skill fills `next_session` at the top of the handoff with the next session's file name or `none`; it does not close with that field empty.

Decision records live in the project repository's `.strata/decisions/`, so the handoff warns you if any decision record is not yet committed. The vault is synced when the session closes, but the project repository is not, so commit the decision records to make the decisions readable on other machines too.

### 5. Carry on in the next session

Open a new session and the header's `resume:` line becomes a `latest handoff next:` line. This line appears when the handoff's `next_session` is filled in, and seeing that it points to the handoff you just wrote tells you the record reached the next session:

```text
latest handoff next: none [sessions/session-2026-12-09-refund-guide.md]
```

The agent reads this handoff, shows the work in progress and what it is blocked on along with the header, and carries on. It does not remember the earlier conversation, but it starts from the same record and so comes back to the same place.

## Check that it worked

- The project's `.strata/decisions/` holds one decision file, and `"$STRATA_PYTHON" "$STRATA_KIT/kb" decision list` shows that decision.
- The vault's `projects/shop-docs/sessions/latest.md` points to this session's handoff.
- The header of a new session shows that handoff.

## Read next

- [The big picture](../concepts/overview.md) — explains why what you just saw works this way.
- [Handoff and resuming](../guides/handoff-and-resume.md) — the sections of a handoff, and what happens at context compaction.
- To follow the same flow on through planning, specification, build and verification, see [the tour](../tour/index.md).
