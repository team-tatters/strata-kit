#!/usr/bin/env python3
"""Install a profile's structure check into a project (DEC-2026-12-10-05).

A convention that is only written down gets broken; measured 2026-12-10, the runs with the check installed left no
violation. So installing the check is a step of setting a profile up. It is the person's choice — the step lists what
it would write and writes only with --apply — and the default way is that the project's own test run carries the check.

  python3 tools/install_checks.py <project> [--profile <id>] [--choice <name>] [--set KEY=VALUE]… [--apply]

A profile describes its checks in profiles/<id>/enforcement/install.yaml:

  checks:
    default: <choice>
    choices:
      <choice>:
        title: one line on what this check is
        needs: {KEY: what the value is}            # values the person gives with --set
        defaults: {KEY: value}                     # values --set may change
        files: [{from: <template in this folder>, to: <path in the project, may use {{KEY}}>}]
        manual: [a step the person does by hand]   # e.g. a dependency to add to the build file
        run: the command that runs the check

{{KEY}} is replaced in the target path and in the file text; {{KEY_PATH}} is the value with dots turned into slashes.
A file that already exists with other content is never overwritten: it is reported and left.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import yaml

KIT = Path(__file__).resolve().parents[1]
PLACEHOLDER = re.compile(r"\{\{([A-Z][A-Z0-9_]*)\}\}")


def manifest(kit: Path, profile: str) -> dict:
    f = kit / "profiles" / profile / "enforcement" / "install.yaml"
    return (yaml.safe_load(f.read_text(encoding="utf-8")) or {}).get("checks") or {} if f.is_file() else {}


def project_profile(project: Path) -> str | None:
    f = project / ".strata" / "profile.yaml"
    return (yaml.safe_load(f.read_text(encoding="utf-8")) or {}).get("kit_profile") if f.is_file() else None


def fill(text: str, values: dict) -> str:
    def one(m):
        k = m.group(1)
        if k in values: return values[k]
        if k.endswith("_PATH") and k[:-5] in values: return values[k[:-5]].replace(".", "/")
        return m.group(0)
    return PLACEHOLDER.sub(one, text)


def plan(kit: Path, profile: str, choice: str | None, values: dict) -> dict:
    """What installing would do: {choice, title, files: [(source, target, text)], manual, run, problems}."""
    m = manifest(kit, profile)
    if not m: return {"problems": [f"profile {profile} describes no check to install (profiles/{profile}/enforcement/install.yaml)"]}
    choices = m.get("choices") or {}
    name = choice or m.get("default")
    if name not in choices: return {"problems": [f"unknown choice {name!r}; one of {', '.join(choices)}"], "choices": {k: v.get("title") for k, v in choices.items()}}
    c = choices[name]; problems = []
    values = {**(c.get("defaults") or {}), **values}
    missing = [k for k in (c.get("needs") or {}) if k not in values]
    if missing: problems.append("values needed: " + "; ".join(f"--set {k}=<{c['needs'][k]}>" for k in missing))
    files = []
    src_dir = kit / "profiles" / profile / "enforcement"
    for f in c.get("files") or []:
        src = src_dir / f["from"]
        if not src.is_file(): problems.append(f"template missing in the kit: {f['from']}"); continue
        files.append((f["from"], fill(f["to"], values), fill(src.read_text(encoding="utf-8"), values)))
    if not missing:
        for _, target, text in files:
            left = sorted(set(PLACEHOLDER.findall(target + text)) - set(c.get("keeps") or []))
            if left: problems.append(f"{target}: placeholders left: {', '.join(left)}")
    return {"choice": name, "title": c.get("title"), "files": files, "manual": [fill(x, values) for x in c.get("manual") or []],
            "run": fill(c.get("run") or "", values), "problems": problems, "choices": {k: v.get("title") for k, v in choices.items()}}


def install(project: Path, p: dict, apply: bool) -> list[str]:
    out = []
    for _, target, text in p.get("files", []):
        dest = project / target
        if dest.is_file():
            same = dest.read_text(encoding="utf-8") == text
            out.append(f"{'same' if same else 'KEPT (exists with other content, not overwritten)'}: {target}"); continue
        if apply:
            dest.parent.mkdir(parents=True, exist_ok=True); dest.write_text(text, encoding="utf-8")
        out.append(f"{'wrote' if apply else 'would write'}: {target}")
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project"); ap.add_argument("--kit", default=str(KIT)); ap.add_argument("--profile")
    ap.add_argument("--choice"); ap.add_argument("--set", action="append", default=[], help="KEY=VALUE for a placeholder")
    ap.add_argument("--apply", action="store_true", help="write the files (default: list what would be written)")
    a = ap.parse_args(argv)
    project, kit = Path(a.project).resolve(), Path(a.kit).resolve()
    profile = a.profile or project_profile(project)
    if not profile:
        print("no profile: give --profile <id>, or set the project up first (strata.init-wizard)"); return 2
    bad = [x for x in a.set if "=" not in x]
    if bad:
        print(f"--set needs KEY=VALUE: {', '.join(bad)}"); return 2
    p = plan(kit, profile, a.choice, dict(x.split("=", 1) for x in a.set))
    if p.get("choices"):
        print(f"checks of profile {profile}: " + " · ".join(f"{k}{' (chosen)' if k == p.get('choice') else ''} — {t_}" for k, t_ in p["choices"].items()))
    for line in p.get("problems", []): print("PROBLEM:", line)
    if p.get("problems"): return 1
    for line in install(project, p, a.apply): print(line)
    for step in p["manual"]: print("by hand:", step)
    if p["run"]: print("run the check:", p["run"])
    if not a.apply: print("nothing written: add --apply")
    return 0


if __name__ == "__main__":
    sys.exit(main())
