"""Order claims (MB-strata-kit-2026-009): before work on an order starts, the order file records which machine and
session holds it, and that one file is pushed at once — another machine pulls it at session start and stops.

  python3 -m kb order claim <order-id|dir|_order.yaml> [--project P] [--session S] [--machine M] [--force] [--no-sync]
  python3 -m kb order release <ref> [--project P] [--session S] [--machine M] [--force] [--keep-status] [--no-sync]
  python3 -m kb order show <ref> [--project P]   the holder ({machine, session, at}), or "not claimed: <path> (status …)"
  python3 -m kb order board [--project P]        the project's open orders: status, tasks over, last written, holder, next task

An order id (2026.12.11-01) is unique inside one project only. It is looked up in --project, else in the project of the
working directory (.strata/profile.yaml `project`). An id that is not in that project is "not found", with the other
projects that have it named — it is never taken from another project. With no project known, an id that exactly one
project has is taken; one that several have is refused (exit 2) with the candidates listed.

claim: free order or the same holder → claimed (status in-progress, claimed_by {machine, session, at, status_before});
another holder → held (exit 3, nothing written) unless --force, which keeps the old holder under claimed_by.previous; a
closed order → exit 4. release removes claimed_by and puts the status back to what it was before the claim
(status_before), unless the status was changed since or --keep-status is given (work started: the order stays
in-progress). Machine defaults to STRATA_ENV, session to the newest .strata/local/active/*.yaml stem in the working
directory. Without --no-sync the vault is pulled first and only the
order file is committed and pushed (kb/legacy/vault_git.sh commit-push).
"""
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import yaml

CLOSED = ("closed", "done", "cancelled", "withdrawn")
ID_RE = re.compile(r"^(\d{4}\.\d{2}\.\d{2})-(\d{2})$")


def candidates(vault: Path, ref: str) -> list[Path]:
    """Every order file in the vault that carries this id, over all projects."""
    m = ID_RE.match(ref)
    return sorted(vault.glob(f"projects/*/tasks/{m.group(1)}/{m.group(2)}-*/_order.yaml")) if m else []


def _project_of(vault: Path, path: Path) -> str:
    return path.relative_to(vault).parts[1]


def find(vault: Path, ref: str, project: str | None = None) -> Path | None:
    """The order file for a path, a folder, or an id. An id is unique inside one project only: with `project` it is
    looked up there and nowhere else; without it, it is taken only when exactly one project has it."""
    p = Path(ref).expanduser()
    if p.is_dir() and (p / "_order.yaml").is_file():
        return p / "_order.yaml"
    if p.is_file():
        return p
    hits = candidates(vault, ref)
    if project:
        hits = [h for h in hits if _project_of(vault, h) == project]
    return hits[0] if len(hits) == 1 else None


def last_written(path: Path) -> str:
    """The day (YYYY-MM-DD) an order file was last written: today when git shows it changed and not committed, else
    the day of its last commit, else (no git) the day of its modification time."""
    folder = str(path.parent)
    try:
        dirty = subprocess.run(["git", "-C", folder, "status", "--porcelain", "--", path.name], capture_output=True, text=True, timeout=20)
        if dirty.returncode == 0:
            if dirty.stdout.strip():
                return datetime.now().strftime("%Y-%m-%d")
            day = subprocess.run(["git", "-C", folder, "log", "-1", "--format=%cs", "--", path.name], capture_output=True, text=True, timeout=20).stdout.strip()
            if day:
                return day
    except Exception:
        pass
    return datetime.fromtimestamp(path.stat().st_mtime).strftime("%Y-%m-%d")


def not_written_since(vault: Path, project: str | None, refs, since: str) -> list[str]:
    """One warning per order a handoff names whose file was not written on or after `since` (YYYY-MM-DD): the
    session worked under the order and left nothing in it (DEC-2026-12-12-04). An order that cannot be found is
    reported too; nothing is an error."""
    out = []
    for ref in refs or []:
        ref = str(ref).strip().strip("[]").split("|")[0].strip()   # an id, or a wikilink to the order file
        if not ref:
            continue
        linked = [c for c in (vault / ref, vault / f"{ref}.yaml") if c.is_file()]
        f = linked[0] if linked else find(vault, ref, project)
        if f is None:
            out.append(f"오더 {ref}: 이 프로젝트의 vault 에서 찾지 못함 — orders 칸의 id 를 확인한다")
            continue
        day = last_written(f)
        if day < since:
            out.append(f"오더 {ref}: 이 세션({since}) 동안 쓰이지 않았다(마지막 {day}) — 끝난 태스크의 상태·커밋·달라진 점을 "
                       "오더에 적는다 (strata.build-task 5단계)")
    return out


