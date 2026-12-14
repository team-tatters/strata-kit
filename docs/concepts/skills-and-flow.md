---
title: Skills and the flow of work
status: ready   # draft | ready — only ready pages are published
translated_from: f97f0594d2ca
---

# Skills and the flow of work

> For anyone who wants to know what happens, and in what order, when work is handed to an agent. After reading, you can explain what a skill is and why it asks for evidence at every step, what documents each stage of work leaves, and what each of the six roles takes on.

## Summary

A skill is a **procedure the agent follows**. It is not a reference document to skim: each numbered step names the evidence to leave, and it ends only when every verification item holds. The kit has 16 core skills, plus optional packs (ideation, design) that only those who want them switch on.

Work flows from planning to specification, order, build, verification, review, deployment and operations, and each stage has defined documents it leaves behind. Six roles share the work. The kit does not, however, force this order. When a skill finishes it only suggests what could come next, and the person chooses. Growing an idea and looking back on past work are not stages of this flow; the person calls them when the person judges they are needed.

## Why it is needed

Agents take shortcuts by default. Judgements like "it is a small change, skip the spec" or "the tests will probably pass" sound reasonable in the middle of a conversation, but later nobody can tell on what grounds the work was called done. Writing rules down as prose is not enough to stop the habit.

Skills put checkpoints exactly where those shortcuts appear. Each step has defined evidence to leave (a file, command output, a record id), and next to it are the excuses an agent is likely to reach for when it wants to skip the step, each with its rebuttal. So "done" always means the same standard.

## How it works

### What a skill looks like

A skill is one file, `skills/<name>/SKILL.md`. Its description at the top of the file starts with "Use when" and says only when to use it, because apps pick skills by that description. The body has six sections.

| Section | What it holds |
|---|---|
| Overview | What this skill produces |
| When to use | The situations to use it in, and the ones not to |
| Process | Numbered steps, each with the evidence to leave |
| Rationalizations | The excuses for skipping steps, each with its rebuttal |
| Red flags | Visible signs that the skill is being skipped |
| Verification | What must be true before reporting completion, and the evidence for it |

Each skill has pressure scenarios in `evals/`. A pressure scenario is a situation that tempts the agent to take a shortcut, such as no time left or a user pressing for speed. The record there checks that without the skill the agent skips steps, and with the skill it passes.

### The entry skill and routing

Every session starts with `using-strata`. This skill does exactly two things. It shows a header with the project, the cards to keep and the next thing to do, and it sends the work to the skill that owns it. Which skill to send to is decided by the routing table in `skills/registry.yaml`, and profiles and projects can add or override routes. So people do not need to memorise skill names; they say what they want to do, such as "handoff" or "is it done?".

### Stages and what they leave

The table shows, for each stage of work, what is left as a document and which skill and role take the stage on. Read top to bottom, it is the path one piece of work takes from planning to operations.

| Stage | What it leaves | Skill | Role |
|---|---|---|---|
| Planning | A planning bundle: the source text, the evidence (fact list, crosswalk), the refined documents | `strata.planning` | builder |
| Specification | The desired specification: goals, scope, acceptance criteria with evidence, constraints, the list of differences | `strata.spec` | builder |
| Design | A design brief and its output | `design.brief` and others (design pack) | builder |
| Order | One order and a task file per layer and worker | `strata.order` | builder |
| Build | Code, tests, evidence | `strata.build-task` | worker |
| Verification | Evidence attached to a completion claim | `strata.verify` | anyone |
| Review | The reviewer's answer and what was done about it | `strata.review` | reviewer |
| Deployment | A pre-deploy note with facts, assumptions and rollback | No skill — a card and the operator role | operator |
| Operations | Indicators; for each worsening indicator, a signal note and the destination a person chose | `strata.signal` | librarian, builder |

Two things are not stages of the flow. `ideation.shape` (ideation pack), which grows an idea, leaves one idea note, and `strata.retro`, which looks back on past work, leaves the person's learning note. The kit does not require either as a step in the order; they are used when the person asks for them and judges it is time. That is not because they matter less. Growing a thought and looking back belong to the person, so the kit does not decide when they happen.

Some skills can be used at any stage: `strata.decision` to record decisions, `strata.kb-update` to update knowledge documents after code changes, `strata.handoff` to close a session, `strata.distill` to carry a judgement that holds beyond this project into personal knowledge, `strata.translate` to make other-language editions of documents, and `strata.init-wizard` to make a project's guidance. Together with `strata.security` for the security note, that makes 16 core skills.

