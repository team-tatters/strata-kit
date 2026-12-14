"""Records the machine leaves, so a claim in a handoff can be compared with what ran (DEC-2026-12-12-02).

What a session writes about itself is a report. These are written by the harness's hooks, with no part for the
model, into the project's .strata/local/ (never committed), and carried into the vault when the handoff is made:

  delivery   every time the session-start hook prints the header, one line says for which folder, on which harness,
             with what result (header, no profile here, failed). A session whose project has no line never got it.
  evidence   every test, check or build command the agent runs through its shell tool is appended with its outcome
             to .strata/local/verify/<session>.yaml — the same file tools/verify_evidence.py writes, with
             source: hook. No fingerprint: the hook does not know which files the command was about.

  python3 -m kb records delivered <project> --harness H --result R [--session S]     (called by the header)
  python3 -m kb records tool-hook                  stdin: the harness's after-tool-use JSON; always exits 0
  python3 -m kb records summary [--project-dir D] [--since YYYY-MM-DD] [--yaml]
  python3 -m kb records check-handoff <file> [--project-dir D]     0 ok · 1 a pass is claimed with no record of one

The summary is what the handoff carries: the commands that ran with how often they passed and failed, the header
deliveries, and the plan lines. The local files are deleted with the checkout; the summary stays in the vault.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

import yaml

LOCAL = Path(".strata") / "local"
DELIVERY = LOCAL / "delivery.yaml"
VERIFY = LOCAL / "verify"
PLAN = LOCAL / "plan.md"
TAIL_LINES = 12
PLAN_LINES = 12

# A command counts as evidence when it runs the project's tests, a checker or a build. Words, not exact commands:
# the same test run is spelled many ways (./gradlew test, npm run test, go test ./..., python -m unittest …).
KINDS = (
    ("test", re.compile(r"(?:^|[\s;&|(/])(?:gradlew?|mvnw?)\b[^;&|]*\b(?:test|check|verify)\b"
                        r"|\b(?:npm|pnpm|yarn|bun)\s+(?:run\s+)?(?:test|e2e)\b|\bnpx\s+(?:jest|vitest|playwright)\b"
                        r"|\b(?:jest|vitest|pytest|tox)\b|\bpython[\d.]*\s+-m\s+(?:unittest|pytest)\b"
                        r"|\bgo\s+test\b|\bcargo\s+(?:test|nextest)\b|\bswift\s+test\b|\bxcodebuild\b[^;&|]*\btest\b"
                        r"|\bnode\s+--test\b|\bdotnet\s+test\b|\bmake\s+(?:test|check)\b")),
    ("check", re.compile(r"\bgolangci-lint\b|\bgo\s+vet\b|\bcargo\s+clippy\b|\bdepcruise\b|\bdependency-cruiser\b"
                         r"|\bstructcheck\b|\bcheck-swift-layers\b|\bswiftlint\b|\beslint\b|\btsc\b[^;&|]*--noEmit"
                         r"|\bkb\b[^;&|]*\b(?:enforce|check-layer|link-check|coverage-gate)\b|\bcards_check\b|\bi18n_check\b"
                         r"|\bruff\b|\bmypy\b|\bktlint\b|\bdetekt\b")),
    ("build", re.compile(r"(?:^|[\s;&|(/])(?:gradlew?|mvnw?)\b[^;&|]*\b(?:build|assemble|compile\w*)\b"
                         r"|\b(?:npm|pnpm|yarn|bun)\s+(?:run\s+)?build\b|\bgo\s+build\b|\bcargo\s+(?:build|check)\b"
                         r"|\bswift\s+build\b|\bxcodebuild\b|\bmake\s+build\b")),
)


def kind_of(command: str) -> str | None:
    for name, rx in KINDS:
        if rx.search(command):
            return name
    return None


def project_root(start: Path) -> Path | None:
    """The nearest folder upward that holds .strata/profile.yaml — the hooks run in every project, and write nothing
    in one that strata does not run in."""
    d = start.resolve()
    for folder in (d, *d.parents):
        if (folder / ".strata" / "profile.yaml").is_file():
            return folder
    return None


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _load(path: Path, key: str) -> dict:
    data = {}
    if path.is_file():
        try:
            data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        except Exception:
            data = {}
    if not isinstance(data.get(key), list):
        data[key] = []
    return data


def _dump(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(data, allow_unicode=True, sort_keys=False, width=1000), encoding="utf-8")


def delivered(project: Path, harness: str, result: str, session: str | None = None, cwd: str | None = None) -> None:
    """One line per header the session-start hook printed for this project."""
    path = project / DELIVERY
    data = _load(path, "deliveries")
    data["deliveries"].append({"at": _now(), "harness": harness, "result": result,
                               **({"session": session} if session else {}), **({"cwd": cwd} if cwd else {})})
    data["deliveries"] = data["deliveries"][-200:]
    _dump(path, data)


def _session_file(project: Path, session: str | None) -> Path:
    """The evidence file of this session: the harness's session id when the hook has one, else the newest active
    file's name (what tools/verify_evidence.py uses), else 'default'."""
    if not session:
        active = project / LOCAL / "active"
        files = sorted(active.glob("*.yaml"), key=lambda f: f.stat().st_mtime, reverse=True) if active.is_dir() else []
        session = files[0].stem if files else "default"
    return project / VERIFY / f"{re.sub(r'[^A-Za-z0-9._-]', '_', session)}.yaml"


