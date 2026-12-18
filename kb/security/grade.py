"""Grade (DEC-2026-11-10-02·03, superseding DEC-2026-11-03-02): two grades, urgent and advisory, split by exploitation.
urgent means the record is on KEV (whatever its scores) or its EPSS is at or above the threshold — 0.1 by default, set per
repository in projects/<p>/security/grading.yaml and overridden per environment; every change is kept in history. The
basis is the same for every project; only the threshold can be set. A record that bundles several vulnerabilities (an OS
notice) is urgent when any of them is on KEV, and the reason names the listed ones. Technical severity (the first of
cvss_v4, cvss_v3, cna, vendor) never changes the grade; it is shown beside the reason and breaks ties in the order.
When EPSS is not known (an advisory without a CVE id, or one too new to be scored) the match is advisory, level P4,
with reason no-score whatever its severity (DEC-2026-11-10-05) — the severity and the vendor label are shown beside the
reason so a person can promote it. Inside the two grades every match carries a priority level: P0 on KEV · P1 EPSS at or
above the threshold and critical severity (at or above severity_high, 9.0) · P2 EPSS at or above the threshold · P3
critical severity with EPSS below it · P4 the rest. P0–P2 are
urgent, P3–P4 advisory; the level orders the note and sets the order's due date (due_days). Matches out of range or
inside an accepted risk's term are filtered with their reason, never dropped. A CVSS `threshold` left in an older grading.yaml is not used;
`grade` says so and goes on.

  python3 -m kb security grade [--date YYYY-MM-DD]
  python3 -m kb security grading show --project P
  python3 -m kb security grading set --project P [--env E] epss_threshold 0.05 --by NAME
"""
from __future__ import annotations

import argparse
import sys
from datetime import date
from pathlib import Path

import yaml

from kb.security import match as M
from kb.security.collect import legacy_ref
from kb.security.store import Store, now_iso, store_path

DEFAULT = {"epss_threshold": 0.1, "severity_high": 9.0, "severity_order": ["cvss_v4", "cvss_v3", "cna", "vendor"],
           "due_days": {"P0": 2, "P1": 5, "P2": 10, "kev": 3, "urgent": 14}}       # kev · urgent: orders written before the levels
LEVELS = ("P0", "P1", "P2", "P3", "P4")
TEMPLATE = Path(__file__).resolve().parents[2] / "core" / "templates" / "vault" / "security" / "grading.yaml"


def grading_path(vault: Path, project: str) -> Path:
    return vault / "projects" / project / "security" / "grading.yaml"


def accepted_path(vault: Path, project: str) -> Path:
    return vault / "projects" / project / "security" / "accepted-risks.yaml"


def load_grading(vault: Path, project: str) -> dict:
    p = grading_path(vault, project)
    doc = yaml.safe_load(p.read_text(encoding="utf-8")) if p.is_file() else {}
    doc = doc or {}
    doc.setdefault("version", "0.1")
    doc["default"] = {**DEFAULT, **(doc.get("default") or {})}
    doc.setdefault("environments", {}) or doc.__setitem__("environments", {})
    doc.setdefault("history", []) or doc.__setitem__("history", [])
    return doc


def save_grading(vault: Path, project: str, doc: dict) -> Path:
    p = grading_path(vault, project)
    p.parent.mkdir(parents=True, exist_ok=True)
    head = TEMPLATE.read_text(encoding="utf-8").split("version:")[0] if TEMPLATE.is_file() else ""
    p.write_text(head + yaml.safe_dump(doc, allow_unicode=True, sort_keys=False), encoding="utf-8")
    return p


def threshold_for(doc: dict, environment: str | None) -> tuple[float, str]:
    """The EPSS threshold that applies and where it came from."""
    env = (doc.get("environments") or {}).get(environment or "", {})
    if isinstance(env, dict) and env.get("epss_threshold") is not None:
        return float(env["epss_threshold"]), f"environments.{environment}"
    return float(doc["default"]["epss_threshold"]), "default"


def legacy_thresholds(doc: dict) -> list[tuple[str, float]]:
    """(scope, value) of every CVSS `threshold` an older grading.yaml still carries — read by nothing since DEC-2026-11-10-02."""
    out = []
    if (doc.get("default") or {}).get("threshold") is not None:
        out.append(("default", doc["default"]["threshold"]))
    for name, env in (doc.get("environments") or {}).items():
        if isinstance(env, dict) and env.get("threshold") is not None:
            out.append((f"environments.{name}", env["threshold"]))
    return out


def set_threshold(vault: Path, project: str, value: float, by: str, environment: str | None = None, at: str | None = None) -> dict:
    if not 0.0 <= value <= 1.0:
        raise ValueError(f"epss_threshold 는 0 과 1 사이의 확률이다: {value}")
    doc = load_grading(vault, project)
    if environment:
        before = (doc["environments"].get(environment) or {}).get("epss_threshold")
        doc["environments"].setdefault(environment, {})["epss_threshold"] = value
        scope = f"environments.{environment}"
    else:
        before = doc["default"]["epss_threshold"]
        doc["default"]["epss_threshold"] = value
        scope = "default"
    doc["history"].append({"at": at or now_iso(), "by": by, "scope": scope, "field": "epss_threshold", "from": before, "to": value})
    save_grading(vault, project, doc)
    return doc


