---
title: "Tour"
status: ready   # draft | ready — only ready pages are published
translated_from: f92103af7ef6
---

# Tour

The tour is for people using strata-kit for the first time: you take one example project from start to finish and learn the methodology by doing it. Each lesson covers one idea, gives you a command to run or something to say to the agent, and shows with real output what you should see when it worked. By the end of the common course you will have taken one meeting memo all the way through specification, decision, implementation and verification into the next session.

If you would rather read the ideas first, start with [The big picture](../concepts/overview.md); to apply strata-kit to your own project straight away, see [Getting started](../getting-started/01-install.md). The tour covers the same ground with an example project you follow along.

## Courses

| Course | Example project | What you learn | What you need |
|---|---|---|---|
| [Common course](common/01-install.md) | `shop-docs` — order, payment and refund help pages | The whole methodology, from install through planning → specification → decision → implementation → verification → handoff → the next session | Claude Code, git, uv |
| [Web course](web/01-profile.md) | `shop-web` — a Next.js order screen | Choosing a profile, frontend layers, the layer checker, the design contract | The common course + Node.js |
| [API course](api/01-profile.md) | `shop-api` — a Kotlin/Spring order service | CQRS layers, ArchUnit checks, opt-in rules such as soft delete | The common course + JDK, Gradle |

If you are new, start with the common course. The web and API courses assume you have finished it and cover only what changes with the stack.

## Common course

1. [Install](common/01-install.md) — the plugin with two commands, the vault and the kit clone with the install script
2. [A look around the vault](common/02-vault.md) — where records live, and the three kinds of record
3. [Make the guidance](common/03-guidance.md) — the wizard's four steps and the person's approval
4. [First session](common/04-first-session.md) — reading the header, handing work to the entry skill
5. [From planning to specification](common/05-plan-to-spec.md) — split the source into facts, then write the specification
6. [Record a decision](common/06-decision.md) — turn what was settled in conversation into a decision record
7. [Task and build](common/07-task-and-build.md) — split the specification into work and finish it with evidence
8. [Verify](common/08-verify.md) — evidence instead of "should work"
9. [Handoff](common/09-handoff.md) — how to close a session
10. [Resume in the next session](common/10-resume.md) — how an agent with no memory gets back to the same place

## Web course

1. [Choose a profile](web/01-profile.md) — guidance for a Next.js repository, and what the profile adds
2. [Frontend layers](web/02-layers.md) — split one screen into layers and write the layer map
3. [The layer checker](web/03-layer-check.md) — catch layer violations with dependency-cruiser
4. [The design contract](web/04-design-contract.md) — design values come from tokens; exceptions carry a deadline

## API course

1. [Choose a profile](api/01-profile.md) — guidance for a Kotlin/Spring repository, and what the profile adds
2. [CQRS layers](api/02-cqrs-layers.md) — split commands and queries into layers and packages
3. [ArchUnit checks](api/03-archunit.md) — bind the layer direction with JUnit tests
4. [Opt-in rule: soft delete](api/04-soft-delete.md) — a rule you choose to adopt, and checking a rule that has no checker

## How to read a lesson

- Every lesson has the same order: What you will do → Try it → What you should see → What happened → If you get stuck → Next lesson.
- In **Try it**, lines starting with `$` go to your terminal and lines starting with `>` go to the agent.
- The output under **What you should see** is real. Paths, machine names and version hashes will differ on your machine, and the agent's wording varies from run to run while the content stays the same.
- The tour was run and recorded with Korean skills and guidance (`--locale ko`). So the outputs stay in Korean in every language edition, and the prose around each output explains what it means.
- Unfamiliar words are in the [Glossary](../glossary.md).
- At the end of a lesson, follow the link to the next one. You can stop anywhere: getting you back to exactly where you stopped is the problem strata-kit sets out to solve, and lessons 9 and 10 show how.
