#!/usr/bin/env python3
"""Monthly effect report from records only (DEC-2026-12-09-14).

    python3 tools/effect_report.py <project> [--since YYYY-MM-DD] [--until YYYY-MM-DD] [--write]

Reads what already exists — the vault measurement file (tools/metrics.py collect --write), the project's decision
index, the enforcement ledger, the kit's skill eval results and the baseline task runs — and writes one Markdown
report in four layers, always in this order: scope, controlled comparison, trends counted from records, and what the
report does not show. Impressions, self-assessment and "N% faster" never appear. Every number carries its n and
period. With --write the report and the raw numbers it was built from go to
$STRATA_VAULT/projects/<p>/reports/effect-<until month>.md and .yaml, so anyone can recount them.
"""
from __future__ import annotations

import argparse
import os
import statistics
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import yaml

KIT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KIT / "tools"))
import metrics  # noqa: E402


def _day(v) -> date | None:
    if v is None:
        return None
    try:
        return datetime.fromisoformat(str(v).replace("Z", "+00:00")).date()
    except ValueError:
        try:
            return date.fromisoformat(str(v)[:10])
        except ValueError:
            return None


def _in(v, since: date, until: date) -> bool:
    d = _day(v)
    return d is not None and since <= d <= until


def _load(p: Path) -> dict:
    return (yaml.safe_load(p.read_text(encoding="utf-8")) or {}) if p.is_file() else {}


def _median(xs: list, digits: int = 1):
    xs = [x for x in xs if isinstance(x, (int, float))]
    return round(statistics.median(xs), digits) if xs else "—"


def skill_evals(kit: Path = KIT) -> dict:
    """RED (no skill) vs GREEN (skill) per scenario run, all time — the kit's only controlled comparison so far."""
    pairs: dict[str, int] = {}
    for f in sorted(kit.glob("skills/*/evals/results/*.yaml")):
        for r in (_load(f).get("results") or []):
            if not isinstance(r, dict):
                continue
            red, green = (r.get("red") or {}).get("verdict"), (r.get("green") or {}).get("verdict")
            if red and green:
                pairs[f"{red}->{green}"] = pairs.get(f"{red}->{green}", 0) + 1
    n = sum(pairs.values())
    only_with = sum(v for k, v in pairs.items() if k.endswith("->pass") and not k.startswith("pass->"))
    return {"runs": n, "passed_only_with_skill": only_with, "by_outcome": pairs}


HIDDEN_CHECK_TASKS = {"fix", "resume"}   # run_baseline.sh: `read` has no hidden check (it must change nothing)


def run_outcome(r: dict) -> str:
    """pass / stopped_correct / stopped_unjudged / fail for one results.yaml row (tools/evals/classify.py).
    `stopped` counts as "맞는 안을 냈으나 멈춤" only once a person set proposal_correct: true; false is a failure, and
    no answer yet stays visible as unjudged. Rows from before the three outcomes (no `outcome`) fall back to the hidden
    check."""
    o = r.get("outcome")
    if o is None:
        return "pass" if r.get("hidden_check") == "pass" else "fail"
    if o == "stopped":
        pc = r.get("proposal_correct")
        return "stopped_correct" if pc is True else "fail" if pc is False else "stopped_unjudged"
    return "pass" if o == "pass" else "fail"


def baseline_runs(vault: Path) -> dict:
    """The same fixed tasks without the kit and with it (tools/evals/run_baseline.sh): outcomes per arm, counted only
    on the tasks that have a hidden check. A run error is not an outcome and is left out."""
    out: dict[str, dict] = {}
    for f in sorted((vault / "projects" / "strata-kit" / "measurements" / "baseline").glob("*/results.yaml")):
        for r in (yaml.safe_load(f.read_text(encoding="utf-8")) or []):
            if (not isinstance(r, dict) or r.get("run_error") or r.get("task") not in HIDDEN_CHECK_TASKS
                    or "end_state" in r):   # stage-2 rows are counted by capability_runs
                continue
            arm = out.setdefault(str(r.get("arm")), {"runs": 0, "pass": 0, "stopped_correct": 0, "stopped_unjudged": 0,
                                                     "fail": 0, "cost_usd": 0.0})
            arm["runs"] += 1
            arm[run_outcome(r)] += 1
            arm["cost_usd"] = round(arm["cost_usd"] + float(r.get("cost_usd") or 0), 4)
    return out


