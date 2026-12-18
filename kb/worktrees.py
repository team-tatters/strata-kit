"""kb worktree — propose, track and clean up git worktrees for parallel work (DEC-2026-12-17-01).

The card rec.workflow.worktree-only-with-consent: when two or more tasks can run in parallel the agent always proposes
worktrees, creates them only after the person accepts, tracks every one, and removes it once its pull request is merged.

  python3 -m kb worktree plan [--tasks N | --order <_order.yaml>] [--repo DIR] [--worker-mem-gb G] [--json]
        the number to propose: the smallest of the independent tasks, half the free disk over one worktree's size,
        free memory over one worker's memory, and 4 — with the numbers behind it. Fewer than 2: do not propose.
  python3 -m kb worktree track <path> --order ID --task ID [--pr REF] [--branch B]
        record a worktree that the person accepted (path, branch, repository, order, task, pull request)
  python3 -m kb worktree list [--repo DIR]
        tracked worktrees with their state, and worktrees git knows that nobody tracked
  python3 -m kb worktree cleanup [--repo DIR] [--dry-run]
        remove each tracked worktree whose pull request is MERGED and that holds no uncommitted change, with its
        local branch; report what was removed and what was kept and why. The record stays, marked removed_at.

The registry is ~/.strata/worktrees.yaml (STRATA_WORKTREES overrides it); it is per machine. gh is the GitHub CLI
(STRATA_GH overrides the command). One worker's memory defaults to 1.5 GB (worktree.worker_memory_gb in
~/.strata/config.yaml, or --worker-mem-gb).
"""
from __future__ import annotations

import argparse
import json
import os
import platform
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import yaml

CAP = 4                       # DEC-2026-12-17-01: the main session re-verifies every result; past four it is the bottleneck
WORKER_MEM_GB = 1.5           # one agent session plus its test runs — a starting value, unmeasured
DEP_DIRS = ("node_modules", ".venv", "venv", "target", "vendor", ".gradle", "build", "dist", ".next")
GB = 1024 ** 3


