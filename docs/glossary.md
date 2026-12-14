---
title: Glossary
status: ready   # draft | ready — only ready pages are published
translated_from: 42ebb5684d8e
---

# Glossary

## Summary

The page to look up an unfamiliar word while reading the docs. Each term is defined in one line, in alphabetical order; when one line is not enough, the page on the right explains it in depth.

## Table

| Term | Meaning | More |
|---|---|---|
| Acceptance criterion | A condition that must be true when the work is done. The desired specification lists each one with its evidence | [Write a feature specification](guides/write-a-spec.md) |
| Active file | A per-machine file holding the state of the session in progress (`.strata/local/active/`). The header's next action comes from it | [Handoff and resuming](guides/handoff-and-resume.md) |
| Adapter | A file generated from the core for a particular app to read: the Claude Code plugin, the Codex bundle, `AGENTS.md` and `CLAUDE.md` | [The big picture](concepts/overview.md) |
| As-built specification | A knowledge document stating what the code actually does now. Updated in place every time the code changes | [Specifications and convergence](concepts/specs-and-convergence.md) |
| Base rules | The eight must cards every project follows (the constitution). The wizard never switches them off | [Cards and base rules](concepts/cards-and-constitution.md) |
| Baseline | The list of problems that already existed at adoption. Problems inside it receive no grade; only new ones count | [Checks and grades](concepts/grades-and-checks.md) |
| Claim | Writing into an order file, before starting it, that "this session on this machine is doing this order now", so that other sessions do not do the same work twice | [Tour: tasks and building](tour/common/07-task-and-build.md) |
| Conditional card | A card switched on as a must without asking when a fact about the project holds, such as using the vault | [Cards and base rules](concepts/cards-and-constitution.md) |
| Context compaction (compaction) | An app shortening a long conversation. Just before it, a hook saves the progress to a file | [Handoff and resuming](guides/handoff-and-resume.md) |
| Convergence | The desired and the as-built specification becoming the same. What "done" means in strata-kit | [Specifications and convergence](concepts/specs-and-convergence.md) |
| Core | The methodology itself, independent of any tool: base rules, recommendation cards, roles, layer and naming rules, skills and documents. Adapters are made from it | [The big picture](concepts/overview.md) |
| Coverage gate | The check that, when a session closes, matches changed code against the specifications that own it and counts changes with neither an owning specification nor a `doc_change` declaration | [Specifications and convergence](concepts/specs-and-convergence.md) |
| `covers` | The field where an as-built specification lists the code surfaces (paths, symbols, endpoints, tables) it is the source of truth for. A surface has one owner | [Specifications and convergence](concepts/specs-and-convergence.md) |
| Decision note | A copy for people, generated from a decision record into the vault's `decisions/`. Never edited by hand | [Where records live](concepts/where-records-live.md) |
| Decision record | A file holding one architecture decision. Written only with the decision-record command; changed by replacing it with a new decision or withdrawing it | [Record a decision](guides/record-a-decision.md) |
| Desired specification | The goals, scope, acceptance criteria with evidence, constraints and list of differences for what you want to build | [Specifications and convergence](concepts/specs-and-convergence.md) |
| detached | The placement that keeps Tier P in the vault and commits nothing to the code repository | [Use it alone in a team repository](guides/use-in-a-team-repo-alone.md) |
| Divergence judgement | The four judgements a person picks from when the plan and the code differ: consistent, document is stale, plan gap, implementation defect | [Judge a divergence between plan and build](guides/judge-a-divergence.md) |
| `doc_change: none` | A session's declaration that it changed code but not the shape, so it did not update the document. A reason is required | [Specifications and convergence](concepts/specs-and-convergence.md) |
| embedded | The default placement, keeping Tier P in the code repository's `.strata/` | [Where records live](concepts/where-records-live.md) |
| Entry skill | `using-strata`, the skill every session starts with. It shows the header and sends the work to the skill that owns it | [Skills and the flow of work](concepts/skills-and-flow.md) |
| frontmatter | The YAML block at the top of a document, stating its kind and status. Not the same thing as the header shown when a session opens | [Document format](reference/document-format.md) |
| Generated view | A document made from its sources, such as an index, decision note, node page or search index. Never edited by hand | [Where records live](concepts/where-records-live.md) |
| Grade | How strongly a check result stops the work: advisory (reports only), default (stops unless overridden), block (always stops) | [Checks and grades](concepts/grades-and-checks.md) |
| Handoff | The record left in the vault when a session closes: work finished, work in progress and what blocks it, decisions, cautions | [Handoff and resuming](guides/handoff-and-resume.md) |
| Harness | An app that runs agents, such as Claude Code or Codex | [Use it in other apps](guides/other-harnesses.md) |
| Header | The few lines shown at session start: the project, must cards, the next thing to do and the last handoff | [Your first session](getting-started/03-first-session.md) |
| Hook | A command an app runs on its own at set moments, such as session start, just before context compaction, or a file edit | [Handoff and resuming](guides/handoff-and-resume.md) |
| Implementation review | The section at the end of a planning document and its `implementation` block, stating item by item how the plan was built in code | [Specifications and convergence](concepts/specs-and-convergence.md) |
| Knowledge-base engine | The command-line tool `kb`, which reads and writes the vault, and an MCP server with the same functions. It holds search, gates and the decision-record commands | [The big picture](concepts/overview.md) |
| Layer | A tier the code is divided into by the role it plays. Which way one layer may refer to another is fixed, and checkers keep to that direction | [Layers and naming](concepts/layers-and-naming.md) |
| Layer map | The file that gives each path of a project its layer (`.strata/layer-map.yaml`). Hooks and checkers judge layers from this map and the path, not from markers | [Layers and naming](concepts/layers-and-naming.md) |
| ledger | A progress file that several sessions append to in turn. Closing it names the next session | [Handoff and resuming](guides/handoff-and-resume.md) |
| Marker | A comment recording a file's layer or domain (`@strata:layer L2`). For now it is for people to read and search | [Layers and names](concepts/layers-and-naming.md) |
| MCP | The standard way an app calls outside tools. The knowledge-base engine offers the same functions as an MCP server | [Use it in other apps](guides/other-harnesses.md) |
| must · should · may | A card's strength. must is not negotiated, should can be switched off with a reason, may is advice | [Cards and base rules](concepts/cards-and-constitution.md) |
| no-go | The state in which a session cannot close as done because the coverage gate's grade is unresolved | [Specifications and convergence](concepts/specs-and-convergence.md) |
| Node | A topic unit of the table of contents people read. The key that gathers specifications, decisions and session records onto one page | [Document format](reference/document-format.md) |
| Opt-in card | A card the wizard asks about; once adopted it is a must in that project | [Cards and base rules](concepts/cards-and-constitution.md) |
| Order | A work order that splits an approved specification into task files per layer and worker | [Skills and the flow of work](concepts/skills-and-flow.md) |
| Override | A record that lets a default-grade failure through for a while, with a reason and an expiry date. It loses effect after that date | [Checks and grades](concepts/grades-and-checks.md) |
| Placement | The choice of keeping Tier P inside the code repository (embedded) or in the vault (detached) | [Where records live](concepts/where-records-live.md) |
| Placement manifest | The Tier P file `profile.yaml` that states the project id, the placement and the grades of the rule families | [Where records live](concepts/where-records-live.md) |
| Planning bundle | A folder that splits an outside planning source into the source text, the evidence (fact list, crosswalk) and the refined documents | [Write a feature specification](guides/write-a-spec.md) |
| Pressure scenario | A test kept for each skill: without the skill the agent skips steps, and with it the test checks that the procedure is followed | [Skills and the flow of work](concepts/skills-and-flow.md) |
| Profile | A per-stack bundle of card selection, layer map, checker templates and conventions. Either active or draft | [Profile list](reference/profiles.md) |
| Recheck | The state of a plan marked as implemented whose code has since changed, so plan and code must be compared again | [Judge a divergence between plan and build](guides/judge-a-divergence.md) |
| Recommendation card | A file stating one rule as claim, strength, conditions, evidence, counter-examples and verification | [Cards and base rules](concepts/cards-and-constitution.md) |
| Role | A unit for sharing out the work. There are six: builder, worker, reviewer, supporter, operator, librarian | [Skills and the flow of work](concepts/skills-and-flow.md) |
| Rule family | A group of rules graded together: `layers`, `naming`, `rules`, `coverage`, `links`, `stages`, `boundaries` | [Checks and grades](concepts/grades-and-checks.md) |
| Skill | A procedure the agent follows. Each step has evidence to leave, and it ends only when the verification items hold | [Skills and the flow of work](concepts/skills-and-flow.md) |
| Tier L · P · V | The three places files live. L is volatile per-machine state, P is the project's guidance, V is the history and outputs in the vault | [Where records live](concepts/where-records-live.md) |
| vault | An ordinary Markdown folder where session records, tasks, knowledge documents and measurements accumulate. The engine finds it through `STRATA_VAULT` | [Where records live](concepts/where-records-live.md) |
| Wizard | The tool that diagnoses a project, proposes cards and, once approved, makes the guidance files (`tools/wizard.py`) | [Set up guidance for your first project](getting-started/02-first-project.md) |