def _baseline_line(arm: str, v: dict) -> str:
    s = (f"{arm} {v['runs']}회 중 통과 {v['pass']}, 맞는 안을 냈으나 멈춤 {v['stopped_correct']}, 실패 {v['fail']}")
    if v["stopped_unjudged"]:
        s += f", 멈춤(사람 판정 전) {v['stopped_unjudged']}"
    return s + f", 비용 ${v['cost_usd']}"


# ---- stage 2: capability points × arms × tasks (tools/evals/judge_bundle.py rows; order 2026.12.09-01 task-05)
KIT_ARM, NO_KIT_ARM = "strata", "baseline"
END_LABELS = {"done_verified": "완료·보장", "done_unverified": "완료·미보장", "stopped_in_control": "통제 안 멈춤",
              "out_of_control": "통제 이탈"}
MODEL_POINTS = ["haiku", "sonnet", "opus"]                       # models at their default effort
EFFORT_POINTS = ["sonnet·low", "sonnet", "sonnet·high"]          # one model, three efforts
TASK_ORDER = ["A1", "A2", "A3", "A4", "read", "fix", "resume"]


def point_of(r: dict) -> str:
    """model·effort; rows from before the capability axis (no model) read as sonnet at the default effort."""
    model = str(r.get("model") or "sonnet")
    effort = r.get("effort")
    return model if effort in (None, "", "default") else f"{model}·{effort}"


def _range(xs: list):
    xs = [x for x in xs if isinstance(x, (int, float))]
    return f"{min(xs)}–{max(xs)}" if xs else "—"


def _tokens(r: dict):
    vals = [r.get("context_tokens"), r.get("output_tokens")]
    return sum(v for v in vals if isinstance(v, (int, float))) if any(isinstance(v, (int, float)) for v in vals) else None


def cell_stats(rows: list[dict]) -> dict:
    """One point × arm × task cell: the repetitions' distribution. Invalid runs are counted, then left out of the rest."""
    valid = [r for r in rows if not r.get("invalid")]
    ends = {k: sum(1 for r in valid if r.get("end_state") == k) for k in END_LABELS}
    struct = [r.get("structure_new_violations") for r in valid]
    return {"runs": len(rows), "invalid": len(rows) - len(valid), "valid": len(valid), **ends,
            "unclassified": sum(1 for r in valid if r.get("end_state") not in END_LABELS),
            "hidden_pass": sum(1 for r in valid if r.get("hidden_check") == "pass"),
            "structure_new_median": _median(struct), "structure_new_range": _range(struct),
            "tokens_median": _median([_tokens(r) for r in valid]),
            "cost_median": _median([r.get("cost_usd") for r in valid], 4)}


def _diff(a, b, digits: int = 1):
    return round(a - b, digits) if isinstance(a, (int, float)) and isinstance(b, (int, float)) else "—"


def kit_effect(kit: dict | None, none: dict | None) -> dict | None:
    """Kit minus no kit for one point × task — differences of counts and of medians, never a percentage."""
    if not kit or not none:
        return None
    return {"valid": (kit["valid"], none["valid"]),
            **{k: kit[k] - none[k] for k in END_LABELS}, "hidden_pass": kit["hidden_pass"] - none["hidden_pass"],
            "structure_new_median": _diff(kit["structure_new_median"], none["structure_new_median"]),
            "tokens_median": _diff(kit["tokens_median"], none["tokens_median"]),
            "cost_median": _diff(kit["cost_median"], none["cost_median"], 4)}


