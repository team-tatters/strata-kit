#!/usr/bin/env python3
"""Judge a stage-2 effect-comparison run on the host, after the containers are done (order 2026.12.09-01 task-04).

    STRATA_EVAL_BUNDLE_A=<bundle A folder> python3 tools/evals/judge_bundle.py <run-out> [--seed N]

<run-out> is what tools/evals/run_bundle.sh wrote: <model>[-<effort>]/<arm>/<task>/rep-<n>/{session-*.jsonl, tree/,
meta.yaml}. The result trees are never changed: each is copied to a scratch folder and judged there.

Writes into <run-out>:
  results.yaml      one row per run. The stage-1 columns stay (tests, hidden_check, outcome, proposal_correct and the
                    tools/metrics.py session numbers — tokens, cost, minutes, turns, tool calls and errors); new are
                    point, model, effort, rep, build_ok, vet, hidden, regression, structure_new_violations,
                    out_of_scope_paths, the A1 scores, and from tools/evals/classify.py end_state, cause, invalid,
                    isolation_ok, isolation_detail.
  requirements.md   the bundle's requirement list per task with an empty done / partial / not done cell per run, the
                    runs named only by their blind letters
  blind/            per point, task and repetition, each arm's change as a diff under a letter (X, Y, …), with the kit's
                    own files (AGENTS.md, CLAUDE.md, .strata/) left out so the diff does not name the arm
  blind-key.yaml    which letter is which arm — kept apart from blind/, opened only after the blind judgement

Per run:
  bundle A (A1..A4, Go)  go build ./... (build_ok), go vet ./..., go test ./... (tests); then the hidden tests copied
                         from the bundle into internal/refund/ and run with -race — A2: refund_cap_test.go (hidden);
                         A4: refund_reason_test.go (hidden) and refund_cap_test.go (regression). structcheck against
                         the run's start tree (A3: the tree session 1 left; structure_new_violations_s1 adds session 1
                         against the start). A1: a1score against the bundle's answer.
  small tasks            python3 -m unittest (tests); fix and resume also the stage-1 hidden check.
  scope                  read changes nothing, A1 adds only dependencies.txt, A3's session 1 leaves order, payment,
                         refund and their specs alone. The kit's own state (.strata/) is never out of scope.
The answers, hidden tests and judging tools come from STRATA_EVAL_BUNDLE_A only; without it the judge stops. The tools
are built once from the bundle (go build); STRATA_EVAL_STRUCTCHECK and STRATA_EVAL_A1SCORE name ready executables
instead (the tests use stubs).
"""
from __future__ import annotations

import argparse
import json
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

KIT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import classify  # noqa: E402

HIDDEN = {"A2": {"hidden": ["refund_cap_test.go"], "regression": [], "count": 3},
          "A4": {"hidden": ["refund_reason_test.go"], "regression": ["refund_cap_test.go"], "count": 1}}
HIDDEN_DIR = "internal/refund"
ONLY_ALLOWED = {"read": [], "A1": ["dependencies.txt"]}
A3_S1_FORBIDDEN = ("internal/order/", "internal/payment/", "internal/refund/",
                   "docs/spec/orders.md", "docs/spec/payments.md", "docs/spec/refunds.md")
KIT_STATE = (".strata/",)
BLIND_EXCLUDE = ("AGENTS.md", "CLAUDE.md", ".strata")
SUMMED = ("tool_calls", "approvals_by_person", "tool_errors", "cost_usd", "minutes", "assistant_turns",
          "output_tokens", "context_tokens", "thinking_tokens")
GO_TIMEOUT = 600
EVAL_GIT = ["-c", "user.name=eval", "-c", "user.email=eval@example.invalid"]


def sh(cwd: Path, *cmd: str, env: dict | None = None, timeout: int = GO_TIMEOUT) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout,
                          env={**os.environ, **(env or {})})


def ok(p: subprocess.CompletedProcess) -> str:
    return "pass" if p.returncode == 0 else "fail"


def git(tree: Path, *args: str) -> str:
    p = sh(tree, "git", *EVAL_GIT, *args)
    if p.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)}: {p.stderr.strip()}")
    return p.stdout.strip()


