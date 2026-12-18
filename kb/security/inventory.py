"""Inventory (spec AC1, Tech Spec G1): one file per project and environment at projects/<p>/security/inventory/<env>.yaml,
built from the targets in $STRATA_VAULT/security/registry.yaml. Without --write the generated list is compared with the
file and the difference (added · removed · version changed) is printed — exit 0 when nothing differs, 1 when something
does; with --write the file is written and the same difference printed. Manual targets are only checked.

Each --write that changes a list appends one JSON line per package that came in, went out or changed version to
projects/<p>/security/inventory/history/<env>.jsonl (order 2026.12.18-01 task-02): {time, change (added · removed ·
changed), name, ecosystem, from_version, to_version, commit, baseline}. The file is only appended to; nothing is
appended when nothing changed. A first write (no list before) records every item as added with baseline true.

A target `repo remove` marked retired is skipped (one line, exit 0 for it): its list and history are not written.

  python3 -m kb security inventory --project P --env E [--write]
  python3 -m kb security inventory --all [--write]
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import date, datetime, timezone
from pathlib import Path

import yaml

from kb.security import sbom
from kb.security.generators import SIX, compose, lockfile, manual, snapshot


def registry_path(vault: Path) -> Path:
    return vault / "security" / "registry.yaml"


def sources_path(vault: Path) -> Path:
    return vault / "security" / "sources.yaml"


def inventory_path(vault: Path, project: str, environment: str) -> Path:
    return vault / "projects" / project / "security" / "inventory" / f"{environment}.yaml"


def history_path(vault: Path, project: str, environment: str) -> Path:
    return inventory_path(vault, project, environment).parent / "history" / f"{environment}.jsonl"


def load_registry(vault: Path) -> dict:
    p = registry_path(vault)
    if not p.is_file():
        raise FileNotFoundError(f"등록 파일 없음: {p}")
    return yaml.safe_load(p.read_text(encoding="utf-8")) or {}


def manual_links(vault: Path) -> dict[str, str]:
    p = sources_path(vault)
    if not p.is_file():
        return {}
    doc = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
    return {str(l["target_ref"]): str(l["notice"]) for l in (doc.get("manual_links") or []) if l.get("target_ref") and l.get("notice")}


def resolve(src: str, vault: Path) -> Path:
    s = str(src).replace("{workspace}", str(vault.parent)).replace("{vault}", str(vault))
    p = Path(s).expanduser()
    return p if p.is_absolute() else vault / p


def key(i: dict) -> str:
    """Identifier without its version (purl up to the last @), else device/name."""
    ident = str(i.get("identifier") or "none")
    if ident != "none" and "@" in ident[1:]:
        return ident.rsplit("@", 1)[0]
    return f"{i.get('device', '')}/{i.get('name')}"


def changes(old: list[dict], new: list[dict]) -> list[tuple[str, dict | None, dict | None]]:
    """[(change, old_item, new_item)] with change added · removed · changed, keyed by identifier-without-version (or
    device/name). A key that appears more than once on either side (the same package at two versions in one lockfile)
    is compared by its full identifier instead, so it shows as added/removed, never as a false version change."""
    from collections import Counter
    co, cn = Counter(key(i) for i in old), Counter(key(i) for i in new)
    multi = {k for k, c in (co + cn).items() if co[k] > 1 or cn[k] > 1}

    def k2(i):
        k = key(i)
        return (k + "@" + str(i.get("version"))) if k in multi else k
    o = {k2(i): i for i in old}
    n = {k2(i): i for i in new}
    return ([("added", None, n[k]) for k in n if k not in o]
            + [("removed", o[k], None) for k in o if k not in n]
            + [("changed", o[k], n[k]) for k in n if k in o and str(o[k].get("version")) != str(n[k].get("version"))])


def diff(old: list[dict], new: list[dict]) -> dict:
    """added · removed · changed [(name, old_version, new_version)], as `changes` finds them."""
    c = changes(old, new)
    return {"added": [b for ch, a, b in c if ch == "added"], "removed": [a for ch, a, b in c if ch == "removed"],
            "changed": [(b["name"], str(a.get("version")), str(b.get("version"))) for ch, a, b in c if ch == "changed"]}


def ecosystem_of(item: dict, declared=None) -> str | None:
    """The item's ecosystem, else the purl type of its identifier, else the registry's ecosystem when it is one name."""
    if item.get("ecosystem") and item["ecosystem"] != "unknown":
        return str(item["ecosystem"])
    ident = str(item.get("identifier") or "")
    if ident.startswith("pkg:") and "/" in ident:
        return ident[4:].split("/", 1)[0]
    return declared if isinstance(declared, str) else None


def history_lines(old: list[dict], new: list[dict], at: str, commit: str | None, declared=None,
                  baseline: bool = False) -> list[dict]:
    """One history line per change between two lists (see the module docstring)."""
    def version(i):
        return None if i is None or i.get("version") is None else str(i.get("version"))
    return [{"time": at, "change": ch, "name": (b or a)["name"], "ecosystem": ecosystem_of(b or a, declared),
             "from_version": version(a), "to_version": version(b), "commit": commit, "baseline": baseline}
            for ch, a, b in changes(old, new)]


def append_history(path: Path, lines: list[dict]) -> None:
    """Append only — the file is never rewritten, a line never removed."""
    if not lines:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        f.write("".join(json.dumps(l, ensure_ascii=False) + "\n" for l in lines))


def render_diff(label: str, d: dict) -> list[str]:
    if not (d["added"] or d["removed"] or d["changed"]):
        return [f"{label}: 차이 없음"]
    lines = [f"{label}: +{len(d['added'])} -{len(d['removed'])} ~{len(d['changed'])}"]
    lines += [f"  + {i['name']}@{i.get('version')}" for i in d["added"]]
    lines += [f"  - {i['name']}@{i.get('version')}" for i in d["removed"]]
    lines += [f"  ~ {n} {a} → {b}" for n, a, b in d["changed"]]
    return lines


def snapshot_path(target: dict, vault: Path) -> Path:
    """Where the Quilt hub writes this target's snapshot: sources[0] when the registry names one, else the contract's
    place beside the inventory (projects/<p>/security/inventory/<env>.snapshot.json)."""
    if target.get("sources"):
        return resolve(target["sources"][0], vault)
    return inventory_path(vault, target["project"], target["environment"]).with_suffix(".snapshot.json")


def source_paths(target: dict, vault: Path) -> list[Path]:
    if target.get("kind") == "snapshot":
        return [snapshot_path(target, vault)]
    if target.get("kind") == "sbom" and not target.get("sources"):   # a target the core makes itself (sbom make)
        return [sbom.result_path(vault, target["project"], target["environment"])]
    return [resolve(s, vault) for s in (target.get("sources") or [])]


def generate(target: dict, vault: Path, links: dict[str, str]) -> list[dict]:
    kind, env, project = target.get("kind"), target["environment"], target["project"]
    if kind == "snapshot":
        sp = snapshot_path(target, vault)
        if not sp.is_file():
            raise FileNotFoundError(f"{project}/{env}: 스냅샷 파일 없음 — {sp} (Quilt 허브가 쓴다)")
        return snapshot.generate(sp, env, project, manual_links=links, internal_prefixes=target.get("internal_image_prefixes"))
    paths = source_paths(target, vault)
    missing = [str(p) for p in paths if not p.is_file()]
    if missing:
        made = kind == "sbom" and not target.get("sources")
        raise FileNotFoundError(f"{project}/{env}: 원본 파일 없음 — {', '.join(missing)}"
                                + (" (만든 SBOM 이 아직 없다: python3 -m kb security sbom make)" if made else ""))
    if kind in ("lockfile", "sbom"):
        return lockfile.generate(paths, target.get("ecosystem"), env, internal_groups=target.get("internal_group_prefixes"))
    if kind == "compose":
        pk = resolve(target["packages"], vault) if target.get("packages") else None
        if pk and not pk.is_file():
            raise FileNotFoundError(f"{project}/{env}: 패키지 목록 없음 — {pk}")
        return compose.generate(paths, env, project, os_spec=target.get("os"), manual_links=links,
                                internal_prefixes=target.get("internal_image_prefixes"), packages=pk)
    raise ValueError(f"{project}/{env}: 모르는 kind {kind!r}")


def read_items(path: Path) -> list[dict]:
    if not path.is_file():
        return []
    doc = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    return list(doc.get("items") or [])


BASIS_FIRST, BASIS_CHANGED, BASIS_UNKNOWN = "first-seen", "changed", "unknown"


def stamp(old: list[dict], new: list[dict], committed_at: str | None) -> list[dict]:
    """Give every item of an SBOM list its updated_at and updated_basis, from the list before it and the commit time of
    the SBOM now — no package registry is asked.

    The same key (see `key`) at the same version in the old list, with a time there: that time and basis stay. Else,
    when the old list has times: the commit time and "changed" (a new item or another version) — or "first-seen" for an
    item that was there at this version without a time. When the old list is missing or none of its items has a time
    (the first SBOM, a list that came from lockfiles): the commit time and "first-seen" for all. Looking at key and
    version together is what `diff` does for a key held at two versions.

    Without a commit time (a file another tool made) no time is made up: an item that cannot keep an old time gets no
    updated_at and the basis "unknown"."""
    def kv(i):
        return key(i), str(i.get("version"))
    timed = {}
    for i in old:
        if i.get("updated_at"):
            timed.setdefault(kv(i), i)
    there = {kv(i) for i in old}
    out = []
    for i in new:
        i = {k: v for k, v in i.items() if k not in ("updated_at", "updated_basis")}
        prev = timed.get(kv(i))
        if prev:
            i["updated_at"], i["updated_basis"] = prev["updated_at"], prev.get("updated_basis") or BASIS_FIRST
        elif not committed_at:
            i["updated_basis"] = BASIS_UNKNOWN
        else:
            i["updated_at"] = committed_at
            i["updated_basis"] = BASIS_CHANGED if timed and kv(i) not in there else BASIS_FIRST
        out.append(i)
    return out


def write_inventory(path: Path, project: str, env: str, items: list[dict], source_ref: list[str], today: date,
                    sbom_head: dict | None = None) -> None:
    """`sbom_head` (lists of kind sbom only) is written as the head's `sbom:`; without it the file is as it always was."""
    path.parent.mkdir(parents=True, exist_ok=True)
    blind = sum(1 for i in items if i.get("blind_candidate"))
    doc = {"project": project, "environment": env, "origin": "generated", "generated_at": today.isoformat(),
           "source_ref": source_ref}
    if sbom_head is not None:
        doc["sbom"] = sbom_head
    doc.update({"counts": {"items": len(items), "blind_candidates": blind}, "items": items})
    path.write_text("# 대상 목록 — 생성본. 손으로 고치지 않는다: python3 -m kb security inventory --write (DEC-2026-11-03-05)\n"
                    + yaml.safe_dump(doc, allow_unicode=True, sort_keys=False, width=200), encoding="utf-8")