NOT_OPEN = CLOSED + ("completed", "superseded")
TASK_OVER = ("done", "completed", "closed", "cancelled", "skipped", "superseded", "dropped")
STALE_DAYS = 7


def _word(v) -> str:
    """The first word of a status value: 'done — 2026-12-12 quilt 111ddedd' → 'done'."""
    m = re.match(r"[A-Za-z][A-Za-z_-]*", str(v or "").strip().strip('"'))
    return m.group(0).lower().replace("_", "-").rstrip("-") if m else "?"


def _tasks(path: Path, o: dict) -> list[tuple[str, str, str]]:
    """(id, status word, title) per task: the order's own list, else the task files beside it."""
    files = {}
    for f in sorted(path.parent.glob("task-*.yaml")):
        try:
            t = yaml.safe_load(f.read_text(encoding="utf-8")) or {}
        except Exception:
            continue
        t = t.get("task", t) if isinstance(t, dict) else {}
        done = (t.get("completion") or {}).get("status") if isinstance(t.get("completion"), dict) else None
        files[f.stem] = (_word(done or t.get("status")), str(t.get("title") or ""))
    rows = [t for t in (o.get("checklist") or o.get("tasks") or []) if isinstance(t, dict)]
    if not rows:
        return [(i, s, t) for i, (s, t) in files.items()]
    out = []
    for t in rows:   # the order's own line first; a line with no status takes the task file's
        i = str(t.get("id") or "?")
        s = _word(t.get("status")) if t.get("status") else files.get(i, ("?", ""))[0]
        out.append((i, s, str(t.get("title") or t.get("what") or files.get(i, ("", ""))[1])))
    return out


def board(vault: Path, project: str, today: str | None = None) -> list[dict]:
    """The open orders of a project, most recently written first: id, status, holder, the next task that is not over,
    how many tasks are over, the day the file was last written and whether that is STALE_DAYS or more ago
    (DEC-2026-12-12-05). Read from the order files only — nothing is kept beside them."""
    today = today or datetime.now().strftime("%Y-%m-%d")
    rows = []
    for f in vault.glob(f"projects/{project}/tasks/*/*/_order.yaml"):
        try:
            o = (yaml.safe_load(f.read_text(encoding="utf-8")) or {}).get("order") or {}
        except Exception:
            continue
        if not isinstance(o, dict) or _word(o.get("status")) in NOT_OPEN:
            continue
        tasks = _tasks(f, o)
        known = any(s != "?" for _i, s, _t in tasks)   # no task carries a status: the next one cannot be told from the file
        nxt = next(((i, t) for i, s, t in tasks if s not in TASK_OVER), None) if known else None
        rows.append({"known": known, "id": str(o.get("id") or f.parent.name), "title": str(o.get("title") or ""), "status": _word(o.get("status")),
                     "holder": (_holder(o) or {}).get("machine"), "next": nxt, "over": sum(1 for _i, s, _t in tasks if s in TASK_OVER),
                     "tasks": len(tasks), "path": f, "mtime": f.stat().st_mtime})
    rows.sort(key=lambda r: -r["mtime"])
    for r in rows:
        r["written"] = datetime.fromtimestamp(r["mtime"]).strftime("%Y-%m-%d")
        r["stale"] = (datetime.strptime(today, "%Y-%m-%d") - datetime.strptime(r["written"], "%Y-%m-%d")).days >= STALE_DAYS
    return rows