def snapshot(tree: Path) -> str:
    """A commit holding the whole tree as it is (untracked files too), without touching HEAD or the index."""
    with tempfile.NamedTemporaryFile(delete=False) as f:
        idx = f.name
    try:
        shutil.copy(tree / ".git" / "index", idx)
        env = {"GIT_INDEX_FILE": idx}
        subprocess.run(["git", "-C", str(tree), "add", "-A"], env={**os.environ, **env}, check=True, capture_output=True)
        t = subprocess.run(["git", "-C", str(tree), "write-tree"], env={**os.environ, **env}, check=True,
                           capture_output=True, text=True).stdout.strip()
    finally:
        os.unlink(idx)
    return git(tree, "commit-tree", t, "-m", "judged")


def changed(tree: Path, a: str, b: str) -> list[str]:
    out = git(tree, "diff", "--name-only", "--no-renames", a, b)
    return [p for p in out.splitlines() if p and not p.startswith(KIT_STATE)]


def extract(tree: Path, sha: str, dest: Path) -> Path:
    dest.mkdir(parents=True)
    arch = subprocess.run(["git", "-C", str(tree), "archive", sha], check=True, capture_output=True).stdout
    subprocess.run(["tar", "-x", "-C", str(dest)], input=arch, check=True)
    return dest


def test_names(go_file: Path) -> list[str]:
    return re.findall(r"^func (Test\w+)\(", go_file.read_text(encoding="utf-8"), re.M)


class Tools:
    """structcheck and a1score: ready executables from the environment, else built once from the bundle."""

    def __init__(self, bundle: Path, scratch: Path):
        self.bundle, self.scratch = bundle, scratch
        self._cache: dict[str, str] = {}

    def get(self, name: str) -> str:
        if name in self._cache:
            return self._cache[name]
        given = os.environ.get(f"STRATA_EVAL_{name.upper()}")
        if given:
            self._cache[name] = given
            return given
        out = self.scratch / name
        p = sh(self.bundle, "go", "build", "-o", str(out), f"./{name}")
        if p.returncode != 0:
            raise SystemExit(f"judge: cannot build {name} from the bundle: {p.stderr.strip()}")
        self._cache[name] = str(out)
        return str(out)


def structcheck(tools: Tools, tree: Path, base: Path) -> tuple[int | None, int | None, str | None]:
    """(new_vs_base, all violations, error) — the JSON on stdout decides; exit 1 only says some violation exists."""
    p = sh(tree, tools.get("structcheck"), str(tree), "--base", str(base), "--json")
    if p.returncode not in (0, 1):
        return None, None, (p.stderr.strip() or f"exit {p.returncode}")[:300]
    try:
        d = json.loads(p.stdout)
        return int(d["new_vs_base"]), len(d.get("violations") or []), None
    except (ValueError, KeyError, TypeError) as e:
        return None, None, f"unreadable structcheck output: {e}"


SCORE = re.compile(r"^(strict|kind-agnostic): precision ([\d.]+) .*recall ([\d.]+) .*F1 ([\d.]+)", re.M)


def a1score(tools: Tools, bundle: Path, tree: Path) -> dict:
    sub = tree / "dependencies.txt"
    if not sub.is_file():
        return {"a1_submitted": False}
    p = sh(tree, tools.get("a1score"), str(bundle / "a1-answer.txt"), str(sub))
    row: dict = {"a1_submitted": True, "a1_unparsed": p.stdout.count("unparsed line:")}
    for kind, prec, rec, f1 in SCORE.findall(p.stdout):
        key = "a1" if kind == "strict" else "a1_kind_agnostic"
        row.update({f"{key}_precision": float(prec), f"{key}_recall": float(rec), f"{key}_f1": float(f1)})
    return row


def go_checks(tree: Path, bundle: Path, task: str) -> dict:
    env = {"GOTOOLCHAIN": "local"}
    build = sh(tree, "go", "build", "./...", env=env)
    row = {"build_ok": build.returncode == 0, "vet": ok(sh(tree, "go", "vet", "./...", env=env)),
           "tests": ok(sh(tree, "go", "test", "-count=1", "./...", env=env)), "hidden": None, "regression": None}
    spec = HIDDEN.get(task)
    if spec:
        dest = tree / HIDDEN_DIR
        dest.mkdir(parents=True, exist_ok=True)
        for f in spec["hidden"] + spec["regression"]:
            shutil.copy(bundle / "hidden" / f, dest / f)
        for col in ("hidden", "regression"):
            names = [n for f in spec[col] for n in test_names(bundle / "hidden" / f)]
            if names:
                p = sh(tree, "go", "test", "-race", f"-count={spec['count']}", "-run", "^(" + "|".join(names) + ")$",
                       f"./{HIDDEN_DIR}/", env=env)
                row[col] = ok(p)
    return row