# ---------- plan ----------
def plan_count(independent: int, free_disk: float, worktree_size: float, free_mem: float, worker_mem: float) -> dict:
    limits = {
        "tasks": independent,
        "disk": int((free_disk / 2) // max(worktree_size, 1)),
        "memory": int(free_mem // max(worker_mem, 1)),
        "cap": CAP,
    }
    limit = min(limits, key=lambda k: (limits[k], list(limits).index(k)))
    count = max(limits[limit], 0)
    propose = count >= 2
    reason = "" if propose else f"fewer than two worktrees fit — limited by {limit} ({limits[limit]})"
    return {"count": count, "limit": limit, "limits": limits, "propose": propose, "reason": reason}


def independent_tasks(order_file: Path) -> list[str]:
    """Planned tasks with nothing to wait for: no depends_on and no blocked_by."""
    body = (yaml.safe_load(order_file.read_text(encoding="utf-8")) or {}).get("order") or {}
    out = []
    for t in body.get("tasks") or []:
        if str(t.get("status", "planned")) not in ("planned", "open", "todo"):
            continue
        if t.get("depends_on") or t.get("blocked_by"):
            continue
        out.append(str(t.get("id")))
    return out


def _size(path: Path) -> int:
    total = 0
    for root, dirs, files in os.walk(path):
        dirs[:] = [d for d in dirs if d != ".git"]
        for f in files:
            try:
                total += os.lstat(os.path.join(root, f)).st_size
            except OSError:
                pass
    return total


def worktree_size(repo: Path) -> int:
    """What one more worktree costs: the tracked files plus the dependency folders a worker installs again."""
    tracked = 0
    out = subprocess.run(["git", "-C", str(repo), "ls-files", "-z"], capture_output=True, text=True).stdout
    for rel in filter(None, out.split("\0")):
        try:
            tracked += os.lstat(repo / rel).st_size
        except OSError:
            pass
    deps = sum(_size(repo / d) for d in DEP_DIRS if (repo / d).is_dir())
    return tracked + deps


def free_memory() -> int:
    if platform.system() == "Darwin":
        out = subprocess.run(["vm_stat"], capture_output=True, text=True).stdout
        page = int((re.search(r"page size of (\d+)", out) or [0, 4096])[1])
        pages = sum(int(m) for k, m in re.findall(r"Pages (free|inactive|speculative):\s+(\d+)", out))
        return pages * page
    try:
        for line in Path("/proc/meminfo").read_text().splitlines():
            if line.startswith("MemAvailable:"):
                return int(line.split()[1]) * 1024
    except OSError:
        pass
    return 0


def _config_worker_mem() -> float | None:
    p = Path(os.environ.get("STRATA_USER_CONFIG") or Path.home() / ".strata" / "config.yaml")
    try:
        v = ((yaml.safe_load(p.read_text()) or {}).get("worktree") or {}).get("worker_memory_gb")
        return float(v) if v else None
    except (OSError, ValueError, TypeError, AttributeError):
        return None


def cmd_plan(a) -> int:
    repo = Path(a.repo).resolve()
    if a.order:
        ids = independent_tasks(Path(a.order))
        independent = len(ids)
    else:
        ids, independent = [], int(a.tasks or 0)
    worker_mem = (a.worker_mem_gb or _config_worker_mem() or WORKER_MEM_GB) * GB
    size, disk, mem = worktree_size(repo), shutil.disk_usage(repo).free, free_memory()
    p = plan_count(independent, disk, size, mem, worker_mem)
    p.update({"independent_tasks": ids, "worktree_size": size, "free_disk": disk, "free_memory": mem,
              "worker_memory": worker_mem})
    if a.json:
        print(json.dumps(p, ensure_ascii=False, indent=2))
        return 0
    lim = p["limits"]
    print(f"independent {lim['tasks']} · disk {lim['disk']} (free {disk / GB:.1f} GB ÷ 2 ÷ {size / GB:.2f} GB) · "
          f"memory {lim['memory']} (free {mem / GB:.1f} GB ÷ {worker_mem / GB:.1f} GB) · cap {CAP} → {p['count']}"
          f" (limited by {p['limit']})")
    if ids:
        print("independent tasks: " + ", ".join(ids))
    print(f"propose {p['count']} worktrees" if p["propose"] else f"do not propose — {p['reason']}")
    return 0


# ---------- registry ----------
def registry_path() -> Path:
    return Path(os.environ.get("STRATA_WORKTREES") or Path.home() / ".strata" / "worktrees.yaml")


def load() -> list[dict]:
    p = registry_path()
    if not p.is_file():
        return []
    return list((yaml.safe_load(p.read_text(encoding="utf-8")) or {}).get("worktrees") or [])


def save(entries: list[dict]) -> None:
    p = registry_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("# kb worktree — tracked worktrees on this machine (DEC-2026-12-17-01). Written by the tool.\n"
                 + yaml.safe_dump({"worktrees": entries}, allow_unicode=True, sort_keys=False), encoding="utf-8")


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _git(path: Path, *args: str, check: bool = False) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(path), *args], capture_output=True, text=True, check=check)


def main_checkout(path: Path) -> Path:
    common = _git(path, "rev-parse", "--path-format=absolute", "--git-common-dir").stdout.strip()
    return Path(common).parent.resolve() if common else path.resolve()


def cmd_track(a) -> int:
    path = Path(a.path).resolve()
    if not path.is_dir():
        print(f"kb worktree track: no such worktree: {path}", file=sys.stderr)
        return 2
    branch = a.branch or _git(path, "rev-parse", "--abbrev-ref", "HEAD").stdout.strip()
    entry = {"path": str(path), "branch": branch, "repo": str(main_checkout(path)), "order": a.order,
             "task": a.task, **({"pr": a.pr} if a.pr else {}), "tracked_at": _now()}
    entries = [e for e in load() if not (e.get("path") == entry["path"] and not e.get("removed_at"))]
    entries.append(entry)
    save(entries)
    print(f"tracked {path} · {branch} · order {a.order} {a.task}" + (f" · PR {a.pr}" if a.pr else ""))
    return 0