def run_target(target: dict, vault: Path, links: dict[str, str], write: bool, today: date) -> tuple[list[str], bool]:
    """Returns (lines, differs_or_problem)."""
    project, env = target["project"], target["environment"]
    label = f"{project}/{env}"
    if sbom.retired_of(target):   # retired by `repo remove`: not refreshed, its list and history stay as they are
        return [f"{label}: 건너뜀 — 해제됨 {sbom.retired_of(target)}: {target.get('retired_reason') or ''}".rstrip()], False
    if target.get("status") in ("pending", "manual-input") and not target.get("sources") and target.get("kind") != "snapshot":
        return [f"{label}: 건너뜀 — {target.get('status')}: {target.get('note', '')}".rstrip()], False
    if target.get("kind") == "manual":
        src = resolve(target["sources"][0], vault)
        if not src.is_file():
            return [f"{label}: 손으로 적은 파일 없음 — {src.relative_to(vault) if src.is_relative_to(vault) else src}"], True
        items, problems = manual.load(src, env)
        lines = [f"{label}: 손 목록 {len(items)}항목, 빠진 값 {len(problems)}건"] + [f"  ! {p}" for p in problems]
        return lines, bool(problems)
    items = generate(target, vault, links)
    path = inventory_path(vault, project, env)
    before = read_items(path)
    d = diff(before, items)
    lines = render_diff(label, d)
    if target.get("kind") == "snapshot" and target.get("os"):
        lines.append("  · 등록부의 os 칸은 쓰이지 않는다 — 종류 snapshot 은 스냅샷의 os 를 쓴다")
    differs = bool(d["added"] or d["removed"] or d["changed"])
    if write:
        paths = source_paths(target, vault)
        refs = [str(p.relative_to(vault.parent)) if p.is_relative_to(vault.parent) else str(p) for p in paths]
        head = None
        if target.get("kind") == "sbom":   # where the SBOM comes from, and since when each item is at its version
            head = sbom.head(vault, target, paths)
            items = stamp(before, items, head["committed_at"])
        first = not path.is_file()
        write_inventory(path, project, env, items, refs, today, sbom_head=head)
        at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        append_history(history_path(vault, project, env),
                       history_lines(before, items, at, (head or {}).get("commit"), target.get("ecosystem"), baseline=first))
        lines.append(f"  → {path.relative_to(vault)} ({len(items)}항목, 눈이 없는 대상 후보 {sum(1 for i in items if i.get('blind_candidate'))})")
    return lines, differs


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="python3 -m kb security", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    inv = sub.add_parser("inventory")
    inv.add_argument("--project")
    inv.add_argument("--env")
    inv.add_argument("--all", action="store_true")
    inv.add_argument("--write", action="store_true")
    inv.add_argument("--today", type=date.fromisoformat, default=None, help=argparse.SUPPRESS)
    a = ap.parse_args(argv)
    from kb import vault_root
    vault = vault_root()
    if not vault:
        print("STRATA_VAULT 없음", file=sys.stderr)
        return 2
    today = a.today or date.today()
    try:
        reg = load_registry(vault)
    except FileNotFoundError as e:
        print(e, file=sys.stderr)
        return 2
    targets = reg.get("targets") or []
    if not a.all:
        if not (a.project and a.env):
            print("--project 와 --env 를 함께 주거나 --all", file=sys.stderr)
            return 2
        targets = [t for t in targets if t.get("project") == a.project and t.get("environment") == a.env]
        if not targets:
            print(f"등록에 없는 대상: {a.project}/{a.env} — {registry_path(vault).relative_to(vault)}", file=sys.stderr)
            return 2
    links = manual_links(vault)
    rc = 0
    for t in targets:
        try:
            lines, differs = run_target(t, vault, links, a.write, today)
        except (FileNotFoundError, ValueError) as e:
            lines, differs = [f"! {e}"], True
        print("\n".join(lines))
        rc = rc or (1 if differs else 0)
    return rc
