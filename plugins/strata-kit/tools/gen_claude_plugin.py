#!/usr/bin/env python3
"""Generate the Claude Code plugin (adapter, Layer 2) from the kit — one plugin for every locale, engine included.

  python3 tools/gen_claude_plugin.py [--out dist/claude/strata-kit] [--allow-dirty]

Refuses a dirty kit working tree unless --allow-dirty, so the stamped core_revision is a commit. The public projection
(tools/project_public.py build) calls generate() over the projected tree and puts the plugin at plugins/strata-kit with
.claude-plugin/marketplace.json at the repository root, so `claude plugin marketplace add <owner>/strata-kit` and
`claude plugin install strata-kit@strata-kit` are the whole install (DEC-2026-12-09-08).

Produces:
  .claude-plugin/plugin.json      plugin manifest (name, version, description)
  skills/<name>/SKILL.md          frontmatter + yaml block + English body, with a line that sends the agent to
                                  skills/<name>/i18n/<locale>.md when the session header names another locale
  skills/<name>/i18n/*.md         the localized bodies (en ko ja zh es fr), next to the skill
  agents/<role>.md                one agent profile per role from core/roles/agent-roles.yaml (English)
  hooks/hooks.json                SessionStart prints the strata header, PreCompact snapshots the active file
  hooks/run.sh                    the runner both hooks and the MCP server go through (tools/plugin_run.sh)
  .mcp.json                       knowledge-base MCP server = sh hooks/run.sh mcp
  core/ kb/ tools/ profiles/ skills/registry.yaml … pyproject.toml uv.lock
                                  the engine, so no kit clone is needed (tests, the kit's own eval harness and caches left out)
  README.md                       install notes and the revision stamp
Every generated file carries core_revision so a project can detect a stale adapter.

The engine is $STRATA_KIT when set (a developer clone), else the plugin's own root. Python: STRATA_PYTHON, else the
kit's own environment (~/.strata/runtime/<id>, made by the person's uv from the bundled uv.lock), else nothing and a
one-line hint — see tools/plugin_run.sh. The skills' language: the header's `locale` (STRATA_LOCALE, the project's
proposal from the wizard's --locale, `locale:` in ~/.strata/config.yaml, else en).
"""
from __future__ import annotations
import argparse, json, re, shutil, subprocess, sys
from datetime import date, datetime, timezone
from pathlib import Path
import yaml

KIT = Path(__file__).resolve().parents[1]
LOCALES = ["en", "ko", "ja", "zh", "es", "fr"]

# Both hooks and the MCP server go through one runner in the plugin (tools/plugin_run.sh → hooks/run.sh). It resolves
# the engine ($STRATA_KIT, else the plugin root) and the python (STRATA_PYTHON, else the kit's own environment, else a
# one-line hint), so nothing here names a workspace path (DEC-2026-12-09-08; the python order replaces DEC-2026-12-08-03's
# python3 fallback, which failed on a machine whose python3 has no PyYAML).
RUNNER = "hooks/run.sh"
HEADER_HOOK = 'sh "${CLAUDE_PLUGIN_ROOT}/hooks/run.sh" header'
PRECOMPACT_HOOK = 'sh "${CLAUDE_PLUGIN_ROOT}/hooks/run.sh" pre-compact'
# after a shell command: a command that exits 0 arrives as PostToolUse, one that exits non-zero as PostToolUseFailure
# (checked 2026-12-12, DEC-2026-12-12-02). The runner filters before it starts Python.
TOOL_HOOK = 'sh "${CLAUDE_PLUGIN_ROOT}/hooks/run.sh" tool-hook'
HEADER_TIMEOUT = 30   # the runner waits up to STRATA_PREPARE_WAIT (15 s) for a first-run environment, then gives way
# what the plugin registers, for the generated guidance's harness event table (tools/wizard.py _claude_hooks_section)
PLUGIN_HOOKS = {"SessionStart": "plugin: wizard header", "PreCompact": "plugin: kb pre-compact",
                "PostToolUse": "plugin: kb records tool-hook (Bash)", "PostToolUseFailure": "plugin: kb records tool-hook (Bash)"}

# Reasoning tier → Claude model: the one mapping table of the Claude adapter (DEC-2026-12-09-15). Core names tiers only
# (core/docs/*/methodology/execution-modes.md); the value is what the Agent tool's `model` argument takes. The wizard
# reads it and puts it into a project's CLAUDE.md only when the profile manifest says `model_tiers: on`; the plugin
# itself does not change with it (one plugin serves every project).
# DEC-2026-12-10-12: light goes to Sonnet too — with the kit, Haiku stopped or went out of order in the measured runs
MODEL_TIERS = {"deep": "opus", "standard": "sonnet", "light": "sonnet"}
# roles whose subagents get a fixed tier when tiers are on: search and lookup (execution-modes: Supporter, search is light)
ROLE_TIERS = {"supporter": "light"}