def append_evidence(project: Path, session: str | None, command: str, exit_code: int | None, outcome: str,
                    tail: str = "", harness: str = "") -> Path | None:
    kind = kind_of(command)
    if kind is None:
        return None
    path = _session_file(project, session)
    data = _load(path, "entries")
    data.setdefault("session", path.stem)
    data["entries"].append({"at": _now(), "command": command.strip()[:500], "kind": kind, "outcome": outcome,
                            **({"exit_code": exit_code} if exit_code is not None else {}), "source": "hook",
                            **({"harness": harness} if harness else {}),
                            **({"output_tail": tail} if tail else {})})
    _dump(path, data)
    return path


def _text(v) -> str:
    if isinstance(v, str):
        return v
    if isinstance(v, list):
        return "\n".join(_text(x) for x in v)
    if isinstance(v, dict):
        return "\n".join(_text(v[k]) for k in ("stdout", "stderr", "output", "text", "content", "error") if v.get(k))
    return "" if v is None else str(v)


PASS_MARK = re.compile(r"BUILD SUCCESSFUL|\bOK\b|\b0 (?:failed|failures|errors)\b|\bpassed\b|^ok\s|test result: ok", re.M)
FAIL_MARK = re.compile(r"BUILD FAILED|\bFAILED\b|\bFAIL\b|\b[1-9]\d* (?:failed|failures|errors)\b|test result: FAILED|Traceback \(most recent", re.M)


SHELL_TOOLS = ("bash", "shell", "run_shell_command", "run_command", "exec", "local_shell")


def read_tool_event(ev: dict, harness: str = "") -> tuple[str, int | None, str, str] | None:
    """(command, exit code or None, outcome, output tail) from an after-tool-use event, or None when it is not a
    shell command. Outcome is passed, failed or unknown.

    What each harness sends was read with a logging hook on 2026-12-12, for a command that exits 3 and one that
    exits 0:

      Claude Code   exit 0 → PostToolUse, tool_response {stdout, stderr, interrupted, …}, no exit code;
                    non-zero → PostToolUseFailure, error "Exit code 3\n<output>". The event name tells pass from fail.
      Codex 0.174   both → PostToolUse, tool_name Bash, tool_input {command}, tool_response the output as a string.
                    No exit code and no failure event: only the output can tell, and when it shows neither a pass
                    nor a failure the outcome is unknown.
      Antigravity   both → PostToolUse, toolCall {name run_command, args {CommandLine}}, result
      1.5.28        "Command exited with code 3.\n\nCommand output:\n…". The exit code is in the text.

    A pipeline hides the first command's exit code (gradle test | tail exits 0 when the tests fail): for a command
    with a pipe the output decides, in every harness. The hook says unknown rather than guess."""
    call = ev.get("toolCall") if isinstance(ev.get("toolCall"), dict) else {}
    tool = str(ev.get("tool_name") or ev.get("tool") or call.get("name") or "")
    if tool and tool.lower() not in SHELL_TOOLS:
        return None
    inp = ev.get("tool_input") or ev.get("input") or call.get("args") or {}
    if isinstance(inp, str):
        try:
            inp = json.loads(inp)
        except ValueError:
            inp = {"command": inp}
    command = (inp.get("command") or inp.get("CommandLine") or inp.get("cmd")) if isinstance(inp, dict) else None
    if isinstance(command, list):
        command = " ".join(str(x) for x in command)
    if not command or not isinstance(command, str):
        return None
    resp = ev.get("tool_response") if "tool_response" in ev else ev.get("result", ev.get("tool_output", ev.get("output")))
    event = str(ev.get("hook_event_name") or ev.get("hookEventName") or ev.get("event") or "")
    text = _text(resp) or _text(ev.get("error"))
    code = None
    if isinstance(resp, dict):
        for k in ("exit_code", "exitCode", "returncode"):
            if isinstance(resp.get(k), int) and not isinstance(resp.get(k), bool):
                code = resp[k]; break
    if code is None:
        m = re.match(r"\s*(?:Exit code|Command exited with code) (\d+)", _text(ev.get("error")) or text)
        if m:
            code = int(m.group(1))
    interrupted = ev.get("is_interrupt") is True or (isinstance(resp, dict) and resp.get("interrupted") is True)
    piped = bool(re.search(r"(?<!\|)\|(?!\|)", command))
    if interrupted:
        outcome = "unknown"
    elif code is not None and not piped:
        outcome = "passed" if code == 0 else "failed"
    elif event == "PostToolUseFailure":
        outcome = "failed"
    elif event == "PostToolUse" and harness == "claude-code" and not piped:
        outcome = "passed"; code = 0   # Claude Code sends a failing command as another event
    else:   # a pipe, or a harness that sends no exit code: the output decides
        outcome = "failed" if FAIL_MARK.search(text) else ("passed" if PASS_MARK.search(text) else "unknown")
        code = None
    tail = "\n".join(text.rstrip("\n").splitlines()[-TAIL_LINES:])[-2000:]
    return command, code, outcome, tail


