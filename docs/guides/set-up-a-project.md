---
title: Bring it into a project
status: ready   # draft | ready — only ready pages are published
translated_from: 37c1f81224a9
---

# Bring it into a project

## Summary

This page is for anyone who has installed the kit and now wants to bring strata-kit into their own project, new or with
plenty of code already. By the end the project has guidance files and every check runs in a record-only state. If this
is your first time, try [Set up guidance for your first project](../getting-started/02-first-project.md), which uses a
practice folder, first.

Bringing strata-kit into a project means going once through the wizard's four steps (diagnose → propose → approve →
generate and check). The procedure is the same for a new project and for one that already has a lot of code; two things
differ. For an existing project the wizard finds the matching profile from its files, and the gaps that existed before
adoption must be saved as a baseline ([glossary](../glossary.md)) so that the checks do not stop work on day one. Either way, every check starts at
`advisory` (recorded, never blocking), and you [promote the grade](promote-a-grade.md) after you have seen the numbers.

## What you need

- A machine that has finished [Install](../getting-started/01-install.md): `STRATA_KIT` and `STRATA_VAULT` are set and
  the vault exists.
- A place for this project in the vault. If there is none, create it with
  `"$STRATA_PYTHON" "$STRATA_KIT/kb" vault-init "$STRATA_VAULT" --project <name>`. Existing files are never overwritten.
- An answer to whether strata files may be committed to this repository. If it is a shared repository whose team has
  not adopted the kit yet, follow [Use it alone in a team repository](use-in-a-team-repo-alone.md) instead of this page.

Kit commands on this page are written `"$STRATA_PYTHON" "$STRATA_KIT/…"`. A Claude Code session with the plugin sets both; outside a session, `sh <plugin>/hooks/run.sh where` shows them ([Install](../getting-started/01-install.md)).

## Steps

Tell the agent "set up strata guidance for this project" and the `strata.init-wizard` skill goes through the steps below
for you, asking whenever there is something to decide. Running them yourself gives the same result.

1. **Diagnose.** The wizard finds profiles from the repository's files, measures the size of the guidance the agent
   always reads in every session, and lists the questions it needs answered to choose rules.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" diagnose <project> --apply
   ```

   For an existing Next.js repository it looks like this. `matched_profiles` lists the profiles that matched and why.
   Here `package.json` mentions `next`, so `frontend.next-web` matched. The two lines below are the size of the guidance
   that is always loaded now, and whether it is within the limit.

   ```text
   matched_profiles:
     frontend.next-web:
     - content:package.json~"next"
   always_loaded_total: 0
   budget_ok: true
   open_questions:
   # … rest abridged
   ```

2. **Choose a profile.** A new project or a repository of documents only shows `matched_profiles: {}`. Then choose
   `core.generic`, which uses only the common guidance, or the profile of the stack you are going to use. If several
   profiles match, choose the one main stack. A profile brings a set of cards, layer
   rules and checker templates with it. The profiles that exist and their status (`active`, whose checker has run on a
   real project, and `draft`, not yet) are in [Profiles](../reference/profiles.md).

3. **Build the proposal and answer the questions.** At first, write down every rule family you use as `advisory`. The
   family names the wizard accepts are `layers`, `naming`, `rules`, `coverage`, `links` and `stages`.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" recommend <project> \
       --profile frontend.next-web --uses-vault yes --domain personal --harness claude --locale en \
       --answer team_size=1 --answer lifetime=years --answer shared_envs=none --answer runtime=uv-venv \
       --enforce layers=advisory --enforce naming=advisory --enforce rules=advisory \
       --apply
   ```

   A family you do not declare is `block`. Only `coverage`, `stages` and `boundaries` are `advisory` when undeclared. In an existing
   project, write down every family you use so that a checker that was already running does not stop work on the day
   you adopt the kit. The other options (`--uses-vault`, `--domain`, `--answer` and so on) are your answers to the
   questions the diagnosis raised.

