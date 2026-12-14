#!/usr/bin/env python3
"""Generate the Antigravity (agy, Gemini) plugin (adapter, Layer 2) from the kit.

  python3 tools/gen_antigravity_plugin.py [--out dist/antigravity/strata-kit] [--allow-dirty]

The same content as the Claude Code plugin (tools/gen_claude_plugin.py generate(): skills with their localized bodies,
role agents, the engine, hooks/run.sh), with Antigravity's own manifest files in place of Claude Code's:

  plugin.json                     plugin manifest at the plugin root (name, version, description, author)
  hooks.json                      SessionStart → sh ./hooks/antigravity_header.sh (hooks run in the plugin folder)
  hooks/antigravity_header.sh     runs hooks/run.sh header in the workspace and wraps the text as an injected system
                                  message — Antigravity reads JSON from a hook and refuses plain text
  mcp_config.json                 knowledge-base MCP server = sh $PLUGIN_ROOT/hooks/run.sh mcp
  skills/ agents/ core/ kb/ …     as in the Claude Code plugin

Left out: .claude-plugin/, .mcp.json, hooks/hooks.json (Claude Code's), and PreCompact (Antigravity has no such event).
Install: `agy plugin install <out>`; check: `agy plugin validate <out>`. The root AGENTS.md the wizard writes is read
by Antigravity as it is. Why a generator and not `agy plugin install` on the Claude Code plugin, which converts it:
the converted SessionStart hook runs in the plugin folder and prints plain text, so the header never arrives
(measured 2026-12-10, agy 1.5.28).
"""
from __future__ import annotations
import argparse, json, shutil, sys
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KIT / "tools"))
from gen_claude_plugin import generate, plugin_version, stamp_revision, tree_size  # noqa: E402

# PostToolUse: tool hooks take the matcher form. No PreToolUse: a pre-tool hook that answers {} blocked both commands of
# the probe session (agy 1.5.28, 2026-12-12).
HOOKS = {"strata-kit": {"SessionStart": [{"type": "command", "command": "sh ./hooks/antigravity_header.sh", "timeout": 30}],
                        "PostToolUse": [{"matcher": "", "hooks": [{"type": "command", "command": "sh ./hooks/antigravity_tool_hook.sh", "timeout": 10}]}]}}
MCP = {"mcpServers": {"knowledge-base": {"command": "sh", "args": ["-c", 'exec sh "$PLUGIN_ROOT/hooks/run.sh" mcp']}}}


def generate_antigravity(src: Path, out: Path, core_rev: str, version: str) -> dict:
    c = generate(src, out, core_rev, version)
    claude = json.loads((out / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    shutil.rmtree(out / ".claude-plugin")
    for f in (out / ".mcp.json", out / "hooks" / "hooks.json"): f.unlink(missing_ok=True)
    dump = lambda d: json.dumps(d, ensure_ascii=False, indent=2) + "\n"   # noqa: E731
    (out / "plugin.json").write_text(dump({"name": claude["name"], "version": claude["version"], "description": claude["description"],
                                           "author": claude["author"]["name"]}), encoding="utf-8")
    (out / "hooks.json").write_text(dump(HOOKS), encoding="utf-8")
    (out / "mcp_config.json").write_text(dump(MCP), encoding="utf-8")
    shutil.copy2(src / "tools" / "antigravity_header.sh", out / "hooks" / "antigravity_header.sh")
    shutil.copy2(src / "tools" / "antigravity_tool_hook.sh", out / "hooks" / "antigravity_tool_hook.sh")
    (out / "README.md").write_text("\n".join([
        f"<!-- strata-kit adapter | core_revision: {core_rev} | harness: antigravity -->", "# strata-kit for Antigravity (agy)", "",
        "Install: `agy plugin install <this folder>` · check: `agy plugin validate <this folder>`.", "",
        "Skills, role agents and the engine are the same as in the Claude Code plugin. At session start "
        "`hooks/antigravity_header.sh` runs the kit's header in the workspace and hands it to the session as a system message. "
        "The `knowledge-base` MCP server goes through `hooks/run.sh mcp` and needs `STRATA_VAULT`. Python: `STRATA_PYTHON`, else "
        "the kit's own environment under `~/.strata/runtime/<id>` (see `hooks/run.sh`). There is no PreCompact hook: Antigravity "
        "has no such event.", ""]), encoding="utf-8")
    return c


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--allow-dirty", action="store_true", help="generate from a dirty working tree (stamped +dirty; local trials only)")
    ap.add_argument("--out", default=str(KIT / "dist" / "antigravity" / "strata-kit")); a = ap.parse_args()
    out = Path(a.out); core_rev = stamp_revision(a.allow_dirty)
    c = generate_antigravity(KIT, out, core_rev, plugin_version())
    print(f"antigravity plugin written to {out}: {c['skills']} skills, {c['agents']} agents, {c['engine_files']} engine files, "
          f"{tree_size(out) / 1e6:.1f} MB, core {core_rev}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