# The engine the plugin carries: what the hooks, the MCP server and the kit commands read at run time.
ENGINE_DIRS = ("core", "kb", "tools", "profiles")
ENGINE_FILES = ("pyproject.toml", "uv.lock", "LICENSE")
SKIP_PARTS = {"tests", "__pycache__", ".DS_Store"}   # path parts never bundled
SKIP_SKILL_PARTS = {"evals"}                          # skill eval cases are for the kit's own measurements
SKIP_PREFIXES = ("tools/evals/",)                     # the measurement harness (tools/metrics.py); kb/evals is `kb eval` and stays

LOCALE_LINE = ("> Language: the session header names the locale (`locale xx`). When it is not `en`, read `i18n/<xx>.md` "
               "in this skill's folder and follow it in place of the body below — the same steps, translated.")

def stamp_revision(allow_dirty: bool, kit: Path | None = None) -> str:
    """The core_revision to stamp: the HEAD commit of a clean tree. A dirty tree is refused unless allow_dirty — then
    the stamp says `+dirty`, because an adapter built from uncommitted files names no commit anyone can check out
    (audit 2026-11-05: the installed plugin carried 0a49bd1fba0e+dirty)."""
    kit = kit or KIT
    try:
        r = subprocess.run(["git", "-C", str(kit), "rev-parse", "--short=12", "HEAD"], capture_output=True, text=True).stdout.strip() or "unborn"
        dirty = [l[3:] for l in subprocess.run(["git", "-C", str(kit), "status", "--porcelain"], capture_output=True, text=True).stdout.splitlines() if l.strip()]
    except Exception:
        return "unknown"
    if dirty and not allow_dirty:
        raise SystemExit(f"refused: the kit working tree is dirty ({len(dirty)} paths: {', '.join(dirty[:5])}{' …' if len(dirty) > 5 else ''}) — "
                         "commit or stash first, or pass --allow-dirty for a local trial (stamped +dirty)")
    return r + ("+dirty" if dirty else "")

def plugin_version(kit: Path | None = None, rev: str = "HEAD") -> str:
    """0.1.<commit count at rev>, plus -dev.<UTC stamp> on a dirty tree. A fixed version made `claude plugin update`
    report 'already at the latest version' and keep a stale cache (order 2026.10.29-01 task-05)."""
    kit = kit or KIT
    try:
        n = subprocess.run(["git", "-C", str(kit), "rev-list", "--count", rev], capture_output=True, text=True).stdout.strip() or "0"
        dirty = subprocess.run(["git", "-C", str(kit), "status", "--porcelain"], capture_output=True, text=True).stdout.strip() if rev == "HEAD" else ""
    except Exception:
        n, dirty = "0", "?"
    return f"0.1.{n}" + (f"-dev.{datetime.now(timezone.utc):%Y%m%d%H%M%S}" if dirty else "")

def t(m, locale):
    if isinstance(m, str): return m
    return m.get(locale) or m.get("en") or m.get("ko") or ""

def split_skill(md: str):
    """frontmatter+H1+yaml block (canonical head) | body"""
    m = re.match(r"(---\n.*?\n---\n\n# [^\n]+\n\n```yaml\n.*?```\n)(.*)$", md, re.S)
    if not m: raise SystemExit("skill file does not match the standard head: " + md[:80])
    return m.group(1), m.group(2)

def kit_files(src: Path) -> list[str]:
    """The kit's files relative to src: tracked and new files git does not ignore (a clone), else every file."""
    try:
        top = subprocess.run(["git", "-C", str(src), "rev-parse", "--show-toplevel"], capture_output=True, text=True)
        if top.returncode == 0 and Path(top.stdout.strip()).resolve() == src.resolve():
            out = subprocess.run(["git", "-C", str(src), "ls-files", "--cached", "--others", "--exclude-standard"],
                                 capture_output=True, text=True, check=True).stdout.splitlines()
            return [f for f in out if f and (src / f).is_file()]
    except (OSError, subprocess.CalledProcessError):
        pass
    return [str(p.relative_to(src)) for p in src.rglob("*") if p.is_file()]

def engine_files(files: list[str]) -> list[str]:
    """What the plugin carries of the kit: the engine folders and files, the skills folder (generated SKILL.md aside),
    no tests, eval cases or caches."""
    keep = []
    for f in files:
        parts = f.split("/")
        if SKIP_PARTS & set(parts) or f.endswith(".pyc") or f.startswith(SKIP_PREFIXES):
            continue
        if parts[0] in ENGINE_DIRS or f in ENGINE_FILES:
            keep.append(f)
        elif parts[0] == "skills" and not (SKIP_SKILL_PARTS & set(parts)):
            if len(parts) == 3 and parts[2] == "SKILL.md":
                continue   # written by generate(), not copied
            keep.append(f)
    return sorted(keep)

