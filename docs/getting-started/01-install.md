---
title: Install
status: ready   # draft | ready — only ready pages are published
translated_from: 62ef9af06303
---

# Install

## Summary

You install strata-kit as a Claude Code plugin. Two commands do it, and once you open a new session and see a header starting with `strata` at the top, the install is done. The plugin does not change your Python or your shell settings. The environment the kit uses is made in one place only, `~/.strata/runtime/` in your home folder, and to remove it you delete that folder and the plugin. The [vault](../glossary.md) where records pile up and the skills for Codex are added with the install script. The chapters after this one need a vault, so if you will follow them, make a vault with the install script as well. Once installed, read [Set up guidance for your first project](02-first-project.md) next.

## What you need

- Claude Code. How to use the kit from other apps is in [Using other apps](../guides/other-harnesses.md)
- [uv](https://docs.astral.sh/uv/) — the kit borrows it to make its own Python environment. The plugin installs without it, and the header tells you what to do (see "What this does to your computer" below)

## Steps

1. Add the strata-kit marketplace to Claude Code. A marketplace is where plugins are downloaded from, and strata-kit's public repository is that marketplace.

   ```sh
   claude plugin marketplace add team-tatters/strata-kit
   ```

2. Install the plugin.

   ```sh
   claude plugin install strata-kit@strata-kit
   ```

   The plugin registers a hook that shows the header when a session starts, a hook that saves progress just before context compaction, 16 skills, six role agents and the knowledge-base MCP server. The kit's tools and engine are inside the plugin too, so there is nothing else to download.

3. Open a new session and read the header. When you start Claude Code fresh in any folder, a line starting with `strata` appears at the top of the session. In the first session you open, the kit makes its own Python environment. If it is ready within 15 seconds (it usually takes a few), the header appears in that same session. In a folder where you have not made guidance yet, the header looks like this.

   ```text
   strata: no .strata/profile.yaml here → run strata.init-wizard first · locale en
   ```

   It means this folder has no strata setup, so run the wizard (`strata.init-wizard`) first; the `locale en` at the end is the language the guidance and skills are read in (see "Choosing the language" below). If preparing the environment takes longer than 15 seconds, you see the line below instead of the header, and the preparation carries on in the background. The header appears from the next session.

   ```text
   strata: preparing the kit's Python environment (first run) in ~/.strata/runtime/<id> with uv — the header appears in the next session (log: ~/.strata/runtime/<id>.log)
   ```

   Without uv, nothing is installed, and one line tells you to install uv or to name the Python to use with `STRATA_PYTHON`.

   ```text
   strata: the kit needs Python 3.11+ and uv is not installed — install uv (https://docs.astral.sh/uv/getting-started/installation/) and open a new session; or set STRATA_PYTHON to a Python 3.11+ that has PyYAML, numpy and mcp
   ```

To update the kit, run `claude plugin marketplace update strata-kit` and `claude plugin update strata-kit@strata-kit`.

### What this does to your computer

The principle of this install is to leave the Python and uv you already use as they are.

- System Python, global pip, `PATH`, shell files (such as `~/.zshrc`) and your default Python version are not touched.
- The plugin itself lives in Claude Code's plugin cache (`~/.claude/plugins/cache/strata-kit/`), and Claude Code installs, updates and removes it. The kit's engine is inside it too.
- The kit borrows the `uv` you already have to make its own environment in `~/.strata/runtime/<id>/`, and writes how it went to `~/.strata/runtime/<id>.log`. `<id>` comes from the kit's dependency list, so when an update changes the dependencies a new folder is made. The kit's tools and hooks run only in that environment.
- If no Python of a suitable version is there, uv fetches one into its own store (`~/.local/share/uv/python`). That Python is not registered as your default `python`.
- When a session opens, the plugin passes `STRATA_KIT` (where the kit's engine is) and `STRATA_PYTHON` (the Python of the kit's environment) only to the Bash commands Claude Code runs in that session. So the agent can run the kit commands written in the skills as they are, and nothing appears in your terminal or your shell settings. If you have already set either value, it is used as it is.
- Without uv, nothing is installed. The header tells you how to install uv, or how to point the `STRATA_PYTHON` environment variable at a Python you choose. That Python must be 3.11 or newer and have PyYAML, numpy and mcp.

The run script in the plugin folder tells you which engine and which Python the kit uses. Below, `<plugin>` is the plugin's folder in the plugin cache (`~/.claude/plugins/cache/strata-kit/strata-kit/<version>/`); inside a Claude Code session, `"$STRATA_KIT"` points at the same place (when you do not use a developer clone).

```sh
sh <plugin>/hooks/run.sh where   # the engine, the Python, and where that Python came from
sh <plugin>/hooks/run.sh sync    # make the kit's environment now (without waiting for the next session)
```

To remove everything, uninstall the plugin and delete the kit's environment folder.

```sh
claude plugin uninstall strata-kit@strata-kit
rm -rf ~/.strata/runtime
```

If you installed the Codex skills with the install script, also run `rm -rf ~/.strata/codex`, and delete the kit's skill folders copied into `~/.codex/skills` (those whose names start with `strata.`, and `using-strata`). To remove the marketplace as well, add `claude plugin marketplace remove strata-kit`. A Python that uv fetched belongs to uv, so manage it separately with `uv python uninstall`. Your vault and the guidance files made in your projects are your records, so these commands do not delete them.

### Running kit commands yourself

Kit commands in these pages are written like `"$STRATA_PYTHON" "$STRATA_KIT/kb" …`. Inside a Claude Code session the plugin sets both values, so handing them to the agent just works. To run them yourself in a terminal outside a session, set `STRATA_KIT` and `STRATA_PYTHON` to the engine and the Python that `sh <plugin>/hooks/run.sh where` shows. If you use a developer clone, you can use the clone's `"$STRATA_KIT/.venv/bin/python"` instead of `STRATA_PYTHON`.

### Choosing the language

There is one plugin, and it carries all six languages (`en` `ko` `ja` `zh` `es` `fr`). Which language the guidance and skills use is chosen in settings, not at install time (only the Codex skills put in by the install script get their language at install time, from the script's `--locale`). When you make guidance for a project, give the wizard a language such as `--locale en`, or say "in English" when you hand it to the agent. The default for the whole machine goes in the user settings file `~/.strata/config.yaml`, as in `locale: en`.

The language a session uses shows at the end of the header's first line, as in `· locale en`. It is decided in this order: the `STRATA_LOCALE` environment variable when set; otherwise the `--locale` you gave the wizard when you made guidance for that project; otherwise `locale:` in `~/.strata/config.yaml`; and `en` when there is none.

### Optional extras: the install script

What is needed outside the plugin is handled by the install script `install.sh`. You can start without it and add it when you need it. The script also does the plugin install of the two commands above (an update if it is already there) and makes the kit's environment, so you can start with the script alone instead of the two commands.

- **Creating a vault.** A vault is a plain Markdown folder where handoffs, tasks, knowledge documents and measurements pile up. The next session and other machines read this folder to carry on the work, so keeping it as a git repository is recommended. The engine never guesses where the vault is, so the `STRATA_VAULT` environment variable must point at it. The plugin's knowledge-base MCP server also needs this value to read the vault. The plugin does not set `STRATA_VAULT` for you, so write it into your shell file yourself or give the script `--write-rc`.
- **Codex skills.** If `codex` is there, the same skills are installed for Codex too ([Using other apps](../guides/other-harnesses.md)).
- **Developer clone.** For people who change the kit or run the commands in these pages directly in a terminal, it fetches the kit repository (`--dev`).

The one-line command is in the repository's README. The options you will use most are these.

| Option | What it does |
|---|---|
| `--project name` | Also makes a place for one project in the vault |
| `--detached` | Keeps that project's settings in the vault rather than in the code repository (with `--project`) |
| `--write-rc` | Appends the needed environment variables to your shell file (`~/.zshrc` for zsh, `~/.bashrc` for bash, `~/.profile` otherwise). Your shell settings change only when you give this option |
| `--dev` | Clones the kit into `~/workspace/strata-kit` (change it with `--dir`) and installs the plugin built from that clone |
| `--no-plugin` | Skips the plugin install |
| `--dry-run` | Shows the commands without running them |

The script shows every command it runs and never deletes or overwrites a file that already exists. See `--help` for all options.

### Manual install for contributors

People who change the kit itself build the plugin from a clone instead of the marketplace. When `STRATA_KIT` is set, the hooks and the MCP server use that clone instead of the engine inside the plugin. The install script's `--dev` does the steps below for you; here they are written out to do by hand.

1. Get the kit and make its Python environment. With a clone, a Claude Code session passes this environment's Python (`"$STRATA_KIT/.venv/bin/python"`) as `STRATA_PYTHON`, and outside a session, as in the steps below, you call it by this path directly. The system `python3` often lacks PyYAML, which the kit uses, and calling it stops with a missing `yaml` module.

   ```sh
   git clone https://github.com/team-tatters/strata-kit.git ~/workspace/strata-kit
   export STRATA_KIT=~/workspace/strata-kit
   cd "$STRATA_KIT" && uv sync
   ```

2. Create the vault. The command lists the files it made and the ones it left alone because they already existed. To commit nothing to a team repository, add `--detached` ([Using it alone in a team repository](../guides/use-in-a-team-repo-alone.md)).

   ```sh
   "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" vault-init ~/workspace/vault --project my-app
   export STRATA_VAULT=~/workspace/vault
   ```

3. Build the plugin from the clone and install it. If the plugin from the marketplace is already installed, uninstall it first.

   ```sh
   "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/gen_claude_plugin.py"
   claude plugin marketplace add "$STRATA_KIT/dist/claude"
   claude plugin install strata-kit@strata-kit
   ```

4. Write `STRATA_KIT` and `STRATA_VAULT` into your shell file. The hooks and MCP server that Claude Code starts must read these values too, so with zsh, `~/.zshenv`, which non-interactive shells also read, is a good place. The install script's `--write-rc` writes to `~/.zshrc`, so for a development setup move the lines into `~/.zshenv` by hand.

## Check that it worked

If a header starting with `strata` appears at the top of a new session, the plugin's session-start hook has run the kit. In a folder without guidance it tells you to run the wizard first; in a project with guidance, the same place shows the project, its must cards and the next thing to do. Either way, the first line ends with the session's language (such as `· locale en`).

If you see one of these, something needs fixing.

| What you see | What to do |
|---|---|
| The header says it cannot find uv | [Install uv](https://docs.astral.sh/uv/getting-started/installation/) and open a new session. To do without uv, set `STRATA_PYTHON` to a Python 3.11 or newer that has PyYAML, numpy and mcp |
| The header says the environment is being prepared | Normal the first time. Open a new session after a moment. If the next session says the same, look at the log file named in that line, or run `sh <plugin>/hooks/run.sh sync` to make the environment now and see what stops it |
| The header says `wizard header failed` | The end of that line names the Python used and where it came from, followed by `run: sh <plugin>/hooks/run.sh sync, or set STRATA_PYTHON`. If it is the kit's environment, remake it with `sync`. If you set `STRATA_PYTHON` yourself, that Python usually lacks the kit's dependencies; unset it so the kit uses its own environment |
| You are not sure which Python is used | `sh <plugin>/hooks/run.sh where` shows the engine, the Python and where that Python came from in one line |
| No line at all | Check that `strata-kit@strata-kit` is in `claude plugin list` |

## What to read next

- [Set up guidance for your first project](02-first-project.md) — run the wizard on a project to make its guidance files.
- If a word on this page is unfamiliar, see the [glossary](../glossary.md).
