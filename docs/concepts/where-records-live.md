---
title: Where records live
status: ready   # draft | ready — only ready pages are published
translated_from: e98fb4ce9082
---

# Where records live

> For anyone about to bring the kit into a project who wants to know where the files it makes pile up and what goes into git. After reading, you can tell what will be committed to your repository and which placement to choose in a team repository.

## Summary

The files strata-kit leaves fall into three places by their nature, and each place is called a Tier. What differs per machine and can be made again at any time goes in **Tier L** (the project's `.strata/local/`, kept out of git). What belongs to the project and must be reviewed together with the code, such as its decisions and rules, goes in **Tier P**. The history of the work and shared outputs, such as session records, tasks and knowledge documents, go in **Tier V** (the vault).

Tier P sits in one of two places. **embedded**, inside the code repository's `.strata/`, is the default; where committing `.strata` is not allowed, as in a team repository, **detached** puts it inside the vault. Either way, the code repository keeps only the minimum.

## Why it is needed

In the kit's early days, handoffs and tasks were committed to the code repository so that sessions could share them. That caused three problems. Records that change every session made the commit count far too high, the same content was kept in two places (the repository and the vault), and different tools came to treat different locations as the original.

The answer was to move the history of the work out of the code repository into the vault, and to leave only the project's own guidance in the repository. The history is shared through the vault's sync, and the code repository is committed only when code or guidance changes.

## How it works

### The three places

The table shows, for each place, where its files sit, whether they go into git and what they hold. Unfamiliar words (placement manifest, layer map, override, baseline) are defined in one line each in the [glossary](../glossary.md).

| Place | Location | git | What it holds |
|---|---|---|---|
| Tier L | `<project>/.strata/local/` | Excluded | The state of the task in progress, the snapshot before compaction, the session log — things tied to the machine that can be made again |
| Tier P | embedded: `<project>/.strata/` · detached: `$STRATA_VAULT/projects/<project>/strata/` | Tracked | The placement manifest (`profile.yaml`), decision records and their index, the constraint list, the layer map, overrides and baselines |
| Tier V | `$STRATA_VAULT/projects/<project>/` | The vault's git | Handoffs and session records, tasks and orders, knowledge documents, planning, decision notes and node pages (generated), measurement records |

In one line: anything that can be made again at any time goes in L, guidance tied to the project goes in P, the history of the work and shared outputs go in V.

### The vault

The vault is an ordinary Markdown folder, and keeping it as a git repository is recommended. You can also open it in Obsidian. Several projects share one vault, and each project has folders such as `knowledge-base/`, `sessions/` and `tasks/` under `projects/<name>/`. The engine finds the vault only through the `STRATA_VAULT` environment variable and never guesses its location.

The original of a decision is the Tier P record. The decision notes in the vault's `decisions/` are copies generated from the records for people to read and link to, so they are never edited by hand.

### embedded and detached

Where Tier P sits is called the **placement**. The difference between the two placements is what stays in the code repository.

| Placement | Tier P location | What stays in the code repository | Where it fits |
|---|---|---|---|
| embedded (default) | `<project>/.strata/` | The Tier P files in `.strata/`, and one line excluding `.strata/local/` | A personal repository, or one whose team has adopted the kit — Tier P is reviewed in the same PR as the code |
| detached | `$STRATA_VAULT/projects/<project>/strata/` | Zero commits. Only `.strata/local/`, which git ignores | Places where committing `.strata` is not allowed, such as a team repository |

The `profile.yaml` manifest decides which placement a project uses. It sits in the repository's `.strata/profile.yaml` for embedded, and in the vault's `projects/<project>/strata/profile.yaml` for detached. So a detached project gets its settings back on a new machine just by pulling the vault. To leave no trace in the repository at all with detached, add `.strata/` to your personal global gitignore (`~/.config/git/ignore`) instead of the team repository's `.gitignore`.

### Only the minimum in the code repository

In a repository others commit to as well, the kit leaves at most two things inside it: the check configuration and tests CI runs, and `.strata/profile.yaml` with the project id and placement. Agent instructions (`AGENTS.md`, `CLAUDE.md`), hooks, skills, decision records and handoffs stay outside the repository until the whole team adopts the kit and records that decision. The point is that one person's instructions do not slip into other people's PRs.

This rule is an opt-in must card (a card the wizard asks you to adopt; see [Cards and base rules](cards-and-constitution.md)), and it is proposed already switched on when you tell the wizard the project is work (company) rather than personal. In a repository you use alone, keep it embedded and commit the generated files if you like.

## Example

Making the same `shop-api` in the two placements puts the files here. Comparing left and right shows that with detached nothing at all is committed to the code repository.

```text
embedded (personal domain)                 detached
~/workspace/shop-api/                      ~/workspace/shop-api/
  .strata/profile.yaml        (committed)     .strata/local/            (ignored by git)
  .strata/decisions/…         (committed)
  .strata/local/              (ignored)    ~/workspace/vault/projects/shop-api/
~/workspace/vault/projects/shop-api/          strata/profile.yaml
  sessions/  tasks/  knowledge-base/          strata/decisions/…
  decisions/  (decision notes, generated)     sessions/  tasks/  knowledge-base/
                                              decisions/  (decision notes, generated)
```

The left side shows the personal domain (`--domain personal`). In the work domain (the default), the wizard writes `.gitignore` so that only `.strata/profile.yaml` is committed to the code repository; see "Only the minimum in the code repository" above.

A detached project needs its Tier P place in the vault before anything else. Giving `--detached` to `kb vault-init` makes that place and its manifest:

```text
$ "$STRATA_PYTHON" "$STRATA_KIT/kb" vault-init ~/workspace/vault --project shop-web --detached
…
created  projects/shop-web/strata/profile.yaml
```

Kit commands on this page are written `"$STRATA_PYTHON" "$STRATA_KIT/…"`. A Claude Code session with the plugin sets both; outside a session, `sh <plugin>/hooks/run.sh where` shows them ([Install](../getting-started/01-install.md)).

## Common misunderstandings

- **"The vault is the original of the decisions."** The original is always the Tier P record. In a detached project that Tier P just happens to sit inside the vault; the decision notes in `decisions/` are generated copies whatever the placement.
- **"In an embedded project, a recorded decision is visible on other machines right away."** The record is in the code repository, so it can be read on another machine only after it is committed and pushed there. To bridge that gap a decision note is also made in the vault, and closing a session warns about records not yet committed.
- **"With detached, nothing can be shared with the team."** Decisions the team needs can be moved into the repository's documents, separately from the vault. The check configuration CI runs can also live in the repository.
- **"Handoffs must be committed to the repository to continue on another machine."** Handoffs are written to the vault and travel through the vault's sync. There is no need to commit them to the code repository.

## Related pages

If you have read [The big picture](overview.md) first, this page falls into place. Once you have chosen a placement, move on to the guides below.

- [Use it alone in a team repository](../guides/use-in-a-team-repo-alone.md) — bring it into a team repository with the detached placement, leaving no trace
- [Handoff and resuming](../guides/handoff-and-resume.md) — continue in another session or on another machine from the records left in the vault
- [Bring it into a project](../guides/set-up-a-project.md) — the whole procedure for choosing a placement and setting up a project
- The source of the placement rules: [data placement](../../core/docs/en/environment/data-placement.md)