def board_line(vault: Path, project: str, shown: int = 3) -> str | None:
    """One header line from the board, and what to say about an order in the first reply. None when the project has
    no order at all (a project that never used orders is not asked to)."""
    if not any(vault.glob(f"projects/{project}/tasks/*/*/_order.yaml")):
        return None
    rows = board(vault, project)
    # DEC-2026-12-12-05, short form (user 2026-12-13): id, status and progress only; the task titles live in `kb order board`
    ask = "say in the first reply which order multi-task work goes under, or none and why — the person decides"
    if not rows:
        return "orders: none open — " + ask
    def one(r):
        prog = (f" {r['over']}/{r['tasks']}" if r["tasks"] else " no tasks") if r["known"] else " no task status"
        return (f"{r['id']} {r['status']}{prog}" + (" [held]" if r["holder"] else "")
                + (f" [idle since {r['written']}]" if r["stale"] else ""))
    stale = sum(1 for r in rows if r["stale"])
    head = f"orders: {len(rows)} open" + (f", {stale} idle {STALE_DAYS}+ days" if stale else "")
    more = f" · +{len(rows) - shown} more" if len(rows) > shown else ""
    return head + " · " + " · ".join(one(r) for r in rows[:shown]) + more + " (`kb order board`) — " + ask


RUNNING = "running"


def running_order(vault: Path, project: str, create: bool = False, today: str | None = None) -> Path | None:
    """The run's own order: the newest open order of the project whose form is `running` — tasks are added to it as they
    come, by sessions with nobody there (DEC-2026-12-13-01). With create, one is opened when none is."""
    hits = []
    for f in vault.glob(f"projects/{project}/tasks/*/*/_order.yaml"):
        try:
            o = (yaml.safe_load(f.read_text(encoding="utf-8")) or {}).get("order") or {}
        except Exception:
            continue
        if isinstance(o, dict) and o.get("form") == RUNNING and _word(o.get("status")) not in NOT_OPEN:
            hits.append(f)
    if hits:
        return sorted(hits)[-1]
    if not create:
        return None
    day = (today or datetime.now().strftime("%Y-%m-%d")).replace("-", ".")
    folder = vault / "projects" / project / "tasks" / day
    n = len(list(folder.glob("*/_order.yaml"))) + 1 if folder.is_dir() else 1
    f = folder / f"{n:02d}-run" / "_order.yaml"
    f.parent.mkdir(parents=True, exist_ok=True)
    _write_order(f, {"id": f"{day}-{n:02d}", "title": "running order — tasks are added as they come", "form": RUNNING,
                     "status": "in-progress", "checklist": []})
    return f


def _write_order(path: Path, o: dict) -> None:
    path.write_text("# order — written by `kb order task-add` / `task-done`; do not edit the task lines by hand\n"
                    + yaml.safe_dump({"order": o}, allow_unicode=True, sort_keys=False, width=10_000), encoding="utf-8")


def task_add(vault: Path, project: str, title: str, plan: str | None = None, now: str | None = None) -> tuple[Path, str]:
    """Add a task to the running order (opened when there is none): its title, the plan line, when it was opened."""
    f = running_order(vault, project, create=True, today=(now or "")[:10] or None)
    o = (yaml.safe_load(f.read_text(encoding="utf-8")) or {}).get("order") or {}
    rows = o.setdefault("checklist", [])
    tid = f"task-{len(rows) + 1:02d}"
    row = {"id": tid, "status": "in-progress", "title": " ".join(title.split())}
    if plan:
        row["plan"] = " ".join(plan.split())
    row["opened"] = now or datetime.now().strftime("%Y-%m-%dT%H:%M")
    rows.append(row)
    _write_order(f, o)
    return f, tid


def task_done(vault: Path, project: str, tid: str, commit: str, differed: str, now: str | None = None) -> Path | None:
    """Close a task of the running order: 'done — <day> <commit>. differed: <text>'. None when there is no such task."""
    f = running_order(vault, project)
    if f is None:
        return None
    o = (yaml.safe_load(f.read_text(encoding="utf-8")) or {}).get("order") or {}
    for row in o.get("checklist") or []:
        if str(row.get("id")) == tid:
            day = (now or datetime.now().strftime("%Y-%m-%dT%H:%M"))[:10]
            row["status"] = f"done — {day} {commit.strip() or 'none'}. differed: {' '.join(differed.split()) or 'nothing'}"
            _write_order(f, o)
            return f
    return None


