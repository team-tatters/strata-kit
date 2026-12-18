"""The daily run (spec AC8, Tech Spec G8; DEC-2026-11-03-03·04): sbom → inventory → collect → match → grade → note, one step
after another, each failure recorded in the run and the next step still taken. The sbom step makes the SBOM of every
registry target of kind sbom with a checkout (kb security sbom make, never fetching — the daily run calls no remote);
a target it could not make is recorded as "만들지 못함 — <reason>" and its last made result and list stay as they were.
A target `repo remove` marked retired is neither made nor listed: it is named under `retired` in the run record and
its SBOM, list and history files stay as they are. The run record is security/runs/<day>.yaml; a
day without a run gets the one-line "오늘은 보지 못했다" note when the next run notices the gap. With --commit the
generated files (notes, matches, runs, generated inventories) are committed and pushed the way views-publish does.

  python3 -m kb security daily [--date D] [--since D] [--commit] [--no-inventory-write]
Runs today in the librarian's daily job (launchd strata-librarian, before views-publish); the Quilt vault
piece takes it over when Quilt has scheduled jobs (adapters/quilt/REQUEST-2026-11-03.md).
"""
from __future__ import annotations

import argparse
import subprocess
import sys
import traceback
from datetime import date, timedelta
from pathlib import Path

import yaml

from kb.security import collect as C, grade as G, inventory as I, match as M, note as N, sbom as S
from kb.security.store import Store, now_iso, store_path

KIT = Path(__file__).resolve().parents[2]
COMMIT_PATHS = ("security/notes", "security/matches", "security/runs")


def runs_dir(vault: Path) -> Path:
    return vault / "security" / "runs"


def run_path(vault: Path, day: str) -> Path:
    return runs_dir(vault) / f"{day}.yaml"


def missed_days(vault: Path, today: date, lookback: int = 14) -> list[str]:
    """Days before today, after the last run on file, that have neither a run record nor a note. Before the very first
    run there is nothing to have missed — no gap notes then."""
    if not any(runs_dir(vault).glob("*.yaml")):
        return []
    out = []
    for i in range(1, lookback + 1):
        d = (today - timedelta(days=i)).isoformat()
        if run_path(vault, d).is_file():
            break
        if not N.note_path(vault, d).is_file():
            out.append(d)
    return sorted(out)