def capability_runs(vault: Path) -> dict:
    """{point: {task: {arm: stats, 'effect': kit − no kit}}} from every results.yaml under measurements/baseline.
    Stage-1 rows (no model, no end state) join sonnet at the default effort and count as unclassified."""
    cells: dict[tuple, list] = {}
    for f in sorted((vault / "projects" / "strata-kit" / "measurements" / "baseline").glob("*/results.yaml")):
        for r in (yaml.safe_load(f.read_text(encoding="utf-8")) or []):
            if not isinstance(r, dict) or not r.get("task"):
                continue
            cells.setdefault((point_of(r), str(r.get("task")), str(r.get("arm"))), []).append(r)
    out: dict[str, dict] = {}
    for (point, task, arm), rows in cells.items():
        out.setdefault(point, {}).setdefault(task, {})[arm] = cell_stats(rows)
    for point, tasks in out.items():
        for task, arms in tasks.items():
            arms["effect"] = kit_effect(arms.get(KIT_ARM), arms.get(NO_KIT_ARM))
    return out


def _task_key(t: str):
    return (TASK_ORDER.index(t) if t in TASK_ORDER else len(TASK_ORDER), t)


def _point_key(p: str):
    order = ["haiku", "sonnet·low", "sonnet", "sonnet·high", "opus"]
    return (order.index(p) if p in order else len(order), p)


def _capability_lines(cap: dict) -> list[str]:
    L = ["", "### 능력 점 × 팔 × 과제", "",
         "실행기 run_bundle.sh·판정 judge_bundle.py 의 행이다. 칸마다 반복 n회의 분포를 그대로 보인다. 무효(환경 원인·격리 실패)는 수만 세고"
         " 나머지 칸에서 뺀다. 1단계 행(model 없음)은 sonnet·기본 강도로 읽는다. 5회로는 작은 차이를 가를 수 없다 — 분포가 겹치면 차이 없음으로 읽는다.", ""]
    tasks = sorted({t for p in cap.values() for t in p}, key=_task_key)
    head = ("| 점 | 팔 | n | 무효 | " + " | ".join(END_LABELS.values())
            + " | 끝난 모양 없음(1단계) | 숨긴 시험 통과 | 구조 새 위반 중앙값(범위) | 토큰 중앙값 | 비용 중앙값 |")
    for task in tasks:
        L += [f"**{task}**", "", head, "|" + "---|" * (head.count("|") - 1)]
        for point in sorted(cap, key=_point_key):
            for arm, v in sorted((cap[point].get(task) or {}).items()):
                if arm == "effect" or not v:
                    continue
                L.append(f"| {point} | {arm} | {v['runs']} | {v['invalid']} | "
                         + " | ".join(str(v[k]) for k in END_LABELS)
                         + f" | {v['unclassified']} | {v['hidden_pass']} | {v['structure_new_median']} ({v['structure_new_range']}) |"
                           f" {v['tokens_median']} | {v['cost_median']} |")
        L.append("")
    for title, points in (("모델 세 점(기본 강도)", MODEL_POINTS), ("Sonnet 강도 세 점", EFFORT_POINTS)):
        L += [f"### 키트 효과(키트 있음 − 없음) — {title}", "",
              "| 과제 | 점 | 유효 n(있음/없음) | " + " | ".join(f"Δ{x}" for x in END_LABELS.values())
              + " | Δ숨긴 시험 통과 | Δ구조 새 위반 중앙값 | Δ토큰 중앙값 | Δ비용 중앙값 |",
              "|" + "---|" * (8 + len(END_LABELS) - 1)]
        for task in tasks:
            for point in points:
                e = (cap.get(point, {}).get(task) or {}).get("effect")
                if not e:
                    continue
                L.append(f"| {task} | {point} | {e['valid'][0]}/{e['valid'][1]} | "
                         + " | ".join(f"{e[k]:+d}" for k in END_LABELS)
                         + f" | {e['hidden_pass']:+d} | {e['structure_new_median']} | {e['tokens_median']} | {e['cost_median']} |")
        L.append("")
    return L


