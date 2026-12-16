<div align="center">
    <img src="./media/strata-kit-symbol.svg" alt="strata-kit symbol: layers stitched across a fault" width="160" height="160"/>
    <h1>strata-kit</h1>
    <h3><em>Work in layers. Keep the thread.</em></h3>
</div>

<p align="center">
    <a href="https://github.com/team-tatters/strata-kit/stargazers"><img src="https://img.shields.io/github/stars/team-tatters/strata-kit?style=social" alt="GitHub stars"/></a>
    <a href="https://github.com/team-tatters/strata-kit/blob/main/LICENSE"><img src="https://img.shields.io/github/license/team-tatters/strata-kit" alt="License: MIT"/></a>
    <img src="https://img.shields.io/badge/python-3.11%2B-3776AB" alt="Python 3.11+"/>
    <img src="https://img.shields.io/badge/agents-Claude_Code_%C2%B7_Codex_%C2%B7_AGENTS.md-263D3A" alt="Agents: Claude Code, Codex, AGENTS.md"/>
    <img src="https://img.shields.io/badge/locales-6-C86646" alt="6 locales"/>
</p>

<p align="center">
    <strong>English</strong> ·
    <a href="./README.ko.md">한국어</a> ·
    <a href="./README.ja.md">日本語</a> ·
    <a href="./README.zh-CN.md">简体中文</a> ·
    <a href="./README.es.md">Español</a> ·
    <a href="./README.fr.md">Français</a>
</p>

strata-kit is a methodology for working with AI coding agents, packaged as a kit. Its centre is the record: every
step of the work is written to a plain Markdown folder (the vault), each topic keeps one document that is updated
in place, and every new session, agent or person starts from those same documents. That is what keeps the work
consistent and lets it continue across sessions, instead of starting over with every chat.

It runs on Claude Code first, and on Codex and any other agent that reads `AGENTS.md` and `SKILL.md`, including
agents you run yourself with an API key.

Author: n0roo · License: [MIT](LICENSE)

## Choose where to start

The quick start below installs the full kit. If you already use it, skip this step. For manual workflows only, choose **Strata Workflows** instead. It uses the same documents without hooks, a local MCP server or Python. Start with `/strata-workflows:planning`. After adding the marketplace, install only the edition you need.

```sh
claude plugin marketplace add team-tatters/strata-kit
claude plugin install strata-workflows@strata-kit
```