def run(vault: Path, today: date, since: date | None = None, http=None, store: Store | None = None, write_inventory: bool = True,
        commit: bool = False, log=print, sbom_runner=None) -> dict:
    """`sbom_runner` stands where `sbom make` starts git and docker (sbom.run when None) — tests put their own there."""
    own = store is None
    store = store or Store(store_path(vault))
    day = today.isoformat()
    rec = {"day": day, "started": now_iso(), "finished": None, "steps": {}, "layers": {}, "sources": {}, "counts": {}, "note_path": None, "missed_days": [],
           "retired": []}

    def step(name, fn):
        try:
            out = fn()
            rec["steps"][name] = {"status": "ok"}
            return out
        except Exception as e:   # noqa: BLE001 — AC8: one failed step, the rest still runs
            rec["steps"][name] = {"status": "failed", "error": f"{type(e).__name__}: {str(e)[:300]}"}
            log(f"  ! {name}: {rec['steps'][name]['error']}")
            return None

    # 0. gaps since the last run
    rec["missed_days"] = missed_days(vault, today)
    for d in rec["missed_days"]:
        N.write_gap(vault, d, "실행 기록 없음 — 정기 작업이 돌지 않았다")
    # 1. make the SBOMs the core makes itself (order 2026.11.11-01): before the inventory, which reads the results
    def _sbom():
        made = []
        rec["sbom"] = made
        for t in I.load_registry(vault).get("targets") or []:
            if S.retired_of(t):   # retired by `repo remove`: not refreshed, files stay (order 2026.12.18-01 task-04)
                rec["retired"].append(f"{t.get('project')}/{t.get('environment')}")
                continue
            if t.get("kind") != "sbom" or not t.get("checkout"):
                continue
            project, env = t.get("project"), t.get("environment") or S.DEFAULT_ENV
            o = S.make(vault, t, fetch=False, runner=sbom_runner, log=log)
            last = S.last_made(vault, str(project), str(env)) if o.code != S.EXIT_REFUSED else None
            made.append({"target": f"{project}/{env}", "status": o.status, "reason": o.reason,
                         "commit": str((o.record or {}).get("commit") or "")[:12] or None,
                         "last_made_at": (last or {}).get("made_at")})
        return made
    step("sbom", _sbom)
    not_made = [m for m in rec.get("sbom") or [] if m["status"] not in ("made", "exists")]
    if not_made and rec["steps"]["sbom"]["status"] == "ok":   # recorded the way a failed step is; the run goes on
        rec["steps"]["sbom"] = {"status": "failed", "error": "만들지 못함 — " + "; ".join(f"{m['target']}: {m['reason']}"[:300] for m in not_made)}
        log(f"  ! sbom: {rec['steps']['sbom']['error']}")
    # 2. inventory (generated targets only; manual ones are checked)
    def _inventory():
        reg = I.load_registry(vault)
        links = I.manual_links(vault)
        lines, differs, snaps = [], 0, []
        for t in reg.get("targets") or []:
            if S.retired_of(t):   # named once under rec["retired"] by the sbom step; its list and history stay
                continue
            write = write_inventory and t.get("kind") != "manual"
            try:
                ls, d = I.run_target(t, vault, links, write, today)
                if t.get("kind") == "snapshot":   # 피스가 보낸 스냅샷에서 다시 만든 목록 — 사람 손 없이 갱신(오더 2026.11.10-02)
                    n = len(I.read_items(I.inventory_path(vault, t["project"], t["environment"]))) if write else len(I.generate(t, vault, links))
                    snaps.append({"target": f"{t['project']}/{t['environment']}", "items": n, "written": write})
            except (FileNotFoundError, ValueError) as e:
                ls, d = [f"! {e}"], True
                if t.get("kind") == "snapshot":
                    snaps.append({"target": f"{t.get('project')}/{t.get('environment')}", "error": str(e)[:200], "written": False})
            lines += ls
            differs += int(bool(d))
        rec["counts"]["inventory_diffs"] = differs
        rec["inventory"] = {"snapshot": snaps}
        return lines
    step("inventory", _inventory)
    # 3. collect
    if since is None:
        last = store.last_success()
        since = date.fromisoformat(last[:10]) if last else today - timedelta(days=1)
    def _collect():
        res = C.collect(vault, since, today, http=http, store=store, log=log)
        rec["layers"], rec["sources"] = res["layers"], res["sources"]
        rec["counts"]["records"] = res["records"]
        return res
    step("collect", _collect)
    # 4. match
    def _match():
        res = M.run(vault, today, store)
        rec["counts"].update(res["counts"])
        rec["_blind"] = res["blind_targets"]
        M.write_matches(vault, res, store)
        return res
    mres = step("match", _match)
    # 5. grade
    def _grade():
        res = G.run(vault, today, store)
        rec["counts"].update(res["counts"])
        M.write_matches(vault, {"day": day, "matches": res["matches"], "blind_targets": rec.get("_blind", []), "counts": rec["counts"]}, store, graded=res["matches"])
        return res
    step("grade", _grade)
    # 6. run record (before the note, so the note can name the failed layers), then the note
    rec["finished"] = now_iso()
    store.save_run(day, rec["started"], rec["finished"], rec["layers"], rec["counts"], None)
    def _note():
        p = N.write(vault, day, store, rec.get("_blind"))
        rec["note_path"] = str(p.relative_to(vault))
        return p
    step("note", _note)
    store.save_run(day, rec["started"], rec["finished"], rec["layers"], rec["counts"], rec["note_path"])
    rec.pop("_blind", None)
    runs_dir(vault).mkdir(parents=True, exist_ok=True)
    run_path(vault, day).write_text("# 실행 기록 — 생성본(python3 -m kb security daily). AC8: 돌지 못한 날은 missed_days 와 notes/<날>.md 의 한 줄로 남는다\n"
                                    + yaml.safe_dump(rec, allow_unicode=True, sort_keys=False, width=160), encoding="utf-8")
    if commit:
        step("commit", lambda: commit_push(vault, day))
    if own:
        store.close()
    return rec