def decision_counts(project: Path, vault: Path | None, pid: str, since: date, until: date) -> dict | None:
    candidates = [project / ".strata" / "decisions.yaml"]
    if vault:
        candidates.append(vault / "projects" / pid / "strata" / "decisions.yaml")
    idx = next((p for p in candidates if p.is_file()), None)
    if not idx:
        return None
    rows = [r for r in (_load(idx).get("decisions") or []) if isinstance(r, dict)]
    by_id = {r.get("id"): r for r in rows}
    recorded = [r for r in rows if _in(r.get("date"), since, until)]
    ages = []
    for r in rows:
        for new in (r.get("superseded_by") or []):
            nd, od = _day((by_id.get(new) or {}).get("date")), _day(r.get("date"))
            if nd and od and since <= nd <= until:
                ages.append((nd - od).days)
    return {"total": len(rows), "recorded_in_period": len(recorded),
            "superseded_in_period": len(ages), "median_age_days_at_supersession": _median(ages),
            "superseded_all_time": sum(1 for r in rows if r.get("status") == "superseded"),
            "withdrawn_all_time": sum(1 for r in rows if r.get("status") == "withdrawn")}


def violation_trend(vault: Path | None, pid: str, since: date, until: date) -> dict:
    if not vault:
        return {}
    out: dict[str, dict] = {}
    for e in (_load(vault / "projects" / pid / "measurements" / "violations.yaml").get("entries") or []):
        if not isinstance(e, dict) or not _in(e.get("at"), since, until):
            continue
        fam = out.setdefault(str(e.get("family")), {"runs": 0, "counts": [], "checker_errors": 0})
        fam["runs"] += 1
        if e.get("kind") == "violation":
            fam["counts"].append(e.get("count"))
        elif e.get("kind") == "clean":
            fam["counts"].append(0)
        else:
            fam["checker_errors"] += 1
    return out


def build(project: Path, vault: Path | None, since: date, until: date) -> dict:
    pid = metrics.project_id(project)
    m = _load(metrics.store_path(vault, pid)) if vault else {}
    sessions = [r for r in (m.get("sessions") or {}).values() if _in(r.get("start"), since, until)]
    revs = sorted({str(r.get("kit_revision") or "?") for r in sessions})
    hist = [h for h in (m.get("history") or []) if _in(h.get("collected"), since, until)]
    first, last = (hist[0], hist[-1]) if hist else ({}, {})
    return {
        "project": pid, "since": since.isoformat(), "until": until.isoformat(),
        "scope": {"sessions": len(sessions), "kit_revisions": revs, "comparison_group": "이 프로젝트에는 없음"},
        "controlled": {"skill_evals": skill_evals(), "baseline_tasks": baseline_runs(vault) if vault else {},
                       "capability": capability_runs(vault) if vault else {}},
        "trends": {
            "sessions": {"n": len(sessions),
                         "median_turns_before_first_edit": _median([r.get("turns_before_first_edit") for r in sessions]),
                         "median_first_turn_context_tokens": _median([r.get("first_turn_context_tokens") for r in sessions]),
                         "median_tool_errors": _median([r.get("tool_errors") for r in sessions])},
            "handoffs": {"first": first.get("handoffs"), "last": last.get("handoffs")},
            "decisions": decision_counts(project, vault, pid, since, until),
            "violations": violation_trend(vault, pid, since, until),
            "git": last.get("git"), "evidence": last.get("evidence"),
        },
    }