| You want to | Start with | You get |
|---|---|---|
| Try it on one project | [Quick start](#quick-start) | a vault, the plugin, generated guidance and a first session |
| Understand the idea | [What it gives you](#what-it-gives-you) | records, specifications, cards, skills and checks in one page |
| Pick the rules for your stack | [Profiles](#profiles) | which profiles are proven on a real project and which are drafts |
| Look something up | [Documentation](#documentation) | generated tables of cards, skills, commands and profiles |
| Know where it stands now | [Current status](#current-status) | what was measured and how, and the status of the profiles |

## Who it is for

Mainly developers who work with a coding agent, and most of all engineers who carry a project from plan to
production on their own. Planners, designers and operators take part through the same records: planning documents
and specifications, decisions, and operational signals. The kit does not yet have a full workflow of its own for
those roles, and it has not yet been used by a whole team.

## What it gives you

- **Records that stay current.** The vault keeps three kinds of record. The work log (sessions, tasks, test
  evidence) is only ever added to. Living docs describe how things are now, one per topic, updated in place and
  citing the work log they came from. The index (decision lists, topic pages) is generated from the other two and
  never edited by hand. Decisions are written by a CLI, one file each, and change only through a record that
  replaces them. Each session ends with a handoff that names what is open and what blocks it.
- **Specifications that converge.** Planning documents link to as-built specifications; specifications own code
  through `covers`; a coverage gate reports changed code with no owner and implemented plans whose code moved,
  graded per project (`advisory` · `default` · `block`), with a baseline for gaps that predate adoption.
- **A method you can learn without an agent.** The conventions (layers by role and names by language, plan before
  specification before code, decisions and handoffs in files) are written for agents, but people can learn and
  use them the same way.
- **Cards, not prose rules.** Each card has a claim, a strength (`must` · `should` · `may`), when it applies and when
  it does not, evidence, counter-examples and how to verify it. `must` is not negotiated; `should` can be switched
  off with a recorded reason. Eight base rules apply to every project.
- **Skills that end in evidence.** 16 core skills (entry and routing, init wizard, planning, specification, order,
  build task, verify, review, decision, knowledge update, handoff, distil, translate, retrospective, operations
  signal, security), in six locales, plus optional packs (ideation, design). Each skill says when to use it, what evidence
  ends it, and the excuses an agent reaches for when it wants to skip a step, with the answer to each. Six roles
  (builder, worker, reviewer, supporter, operator, librarian) each have what they may and may not do.
- **Hooks where the app has them, plain files where it does not.** In Claude Code, hooks and cards steer the flow:
  a session-start header shows the project, its `must` cards and the next action read from files, and a hook
  saves state before the context is compacted. Where there are no hooks, the same guidance and skills are plain
  `AGENTS.md` and `SKILL.md` files, and the knowledge-base engine is a command-line tool and an MCP server.
- **Graded checks around the checkers you already have.** `kb enforce run` wraps an existing checker (a layer test,
  dependency-cruiser, a lint) and records every run, so a rule family can be promoted once its numbers are known.

## Documentation

Reference tables generated from the sources: [cards](docs/reference/cards.md) · [skills](docs/reference/skills.md) ·
[commands](docs/reference/cli.md) · [profiles](docs/reference/profiles.md) (Korean: `docs/ko/reference/`). Guides and
concept pages are being written. The full methodology reference for agents is in `core/docs/en/`.

## Layout

```text
core/       base rules (constitution/), recommendation cards, roles, schemas, layer and naming rules, docs (six locales)
profiles/   per-stack bundles: card selection, layer-map and checker templates, conventions
skills/     SKILL.md procedures and registry.yaml (the routing table the entry skill reads); packs/
kb/         knowledge-base engine: store, search, gates, decision CLI, MCP server
tools/      wizard, plugin and bundle generators, validators, doctor, metrics, evals runner
adapters/   inputs for the Claude Code plugin and the Codex bundle
i18n/       glossary and pending-translation markers
```

## Profiles

| Profile | Status |
|---|---|
| `core.generic` | active |
| `frontend.next-web` (Next.js / React) | active |
| `backend.kotlin-spring-cqrs` | active |
| `frontend.swiftui` | active |
| `cli.go` | active |
| `backend.go-service`, `backend.typescript-nest`, `service.rust` | draft |

*Active* means the profile is used on a real project and a checker for its layer rules has run there and left a
record. A draft profile has its documents and rules, but its checkers have not been proven on a project yet.

## Quick start

Requirements: Claude Code, and [uv](https://docs.astral.sh/uv/), which the kit borrows to build its own Python
environment.

1. Install the plugin. strata-kit's public repository is the plugin marketplace.

   ```sh
   claude plugin marketplace add team-tatters/strata-kit
   claude plugin install strata-kit@strata-kit
   ```

   It registers the session-start header hook, a pre-compaction snapshot hook, the skills, six role agents and the
   knowledge-base MCP server; the kit's tools and engine ship inside the plugin. There is one plugin for all six
   languages — you choose the language of guidance and skills when you generate guidance.

2. Open a new session and read the header. In the first session you open, the kit builds its own Python environment;
   if it is ready within 15 seconds, the header appears in that same session. If it takes longer, one line says the
   environment is being prepared, and the header appears from the next session. In a folder without guidance yet, the
   header tells you to run the wizard first.

   ```text
   strata: no .strata/profile.yaml here → run strata.init-wizard first · locale en
   ```

   Installing changes almost nothing on your computer. System Python, global pip, `PATH` and your shell files are left
   alone; the kit uses the uv you already have to keep its own environment under `~/.strata/runtime/`. Without uv
   nothing is installed, and the header tells you how to get uv or point `STRATA_PYTHON` at a Python you choose. To
   remove everything, run `claude plugin uninstall strata-kit@strata-kit` and delete `~/.strata/runtime` (and
   `~/.strata/codex` if you installed the Codex skills with the install script). `sh <plugin>/hooks/run.sh where` shows
   which engine and Python are in use.

3. Add optional extras with the install script when you need them: a vault (a plain Markdown folder, a git
   repository is recommended, where handoffs, tasks, knowledge documents and measurements live), Codex skills, and a
   developer clone of the kit (`--dev`); it also installs the plugin. It never overwrites a file, and it only appends environment variables to your shell
   file when you pass `--write-rc`. The engine never guesses a vault path, so `STRATA_VAULT` must point at the vault.

   ```sh
   curl -fsSL https://raw.githubusercontent.com/team-tatters/strata-kit/main/install.sh | sh -s -- --project my-app --write-rc
   ```

4. Open a session in the project and ask the agent "set up strata guidance for this project, in English". The wizard
   skill walks through diagnose → propose → approve → generate → verify and asks you at each choice. You can also run
   the same steps as commands. A Claude Code session sets both `STRATA_KIT` and `STRATA_PYTHON`; outside a session,
   `sh <plugin>/hooks/run.sh where` shows them.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" diagnose  <project>
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" recommend <project> --profile <id> --uses-vault yes --locale en
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" generate  <project> --apply
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" verify    <project>
   ```

5. From the next session on, the header shows the project, its must cards and the next action from files; say what
   you want to do and the entry skill routes it. Say "handoff" to close.

A project can keep strata out of a shared repository entirely (`detached`, the install script's `--detached`):
guidance and records then live in the vault, and the repository receives only what its CI runs. Installing for kit
contributors is under "Manual install for contributors" in the install page of the documentation.

## Current status

- Every core skill has pressure scenarios that fail without the skill and pass with it (`skills/*/evals/`).
- The effect was measured by running a 16-session task, ported to Kotlin · NestJS · Go · Rust, with Claude Haiku · Sonnet ·
  Opus and Gemini, comparing without the kit and with the kit under the same conditions. Structure violations fell from 8–14
  to 0–2 with all three Claude models, and hidden-test passes stayed the same. A new session that read the handoff pointed
  out 83–88% of the unfinished work again (24–30% without it).
- The three draft profiles (Go service, NestJS, Rust) also have structure checks that hold the layers.
- The documentation tree under `core/docs/en/` and the rule files, templates and checker READMEs are in English.
  Many `kb` code comments and some command-line messages are still in Korean.
- Used with [Quilt](https://quilt.tatters.io), the work environment built alongside the kit, even when one account reaches
  its usage limit, work switches to another subscription account or another agent and carries on running from the kit's
  handoff. The vault is served to the sessions of every piece as a KB piece, and the mockups and reports agents make are
  kept by version in the artifact piece. No part of the kit depends on Quilt.
- New teams should start with every check at `advisory` and promote a family only after looking at its numbers.

## Contributing

Issues and pull requests are welcome — see [CONTRIBUTING.md](CONTRIBUTING.md). Report security problems as
described in [SECURITY.md](SECURITY.md).

Third-party material is listed in the `NOTICE.md` files next to it (`skills/packs/*/`).