_CD = re.compile(r"""(?:^|&&|;|\|\|)\s*cd\s+("[^"]+"|'[^']+'|[^\s;&|]+)""")


def command_dirs(command: str, base: str) -> list[str]:
    """The folders a shell command moved into with `cd <dir>` before it ran, last one first — the command ran there,
    not in the session's folder (order 2026.12.13-02: a vault session's `cd <repo> && <test>` was never recorded)."""
    out = []
    for m in _CD.finditer(command or ""):
        d = m.group(1).strip("'\"")
        p = Path(os.path.expanduser(d))
        out.append(str(p if p.is_absolute() else Path(base) / p))
    return out[::-1]


def tool_hook(raw: str, cwd: Path, harness: str = "") -> Path | None:
    try:
        ev = json.loads(raw) if raw.strip() else {}
    except ValueError:
        return None
    if not isinstance(ev, dict):
        return None
    got = read_tool_event(ev, harness)
    if got is None:
        return None
    base = str(ev.get("cwd") or cwd)
    places = [*command_dirs(got[0], base), ev.get("cwd"), *(ev.get("workspacePaths") or []), str(cwd)]   # Antigravity: the workspace may not be the cwd
    project = next((r for r in (project_root(Path(x)) for x in places if isinstance(x, str) and x) if r is not None), None)
    if project is None:
        return None
    command, code, outcome, tail = got
    session = str(ev.get("session_id") or ev.get("conversationId") or "") or None
    return append_evidence(project, session, command, code, outcome, tail, harness)


def _since(at: str, since: str | None) -> bool:
    return not since or str(at)[:10] >= since


def summary(project: Path, since: str | None = None) -> dict:
    """What the handoff carries into the vault. Only counts, times and the plan lines: no output, no file content."""
    out: dict = {"evidence": [], "deliveries": {}, "plan": []}
    by: dict[str, dict] = {}
    vdir = project / VERIFY
    for f in sorted(vdir.glob("*.yaml")) if vdir.is_dir() else []:
        for e in _load(f, "entries")["entries"]:
            if not isinstance(e, dict) or not _since(e.get("at", ""), since):
                continue
            cmd = str(e.get("command", ""))
            if e.get("outcome") in ("passed", "failed", "unknown"):
                outcome = e["outcome"]
            else:   # an entry of tools/verify_evidence.py: it has the exit code
                outcome = "passed" if e.get("exit_code") == 0 else "failed"
            row = by.setdefault(cmd, {"command": cmd, "kind": e.get("kind") or kind_of(cmd) or "recorded",
                                      "runs": 0, "passed": 0, "failed": 0, "unknown": 0, "source": set()})
            row["runs"] += 1; row[outcome] += 1
            row["last"] = outcome; row["last_at"] = e.get("at")
            row["source"].add(e.get("source") or "recorder")
    for row in by.values():
        row["source"] = "+".join(sorted(row["source"]))
        if not row["unknown"]:
            del row["unknown"]
        out["evidence"].append(row)
    out["evidence"].sort(key=lambda r: str(r.get("last_at")))
    ds = [d for d in _load(project / DELIVERY, "deliveries")["deliveries"] if isinstance(d, dict) and _since(d.get("at", ""), since)]
    counts: dict[str, int] = {}
    for d in ds:
        k = f"{d.get('harness') or 'unknown'}: {d.get('result') or '?'}"
        counts[k] = counts.get(k, 0) + 1
    out["deliveries"] = counts
    plan = project / PLAN
    if plan.is_file():
        lines = [l.rstrip() for l in plan.read_text(encoding="utf-8", errors="replace").splitlines() if l.strip()]
        out["plan"] = lines[:PLAN_LINES] + ([f"… ({len(lines) - PLAN_LINES} more lines)"] if len(lines) > PLAN_LINES else [])
    return out