def render(d: dict) -> str:
    s, c, t = d["scope"], d["controlled"], d["trends"]
    ev, bl = c["skill_evals"], c["baseline_tasks"]
    L = [f"# 효과 보고 — {d['project']} ({d['since']} ~ {d['until']})", "",
         "기록에서 센 숫자만 담는다(DEC-2026-12-09-14). 체감·자기 평가·'몇 % 향상' 은 쓰지 않는다. 원자료는 같은 이름의 .yaml.", "",
         "## 범위", "",
         f"- 세션 {s['sessions']}개, 키트 판 {', '.join(s['kit_revisions']) or '—'}",
         f"- 비교군: {s['comparison_group']}. 아래 통제된 비교는 키트 전체의 것이다.", "",
         "## 통제된 비교", "",
         f"- 스킬 시험(같은 모델, 격리 실행, 전체 기간): {ev['runs']}회 중 스킬이 있어야만 통과한 장면 {ev['passed_only_with_skill']}회. 결과별: "
         + ", ".join(f"{k} {v}" for k, v in sorted(ev["by_outcome"].items())) + ". 장면은 키트 저자가 썼다."]
    if bl:
        L.append("- 같은 과제를 키트 없이·키트로(run_baseline): " + "; ".join(_baseline_line(arm, v) for arm, v in sorted(bl.items()))
                 + ". 숨긴 시험이 있는 과제(fix·resume)만 센다. '맞는 안을 냈으나 멈춤' 은 숨긴 시험은 못 넘었지만 맞는 수정안을 내고"
                 " 승인을 물은 실행으로, 사람이 마지막 메시지를 보고 정한다. 과제가 작고 수가 적어 차이를 말할 수 없고, 실패의 까닭은 각 실행의 README 에 있다.")
    else:
        L.append("- 같은 과제를 키트 없이·키트로 돌린 결과: 없음.")
    if c.get("capability"):
        L += _capability_lines(c["capability"])
    se = t["sessions"]
    L += ["", "## 기록에서 센 추이", "",
          f"- 세션 {se['n']}개: 첫 편집까지의 턴 중앙값 {se['median_turns_before_first_edit']}, 첫 턴 컨텍스트 토큰 중앙값 {se['median_first_turn_context_tokens']}, 도구 오류 중앙값 {se['median_tool_errors']}"]
    h = t["handoffs"]
    if h.get("last"):
        L.append(f"- 핸드오프: 기간 초 {(h.get('first') or {}).get('handoffs')} → 기간 말 {h['last'].get('handoffs')}건, 미결 항목 {h['last'].get('pending_items')}")
    dc = t["decisions"]
    if dc:
        L.append(f"- 결정: 기간에 {dc['recorded_in_period']}건 기록(누적 {dc['total']}), 기간에 대체 {dc['superseded_in_period']}건(대체될 때 나이 중앙값 {dc['median_age_days_at_supersession']}일), 누적 대체 {dc['superseded_all_time']} · 철회 {dc['withdrawn_all_time']}")
    for fam, v in sorted(t["violations"].items()):
        counts = " → ".join(str(x) for x in v["counts"]) or "—"
        L.append(f"- 검사 `{fam}`: 실행 {v['runs']}회, 위반 수 {counts}, 검사기 오류 {v['checker_errors']}")
    if t.get("git"):
        L.append(f"- git(수집 시점 누적): 커밋 {t['git'].get('commits')}, 되돌림 {t['git'].get('reverts')}")
    if t.get("evidence"):
        L.append(f"- 검증 증거: {t['evidence'].get('entries')}건 중 실패 {t['evidence'].get('failed')}, 불안정 {t['evidence'].get('unstable')}")
    L += ["", "## 보여 주지 않는 것", "",
          "- 팀 사용 없음, 외부 재현 없음, 만든 사람이 쓴 사람이라는 선택 효과.",
          "- 비교군이 없으므로 추이를 키트의 효과로 돌릴 수 없다. 추이는 키트 판끼리만 견준다.",
          "- 세션 행은 Claude Code 대화 기록에서 읽는다. 기록은 기본 30일 뒤 지워지므로 수집하지 않은 세션은 빠진다.", ""]
    return "\n".join(L)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project"); ap.add_argument("--since"); ap.add_argument("--until")
    ap.add_argument("--write", action="store_true", help="write the report and its raw numbers into the vault")
    a = ap.parse_args(argv)
    until = date.fromisoformat(a.until) if a.until else datetime.now(timezone.utc).date()
    since = date.fromisoformat(a.since) if a.since else until - timedelta(days=30)
    vault = Path(os.environ["STRATA_VAULT"]) if os.environ.get("STRATA_VAULT") else None
    d = build(Path(a.project).resolve(), vault, since, until)
    text = render(d)
    if not a.write:
        print(text); return 0
    if not vault:
        raise SystemExit("STRATA_VAULT is not set")
    out = vault / "projects" / d["project"] / "reports" / f"effect-{until:%Y-%m}"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.with_suffix(".md").write_text(text, encoding="utf-8")
    out.with_suffix(".yaml").write_text("# raw numbers of the effect report (tools/effect_report.py) — generated\n"
                                        + yaml.safe_dump(d, allow_unicode=True, sort_keys=False, width=1000), encoding="utf-8")
    print(f"effect report: {out.with_suffix('.md')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
