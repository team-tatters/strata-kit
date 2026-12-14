---
title: Set up guidance for your first project
status: ready   # draft | ready — only ready pages are published
translated_from: bd3916ca9d70
---

# Set up guidance for your first project

## Summary

This page is for people who have finished [installing](01-install.md) and want to apply strata-kit to their own project for the first time. When you have followed it, the project has guidance files the agent reads, and you know what each file does.

The guidance is made by the [wizard](../glossary.md) (`tools/wizard.py`). It diagnoses the project, picks the [recommendation cards](../glossary.md) (files that each state one working rule) that fit it and writes a proposal. Once a person has read and approved the proposal, the wizard makes the guidance files (`AGENTS.md`, `CLAUDE.md`) and the settings files, and finally checks the result. The order is diagnose → recommend → approve → generate → verify, and no guidance is made without approval.

## What you need

- A finished [installation](01-install.md) (the plugin is installed and `STRATA_VAULT` points at the vault)
- The project to make guidance for. It must be a git repository
- A place for the project in the vault. Giving the install script `--project <name>` makes it. Files that already exist are left alone

The easiest way is to open a session in that project and tell the agent "set up strata guidance for this project". The plugin's wizard skill goes through the five steps below in the same order and asks you whenever there is something to choose. The language of the guidance is decided here too — add "in English" and the guidance and skills are made in English. This page writes each step as a command so you can see what happens. The commands are written `"$STRATA_PYTHON" "$STRATA_KIT/…"`; a Claude Code session with the plugin sets both values, and outside a session `sh <plugin>/hooks/run.sh where` shows them ("Running kit commands yourself" in [Install](01-install.md)).

## Steps

The commands below assume you run them in the project folder and use `.`. Without `--apply`, the wizard only shows its result and writes nothing.

1. **Diagnose.** The wizard looks at the files to find matching [profiles](../glossary.md) (per-stack bundles of card choices and a layer map), measures the guidance that is always read today, and lists the questions it needs answered to pick cards. You read this output to learn what you will have to choose in the next step.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" diagnose . --apply
   ```

   An empty `matched_profiles` means no stack profile matches; then choose `core.generic`, which uses only the common guidance. The items under `open_questions` are answered in the next step.

2. **Recommend.** Choose a profile and answer the questions the diagnosis raised, and the proposal `.strata/kit/proposal.yaml` is made. The example below assumes a personal project one person will use for years, with every check grade left at `advisory` as first recommended.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" recommend . \
       --profile core.generic --uses-vault yes --domain personal --harness claude --locale en \
       --answer team_size=1 --answer lifetime=years --answer cross_domain_writes=0 \
       --answer shared_envs=none --answer runtime=uv-venv \
       --enforce layers=advisory --enforce naming=advisory --enforce rules=advisory --enforce links=advisory \
       --apply
   ```

   `--locale` is the language of the guidance and skills (`en` `ko` `ja` `zh` `es` `fr`). The output shows, one line each, which cards were switched on or off and why. Read it to know what you are about to approve; the symbol at the start of each line is the verdict:

   - `=` is something settled by facts. For example, answering that you use the vault switches on the vault's conditional cards, and not using an orchestrator leaves its card out.
   - `?` is something you can decide: opt-in must cards, check grades and questions not yet answered appear here.

   To change a choice, run the same command again with `--adopt <card>`, `--decline <card>=<reason>`, `--waive <should card>=<reason>` or `--enforce <family>=<grade>` added. When you switch something off or decline it, give the reason, because the next person needs to know why it was decided that way. To begin with, setting every check grade to `advisory` is recommended. A family you do not name with `--enforce` is treated as block (only `coverage` and `stages` are advisory), and the `? enforcement:` line in the output shows the grades currently set ([Checks and grades](../concepts/grades-and-checks.md)).

3. **Approve.** Open and read `.strata/kit/proposal.yaml`, and change `approved: false` at the bottom to `approved: true`. That one line is the record that a person decided what goes into the guidance. If you try to generate before approving, the wizard refuses.

4. **Generate.** Writes the guidance and settings files as the approved proposal says. The files it makes are listed in the table below.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" generate . --apply
   ```

5. **Verify.** Checks that the guidance is within its budget and routes to the skills correctly. This command only reads.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" verify .
   ```

The full output and what each line means are shown as a real example in [the guidance lesson of the tour](../tour/common/03-guidance.md).

### The new files

| File | What it does |
|---|---|
| `AGENTS.md` | The contract. It holds a one-line summary of each approved must card, the list of should cards, layers and check grades, and where records live; Claude Code, Codex and other agents all read this file |
| `CLAUDE.md` | An index for Claude Code. It holds only "read `AGENTS.md` first", where the knowledge base and the latest handoff are, and a table of the installed hooks |
| `.strata/profile.yaml` | The placement manifest: the project id, the placement (embedded or detached), the profile, the work/personal domain, and the check grades set with `--enforce` |
| `.strata/kit/diagnosis.yaml` | The diagnosis result. Written by `diagnose --apply` |
| `.strata/kit/proposal.yaml` | The proposal you approved. When you run `recommend` again later, this one is left as it is and `proposal.next.yaml` is made beside it |
| `.strata/kit/registry.yaml` | This project's layer of skill routing. It adds to or overrides the kit's and the profile's routes |
| `.strata/kit/runtime/` | Snippets to paste into your shell, Claude Code and the MCP server, naming the Python and environment variables the kit uses in this project. The wizard never edits files in your home directory itself. Today, choosing `runtime=uv-venv` makes the snippet's `STRATA_PYTHON` point at a `.venv` inside the kit folder, but if you installed with the plugin that folder does not exist and the kit environment is in `~/.strata/runtime/<id>`. While you use the plugin, the session passes both values, so you do not need to paste this snippet |
| `.gitignore` | One line is added so that per-machine session state (`.strata/local/`) is not committed |

Files starting with `quilt-` are for the orchestrator Quilt, an optional adapter. If you do not use it, ignore them.

`AGENTS.md` and `CLAUDE.md` are generated. Do not edit them by hand; to change them, run `recommend` again, approve, and `generate`.

## Check that it worked

Look for three things in the output of `verify`:

```text
budget: ok
approved_musts: 12
trigger_samples: 8/8
```

- `budget: ok` — the two always-read files together are within the budget (12KB).
- `approved_musts` — the number of must cards you approved. It depends on your answers.
- `trigger_samples` — sample phrases such as "handoff" and "is it done?" all went to the right skill.

And when you open Claude Code in this project, instead of the 'run the wizard first' notice you saw at installation, a header with the project name and its must cards appears.

## Read next

- [Your first session](03-first-session.md) — read the header, hand over some work and close with a handoff.
- For a team repository, read [Use it alone in a team repository](../guides/use-in-a-team-repo-alone.md) first.
- Choosing a profile and the opt-in cards are covered in more depth in [Bring it into a project](../guides/set-up-a-project.md).
