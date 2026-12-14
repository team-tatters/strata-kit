<!-- strata-kit adapter | core_revision: 473709e6350b | locale: all | 2026-12-14 -->
# strata-kit (Claude Code plugin)

Generated from strata-kit core revision `473709e6350b`. Do not edit here; regenerate with `tools/gen_claude_plugin.py`.

## Install

    claude plugin marketplace add team-tatters/strata-kit
    claude plugin install strata-kit@strata-kit

The plugin carries the kit's engine (core, kb, tools, profiles, skills, pyproject.toml, uv.lock); no clone is needed. On the first session the SessionStart hook asks your `uv` to make the kit's own virtual environment from the bundled uv.lock in `~/.strata/runtime/<id>/` (in the background; the header appears once it is ready). Nothing else on the machine changes: no system Python, global pip, PATH, shell rc file or uv default python is touched. Without uv the header prints how to install it (https://docs.astral.sh/uv/getting-started/installation/) or to set `STRATA_PYTHON` to a Python 3.11+ that has PyYAML, numpy and mcp.

Uninstall: `claude plugin uninstall strata-kit@strata-kit`, then remove `~/.strata/runtime`.

## How it runs

Hooks and the `knowledge-base` MCP server go through `hooks/run.sh`. The engine is `$STRATA_KIT` when set (a developer clone), else this plugin's folder. The python is `STRATA_PYTHON` when set, else the kit's own environment (a developer clone's `.venv`, else `~/.strata/runtime/<id>`), else none and a one-line hint. `sh hooks/run.sh where` prints which. SessionStart prints the strata header (after a compaction, a short restore note), and exports `STRATA_KIT` and `STRATA_PYTHON` to this session's shell commands when they are not set. PreCompact snapshots this session's active file into `.strata/local/last-compaction.yaml` in strata projects and never blocks compaction.

The MCP server needs `STRATA_VAULT` in the environment. Embeddings are optional (DEC-2026-10-29-20): `STRATA_KB_EMBED=1` makes a separate environment with the embed extra (sentence-transformers·torch, bge-m3 hybrid search); without it search runs on FTS and says so in each result's mode.

## Language

One plugin serves en ko ja zh es fr. Each skill's SKILL.md is English; the localized bodies sit next to it in `i18n/`. The session header names the locale — `STRATA_LOCALE`, else the project's proposal (`tools/wizard.py recommend --locale xx`), else `locale:` in `~/.strata/config.yaml`, else en — and the agent reads that body.