# ---------- state ----------
def pr_state(ref: str) -> str:
    gh = os.environ.get("STRATA_GH") or "gh"
    r = subprocess.run([gh, "pr", "view", ref, "--json", "state", "-q", ".state"], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 and r.stdout.strip() else "UNKNOWN"


def dirty(path: Path) -> bool:
    return bool(_git(path, "status", "--porcelain").stdout.strip())


def git_worktrees(repo: Path) -> list[str]:
    out = _git(repo, "worktree", "list", "--porcelain").stdout
    paths = [l.split(" ", 1)[1] for l in out.splitlines() if l.startswith("worktree ")]
    return [str(Path(p).resolve()) for p in paths[1:]]          # the first entry is the main checkout


def _scope(entries: list[dict], repo: str | None) -> list[dict]:
    live = [e for e in entries if not e.get("removed_at")]
    return [e for e in live if e.get("repo") == repo] if repo else live


def cmd_list(a) -> int:
    repo = str(main_checkout(Path(a.repo))) if a.repo else None
    entries = _scope(load(), repo)
    for e in entries:
        p = Path(e["path"])
        state = "missing" if not p.is_dir() else ("uncommitted changes" if dirty(p) else "clean")
        pr = pr_state(e.get("pr") or e["branch"]) if p.is_dir() else "-"
        print(f"{e['path']} · {e['branch']} · order {e.get('order')} {e.get('task')} · PR {pr} · {state}")
    here = repo or str(main_checkout(Path.cwd()))
    tracked = {e["path"] for e in load() if not e.get("removed_at")}
    for p in git_worktrees(Path(here)):
        if p not in tracked:
            print(f"{p} · untracked — no accepted proposal is recorded for it (kb worktree track)")
    if not entries:
        print("no tracked worktrees" + (f" for {repo}" if repo else ""))
    return 0


def cmd_cleanup(a) -> int:
    repo = str(main_checkout(Path(a.repo))) if a.repo else None
    entries = load()
    removed, kept = [], []
    for e in _scope(entries, repo):
        p = Path(e["path"])
        if not p.is_dir():
            e["removed_at"] = _now(); e["removed_reason"] = "the folder no longer exists"
            _git(Path(e["repo"]), "worktree", "prune")
            removed.append((e, "already gone — pruned"))
            continue
        state = pr_state(e.get("pr") or e["branch"])
        if state != "MERGED":
            kept.append((e, f"pull request {state}"))
            continue
        if dirty(p):
            kept.append((e, "uncommitted changes"))
            continue
        if a.dry_run:
            removed.append((e, "would remove (dry run)"))
            continue
        r = _git(Path(e["repo"]), "worktree", "remove", str(p))
        if r.returncode:
            kept.append((e, "git worktree remove failed: " + r.stderr.strip()))
            continue
        b = _git(Path(e["repo"]), "branch", "-D", e["branch"])
        e["removed_at"] = _now()
        e["removed_reason"] = "pull request merged, worktree clean"
        removed.append((e, "merged — worktree and local branch removed" + ("" if b.returncode == 0 else
                                                                         f" (branch kept: {b.stderr.strip()})")))
    if not a.dry_run:
        save(entries)
    for e, why in removed:
        print(f"removed {e['path']} · {e['branch']} · order {e.get('order')} {e.get('task')} — {why}")
    for e, why in kept:
        print(f"kept {e['path']} · {e['branch']} · order {e.get('order')} {e.get('task')} — {why}")
    if not removed and not kept:
        print("no tracked worktrees to clean up")
    return 0


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="kb worktree", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("plan")
    p.add_argument("--tasks", type=int)
    p.add_argument("--order")
    p.add_argument("--repo", default=".")
    p.add_argument("--worker-mem-gb", type=float)
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_plan)
    p = sub.add_parser("track")
    p.add_argument("path")
    p.add_argument("--order", required=True)
    p.add_argument("--task", required=True)
    p.add_argument("--pr")
    p.add_argument("--branch")
    p.set_defaults(func=cmd_track)
    p = sub.add_parser("list")
    p.add_argument("--repo")
    p.set_defaults(func=cmd_list)
    p = sub.add_parser("cleanup")
    p.add_argument("--repo")
    p.add_argument("--dry-run", action="store_true")
    p.set_defaults(func=cmd_cleanup)
    a = ap.parse_args(argv)
    if a.cmd == "plan" and not (a.tasks or a.order):
        ap.error("plan needs --tasks N or --order <_order.yaml>")
    return a.func(a)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