4. **Answer the opt-in cards.** Lines in the proposal output that start with `?` are yours to decide. Among them, the
   cards that ask "adopt as a must for this project?" are the opt-in cards (cards that become a must for this project
   once adopted); there are five today.

   | Card | What it asks | First proposed value |
   |---|---|---|
   | `rec.data.soft-delete-only` | Is domain data only marked deleted, never physically deleted? | Adopted with a backend profile (Kotlin · Spring, Go service, NestJS) |
   | `rec.kb.covers-owner` | Does every changed piece of code have a document that owns it? | Adopted when the vault is used |
   | `rec.kb.session-records-in-vault` | Are session records kept in the vault rather than the code repository? | Adopted when the vault is used |
   | `rec.placement.minimal-strata-in-code-repo` | Does the code repository hold only what CI runs? | Adopted for a work project (`--domain work`) |
   | `rec.workflow.worktree-only-with-consent` | Are worktrees created only with consent? | Not adopted |

   To change one, run the same command again with `--adopt <card>` or `--decline <card>=<reason>`. When you decline,
   give the reason, so that the next person knows why it was decided that way. Cards you want adopted in every project can
   be listed under `wizard.adopt_cards` in `~/.strata/config.yaml`; they are then proposed already adopted. The eight
   base rules are never asked about and are always on. To turn off a should card that is on, use
   `--waive <card>=<reason>`.

5. **Approve.** Open `.strata/kit/proposal.yaml`, read it, and change `approved: false` at the bottom to `approved: true`.
   Before approval, `generate` refuses.

6. **Generate and check.**

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" generate <project> --apply
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" verify <project>
   ```

   `generate` writes `AGENTS.md`, `CLAUDE.md`, `.strata/profile.yaml`, and the registry and runtime snippets under
   `.strata/kit/`. For a personal project (`--domain personal`), it also adds a `.strata/local/` line to the repository's
   `.gitignore` so that session state is not committed (`updated .gitignore: .strata/local/`). `verify` reads the generated guidance back and checks that its size is within the limit and that
   sample requests go to the right skills. If a hand-written `AGENTS.md` or `CLAUDE.md` already exists, it is left in place, not overwritten. What
   each file does is explained in [Set up guidance for your first project](../getting-started/02-first-project.md).

7. **For an existing project, save the baseline.** When the source files that have no owning specification today are
   saved as the baseline, they receive no grade and are only counted as "baseline" until a specification takes them.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" coverage-gate --project-dir <project> --write-baseline
   ```

   ```text
   기준선 저장: <project>/.strata/coverage-baseline.yaml — 소유 명세 없는 소스 1개
   ```

   The number in the output is how many files went into the baseline. If the vault's link violations need a baseline too, also run `"$STRATA_PYTHON" "$STRATA_KIT/kb" link-check --write-baseline`.
   Baselines are covered further in [Promote a grade](promote-a-grade.md).

8. **If the profile has checkers, install them.** The profile's `enforcement/` folder holds checker templates and
   installation notes: dependency-cruiser for Next.js, ArchUnit for Kotlin · Spring. Run the checker wrapped in
   `kb enforce run` as in [Wrap an existing checker](wrap-an-existing-checker.md), and every run leaves a record.

## Check that it worked

- The `verify` output shows `budget: ok` and the number of approved must cards (`approved_musts`), and every `sample:`
  line goes to the expected skill.
- `enforcement:` in `.strata/profile.yaml` lists every family you use as `advisory`.
- When you open a new session in the project, the first line of the header shows the project name and the profile.
- You can see the installation and the check records at any time with
  `"$STRATA_PYTHON" "$STRATA_KIT/tools/doctor.py" <project>`. It only reads.

## Read next

- [Checks and grades](../concepts/grades-and-checks.md) — why you start at `advisory`
- [Cards and base rules](../concepts/cards-and-constitution.md) — must, should and opt-in cards
- [Promote a grade](promote-a-grade.md) — the procedure for raising a grade one step at a time after reading the numbers