def write_marketplace(root: Path, core_rev: str, source: str = "./strata-kit", plugin_dir: Path | None = None) -> None:
    """The marketplace next to the plugin, so `claude plugin marketplace add <root>` then
    `claude plugin install strata-kit@strata-kit` installs it. root is dist/claude for a local build and the public
    repository root for the projection (source ./plugins/strata-kit). After regenerating, run
    `claude plugin marketplace update strata-kit` and `claude plugin update strata-kit@strata-kit`."""
    plugin_dir = plugin_dir or (root / source)
    meta = json.loads((plugin_dir / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    (root / ".claude-plugin").mkdir(parents=True, exist_ok=True)
    (root / ".claude-plugin" / "marketplace.json").write_text(json.dumps({
        "name": "strata-kit", "description": f"strata-kit — the Strata methodology kit for Claude Code (core {core_rev})",
        "owner": {"name": "n0roo"},
        "plugins": [{"name": meta["name"], "source": source, "description": meta["description"], "version": meta["version"]}]},
        ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

def generate(src: Path, out: Path, core_rev: str, version: str, files: list[str] | None = None) -> dict:
    """Write the plugin for the kit at src into out (replaced). files: the kit files to consider (relative to src);
    default kit_files(src). Returns counts for the caller's report."""
    stamp = f"<!-- strata-kit adapter | core_revision: {core_rev} | locale: all | {date.today()} -->"
    if out.exists(): shutil.rmtree(out)
    (out / ".claude-plugin").mkdir(parents=True)
    (out / ".claude-plugin" / "plugin.json").write_text(json.dumps({
        "name": "strata-kit", "version": version,
        "description": f"Strata methodology kit: recommendation cards, profiles, skills, the guidance wizard and the knowledge-base engine (core {core_rev}; en ko ja zh es fr)",
        "author": {"name": "n0roo"}}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    # the engine (and the skills' own files: i18n bodies, references, scripts, registries, packs)
    bundled = engine_files(files if files is not None else kit_files(src))
    for f in bundled:
        (out / f).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src / f, out / f)
    # skills: core skills only — packs reach a person through the user layer (`kb skills install`), never as plugin
    # skills (DEC-2026-10-31-36); their files ride along under skills/packs/ for that command
    n = 0
    for sk in sorted((src / "skills").glob("*/SKILL.md")):
        head, body = split_skill(sk.read_text(encoding="utf-8"))
        (out / "skills" / sk.parent.name).mkdir(parents=True, exist_ok=True)
        (out / "skills" / sk.parent.name / "SKILL.md").write_text(head + stamp + "\n\n" + LOCALE_LINE + "\n" + body, encoding="utf-8")
        n += 1
    # agents from roles (English; the agent answers in the person's language anyway)
    roles = yaml.safe_load((src / "core" / "roles" / "agent-roles.yaml").read_text(encoding="utf-8"))
    (out / "agents").mkdir()
    for r in roles.get("roles", []):
        lines = ["---", f"name: strata-{r['id']}", f"description: {t(r['label'], 'en')} ({r['quilt_role']}). {t(r['duty'], 'en')}", "---", "",
                 stamp, f"# {t(r['label'], 'en')}", "", t(r["duty"], "en"), "", "## Must not", ""]
        lines += [f"- {t(x, 'en')}" for x in r.get("must_not", [])]
        lines += ["", "## Tools", ""] + [f"- {x}" for x in r.get("tools", [])]
        lines += ["", "## Entry", "", "Start with the `using-strata` skill unless dispatched as a subagent for one concrete task.", ""]
        (out / "agents" / f"strata-{r['id']}.md").write_text("\n".join(lines), encoding="utf-8")
    # runner, hooks and MCP: no workspace path anywhere — the runner finds the engine itself (DEC-2026-12-09-08)
    (out / "hooks").mkdir(exist_ok=True)
    shutil.copy2(src / "tools" / "plugin_run.sh", out / RUNNER)
    (out / RUNNER).chmod(0o755)
    (out / "hooks" / "hooks.json").write_text(json.dumps({"hooks": {
        "SessionStart": [{"matcher": "", "hooks": [{"type": "command", "command": HEADER_HOOK, "timeout": HEADER_TIMEOUT}]}],
        "PreCompact": [{"matcher": "", "hooks": [{"type": "command", "command": PRECOMPACT_HOOK, "timeout": 10}]}],
        "PostToolUse": [{"matcher": "Bash", "hooks": [{"type": "command", "command": TOOL_HOOK, "timeout": 10}]}],
        "PostToolUseFailure": [{"matcher": "Bash", "hooks": [{"type": "command", "command": TOOL_HOOK, "timeout": 10}]}]}},
        ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    # MCP (DEC-2026-10-28-11): light by default; STRATA_KB_EMBED=1 adds the embed extra (bge-m3 hybrid search, DEC-2026-10-29-20)
    (out / ".mcp.json").write_text(json.dumps({"knowledge-base": {
        "type": "stdio", "command": "sh", "args": ["${CLAUDE_PLUGIN_ROOT}/hooks/run.sh", "mcp"], "env": {}}},
        ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (out / "README.md").write_text("\n".join([stamp, "# strata-kit (Claude Code plugin)", "",
        f"Generated from strata-kit core revision `{core_rev}`. Do not edit here; regenerate with `tools/gen_claude_plugin.py`.", "",
        "## Install", "",
        "    claude plugin marketplace add team-tatters/strata-kit",
        "    claude plugin install strata-kit@strata-kit", "",
        "The plugin carries the kit's engine (core, kb, tools, profiles, skills, pyproject.toml, uv.lock); no clone is needed. "
        "On the first session the SessionStart hook asks your `uv` to make the kit's own virtual environment from the bundled "
        "uv.lock in `~/.strata/runtime/<id>/` (in the background; the header appears once it is ready). Nothing else on the "
        "machine changes: no system Python, global pip, PATH, shell rc file or uv default python is touched. Without uv the "
        "header prints how to install it (https://docs.astral.sh/uv/getting-started/installation/) or to set `STRATA_PYTHON` "
        "to a Python 3.11+ that has PyYAML, numpy and mcp.", "",
        "Uninstall: `claude plugin uninstall strata-kit@strata-kit`, then remove `~/.strata/runtime`.", "",
        "## How it runs", "",
        "Hooks and the `knowledge-base` MCP server go through `hooks/run.sh`. The engine is `$STRATA_KIT` when set (a developer "
        "clone), else this plugin's folder. The python is `STRATA_PYTHON` when set, else the kit's own environment (a developer "
        "clone's `.venv`, else `~/.strata/runtime/<id>`), else none and a one-line hint. `sh hooks/run.sh where` prints which. "
        "SessionStart prints the strata header (after a compaction, a short restore note), and exports `STRATA_KIT` and "
        "`STRATA_PYTHON` to this session's shell commands when they are not set. PreCompact snapshots this session's active "
        "file into `.strata/local/last-compaction.yaml` in strata projects and never blocks compaction.", "",
        "The MCP server needs `STRATA_VAULT` in the environment. Embeddings are optional (DEC-2026-10-29-20): `STRATA_KB_EMBED=1` "
        "makes a separate environment with the embed extra (sentence-transformers·torch, bge-m3 hybrid search); without it "
        "search runs on FTS and says so in each result's mode.", "",
        "## Language", "",
        "One plugin serves en ko ja zh es fr. Each skill's SKILL.md is English; the localized bodies sit next to it in `i18n/`. "
        "The session header names the locale — `STRATA_LOCALE`, else the project's proposal (`tools/wizard.py recommend --locale xx`), "
        "else `locale:` in `~/.strata/config.yaml`, else en — and the agent reads that body.", ""]), encoding="utf-8")
    return {"skills": n, "agents": len(roles.get("roles", [])), "engine_files": len(bundled)}

def tree_size(d: Path) -> int:
    return sum(p.stat().st_size for p in d.rglob("*") if p.is_file())

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--locale", choices=LOCALES, help="ignored: one plugin carries every locale; choose the guidance language with tools/wizard.py --locale")
    ap.add_argument("--allow-dirty", action="store_true", help="generate from a dirty working tree (stamped +dirty; local trials only)")
    ap.add_argument("--out", default=str(KIT / "dist" / "claude" / "strata-kit")); a = ap.parse_args()
    if a.locale:
        print(f"note: --locale {a.locale} is ignored — the plugin carries every locale; the session header's locale picks the skill body", file=sys.stderr)
    out = Path(a.out); core_rev = stamp_revision(a.allow_dirty)
    c = generate(KIT, out, core_rev, plugin_version())
    write_marketplace(out.parent, core_rev, f"./{out.name}", out)
    print(f"plugin written to {out}: {c['skills']} skills, {c['agents']} agents, {c['engine_files']} engine files, "
          f"{tree_size(out) / 1e6:.1f} MB, core {core_rev}, every locale")
    return 0

if __name__ == "__main__":
    sys.exit(main())
