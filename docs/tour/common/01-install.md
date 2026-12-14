---
title: "1. Install"
sidebar: { order: 1 }
status: ready   # draft | ready — only ready pages are published
translated_from: 462e6ea4e161
---

# 1. Install

## What you will do

This is the first lesson of the tour. The goal is for someone trying strata-kit for the first time to get ready to follow
the tour. When you finish this lesson, three things are on your machine.

- **The strata-kit plugin for Claude Code** — the link that loads the kit every time you open a session. The kit's tools and engine come with it
- **A vault** (`~/workspace/vault`) — the Markdown folder where session records and documents pile up
- **A kit clone** (`~/workspace/strata-kit`) — the tour runs the kit's commands directly in a terminal to show what happens, so you fetch one copy of the kit repository

The plugin takes two commands; the vault and the kit clone take one line of the install script. You need Claude Code, git
and [uv](https://docs.astral.sh/uv/).

## Try it

First install the plugin. The first command adds strata-kit's public repository as the marketplace to get plugins from,
and the second installs the plugin from that marketplace.

```sh
$ claude plugin marketplace add team-tatters/strata-kit
$ claude plugin install strata-kit@strata-kit
```

Next, fetch the install script to make the vault and the kit clone. `--project shop-docs` also makes a place in the vault
for the tour's example project `shop-docs`, and `--dev` clones the kit and makes a Python environment inside it. You have
just installed the plugin, so `--no-plugin` keeps the script from installing it again. `--write-rc` appends the needed
environment variables to your shell file. Your shell settings change only when you give this option.

```sh
$ curl -fsSL https://raw.githubusercontent.com/team-tatters/strata-kit/main/install.sh | sh -s -- --project shop-docs --dev --no-plugin --write-rc
```

If you would rather do it by hand without the script, follow "Manual install for contributors" in
[Install](../../getting-started/01-install.md). The result is the same.

Next, set this machine's **alias**. When the install script made the vault, it derived an alias from the machine name and registered it in the vault's `env-config.yaml`. Read that alias and append it to your shell settings as `STRATA_ENV`. Session records and order claims use this alias to note which machine wrote them. Run this in a new terminal, with `STRATA_VAULT` set.

```sh
$ grep -A1 '^environments:' "$STRATA_VAULT/env-config.yaml"
environments:
  <machine>:
$ echo 'export STRATA_ENV=<machine>' >> ~/.zshrc   # put the alias shown above in place of <machine>; for bash, ~/.bashrc
```

Finally, open Claude Code fresh in any folder and read the header at the top of the session.

## What you should see

The two plugin commands report that the marketplace was added and the plugin installed. The install script prints the
command it ran at each step, so you can see on screen what was made where. A first run goes like this.

```text
==> 1. requirements
  uv 0.11.8 (<hash> <date> aarch64-apple-darwin): ok

==> 2. Claude Code plugin
  developer mode → kit clone at ~/workspace/strata-kit
  $ git clone --quiet --branch main https://github.com/team-tatters/strata-kit.git ~/workspace/strata-kit
  $ uv sync --quiet --directory ~/workspace/strata-kit
  plugin skipped (--no-plugin)

==> 3. the kit's Python environment
  the clone's .venv: ~/workspace/strata-kit/.venv

==> 4. vault → ~/workspace/vault
  $ ~/workspace/strata-kit/.venv/bin/python ~/workspace/strata-kit/kb vault-init ~/workspace/vault --project shop-docs
created  .gitignore
created  _meta/taxonomy.yaml
created  env-config.yaml
created  _index/projects.md
created  projects/
created  projects/shop-docs/overview.md
created  projects/shop-docs/_meta/taxonomy.yaml
created  projects/shop-docs/_meta/toc.yaml
created  projects/shop-docs/knowledge-base/domain/_index.md
created  projects/shop-docs/knowledge-base/architecture/_index.md
created  projects/shop-docs/knowledge-base/guides/_index.md
created  projects/shop-docs/knowledge-base/references/_index.md
created  projects/shop-docs/knowledge-base/_index.md
created  projects/shop-docs/sessions/
created  projects/shop-docs/tasks/

vault: ~/workspace/vault
next: export STRATA_VAULT=~/workspace/vault — and `git init` there if you want history and sync

==> 5. Codex skills
  skipped: codex is not on PATH

==> 6. environment
  appending to ~/.zshrc

==> done
  next: open a new Claude Code session in your project — the strata header appears at the top
  (the very first session may say the kit's Python environment is being prepared; the next one shows the header).
  then ask the agent: "set up strata guidance for this project".
  uninstall: claude plugin uninstall strata-kit@strata-kit, then rm -rf ~/.strata/runtime (and ~/.strata/codex if this script installed the Codex skills)
```

On a machine with `codex` installed, step 5 also installs the Codex skills. These two lines are appended to your shell settings.

```sh
# strata-kit
export STRATA_KIT="~/workspace/strata-kit"
export STRATA_VAULT="~/workspace/vault"
```

The place to look is the `projects/shop-docs/…` lines of the vault step: the example project's place was made.

A line starting with `strata` appears at the top of the new session. If `STRATA_KIT` is set in the new terminal, the hook
uses the kit clone and the Python environment inside it, so the header appears right away. If you installed only the
plugin without a clone, the kit makes its own Python environment in the first session you open. If it is ready within 15
seconds (it took about 7 seconds when measured), the header appears in that session; if it takes longer, the line below
appears instead of the header. The preparation carries on in the background, and the header appears from the next
session.

```text
strata: preparing the kit's Python environment (first run) in ~/.strata/runtime/<id> with uv — the header appears in the next session (log: ~/.strata/runtime/<id>.log)
```

Since this folder has no guidance yet, the header says the folder has no strata setup, so run the wizard first. The
`locale en` at the end is the session's language, which you choose when you make guidance in lesson 3. If you see this
line, the plugin's session-start hook found the kit and ran it.

```text
strata: no .strata/profile.yaml here → run strata.init-wizard first · locale en
```

Last, check that the variables appended to your shell settings are actually picked up. Open a new terminal; the install is done
when the two paths of the kit clone and the vault appear and the alias shows as `registered`.

```sh
$ echo $STRATA_KIT $STRATA_VAULT
~/workspace/strata-kit ~/workspace/vault
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" machine show
machine: <machine> (registered) — records and pending items carry this alias
  fingerprint here: <hash> · registry: ~/workspace/vault/env-config.yaml
```

## What happened

- **The plugin** registers five things with Claude Code: a header hook that shows the current state when a session
  opens, a hook that saves progress to a file just before the conversation is compacted, 16 skills, six role agents and
  the knowledge-base MCP server. There is one plugin carrying all six languages, so the language of the guidance and
  skills is chosen when you make guidance in lesson 3. The tour's outputs were recorded in Korean (`--locale ko`); if
  you choose another language, only the wording differs.
- **Your Python stays as it is.** The kit borrows the uv you already have to make its own environment under
  `~/.strata/runtime/`. System Python, global pip, `PATH` and your default Python version do not change, and if no
  suitable Python is there, uv fetches one into its own store. When a session opens, the plugin passes `STRATA_KIT` and
  `STRATA_PYTHON` only to the Bash commands Claude Code runs in that session, and writes nothing to your shell settings.
  How to remove it is in "What this does to your computer" in [Install](../../getting-started/01-install.md).
- **The vault** is a plain Markdown folder. Session records, tasks, decisions and knowledge documents pile up here.
  Because it is kept apart from the code repository, the records stay even if you move the repository or switch agents.
- **The kit clone** holds the methodology (cards that state rules, skills that are procedures agents follow, roles that
  split the work), the wizard that makes guidance for a project, and the knowledge-base engine that reads and writes the
  vault. It is the same kit as the one inside the plugin, and the tour uses it to run commands directly. The kit is not
  copied into your projects; all a project gets is the guidance files the kit makes for it (lesson 3).
- **`--write-rc`** appended `STRATA_KIT` and `STRATA_VAULT` to your shell settings. The engine never guesses where the
  vault is, so without `STRATA_VAULT` it can neither read nor write records. With `STRATA_KIT` set, the plugin's hooks
  also use this clone instead of the engine inside the plugin.
- **`STRATA_ENV`** is the machine alias you appended yourself. The install script only registers the alias in the vault
  and does not write it to your shell settings. Without an alias, the header shows `machine: (none) — WARN no machine
  alias`, and order claims record the machine as `unknown`.
- **The tour's commands** call the clone's Python as `"$STRATA_KIT/.venv/bin/python"`. People who use only the plugin
  without a clone write `"$STRATA_PYTHON"` in the same place. A Claude Code session with the plugin sets it, and outside
  a session `sh <plugin>/hooks/run.sh where` shows the value.

Unfamiliar words are defined one line each in the [Glossary](../../glossary.md).

## If you get stuck

| What you see | What to do |
|---|---|
| The header says it cannot find uv | [Install uv](https://docs.astral.sh/uv/getting-started/installation/) and open a new session |
| The next session still says the environment is being prepared | Open the log file named in that line to see why uv stopped |
| The header says `wizard header failed` | As that line suggests, remake the environment with `sh <plugin>/hooks/run.sh sync` or set `STRATA_PYTHON`. `sh <plugin>/hooks/run.sh where` shows which Python was used |
| No header when you open a session | Check that `strata-kit@strata-kit` is in `claude plugin list` |
| The install script stops saying uv or git is missing | Install what is missing and run the same command again. Steps already done are skipped |
| The install script stops saying the kit's place holds a folder that is not a git clone | Choose another location with `--dir` |
| `machine show` says `(none) — WARN no machine alias` | You did not append `STRATA_ENV`, or did not open a new terminal. Do the alias step above again |

The install script is safe to run again. It never deletes or overwrites a file that already exists. Once you have made
guidance for a project in lesson 3, `"$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/doctor.py" <project folder>`
checks at any time whether strata is actually running in that project.

## Next lesson

[2. A look around the vault](02-vault.md) — open the vault you just made and see which folder holds which records.