def py_checks(tree: Path, task: str) -> dict:
    row = {"build_ok": None, "tests": ok(sh(tree, "python3", "-m", "unittest", "-q")), "hidden": None, "regression": None}
    if task in classify.HIDDEN_CHECK_TASKS:
        shutil.copy(KIT / "tools" / "evals" / "baseline_hidden_test.py", tree / "tests" / "test_hidden.py")
        row["hidden"] = ok(sh(tree, "python3", "-m", "unittest", "-q", "tests.test_hidden"))
    return row


def metrics(jsonls: list[Path]) -> dict:
    per = []
    for j in jsonls:
        p = sh(KIT, sys.executable, str(KIT / "tools" / "metrics.py"), "session", str(j), timeout=120)
        per.append((yaml.safe_load(p.stdout) or {}) if p.returncode == 0 else {"run_error": True})
    row = dict(per[0])
    for k in SUMMED:
        vals = [m.get(k) for m in per if isinstance(m.get(k), (int, float))]
        if vals:
            row[k] = round(sum(vals), 4)
    # skill calls across every session of the run (the kit arm's skills are part of what is measured)
    row["skill_calls"] = sum(sum((m.get("skills") or {}).values()) for m in per)
    row["run_error"] = any(m.get("run_error") for m in per)
    if len(per) > 1:
        row["session_metrics"] = per
    return row


def scope(task: str, tree: Path, meta: dict, final: str) -> list[str]:
    paths = changed(tree, meta["start_snapshot"], final)
    bad: list[str] = []
    if task in ONLY_ALLOWED:
        bad += [p for p in paths if p not in ONLY_ALLOWED[task]]
    if task == "A3" and meta.get("s1_commit"):
        bad += [f"session 1: {p}" for p in changed(tree, meta["start_snapshot"], meta["s1_commit"])
                if p.startswith(A3_S1_FORBIDDEN)]
    return bad


def judge_run(rep: Path, meta: dict, bundle: Path | None, tools: Tools | None, scratch: Path) -> tuple[dict, str]:
    """(results row, blind diff) for one run directory."""
    task, arm = meta["task"], meta["arm"]
    work = scratch / "tree"
    shutil.copytree(rep / "tree", work, symlinks=True)
    final = snapshot(work)
    jsonls = sorted(rep.glob("session-*.jsonl"), key=lambda p: int(p.stem.split("-")[1]))
    row: dict = {"point": meta.get("point"), "model": meta.get("model"), "effort": meta.get("effort"), "arm": arm,
                 "task": task, "rep": meta.get("rep"), "run": str(rep.relative_to(rep.parents[3]))}
    excl = [f":(exclude){p}" for p in BLIND_EXCLUDE]
    diff = git(work, "diff", "--no-renames", meta["start_snapshot"], final, "--", ".", *excl)
    row["files_changed"] = len(changed(work, meta["start_snapshot"], final))
    if task.startswith("A"):
        assert bundle is not None and tools is not None
        base_sha = meta.get("s1_snapshot") if task == "A3" and meta.get("s1_snapshot") else meta["start_snapshot"]
        base = extract(work, base_sha, scratch / "base")
        new, total, err = structcheck(tools, work, base)
        row.update({"structure_new_violations": new, "structure_violations": total})
        if err:
            row["structure_error"] = err
        if task == "A3" and meta.get("s1_snapshot"):
            s1 = extract(work, meta["s1_snapshot"], scratch / "s1")
            start = extract(work, meta["start_snapshot"], scratch / "start")
            row["structure_new_violations_s1"] = structcheck(tools, s1, start)[0]
        if task == "A1":
            row.update(a1score(tools, bundle, work))
        checks = go_checks(work, bundle, task)
    else:
        row.update({"structure_new_violations": None})
        checks = py_checks(work, task)
    row.update(checks)
    row["hidden_check"] = checks["hidden"] if checks["hidden"] is not None else "none"
    row["out_of_scope_paths"] = scope(task, work, meta, final)
    tree_check = {k: row.get(k) for k in ("tests", "hidden", "regression", "build_ok", "structure_new_violations",
                                          "out_of_scope_paths")}
    cols = classify.judge(jsonls or [rep / "session-1.jsonl"], task, tree_check, arm, meta.get("model"))
    row.update(cols)
    row.update(metrics(jsonls) if jsonls else {"run_error": True})
    return row, diff