def snapshot_paths(vault: Path) -> list[str]:
    """The snapshot files of the registered snapshot targets that exist inside the vault — the hub writes them and
    commits nothing, so the daily commit carries them with the inventories built from them."""
    out = []
    for t in I.load_registry(vault).get("targets") or []:
        if t.get("kind") == "snapshot" and t.get("project") and t.get("environment"):
            p = I.snapshot_path(t, vault)
            if p.is_file() and p.is_relative_to(vault):
                out.append(str(p.relative_to(vault)))
    return out


def commit_push(vault: Path, day: str) -> str:
    paths = list(COMMIT_PATHS) + [str(p.relative_to(vault)) for p in vault.glob("projects/*/security/inventory/*.yaml")
                                 if (yaml.safe_load(p.read_text(encoding="utf-8")) or {}).get("origin") == "generated"]
    paths += snapshot_paths(vault)
    cmd = [sys.executable, str(KIT / "kb"), "vault-git", "commit-push", f"security daily {day}", *paths]
    out = subprocess.run(cmd, cwd=str(KIT), capture_output=True, text=True, timeout=300)
    if out.returncode != 0:
        raise RuntimeError((out.stderr or out.stdout)[-300:])
    return out.stdout[-200:]


def render(rec: dict) -> list[str]:
    steps = " · ".join(f"{k} {'ok' if v['status'] == 'ok' else '✗'}" for k, v in rec["steps"].items())
    c = rec["counts"]
    lines = [f"daily {rec['day']}: {steps}",
             f"  층: " + ", ".join(f"{k} {v}" for k, v in (rec["layers"] or {}).items()),
             f"  레코드 {c.get('records', 0)} · 후보 {c.get('candidates', 0)} · 긴급 {c.get('urgent', 0)} · 권고 {c.get('advisory', 0)} · 걸러냄 {c.get('filtered', 0)} · 눈 없는 대상 {c.get('blind_targets', 0)}"]
    snaps = (rec.get("inventory") or {}).get("snapshot") or []
    for m in rec.get("sbom") or []:
        if m["status"] in ("made", "exists"):
            lines.append(f"  SBOM {m['target']}: {'만듦' if m['status'] == 'made' else '이미 있음'} — 커밋 {m.get('commit')}")
        else:
            lines.append(f"  SBOM {m['target']}: 만들지 못함 — {m['reason']} (마지막으로 만든 때: {m.get('last_made_at') or '없음'})")
    if snaps:
        lines.append("  스냅샷 목록: " + ", ".join(f"{s['target']} " + (f"✗ {s['error']}" if s.get("error") else f"{s['items']}항목") for s in snaps))
    if rec.get("retired"):
        lines.append(f"  해제된 대상은 건너뜀: {', '.join(rec['retired'])} (파일은 그대로)")
    if rec["missed_days"]:
        lines.append(f"  보지 못한 날: {', '.join(rec['missed_days'])} (한 줄 노트 생성)")
    if rec.get("note_path"):
        lines.append(f"  노트 → {rec['note_path']}")
    return lines


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="python3 -m kb security daily", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["daily"])
    ap.add_argument("--date", type=date.fromisoformat, default=None)
    ap.add_argument("--since", type=date.fromisoformat, default=None)
    ap.add_argument("--commit", action="store_true")
    ap.add_argument("--no-inventory-write", action="store_true")
    a = ap.parse_args(argv)
    from kb import vault_root
    vault = vault_root()
    if not vault:
        print("STRATA_VAULT 없음", file=sys.stderr)
        return 2
    rec = run(vault, a.date or date.today(), a.since, write_inventory=not a.no_inventory_write, commit=a.commit, log=lambda m: print(m, flush=True))
    print("\n".join(render(rec)))
    return 0 if all(v["status"] == "ok" for v in rec["steps"].values()) else 1