def kev_listed(m: dict, record: dict, kev_ids: set[str] | None) -> list[str]:
    """Which of the record's vulnerabilities are on KEV — for a bundled notice, the ones that make it urgent."""
    if not kev_ids:
        return []
    seen, out = set(), []
    for i in [m.get("vuln_id"), record.get("vuln_id"), *(record.get("aliases") or [])]:
        if i and i in kev_ids and i not in seen:
            seen.add(i)
            out.append(i)
    return out


def severity(record: dict, order=DEFAULT["severity_order"]) -> tuple[float | None, str | None]:
    scores = record.get("scores") or {}
    for f in order:
        if scores.get(f) is not None:
            return float(scores[f]), f
    return None, None


def load_accepted(vault: Path, project: str) -> list[dict]:
    p = accepted_path(vault, project)
    if not p.is_file():
        return []
    return list((yaml.safe_load(p.read_text(encoding="utf-8")) or {}).get("accepted") or [])


def _refs(target_ref: str, device: str | None) -> set[str]:
    """The references an accepted risk may name for this target: its own, and for a target on a device the reference
    without the device — a risk accepted before devices were told apart covers every device of the environment."""
    return {target_ref} | ({legacy_ref(target_ref, device)} - {None})


def accepted_until(accepted: list[dict], target_ref: str, vuln_id: str, day: str, device: str | None = None) -> str | None:
    refs = _refs(target_ref, device)
    for a in accepted:
        if a.get("target_ref") in refs and a.get("vuln_id") == vuln_id and a.get("status", "active") == "active" and str(a.get("until", "")) >= day:
            return str(a["until"])
    return None


def accepted_expired(accepted: list[dict], target_ref: str, vuln_id: str, day: str, device: str | None = None) -> str | None:
    """The most recent accepted term that has run out — the pair shows again, marked (AC11)."""
    refs = _refs(target_ref, device)
    ends = [str(a["until"]) for a in accepted if a.get("target_ref") in refs and a.get("vuln_id") == vuln_id and a.get("status", "active") == "active" and str(a.get("until", "")) < day]
    return max(ends) if ends else None


def grade_match(m: dict, record: dict, gdoc: dict, accepted: list[dict], day: str, kev_ids: set[str] | None = None) -> dict:
    """Adds grade · reason · severity · severity_from · threshold · sort_key to a match (returns a new dict)."""
    out = dict(m)
    env = (m.get("detail") or {}).get("environment") or m["target_ref"].split("/")[1] if m["target_ref"].count("/") >= 2 else None
    thr, thr_from = threshold_for(gdoc, env)
    sev, sev_from = severity(record, gdoc["default"].get("severity_order") or DEFAULT["severity_order"])
    kev = bool(record.get("kev"))
    epss = record.get("epss")
    label = str(record.get("severity_label") or "").lower()
    high = float(gdoc["default"].get("severity_high") or DEFAULT["severity_high"])
    critical = sev is not None and sev >= high
    shown = (f" · {sev_from} {sev}" if sev is not None else (f" · label {label}" if label else ""))   # severity is shown beside the reason
    out.update({"severity": sev, "severity_from": sev_from, "threshold": thr, "threshold_from": thr_from,
                "sort_key": [1 if kev else 0, float(epss or 0.0), sev or 0.0, 0.0]})
    device = (m.get("detail") or {}).get("device")
    until = accepted_until(accepted, m["target_ref"], m["vuln_id"], day, device)
    if m.get("version_in_range") is False:
        out.update(grade="filtered", reason="out-of-range")
    elif until:
        out.update(grade="filtered", reason=f"accepted-risk until {until}")
    elif (m.get("detail") or {}).get("not_running"):
        basis = "kev" if kev else (f"epss {epss}" if epss is not None else "no-score")
        out.update(grade="advisory", reason=f"installed-not-running (실행 커널 {(m.get('detail') or {}).get('running_kernel')}) · {basis}{shown}")
    elif record.get("kind") in ("release", "post"):
        out.update(grade="advisory", reason="new-post" + (" security-mentioned" if record.get("security_mentioned") else ""))
    elif kev:
        listed = kev_listed(m, record, kev_ids)
        names = (" " + ", ".join(listed[:3]) + (f" 외 {len(listed) - 3}" if len(listed) > 3 else "")) if listed else ""
        out.update(grade="urgent", priority_level="P0", reason=f"kev{names}" + (f" · epss {epss}" if epss is not None else "") + shown)
        if listed:
            out["kev_listed"] = listed
    elif epss is None:                                                 # unknown EPSS: P4 whatever the severity (DEC-2026-11-10-05)
        out.update(grade="advisory", priority_level="P4", reason="no-score" + shown)
    elif float(epss) >= thr:
        out.update(grade="urgent", priority_level="P1" if critical else "P2", reason=f"epss {epss} ≥ {thr} ({thr_from}){shown}")
    else:
        out.update(grade="advisory", priority_level="P3" if critical else "P4", reason=f"epss {epss} < {thr} ({thr_from}){shown}")
    if m.get("version_in_range") is None and out["grade"] != "filtered":
        out["reason"] += " · version-unknown"
    exp = accepted_expired(accepted, m["target_ref"], m["vuln_id"], day, device)
    if exp and out["grade"] != "filtered":
        out["reason"] += f" · 수용 기한 만료 {exp}"
    return out