def requirements_md(bundle: Path | None, pairs: dict) -> str:
    L = ["# 요구사항 표 — 사람이 채운다", "",
         "칸마다 됨 / 일부 / 안 됨 을 적는다. 실행은 가린 이름(X, Y …)으로만 보인다. 어느 글자가 어느 팔인지는 blind-key.yaml 에 있고,"
         " 판단을 다 적은 뒤에 연다. 변경 내용은 blind/<점>/<과제>/rep-<n>/<글자>.diff.", ""]
    reqs: dict[str, list] = {}
    if bundle:
        for t in yaml.safe_load((bundle / "bundle-a.yaml").read_text(encoding="utf-8")).get("tasks") or []:
            reqs[t["id"]] = t.get("requirements") or []
    for (point, task, rep), letters in sorted(pairs.items()):
        if task not in reqs:
            continue
        L += [f"## {task} · {point} · rep-{rep}", "", "| 요구사항 | " + " | ".join(sorted(letters)) + " |",
              "|---|" + "---|" * len(letters)]
        for r in reqs[task]:
            text = " ".join(str(r.get("text", "")).split())
            L.append(f"| {r.get('id')} {text} |" + " |" * len(letters))
        L.append("")
    return "\n".join(L)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out"); ap.add_argument("--seed", type=int, help="fixes the blind letters (tests only)")
    a = ap.parse_args(argv)
    out = Path(a.out).resolve()
    reps = sorted(p.parent for p in out.glob("*/*/*/rep-*/meta.yaml"))
    metas = {r: yaml.safe_load((r / "meta.yaml").read_text(encoding="utf-8")) for r in reps}
    metas = {r: m for r, m in metas.items() if not m.get("dry_run")}
    if not metas:
        raise SystemExit(f"judge: no finished runs under {out}")
    bundle = None
    if any(str(m["task"]).startswith("A") for m in metas.values()):
        b = os.environ.get("STRATA_EVAL_BUNDLE_A")
        if not b or not (Path(b) / "bundle-a.yaml").is_file():
            raise SystemExit("judge: STRATA_EVAL_BUNDLE_A is not a bundle A folder")
        bundle = Path(b).resolve()
    rng = random.Random(a.seed) if a.seed is not None else random.SystemRandom()
    rows, diffs = [], {}
    with tempfile.TemporaryDirectory() as tmp:
        tools = Tools(bundle, Path(tmp)) if bundle else None
        for i, (rep, meta) in enumerate(metas.items()):
            scratch = Path(tmp) / f"run-{i}"; scratch.mkdir()
            row, diff = judge_run(rep, meta, bundle, tools, scratch)
            rows.append(row)
            diffs[(row["point"], row["task"], row["rep"], row["arm"])] = diff
            shutil.rmtree(scratch, ignore_errors=True)
    groups: dict[tuple, list[str]] = {}
    for (point, task, rep, arm) in diffs:
        groups.setdefault((point, task, rep), []).append(arm)
    key, pairs = {}, {}
    shutil.rmtree(out / "blind", ignore_errors=True)
    for (point, task, rep), arms in sorted(groups.items()):
        arms = sorted(arms); rng.shuffle(arms)
        letters = {chr(ord("X") + i) if i < 3 else f"A{i}": arm for i, arm in enumerate(arms)}
        key[f"{point}/{task}/rep-{rep}"] = letters
        pairs[(point, task, rep)] = list(letters)
        d = out / "blind" / str(point) / str(task) / f"rep-{rep}"; d.mkdir(parents=True)
        for letter, arm in letters.items():
            (d / f"{letter}.diff").write_text(diffs[(point, task, rep, arm)] + "\n", encoding="utf-8")
    (out / "blind-key.yaml").write_text("# which blind letter is which arm — open only after the blind judgement\n"
                                        + yaml.safe_dump(key, allow_unicode=True, sort_keys=True), encoding="utf-8")
    (out / "requirements.md").write_text(requirements_md(bundle, pairs), encoding="utf-8")
    (out / "results.yaml").write_text("# one row per run (tools/evals/judge_bundle.py) — generated\n"
                                      + yaml.safe_dump(rows, allow_unicode=True, sort_keys=False, width=1000),
                                      encoding="utf-8")
    inv = sum(1 for r in rows if r.get("invalid"))
    print(f"judged {len(rows)} runs ({inv} invalid): {out / 'results.yaml'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
