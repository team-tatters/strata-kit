---
title: strata-kit documentation
status: ready   # draft | ready — only ready pages are published
translated_from: e7689c534171
---

# strata-kit documentation

Agents pour out ideas, code and documents in an instant. But understanding what was made and why, and taking responsibility for it to the end, is still left to people. **strata-kit** is a methodology kit that ties the whole process of thinking and building with agents together with structure and records, so ownership of the results stays in people's hands.

Run the same task with the same model, and the difference shows in numbers.

- **Structure violations 8–14 → 0–2**: accuracy holds, and whichever model runs it, Haiku, Sonnet or Opus, the code is divided into the layers and folders the conventions call for.
- **All 14 sessions start with a plan**: before touching the code, the session first agrees on what goes where in a plan file.
- **83–88% of unfinished work picked up again**: a new session that read the handoff points out the remaining work again on its own (24–30% without the handoff).
- **Runs that carry on across accounts and agents**: when one account reaches its limit, [Quilt](https://quilt.tatters.io) switches to another subscription account or agent, and the new session carries on from the kit's handoff and git state.
- **Side effects checked at the planning stage**: from the specifications, decisions and code map built up so far, it shows before implementation where a new plan has effects and which decisions it collides with.
- **Proven in practice across five areas**: [Quilt](https://quilt.tatters.io), a product spanning Go, Rust, web, iOS and Android, has been built this way from the start, carrying some 190 decisions and about 70 session records.

The kit is for people who want to sharpen their own judgement rather than stop at taking answers from an agent, and for people who must manage and explain results handed on to other sessions and colleagues. Beyond software development, it links **ideation**, which grows a thought, and **retrospectives**, which learn from past judgements, into one record in the [vault](glossary.md). To start right away, pick the path that fits your situation under [Where to start](#where-to-start), and look up unfamiliar words in the [glossary](glossary.md).

## The loop that runs on records, and the parts

![The loop: people work, every step is recorded in the vault, and the next session reads the same records and carries on. Inside the vault are living docs, the work log and the index.](images/strata-loop.svg)

Whether a person works alone or with an agent, every step of planning, specification, decision, implementation and verification is left in the [vault](glossary.md) (a Markdown folder). The next session reads these records and carries on from the same evidence. Records in the vault fall into three kinds by their nature.

- The **work log** (session records, tasks): written once and never edited, only added to.
- **Living docs**: each topic keeps one document that is rewritten again and again, and every rewrite links the work log entries it was based on as its source.
- The **index**: generated automatically from the work log and the living docs, and never edited by hand.

![The parts: from the method, the guidance wizard makes project instructions; Claude Code and other apps without hooks read the instructions, and both read and write the same vault through the knowledge-base engine.](images/strata-kit-parts.svg)

The parts are simple. The method can be learned and used without an agent, and the guidance wizard makes each project's instructions from the method. Claude Code, which supports hooks, and other apps without hooks both read and write the same vault through the knowledge-base engine.

## See side effects and scope at the planning stage

The documents agents leave behind do not end as archived records. They become the knowledge base (KB) for the next plan, and bring side effects and conflicts to light before a single line of code is written.

Documents in the vault are grouped into **topic nodes**. When you start a new plan (`strata.planning`), outside source material such as a Notion plan, meeting notes, a ticket or an idea note is split into facts, and each fact is given its place. Then `kb planning impact` builds an impact report (`audit/impact.md`) from the plan's topic node. The report brings five things together at a glance.

- the node's specifications
- the code those specifications own
- the code one step away, and its tests
- the node's decisions
- other plans in the same node

If a new plan contradicts a current decision or overlaps another plan, this is put in front of a person right away, before implementation. Whether to change the specification or replace the existing decision is for the person to decide.

## Four things built-up records give a team

Records grouped by topic node do more than show a plan's scope at the planning stage. As documents and history build up, they turn straight into strength in four jobs a team runs into.

- **Debt becomes visible.** For each topic, the node page automatically gathers onto one page the final shape, policies, decisions, plans and work log, together with **debt**. When you start a plan, the debt left in that topic shows up with it, so deferred homework is not missed and goes into the plan.
- **New team members get onboarded faster.** Instead of digging through long conversation logs, a newcomer reads the node pages, the living docs and the last handoff, and starts from the same evidence. When they are served as a KB piece in [Quilt](https://quilt.tatters.io), a new member's agent also finds and reads the same documents, just like the sessions in other pieces. At 12 handoff points in real projects, a new session that read the handoff pointed out 83–88% of the unfinished work again; without that one document it was 24–30%.
- **Midpoint reviews speed up product improvement.** Because the raw plan, specification, decisions and implementation are linked, looking back midway shows at once where the plan and the build diverged and why a decision went the way it did. Through retrospectives and [divergence judgement](guides/judge-a-divergence.md), the next improvement is chosen on evidence rather than a hunch.
- **When something goes wrong, the cause is found fast.** Changed code traces back to the specifications and decisions that own it, and to the work log. Since the records keep when, by which decision, what changed, the cause is narrowed down from the records instead of guesswork.

## Keeping ownership while working with agents

Agents finish work fast, but they easily leave results where, when you come back, it is hard to tell what changed and why. strata-kit keeps the size and context of the work in people's hands with six rules.

- **Thinking and learning stay yours.** In **ideation**, which grows a thought that has no shape yet, the agent does not hand you the answer but gives questions and process, and each idea leaves one note. In **retrospectives** too, it does not draw the conclusion for you; it finds in the records the reasons at the time, the alternatives that were dropped, the background knowledge and a better path. What to learn is for the person to decide, and it is kept as a learning note.
- **The plan is written before the code.** Before touching anything, the session writes down in a file what goes where. The person reads those few lines, not the whole code, and corrects the direction.
- **The size of the work is visible.** The session states, with reasons, whether this job is small, medium or large, or needs design first. Large jobs and jobs that need design come up to where a person decides.
- **Changes can be followed and compared.** Changing a decision means marking the old one as replaced and recording a new one, so a decision is never quietly overturned in the middle of a conversation. A specification names the code it describes, so when the code changes and the specification does not follow, a check reports the gap, and the verification evidence is kept in files too.
- **Judgements come up as proposals.** When the plan and the code diverge, the person chooses which side was wrong and what to do next. The agent gathers evidence and puts forward options.
- **The next session carries on from the same place.** A new session does not remember the previous conversation, but when it starts it reads the project's decisions, the last handoff and the next action from the vault. Whether the agent changes or a person does the work directly, the work carries on from the same documents.

## Effect and cost in numbers

These are the results of running the same task (16 sessions), in five language versions, with the same model.

| | Without the kit | With the kit |
|---|---|---|
| Hidden tests passed (of 108) | 102–108 | 104–108 |
| Shape of the code | crammed into 4–17 files | 65–95 files divided into layers and folders |
| Cost of one run | $3.5–4.2 | $5.5–8.8 |

The same shape comes out when the model changes. These are the results of running the same Kotlin task with three models.

| Model | Structure violations (without → with the kit) | Hidden tests (with the kit) | Cost multiple |
|---|---|---|---|
| Haiku | 10–13 → 0–2 | 104–106 | about 1.8× |
| Sonnet | 8–9 → 0–2 | 105–108 | about 2× |
| Opus | 12–14 → 0–2 | 107–108 | 1.1–1.7× |

Most of the added cost goes into dividing the code into layers and folders. The recording procedures, such as plan lines, resume summaries and the start skill, together account for about $1 per run. Most of what the kit costs is the price of the structure itself, and that structure becomes the map the next person and the next session use to read the code.

It fits best for code that several sessions and several people pick up from one another, decisions you will later have to explain, and products where cost grows when the structure falls apart. It also fits people who want to grow their own judgement, not only their results. A retrospective needs records to look back on.

## The same shape on every stack: profiles and conventions

If the procedures leave the records, it is the conventions that shape the code. In measurements that took the kit apart one piece at a time, what decided how the results were laid out was the convention body. With the body, every run produced the same layers; without it, each run came out differently.

A single sentence can change the outcome. Before "components come from the container" was added to the NestJS convention, all six runs had 0 injectable components; after it was added, they rose to 41, 46 and 52. The NestJS profile now ships with a structure check that enforces this rule, and all six runs produced 47–52 and ended with 0 check violations.

A **profile** bundles one stack's convention body with the checks that enforce it into one set. The same kind of code always sits in the same place under the same name, so even when the session changes, it knows at once where to look.

| Profile | Without the kit | With the profile |
|---|---|---|
| Kotlin · Spring | no layers, 8–9 structure violations | the convention's layers, 0–2 structure violations |
| NestJS | one folder, no role suffixes | folders and suffixes by role, 47–52 injectable components |
| Go service | flat in one root package | packages by layer |
| Go service (a project that already has a structure) | 8.3 structure violations on average | 0 structure violations (all six runs) |
| Rust | flat `src` | layer modules |

The full list of profiles is in [Profiles](reference/profiles.md).

Conventions are written to four principles.

- **Written in containers every project has.** A layer's place is stated as package paths, module paths, folders and file suffixes, so it applies as is from the first session, even in an empty project.
- **Stronger containers go on top.** Where there are build modules or a framework's container, the compiler and the container keep the direction.
- **Each thing has one owner.** Stored state, the values on a screen and the state of one task are each owned by one place only. Code on the same layer does not reference sideways, and what is shared moves down a layer.
- **Existing code is handled narrowly.** Whether to follow the existing layout is decided by what the code already holds, and that judgement is kept in a file so the next session does not decide it again.

The rules for dividing layers by role and naming them, the order from plan through specification to implementation, and the habit of keeping decisions in files all work just as well when people do the work themselves.

## The five parts of the kit

strata-kit's core is made of five elements, each with clear rules of conduct.

- **Recommendation cards**: documents that state a working rule with its claim and evidence, when it applies and counter-examples. They come as what must always be followed (`must`) and what can be switched off with a recorded reason (`should`).
- **Skills**: the procedures the agent follows. Each says when to use it, what evidence must be left before it ends, and the excuses that come to mind when you want to skip a step, with the answer to each.
- **Roles**: the seats that share the work. Each has what it may and may not do.
- **Hooks**: when a session starts, they show the project, the cards to follow and the next action as a header, and before the context is compacted they save the progress to a file.
- **Knowledge-base engine**: a command-line tool and MCP server that reads and writes the vault.

Instructions are written as `AGENTS.md` and procedures as `SKILL.md`, so not only Claude Code but other apps such as Codex and Gemini CLI, and agents run directly through an API, read the same rules. The kit also checks, app by app, that the instructions actually reach the session. In Gemini CLI, this check led to a fix in how the header is delivered, so that it reached all 16 sessions.

## Tuning it to your project

Each project needs different rules and a different level of strictness. The kit sets aside places to choose them.

- **Guidance wizard**: examines the project and proposes a profile and cards, and once a person approves, writes that project's instruction files. When the cards change, it rewrites the instructions to keep them current.
- **Check grades**: set how strictly quality is enforced. Start with warnings only, then raise them one step at a time while watching the numbers.
- **Layer map**: leaves the layout of existing code as it is and only lays the rules over it.
- **Reasoned exceptions**: with a recorded reason, a `should` card can be switched off, and that reason passes unchanged to the next session and the next person.

Details are in [Customization and configuration management](concepts/customization.md) and [Checks and grades](concepts/grades-and-checks.md).

## Stronger together with Quilt

[Quilt](https://quilt.tatters.io) is a work environment in which one person ties several agent sessions into one hub and runs them, and it has been developed with strata-kit from the start. The hub and command-line tools are built in Go, the desktop app's base in Rust, the screens as a web frontend, and mobile in iOS and Android, and all five areas were carried out the same way. One person, working with agents, has built up some 190 decisions and about 70 session records, showing in practice that a product spanning several languages and platforms can be carried through to the end.

The structure and records strata-kit builds up become stronger when several agents work together on Quilt. The biggest difference is that **the work does not stop**. Because the kit leaves a handoff for every session, even when one account reaches its usage limit or its token expires, Quilt switches to another subscription account or another agent and carries on running the same work. The session that takes over reads that handoff and git state and starts from the same place.

- **Carrying on while switching accounts and agents**: the hub manages a pool of subscription accounts and watches each account's limit separately. When one account approaches its limit or stops, it proposes a handover, and when a person approves, or if there is no response, HighFive decides and hands the work over, in order, to another subscription account with room left → another agent in the same piece (Codex · sLLM). The handoff and git state go along with the handover, and a record of the switch is kept. Even when one account stops, the work and flows of the other accounts and agents keep running. When a flow is published, the approval screen shows in advance the account pool and agent order that will stand in.
- **An account path for each agent**: each agent in a piece chooses its own path to an account. You can choose among its own account (a login inside the piece), a token file (a file on this Mac read at session start and passed as an environment variable, `claude setup-token`) and a provider (a provider name on the hub, or an sLLM on a local model server piece such as LM Studio), so in one piece Claude works on a subscription token while Codex works on a local sLLM. The principle is to stay within subscriptions, and when running on a subscription, the paid API billing variables are cleared from the session environment. Tokens are left nowhere in settings, records or exports, and people who receive a shared pack or flow work with their own accounts.
- **KB piece (a bundle of documents)**: like strata-kit's vault, it points at a person's folder, or the hub keeps uploaded files. Sessions in any piece find and read the same documents with `kb_search` · `kb_read` · `kb_spec` · `kb_node`. People find them with the same search on the console's Documents screen (Ask · Search · Manage · Proposals) and ask a session dedicated to the documents. Word, PowerPoint, PDF and mail are also turned into documents when uploaded, and the only way a session can change a document is a proposal that a person approves.
- **Artifact piece**: whichever agent and account made them, HTML mockups, reports, static websites, images, Markdown and PDFs are published in one place under the same name, and each version is kept along with who made it. Because they open isolated at an address separate from the console, chart and diagram scripts run as they are, and they open anywhere, on mobile or desktop. When a person approves, they are published externally to MinIO, S3, Cloudflare R2 or GitHub Pages.
- **Pieces**: the work seats the hub runs (a local folder, a microVM, a remote machine). Each piece runs agent sessions such as Claude, Codex and Antigravity.

## Where to start

### If you are trying it for the first time

Follow the three getting-started pages in order, and you will go from installation to closing your first session in one sitting.

1. [Install](getting-started/01-install.md)
2. [Set up guidance for your first project](getting-started/02-first-project.md)
3. [Your first session](getting-started/03-first-session.md)

When you have finished, read [The big picture](concepts/overview.md). It explains why the things you just saw work the way they do. If you want to follow one example project all the way from planning to verification and the next session, the [tour](tour/index.md) is that path.

### If you want to bring it into a team project

First read [The big picture](concepts/overview.md) and [Cards and base rules](concepts/cards-and-constitution.md) to see what the kit always enforces and what it leaves to the project. [Where records live](concepts/where-records-live.md) explains which records go in the code repository and which go in the vault. Then follow [Bring it into a project](guides/set-up-a-project.md) to choose a profile. It is best to start every check at the lightest grade; [Checks and grades](concepts/grades-and-checks.md) explains why.

To try it on your own first, in a repository your team has not adopted it in, read [Use it alone in a team repository](guides/use-in-a-team-repo-alone.md). It explains how to use it without committing anything to the repository.

### If you only want the conventions, without an agent

Read [Layers and names](concepts/layers-and-naming.md) for how layers are divided, then find the [conventions](#reference) for your language. How plans and records are kept is covered in [Write a feature specification](guides/write-a-spec.md) and [Record a decision](guides/record-a-decision.md).

### If you want to contribute to the kit

strata-kit is a method for working with agents, so contributions made with the help of AI are welcome. The kit holds them to the same standard it holds agents to: a change needs a reason and evidence that shows it, and the person who submits it must be able to explain every change themselves.

The most welcome contributions are the ones only someone who has actually used the kit can make: a defect report with steps to reproduce it, a check record left by using a profile on a real project, a case where an agent skipped a step even though a skill was in place, and a situation where a card turned out to be wrong. Please discuss a new card or skill, or a change to the structure, in an issue before sending it.

The full process is in the [contributing guide](../CONTRIBUTING.md). The kit's structure is explained in [The big picture](concepts/overview.md) and [Skills and the flow of work](concepts/skills-and-flow.md), and the whole methodology the agents read is in the [core documentation](../core/docs/en/).

## How the docs are organised

The docs come in five kinds, by what they do. **Getting started** is a first experience you follow to the end, and the **tour** is a course that teaches the whole methodology step by step with one example project. **Concepts** explain why the kit is shaped the way it is. **Guides** are procedures that finish one task, and **reference** is a set of lists you look things up in.

### Getting started

- [Install](getting-started/01-install.md): install the Claude Code plugin with two commands. Your Python and shell settings stay as they are, and optional extras such as the vault are added with the install script. You are done when the header appears as you open a session.
- [Set up guidance for your first project](getting-started/02-first-project.md): the wizard examines your project and proposes cards; you read the proposal, approve it and generate the instruction files. It also explains what each new file does.
- [Your first session](getting-started/03-first-session.md): read the header, say what you want to do so it goes to a skill, record one decision and close the session with a handoff. It ends with the next session picking up from that point.

### Tour

- [About the tour](tour/index.md): introduces the three courses and how to read a lesson. The common course follows the docs project `shop-docs` from installation through planning → spec → decision → build → verification → handoff → the next session; the [web course](tour/web/01-profile.md) and the [API course](tour/api/01-profile.md) are for people who finished the common course and want the stack-specific profile and layer checks. Every lesson shows output from a real run.

### Concepts

- [The big picture](concepts/overview.md): how the kit splits into three layers (core, adapters and tools), the five principles it keeps, and what the kit does not do.
- [Cards and base rules](concepts/cards-and-constitution.md): what a card is made of, how must, should and may differ, and what the eight base rules every project follows are.
- [Skills and the flow of work](concepts/skills-and-flow.md): a skill is a procedure the agent follows, and it ends only when evidence is left. Covers what each stage from planning to operations produces, and how the six roles divide the work.
- [Specifications and convergence](concepts/specs-and-convergence.md): the chain from planning documents to the desired specification, and on to the specification of what was actually built. Also covers how to check that specifications and code agree.
- [Checks and grades](concepts/grades-and-checks.md): the grades that decide whether a check result is only a warning, blocks by default or always blocks. Also covers why the checkers you already use are wrapped rather than replaced.
- [Layers and names](concepts/layers-and-naming.md): why layers are set by the role code plays and names follow the language's conventions, and the order in which rule violations are blocked with tools.
- [Where records live](concepts/where-records-live.md): which of decisions, session records and knowledge documents go in the code repository and which in the vault, and why the code repository keeps only the minimum.
- [Customization and configuration management](concepts/customization.md): where you change profiles, cards, layer maps, check grades and skills to fit your project and your own habits, and why those changes carry over unchanged to the next session and the next person.

### Guides

- [Bring it into a project](guides/set-up-a-project.md): for a new or an existing project, choose a profile, answer the cards that ask whether to adopt them, and start the checks at the lightest grade.
- [Use it alone in a team repository](guides/use-in-a-team-repo-alone.md): keep all instructions and records in the vault and commit nothing to the team repository, and move them into the repository once the team adopts it.
- [Write a feature specification](guides/write-a-spec.md): write the desired specification from planning material, set acceptance criteria and their evidence, and when the work is done, turn it into a specification of what was actually built.
- [Record a decision](guides/record-a-decision.md): record a decision with the alternatives considered and the background, and when it changes, replace it with a new decision or withdraw it.
- [Handoff and resuming](guides/handoff-and-resume.md): what to leave when closing a session, how to write down what blocks each unfinished item, and how the next session carries on from that record.
- [Judge a divergence between plan and build](guides/judge-a-divergence.md): when the plan and the build differ, choose one of four judgements and set out what to do next for each.
- [Wrap an existing checker](guides/wrap-an-existing-checker.md): wrap a checker you already use with `kb enforce run` so every run is recorded.
- [Promote a grade](guides/promote-a-grade.md): save a baseline, look at the numbers, then raise a check's grade one step at a time.
- [Use it in other apps](guides/other-harnesses.md): how far instructions, skills, the engine and hooks each work in Codex and other apps that read `AGENTS.md`, and how to stand in for hooks with git hooks and CI.

### Reference

The lists of cards, skills, commands and profiles are generated from the kit's own source files, so they always match the current kit.

- [Cards](reference/cards.md) · [Skills](reference/skills.md) · [Commands](reference/cli.md) · [Profiles](reference/profiles.md)
- [Document format](reference/document-format.md): the fields that go in the frontmatter of knowledge documents, planning documents and decision notes.
- Conventions by language: [Kotlin · Spring](reference/conventions/kotlin.md) · [Next.js · React](reference/conventions/next-web.md) · [Go service](reference/conventions/go.md) · [Go CLI · daemon](reference/conventions/cli-go.md) · [NestJS](reference/conventions/nest.md) · [Rust](reference/conventions/rust.md) · [SwiftUI](reference/conventions/swiftui.md) · [Python (proposal)](reference/conventions/python.md)

### More

- [FAQ](faq.md): questions people have actually asked, with short answers.
- [Glossary](glossary.md): one-line definitions of the terms used in these docs, each linking to the page that covers it in depth.