def has_pass(s: dict) -> bool:
    return any(r.get("kind") in ("test", "recorded") and r.get("passed") for r in s.get("evidence") or [])


def summary_block(s: dict) -> str:
    """The yaml block a handoff shows under its machine-records section."""
    return yaml.safe_dump({"machine_records": s}, allow_unicode=True, sort_keys=False, width=1000).rstrip()


def _yaml_blocks(body: str) -> dict:
    out: dict = {}
    for b in re.findall(r"```yaml\n(.*?)```", body, re.S):
        try:
            d = yaml.safe_load(b)
        except Exception:
            continue
        if isinstance(d, dict):
            out.update(d)
    return out


def handoff_problems(text: str, project: Path | None = None) -> list[str]:
    """A completed item that says tests_passed: true needs a record of a test that passed — in the handoff's own
    machine_records block, or still in the project's local files. A claim with neither is named."""
    blocks = _yaml_blocks(text)
    claims = [str(i.get("description", ""))[:70] for i in (blocks.get("completed") or [])
              if isinstance(i, dict) and i.get("tests_passed") is True]
    if not claims:
        return []
    carried = blocks.get("machine_records") if isinstance(blocks.get("machine_records"), dict) else None
    if carried and has_pass(carried):
        return []
    m = re.search(r"^created:\s*['\"]?(\d{4}-\d{2}-\d{2})", text, re.M)
    if project is not None and has_pass(summary(project, m.group(1) if m else None)):
        return []
    where = "the handoff carries no machine_records block" if carried is None else "its machine_records block has no test that passed"
    return [f"tests_passed: true on {len(claims)} completed item(s), but {where} — nothing the machine wrote shows a test "
            f"that ran and passed (first: {claims[0]!r}). Run the tests through the agent's shell, or write tests_passed: false / leave it out"]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="kb records", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="action", required=True)
    d = sub.add_parser("delivered"); d.add_argument("project"); d.add_argument("--harness", default="unknown")
    d.add_argument("--result", required=True); d.add_argument("--session"); d.add_argument("--cwd")
    t = sub.add_parser("tool-hook"); t.add_argument("--harness", default="")
    s = sub.add_parser("summary"); s.add_argument("--project-dir", default="."); s.add_argument("--since"); s.add_argument("--yaml", action="store_true")
    c = sub.add_parser("check-handoff"); c.add_argument("file"); c.add_argument("--project-dir")
    a = ap.parse_args(argv)
    if a.action == "delivered":
        root = project_root(Path(a.project))
        if root is not None:
            delivered(root, a.harness, a.result, a.session, a.cwd)
        return 0
    if a.action == "tool-hook":
        try:
            tool_hook(sys.stdin.read(), Path.cwd(), a.harness)
        except Exception as ex:   # a hook never breaks the session
            print(f"strata: evidence hook skipped — {ex}", file=sys.stderr)
        return 0
    if a.action == "summary":
        root = project_root(Path(a.project_dir)) or Path(a.project_dir).resolve()
        sm = summary(root, a.since)
        if a.yaml:
            print(summary_block(sm))
        else:
            for r in sm["evidence"]:
                print(f"{r['kind']:5} runs {r['runs']} · passed {r['passed']} · failed {r['failed']}"
                      + (f" · unknown {r['unknown']}" if r.get("unknown") else "") + f" · last {r.get('last')} {r.get('last_at')} · {r['command'][:100]}")
            if not sm["evidence"]:
                print("no test, check or build was recorded")
            print("header deliveries: " + (", ".join(f"{k} ×{v}" for k, v in sm["deliveries"].items()) or "none recorded"))
        return 0
    text = Path(a.file).read_text(encoding="utf-8")
    problems = handoff_problems(text, project_root(Path(a.project_dir)) if a.project_dir else None)
    for p in problems:
        print(p, file=sys.stderr)
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
