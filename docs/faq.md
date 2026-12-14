---
title: FAQ
status: ready   # draft | ready — only ready pages are published
translated_from: 60b0d8bf393e
---

# FAQ

Questions actually asked by people trying strata-kit or considering adopting it. The answers stay short and hand the details to the page linked at the end of each one. Look up unfamiliar words in the [glossary](glossary.md).

## Installation and environment

**Can I use it without Claude Code?**
Yes. The guidance is a plain `AGENTS.md` file and the procedures are plain `SKILL.md` files, and the knowledge-base engine is both a command-line tool and an MCP server. For Codex, the install script installs the same skills (when `codex` is present; `tools/gen_codex_bundle.py` builds the bundle). Only the parts that rely on hooks (the header shown at session start, the progress snapshot taken just before context compaction) differ between apps. See [Use it in other apps](guides/other-harnesses.md).

**Does installing change my Python or my shell settings?**
No. Installing the plugin does not touch system Python, global pip, `PATH`, your shell files or your default Python version. The kit borrows the uv you already have to make its own environment under `~/.strata/runtime/`, and if no suitable Python is there, uv fetches one into its own store. Without uv nothing is installed, and the header tells you to install uv or to name the Python to use with `STRATA_PYTHON`. The kit's location and Python are passed only to the Bash commands Claude Code runs inside a session, and nothing stays in your shell. To remove it, run `claude plugin uninstall strata-kit@strata-kit` and delete the `~/.strata/runtime` folder. If you installed the Codex skills with the install script, delete `~/.strata/codex` too. The details are in "What this does to your computer" in [Install](getting-started/01-install.md).

**Do I need a different plugin for each language?**
No. There is one plugin, and it carries all six languages. The language of the guidance and skills is chosen with the wizard's `--locale` when you make guidance for a project, and the default for the whole machine goes in `locale:` in `~/.strata/config.yaml`. To change it for one session only, use the `STRATA_LOCALE` environment variable. The current session's language shows at the end of the header's first line, as in `· locale en`.

**I opened a session but no header appears.**
First check that `strata-kit@strata-kit` is in `claude plugin list`. In the very first session you may see one line saying the kit's Python environment is being prepared instead of the header; the header then appears from the next session. If the plugin is there and the header is still missing or reports an error, most of the time the hook could not get a Python to run the kit with. If the header says it cannot find uv, install uv; if you set `STRATA_PYTHON` yourself, check that the Python is 3.11 or newer and has the kit's dependencies (PyYAML, numpy, mcp). A failed header ends with `run: sh <plugin>/hooks/run.sh sync, or set STRATA_PYTHON`, and `sh <plugin>/hooks/run.sh where` shows which engine and which Python are in use. People using a developer clone also check that `STRATA_KIT` points at the clone. "Check that it worked" in [Install](getting-started/01-install.md) has a table by symptom.

**Does the vault have to be a git repository?**
Not strictly, but it is recommended. Handoffs and decision notes are written to the vault, and the vault's git sync is how those records reach other machines and the next session. Records are still written if it is not a git repository, but closing a session warns that the sync was skipped.

**Does search need a GPU or an embedding model?**
No. When the knowledge base has no embeddings, search uses full-text search (FTS), which finds documents by the words they contain. For hybrid search mixed with semantic search, install the optional dependencies with `uv sync --extra embed` (the plugin's MCP server is switched on with `STRATA_KB_EMBED=1`) and compute the documents' embeddings with `"$STRATA_PYTHON" "$STRATA_KIT/kb" embed`. Without embeddings, search uses full-text only, and each search result says which method found it.

## Adopting it

**Can I try it alone in a repository my team does not use it in yet?**
Yes. With the detached placement (choosing the vault instead of the code repository as the place for your records), the guidance and records all live in the vault and nothing is committed to the team repository. See [Use it alone in a team repository](guides/use-in-a-team-repo-alone.md).

**Won't an old project flood me with warnings?**
That is why every check starts at advisory, the grade that only reports, and the problems that already exist on the day of adoption go into a baseline. Only new problems outside the baseline count, and grades are raised one step at a time after seeing the numbers. See [Checks and grades](concepts/grades-and-checks.md) and [Promote a grade](guides/promote-a-grade.md).

**There is no profile for my stack.**
You can start with `core.generic`, which uses only the common guidance. Five active profiles have been verified on real projects (`core.generic`, `frontend.next-web`, `backend.kotlin-spring-cqrs`, `frontend.swiftui`, `cli.go`); the other three are drafts with documents and rules whose checkers have not yet been verified on a project. Python has no profile, only a [conventions proposal](reference/conventions/python.md).

**Can I switch off a must card that does not fit our project?**
Base rules and conditional must cards cannot be switched off. Opt-in must cards can be declined with a reason when you adopt the kit, and should cards can be switched off with a reason. An objection that a card does not fit is recorded as a counter-example candidate for the card and becomes grounds for changing it later. See [Cards and base rules](concepts/cards-and-constitution.md).

## Specifications and checks

**Does every change need a specification?**
No. If you changed code a specification owns but the behaviour stayed the same (pure refactoring, for example), write `doc_change: none` and a reason in the session record. When the behaviour changes, update the specification in place. See [Specifications and convergence](concepts/specs-and-convergence.md).

**Do I have to install a new layer checker?**
No. The kit wraps the checkers you already use (ArchUnit, dependency-cruiser, depguard, linters) with `kb enforce run`, gives them a grade and records every run. The checkers themselves are not changed. See [Wrap an existing checker](guides/wrap-an-existing-checker.md).

**If the plan and the code differ, does the agent fix it on its own?**
No. A person judges which side is wrong. The agent gathers the evidence and leaves a judgement request, and does the next piece of work according to the judgement the person picks. See [Judge a divergence between plan and build](guides/judge-a-divergence.md).

## Compared with other tools

**How is it different from tools that generate code from a specification?**
Regenerating code from a specification lets you assume the specification and the code are always the same. strata-kit updates, in place, a specification of what the code does now, over an existing codebase, so it does not assume that. Instead, when a session closes, the coverage gate matches the changed code against the specifications that own it and reports changes that have neither an owning specification nor a "no document change needed" declaration.

**How is it different from other skill collections that install agent guidance into the repository?**
Such tools usually put guidance at the repository root for every contributor. In a repository others commit to, strata-kit defaults to the opposite: until the team adopts it, guidance, hooks and records stay outside the repository, and the repository keeps only the checks CI runs and `.strata/profile.yaml`.

**Is there evidence that this method is better?**
So far only evidence one person gathered on a few projects. Each skill has pressure scenarios (tests where the agent skips steps without the skill and is checked for following the procedure with it), but there is no measurement that it is more productive than other ways of working.