Deployment has no core skill because deployment procedures differ too much between projects. Instead, the base rule "deploy only to check what reproduces only in that environment" and the operator role draw the lines to keep.

### The six roles

A role bundles what it may do and what it does not do. The "does not do" column in particular is the line that keeps roles from stepping on each other's work.

| Role | What it does | What it does not do |
|---|---|---|
| builder | Talks with the person, splits the work and hands it out, and reports what is done and what waits on the person | Does not close a session without a handoff |
| worker | Takes a complete specification, builds one task within one layer, and reports with evidence | Does not write code without a specification or leave its assigned layer |
| reviewer | Takes a review request in a fresh context and checks spec compliance first, code quality second | Does not edit the code under review |
| supporter | Searches the knowledge base and rules, answers with sources, and leaves changes as proposals | Does not edit code or specifications directly |
| operator | Deploys and changes environments only after a pre-deploy report, and measures the user flows the change touches | Does not deploy without the report |
| librarian | Once a day, aligns documents with measurements and merged changes, collects indicators and writes worsening ones up as signal notes | Does not choose where a signal goes, and does not edit code, tests or configuration |

The Claude Code plugin registers these six as role agents. When one person works in one session, the builder does most of the work; as the work grows, the roles are split.

### The order is a suggestion

What can follow each skill is listed as candidates in `skills/next.yaml`, and `kb skills next <skill>` shows them. The end of the list always has "do nothing". A project can decide per area whether the kit decides or only proposes, but that changes only the order and wording of the suggestions, not what is allowed.

## Example

That the order is only a suggestion shows in the actual output. Asking what can come next after finishing a specification gives this (the command prints its text in Korean today). The brackets show the area a candidate belongs to and whether the project lets the kit decide in that area (decides) or only propose (proposes); an area left unset decides.

```text
$ "$STRATA_PYTHON" "$STRATA_KIT/kb" skills next strata.spec
strata.spec 다음 후보 (고르는 것은 사용자, 안건마다 자리를 바꿔 고를 수 있다)
  1. strata.order — 명세가 승인됐다 — 오더와 태스크로 나눈다 [planning: decides]
  2. design.brief — 명세에 화면이 있거나 출시에 문서·이미지·포스트가 필요하다 — 디자인을 브리프에서 시작한다(design 팩) [planning: decides]
  3. strata.review — 만들기 전에 기준을 독립적으로 확인한다
  4. strata.decision — 명세를 쓰다가 앞으로의 일을 묶는 제약이 정해졌다 [architecture: decides]
  5. 아무것도 안 함 — 지금은 여기서 멈춘다
```

In English the candidates read: 1. `strata.order` — the specification is approved, split it into an order and tasks; 2. `design.brief` — the specification has screens, or its release needs a document, image or post, so start the design from a brief (design pack); 3. `strata.review` — an independent check of the criteria before building; 4. `strata.decision` — writing the specification settled a constraint on future work; 5. do nothing — stop here for now.

If the person picks 3 the work goes to review; if they pick 5 it stops there. The choice is recorded in the progress file and in the judgement-trail section of the handoff.

Kit commands on this page are written `"$STRATA_PYTHON" "$STRATA_KIT/…"`. A Claude Code session with the plugin sets both; outside a session, `sh <plugin>/hooks/run.sh where` shows them ([Install](../getting-started/01-install.md)).

## Common misunderstandings

- **"A skill is a document the agent consults."** A skill is a procedure to follow. The checkpoints and the evidence are in the body, so acting on the description alone is not following the skill.
- **"All work has to go through every stage from planning to operations."** The stages are a map. Fixing one file can be done without a specification or an order. Recording decisions and confirming before a state change, however, are never left out.
- **"Using the six roles takes six agents."** A role is a set of what it may and may not do. One session can take several roles in turn.
- **"Skills guarantee that the agent never skips steps."** The pressure scenarios only check that the procedure is followed; there is no measurement yet that this is more productive than other ways of working.

## Related pages

This page expands the third principle of [The big picture](overview.md). The standard by which a skill calls something finished continues on the next page.

- [Specifications and convergence](specs-and-convergence.md) — the specification stage and what "done" means
- [Your first session](../getting-started/03-first-session.md) — see the entry skill and the header yourself
- [Skill list](../reference/skills.md) — when to use each skill
- The source for all the stages: [the flow of work](../../core/docs/en/methodology/work-flow.md)
