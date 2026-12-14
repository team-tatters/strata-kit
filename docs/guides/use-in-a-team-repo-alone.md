---
title: Use it alone in a team repository
status: ready   # draft | ready — only ready pages are published
translated_from: 947d613f5e92
---

# Use it alone in a team repository

## Summary

This page is for anyone working in a repository the team shares, where the team does not use strata-kit yet but you
want to try it on your own first. By the end you can use the kit without committing anything to the repository, and
move the guidance into the repository later if the team adopts it.

In a repository whose team has not adopted strata-kit yet, use the **detached** placement. The project's guidance
(decision records, the placement manifest, the originals of the generated instructions) and the work history (handoffs,
tasks) all live in the vault, and nothing is committed to the repository. The repository folder on the machine you work
on does get instruction files, but they are excluded locally so that git does not see them. If the team adopts the kit
later, you move the guidance from the vault into the repository's `.strata/` and switch to the **embedded** placement.

## What you need

- A machine and a vault that have finished [Install](../getting-started/01-install.md).
- A local clone of the team repository. **Its folder name must be the same as the project name in the vault.** The kit
  finds `$STRATA_VAULT/projects/<name>/strata/profile.yaml` by the repository's folder name and learns from it that the
  project is detached.
- No strata file committed to this repository.

Kit commands on this page are written `"$STRATA_PYTHON" "$STRATA_KIT/…"`. A Claude Code session with the plugin sets both; outside a session, `sh <plugin>/hooks/run.sh where` shows them ([Install](../getting-started/01-install.md)).

## Steps

1. **Create a detached project in the vault.**

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" vault-init "$STRATA_VAULT" --project shop-web --detached
   ```

   Along with the usual project layout (folders for session records, tasks and knowledge documents),
   `projects/shop-web/strata/profile.yaml` is created. This file is the
   declaration that "this project's guidance is in the vault".

   ```yaml
   profile: detached
   project: shop-web
   ```

2. **Run the wizard as a work project.** Answering `--domain work` proposes the card "a code repository holds only what
   the team runs" (`rec.placement.minimal-strata-in-code-repo`) already adopted.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" recommend ~/workspace/shop-web \
       --profile core.generic --uses-vault yes --domain work --harness claude --locale en --apply
   ```

   Read the proposal (`.strata/kit/proposal.yaml`), change it to `approved: true`, then generate. What to look for in
   the output is what was written to the vault and what stays only in the repository folder.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" generate ~/workspace/shop-web --apply
   ```

   ```text
   updated detached manifest $STRATA_VAULT/projects/shop-web/strata/profile.yaml: kit_profile: core.generic, domain: work
   updated .git/info/exclude (local only): AGENTS.md, CLAUDE.md, .strata/* except profile.yaml
   wrote AGENTS.md (4216 B)
   wrote canonical $STRATA_VAULT/projects/shop-web/strata/AGENTS.md
   wrote CLAUDE.md (1769 B)
   wrote canonical $STRATA_VAULT/projects/shop-web/strata/CLAUDE.md
   …
   ```

   The wizard did three things. It added the profile and the domain to the placement manifest, wrote the originals of
   `AGENTS.md` and `CLAUDE.md` to the vault, and listed the copies in the repository folder and `.strata/` in
   `.git/info/exclude`. That file is a local exclusion list that is never committed, so teammates see no trace at all.

3. **(Optional) Also add it to the global exclusions.** If you work this way in several repositories, add one line
   `.strata/` to git's global exclusion file `~/.config/git/ignore`, and there is less to think about per repository. Do
   not change the team repository's `.gitignore`; that would be a commit too.

4. **Work as usual.** When you record a decision, the record is written to the vault's
   `projects/shop-web/strata/decisions/`, and handoffs and tasks to `projects/shop-web/sessions/` and `tasks/`. Nothing
   shows up in the repository's git. On another machine, pull the vault and clone under the same name, and the decisions and
   records carry on as they were. The instruction copies in the repository folder are copied from the originals in the
   vault, or made by running the wizard again on that machine.

Where each thing lives:

| What | Where it lives | Where it is committed |
|---|---|---|
| Placement manifest `profile.yaml` | vault `projects/<p>/strata/` | vault |
| Decision records and their index | vault `projects/<p>/strata/decisions/` | vault |
| Originals of `AGENTS.md` and `CLAUDE.md` | vault `projects/<p>/strata/` | vault |
| Copies of `AGENTS.md` and `CLAUDE.md`, `.strata/kit/` | repository folder | nowhere (local exclusion) |
| Handoffs, tasks, knowledge documents | vault `projects/<p>/` | vault |

### Moving to embedded once the team adopts it

When the team decides to use the kit, move the guidance into the repository so that it is reviewed with the code. There
is no dedicated command for this move, so do it by hand in this order.

1. Record the fact that the team adopted the kit as a decision. The wizard also warns that "team adoption must be
   recorded as a decision" when it sees strata files tracked by the repository.
2. Move `decisions/` (leaving out the `.lock` file inside it) and `decisions.yaml` from the vault's
   `projects/<p>/strata/`, and `layer-map.yaml`, `constraint-registry.yaml` and `gate-overrides.yaml` if they exist, into
   the repository's `.strata/`.
3. Put away the vault's `projects/<p>/strata/profile.yaml`. While that file remains, the kit keeps reading the project
   as detached.
4. Run the wizard again, declining the placement card with a reason.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" recommend ~/workspace/shop-web \
       --profile core.generic --uses-vault yes --domain work --locale en \
       --decline "rec.placement.minimal-strata-in-code-repo=the team adopted the kit" \
       --enforce layers=advisory --enforce naming=advisory --enforce rules=advisory --apply
   ```

   Without `--enforce`, the new `.strata/profile.yaml` has no `enforcement:`, so `layers`, `naming` and `rules` all
   become `block`. Why you write down every rule family the team uses is the same as in step 3 of
   [Bring it into a project](set-up-a-project.md).

   The proposal you already approved is kept, and `proposal.next.yaml` appears beside it. After reading it, rename it to
   `proposal.yaml`, approve it again, then run `generate --apply`. This time `.strata/profile.yaml` is written into the
   repository.
5. Delete the five lines the wizard wrote to `.git/info/exclude` (`# strata-kit adapters stay local …`, `AGENTS.md`,
   `CLAUDE.md`, `.strata/*`, `!.strata/profile.yaml`), and if you put `.strata/` in the global exclusions, remove that
   too. In a work project `generate` writes instruction files that are not tracked yet back into the local exclusions,
   so do this step right before committing.
6. Add `.strata/local/` and `.strata/cowork/` to the repository's `.gitignore`. They are runtime state that differs per
   machine. `.strata/kit/runtime/` also contains the machine's absolute paths, so it is better not committed.
7. Commit `AGENTS.md`, `CLAUDE.md` and `.strata/` and have the team review them. From then on `generate` leaves tracked
   files alone and only leaves a warning.

## Check that it worked

- While you work detached, `git status --short` in the repository shows nothing. That line is your check that no
  trace is left for teammates.
- The first line of `"$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" header <repository>` shows the project name and the
  profile. The same line appears as the header when you open a session.
- When you record a decision, the record's path points into the vault's `projects/<p>/strata/decisions/`.
- After the move to embedded, the "Where things live" section of the generated `AGENTS.md` names the placement
  `embedded`.

## Read next

- [Where records live](../concepts/where-records-live.md) — the three tiers and the difference between embedded and
  detached
- [Bring it into a project](set-up-a-project.md) — the wizard's steps and the opt-in cards
- [Handoff and resuming](handoff-and-resume.md) — moving between machines with the vault alone