def _plan_line(cwd: Path | None = None) -> str | None:
    """Line 1 of the plan file of the project above the working directory, when it is there."""
    d = (cwd or Path.cwd()).resolve()
    for folder in (d, *d.parents):
        if (folder / ".strata" / "profile.yaml").is_file():
            f = folder / ".strata" / "local" / "plan.md"
            lines = f.read_text(encoding="utf-8").splitlines() if f.is_file() else []
            return lines[0].strip() if lines and lines[0].strip() else None
    return None


def current_project(cwd: Path | None = None) -> str | None:
    """The project of the working directory: `project` in the nearest .strata/profile.yaml, or None."""
    d = (cwd or Path.cwd()).resolve()
    for folder in (d, *d.parents):
        f = folder / ".strata" / "profile.yaml"
        if f.is_file():
            try:
                v = (yaml.safe_load(f.read_text(encoding="utf-8")) or {}).get("project")
            except Exception:
                return None
            return str(v) if v else None
    return None


def _flow(v: dict) -> str:
    return yaml.safe_dump(v, default_flow_style=True, allow_unicode=True, sort_keys=False, width=10_000).strip()


def _set(text: str, key: str, value: str | None) -> str:
    """Replace, insert (after the order's status line) or remove (value None) a one-line field of the order block."""
    line = re.compile(rf"^  {key}:.*\n", re.M)
    if value is None:
        return line.sub("", text, count=1)
    new = f"  {key}: {value}\n"
    if line.search(text):
        return line.sub(lambda _m: new, text, count=1)
    status = re.compile(r"^  status:.*\n", re.M).search(text)
    at = status.end() if status else text.index("\n", text.index("order:")) + 1
    return text[:at] + new + text[at:]


def _holder(o: dict) -> dict | None:
    h = o.get("claimed_by")
    return h if isinstance(h, dict) else None


def claim(path: Path, machine: str, session: str, now: str | None = None, force: bool = False) -> dict:
    text = path.read_text(encoding="utf-8")
    o = (yaml.safe_load(text) or {}).get("order", {})
    if str(o.get("status", "")).lower() in CLOSED:
        return {"result": "closed", "status": o.get("status")}
    holder = _holder(o)
    same = holder and (holder.get("machine"), holder.get("session")) == (machine, session)
    if holder and not same and not force:
        return {"result": "held", "holder": holder}
    new = {"machine": machine, "session": session, "at": now or datetime.now().strftime("%Y-%m-%dT%H:%M")}
    # what release puts back: the status this claim replaces — or, when the order was already held, the one the
    # first claim replaced
    before = holder.get("status_before") if holder else o.get("status")
    if before and str(before) != "in-progress":
        new["status_before"] = str(before)
    if holder and not same:
        new["previous"] = {k: v for k, v in holder.items() if k not in ("previous", "status_before")}
    text = _set(text, "status", '"in-progress"')
    text = _set(text, "claimed_by", _flow(new))
    path.write_text(text, encoding="utf-8")
    return {"result": "claimed", "claimed_by": new}


def release(path: Path, machine: str, session: str, force: bool = False, keep_status: bool = False) -> dict:
    text = path.read_text(encoding="utf-8")
    o = (yaml.safe_load(text) or {}).get("order", {})
    holder = _holder(o)
    if not holder:
        return {"result": "free"}
    if (holder.get("machine"), holder.get("session")) != (machine, session) and not force:
        return {"result": "held", "holder": holder}
    text = _set(text, "claimed_by", None)
    r = {"result": "released", "status": o.get("status")}
    before = holder.get("status_before")
    # put back only what the claim itself set: a status someone changed since (done, blocked, …) is the order's
    if before and not keep_status and str(o.get("status")) == "in-progress":
        text = _set(text, "status", f'"{before}"')
        r["status"] = before
    path.write_text(text, encoding="utf-8")
    return r


def _default_session() -> str:
    active = sorted(Path(".strata/local/active").glob("*.yaml"), key=lambda p: p.stat().st_mtime)
    return active[-1].stem if active else "unknown"


def _vault() -> Path:
    from kb import vault_root
    v = vault_root()   # no silent default (MB-strata-kit-2026-048)
    if v is None:
        raise SystemExit("STRATA_VAULT is not set — orders live in the vault; set it to the vault path")
    return v