def run(vault: Path, day: date, store: Store | None = None) -> dict:
    own = store is None
    store = store or Store(store_path(vault))
    d = day.isoformat()
    matches = store.matches_on(d)
    gdocs, accepted = {}, {}
    kev_ids = store.kev_set()
    graded, unused = [], []
    for m in matches:
        project = m["target_ref"].split("/")[0]
        if project not in gdocs:
            gdocs[project] = load_grading(vault, project)
            accepted[project] = load_accepted(vault, project)
            unused += [{"project": project, "scope": s, "value": v} for s, v in legacy_thresholds(gdocs[project])]
        rec = store.record(m["record_id"]) or {}
        graded.append(grade_match(m, rec, gdocs[project], accepted[project], d, kev_ids))
    graded.sort(key=lambda g: ({"urgent": 0, "advisory": 1, "filtered": 2}[g["grade"]],
                               LEVELS.index(g["priority_level"]) if g.get("priority_level") in LEVELS else len(LEVELS),
                               [-x for x in g["sort_key"]]))
    store.replace_matches(d, graded)
    counts = {"urgent": sum(g["grade"] == "urgent" for g in graded), "advisory": sum(g["grade"] == "advisory" for g in graded),
              "filtered": sum(g["grade"] == "filtered" for g in graded), "no_score": sum(g.get("reason", "").startswith("no-score") for g in graded),
              "levels": {lv: sum(g.get("priority_level") == lv and g["grade"] != "filtered" for g in graded) for lv in LEVELS}}
    res = {"day": d, "matches": graded, "counts": counts, "unused_settings": unused}
    if own:
        store.close()
    return res


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="python3 -m kb security", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("grade"); g.add_argument("--date", type=date.fromisoformat, default=None)
    gr = sub.add_parser("grading")
    gsub = gr.add_subparsers(dest="sub", required=True)
    sh = gsub.add_parser("show"); sh.add_argument("--project", required=True)
    st = gsub.add_parser("set"); st.add_argument("--project", required=True); st.add_argument("--env"); st.add_argument("field", choices=["epss_threshold"])
    st.add_argument("value", type=float); st.add_argument("--by", required=True)
    a = ap.parse_args(argv)
    from kb import vault_root
    vault = vault_root()
    if not vault:
        print("STRATA_VAULT 없음", file=sys.stderr)
        return 2
    if a.cmd == "grading":
        if a.sub == "show":
            print(yaml.safe_dump(load_grading(vault, a.project), allow_unicode=True, sort_keys=False))
            return 0
        try:
            doc = set_threshold(vault, a.project, a.value, a.by, a.env)
        except ValueError as e:
            print(str(e), file=sys.stderr)
            return 2
        h = doc["history"][-1]
        print(f"{a.project} {h['scope']}.epss_threshold {h['from']} → {h['to']} (by {a.by}, {h['at']}) → {grading_path(vault, a.project).relative_to(vault)}")
        return 0
    day = a.date or date.today()
    store = Store(store_path(vault))
    try:
        res = run(vault, day, store)
        mres = {"day": res["day"], "matches": res["matches"], "blind_targets": [], "counts": res["counts"]}
        existing = M.matches_path(vault, res["day"])
        if existing.is_file():
            prev = yaml.safe_load(existing.read_text(encoding="utf-8")) or {}
            mres["blind_targets"] = prev.get("blind_targets", [])
            mres["counts"] = {**prev.get("counts", {}), **res["counts"]}
        p = M.write_matches(vault, mres, store, graded=res["matches"])
    finally:
        store.close()
    c = res["counts"]
    for u in res.get("unused_settings", []):
        print(f"쓰이지 않는 설정: {u['project']} {u['scope']}.threshold {u['value']} — CVSS 문턱은 등급을 가르지 않는다(DEC-2026-11-10-02). epss_threshold 를 쓴다", file=sys.stderr)
    print(f"판정 {res['day']}: 긴급 {c['urgent']} · 권고 {c['advisory']} (점수 없음 {c['no_score']}) · 걸러냄 {c['filtered']} → {p.relative_to(vault)}")
    return 0
