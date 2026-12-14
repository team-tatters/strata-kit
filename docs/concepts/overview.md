---
title: The big picture
status: ready   # draft | ready — only ready pages are published
translated_from: 46a2645db777
---

# The big picture

> The first concept page to read if strata-kit is new to you. After reading, you can explain what parts the kit is made of, where a rule is written once and where it spreads from there, and what the kit deliberately does not do.

## Summary

strata-kit has three layers. The **core** is the methodology itself, tied to no app (base rules, recommendation cards, roles, layer and naming rules, skills, documents). **Adapters** are files generated from the core for apps such as Claude Code and Codex to read. **Tools** are the programs that actually run the core, such as the wizard and the knowledge-base engine. Rules are written once, in the core, and every file an app or a project needs is made from there.

The kit keeps five principles and deliberately does not do some things. Both are set out under "How it works" below.

## Why it is needed

The easiest way to tell an agent how to work is to write rules as prose in an instructions file. With one project that is enough, but as projects and apps multiply, the same rules get copied into several files, each a little different. You cannot tell which file is current, and fixing a rule in one place does not reach the other projects.

strata-kit keeps the source of the rules in one place, the core, and generates the files each project and app needs from that source. Each generated file records the core revision it was made from (a commit of the kit repository). So when the core changes you can see right away which projects' instructions have fallen behind.

## How it works

### The three layers

The table shows what each layer holds and where it lives in the kit repository. The units that select and bundle the core for a project (profiles and skills) get a row of their own.

| Layer | What it holds | Folders in the kit |
|---|---|---|
| Core | Base rules, recommendation cards, the six roles, schemas, layer and naming rules, methodology documents | `core/` |
| Units that bundle the core | Card selection and checkers per stack (profiles), skill procedures and the routing table | `profiles/`, `skills/` |
| Adapters | The Claude Code plugin, the Codex bundle, the `AGENTS.md` and `CLAUDE.md` generated for each project | Generated from the inputs in `adapters/` into `dist/` and into each project |
| Tools | The guidance wizard, the plugin and bundle generators, the knowledge-base engine (`kb`) and its MCP server, checkers such as doctor | `tools/`, `kb/` |

The core does not know the name of any particular app. A card saying "record a decision in the same session" is the same in every app; how that card goes into Claude Code's instructions is the adapter's job. So supporting a new app does not require changing the core.

Adapters are never edited by hand. The first line of a generated `AGENTS.md` records `core_revision` and `adapter_revision`, and when the core changes you make it again with the wizard's `generate`.

### Five principles the kit keeps

1. **On the surface it is spec-driven development; underneath it is personal knowledge.** What was done and why (the alternatives dropped, the background consulted, reviews and rebuttals) is kept so that agents find and use it precisely and people can come back later and learn from it. In retrospectives and ideation the agent does not hand over conclusions or ideas; it gives questions and process.
2. **Recommendations are written as cards.** A rule is written in fixed fields, down to its strength (must, should, may), when it applies, evidence, counter-examples and a way to verify it. See [Cards and base rules](cards-and-constitution.md).
3. **Skills are procedures to follow, not documents to read, and they end with evidence.** See [Skills and the flow of work](skills-and-flow.md).
4. **Specifications state the desired shape, knowledge documents state the shape that was built, and done means the two are the same.** See [Specifications and convergence](specs-and-convergence.md).
5. **Rules exist once, in the core.** Adapters are generated and carry the core revision that made them.

### What the kit does not do

- **It does not force the order of work.** When a skill finishes it suggests what could come next, but "do nothing" is always on the list and the person chooses.
- **It does not judge in the person's place.** When a plan and the code disagree, a person decides which side is wrong; a person decides where a worsening indicator goes. The agent gathers evidence and leaves the question.
- **It does not guess where the vault is.** The vault is the Markdown folder where records pile up ([glossary](../glossary.md)). Without the `STRATA_VAULT` environment variable the engine neither reads nor writes records.
- **It does not write into the product's own flows.** Operations indicators are collected only through read-only commands the project names, and handling the product's incidents and feedback stays the product's work.
- **It does not deploy to check something.** Not using a deployment to check what can be checked locally is one of the base rules.
- **It does not plant instructions in a repository the team has not adopted it for.** In a shared repository the instructions and records can live outside the repository ([Where records live](where-records-live.md)).

## Example

When you run the wizard in a documentation project called `shop-docs`, the cards from the core that apply to it are selected and generated into `AGENTS.md`. The first line tells you which kit the file was made from:

```text
<!-- generated by strata-kit wizard | core_revision: <hash> | adapter_revision: <hash> | profile: core.generic | 2026-12-07 -->
```

Say that a few weeks later you update the kit and the wording of one card changes. Whether the instructions have fallen behind shows in the header you see when a session starts: the revision the instructions were made from and the kit's current revision appear side by side on one line:

```text
core revision: <hash> · adapter revision: <hash> (kit now: <hash>)
```

If the two differ, make a new proposal with `"$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" recommend`, read and approve it, then write the instructions again with `generate`. The files for Codex are generated from the same cards, so the two apps never read different rules.

Kit commands on this page are written `"$STRATA_PYTHON" "$STRATA_KIT/…"`. A Claude Code session with the plugin sets both; outside a session, `sh <plugin>/hooks/run.sh where` shows them ([Install](../getting-started/01-install.md)).

## Common misunderstandings

- **"strata-kit is a Claude Code plugin."** The plugin is just one of the adapters. The methodology lives in the core, and other apps or people that read `AGENTS.md` and `SKILL.md` use the same rules.
- **"I change the rules by editing the generated `AGENTS.md`."** It is overwritten on the next generation. To change a project's rules, adopt or switch off cards with the wizard (with a reason); to change the rules for the whole kit, change the cards in the core.
- **"Using the kit means working only in a fixed order."** The order is only a suggestion. What you must keep are the must cards, and most of them are about "leave a record" and "show evidence".
- **"It has been proven that this method is better."** So far the evidence comes from one person on a few projects. It has not been reproduced elsewhere or measured against other ways of working.

## Related pages

After this page, read the concept page for each principle. If you would rather try it yourself, go on to Getting started.

- [Cards and base rules](cards-and-constitution.md) — what a rule looks like and how strong it is
- [Skills and the flow of work](skills-and-flow.md) — the procedures agents follow and the stages of work
- [Specifications and convergence](specs-and-convergence.md) — how "done" is judged
- [Where records live](where-records-live.md) — whether a file goes in the repository or in the vault
- [Set up guidance for your first project](../getting-started/02-first-project.md) — make an `AGENTS.md` yourself with the wizard
- The full methodology the agents read: [core documents](../../core/docs/en/)