def _vault_git(*args: str) -> None:
    script = Path(__file__).resolve().parent / "legacy" / "vault_git.sh"
    subprocess.run(["sh", str(script), *args])


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="kb order", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("action", choices=["claim", "release", "show", "board", "task-add", "task-done"])
    ap.add_argument("--commit", default="", help="task-done: the commit that holds the work, or none")
    ap.add_argument("--differed", default="", help="task-done: what turned out different from the plan line, or nothing")
    ap.add_argument("ref", nargs="?", default="")
    ap.add_argument("--session", default=None)
    ap.add_argument("--machine", default=os.environ.get("STRATA_ENV", "unknown"))
    ap.add_argument("--project", default=None, help="the project the order id belongs to (default: the working directory's .strata/profile.yaml)")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--keep-status", action="store_true", help="release: leave the status as it is (work has started)")
    ap.add_argument("--no-sync", action="store_true")
    a = ap.parse_args(argv)
    vault = _vault()
    sync = not a.no_sync and a.action not in ("show", "board", "task-add", "task-done")   # a run writes its order where it is; the handoff channel publishes
    if sync:
        _vault_git("pull")
    project = a.project or current_project()
    if a.action in ("task-add", "task-done"):
        if not project:
            print(f"kb order {a.action}: no project here (.strata/profile.yaml) — pass --project", file=sys.stderr)
            return 2
        if not a.ref.strip():
            print(f"kb order {a.action}: give the task " + ("in one line" if a.action == "task-add" else "id"), file=sys.stderr)
            return 2
        if a.action == "task-add":
            f, tid = task_add(vault, project, a.ref, _plan_line())
            print(f"{tid} added to {f} — close it with: kb order task-done {tid} --commit <hash|none> --differed \"<…|nothing>\"")
            return 0
        f = task_done(vault, project, a.ref.strip(), a.commit, a.differed)
        if f is None:
            print(f"kb order task-done: no task {a.ref} in this project's running order", file=sys.stderr)
            return 2
        print(f"{a.ref} closed in {f}")
        return 0
    if a.action == "board":
        if not project:
            print("kb order board: no project here — pass --project", file=sys.stderr)
            return 2
        for r in board(vault, project):
            nxt = f"next {r['next'][0]} {r['next'][1]}" if r["next"] else ("no task left" if r["known"] else "tasks carry no status")
            print(f"{r['id']}  {r['status']}  {r['over']}/{r['tasks']}  written {r['written']}{' (stale)' if r['stale'] else ''}"
                  f"{'  held by ' + r['holder'] if r['holder'] else ''}  {nxt}  — {r['title']}")
        return 0
    path = find(vault, a.ref, project)
    if not path:
        others = sorted({_project_of(vault, h) for h in candidates(vault, a.ref)} - {project})
        if project and others:
            print(f"order not found in project {project}: {a.ref} — the id exists in {', '.join(others)}; "
                  f"an id belongs to one project, so pass --project or the order's path if that is the one you mean", file=sys.stderr)
        elif len(others) > 1:
            print(f"order id {a.ref} is in several projects ({', '.join(others)}) and no project is known here — pass --project or the order's path", file=sys.stderr)
        else:
            print(f"order not found: {a.ref}", file=sys.stderr)
        return 2
    if a.action == "show":
        o = (yaml.safe_load(path.read_text(encoding="utf-8")) or {}).get("order", {})
        holder = _holder(o)
        print(_flow(holder) if holder else f"not claimed: {path} (status {o.get('status') or '?'})")
        return 0
    session = a.session or _default_session()
    r = (claim(path, a.machine, session, force=a.force) if a.action == "claim"
         else release(path, a.machine, session, force=a.force, keep_status=a.keep_status))
    print(f"{r['result']}: {path}" + (f" — held by {_flow(r['holder'])}" if r.get("holder") else "")
          + (f" (status {r['status']})" if r["result"] == "released" and r.get("status") else ""))
    if r["result"] in ("claimed", "released") and sync:
        rel = path.relative_to(vault) if path.is_relative_to(vault) else path
        _vault_git("commit-push", f"order {a.ref} {a.action}: {a.machine}/{session}", str(rel))
    return {"claimed": 0, "released": 0, "free": 0, "held": 3, "closed": 4}[r["result"]]


if __name__ == "__main__":
    raise SystemExit(main())
