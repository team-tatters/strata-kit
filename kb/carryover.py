"""The carry-over summary: the one file the next session reads (DEC-2026-12-10-07).

Session notes pile up for people to read and audit; the next session needs only what holds now. Measured 2026-12-10:
with eleven or twelve handoffs to read, the kit sessions' input tokens roughly doubled and the changes they made were
no more often right. So the handoff rewrites one summary — never appends to it — with five sections, at most 60 lines,
every item carrying where it comes from or marked as an assumption.

  python3 -m kb carryover path --project <id> [--project-dir <repo>]
  python3 -m kb carryover template [--locale en|ko]
  python3 -m kb carryover check <file>          exit 0 ok · 1 problems (listed)

The file lives in the vault at projects/<id>/sessions/carryover.md, or in the repository at .strata/local/carryover.md
when there is no vault.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

MAX_LINES = 60
MIN_LINES = 40   # reported, not failed: a young project has less to carry
# section key → the words either language's heading must carry
SECTIONS = (
    ("values", ("values in force", "지금 유효한 값")),
    ("rules", ("rules given only by instruction", "지시로만 받은 규칙")),
    ("choices", ("choices and assumptions", "일부러 한 선택과 가정")),
    ("open", ("open items", "열린 일")),
    ("next", ("next", "다음 할 일")),
)
SOURCE = re.compile(r"[\(\[](?:src|source|출처)\s*:\s*[^\)\]]+[\)\]]", re.I)
ASSUMPTION = re.compile(r"[\(\[](?:assumption|가정)[^\)\]]*[\)\]]", re.I)
TEMPLATES = {
    "en": """# Carry-over summary

Rewritten whole at every handoff. Each item says where it comes from — (src: DEC id | session date | file path) — or is marked (assumption).

## Values in force

- <a value that two or more places in the code rely on, and where it is set> (src: …)

## Rules given only by instruction

- <a rule that is not yet in any repository document; once written down, say where> (src: session …)

## Choices and assumptions

- <a choice made without asking, when another was possible> (assumption)

## Open items

- <what is blocked, why, and what unblocks it> (src: …)

## Next

- <one line>
""",
    "ko": """# 이어받기 요약

핸드오프마다 통째로 다시 쓴다. 줄마다 출처 — (출처: 결정 번호 | 세션 날짜 | 파일 경로) — 를 달거나 (가정) 으로 표시한다.

## 지금 유효한 값

- <코드 두 곳 이상이 기대는 값과 그 값이 정해진 위치> (출처: …)

## 지시로만 받은 규칙

- <저장소 문서에 아직 없는 규칙. 문서에 적었으면 어디에 적었는지> (출처: 세션 …)

## 일부러 한 선택과 가정

- <다른 선택지가 있었고 확인받지 않고 정한 것> (가정)

## 열린 일

- <막힌 것, 막힌 까닭, 풀리는 조건> (출처: …)

## 다음 할 일

- <한 줄>
""",
}


def carryover_path(project_id: str, project_dir: Path | None = None) -> Path:
    from kb import vault_root
    v = vault_root()
    if v and (v / "projects" / project_id).is_dir():
        return v / "projects" / project_id / "sessions" / "carryover.md"
    return (project_dir or Path.cwd()) / ".strata" / "local" / "carryover.md"


def _body(text: str) -> str:
    if text.startswith("---") and text.count("---") >= 2:
        return text.split("---", 2)[2]
    return text


def sections(text: str) -> dict[str, list[str]]:
    """Item lines per section key, in the order found; headings that match no section are ignored."""
    out: dict[str, list[str]] = {}
    cur = None
    for line in _body(text).splitlines():
        if line.startswith("## "):
            head = line[3:].strip().lower()
            cur = next((k for k, words in SECTIONS if any(head.startswith(w) for w in words)), None)
            if cur: out.setdefault(cur, [])
        elif cur and line.lstrip().startswith("- "):
            out[cur].append(line.strip())
    return out


def check(text: str) -> tuple[list[str], list[str]]:
    """(problems, notes). Problems fail the check."""
    problems, notes = [], []
    lines = _body(text).strip().splitlines()
    if len(lines) > MAX_LINES: problems.append(f"{len(lines)} lines > {MAX_LINES}: rewrite, do not append")
    elif len(lines) < MIN_LINES: notes.append(f"{len(lines)} lines (the usual size is {MIN_LINES}-{MAX_LINES})")
    found = sections(text)
    order = [k for k, _ in SECTIONS]
    missing = [k for k in order if k not in found]
    if missing: problems.append("missing sections: " + ", ".join(dict(SECTIONS)[k][0] for k in missing))
    if [k for k in found] != [k for k in order if k in found]: problems.append("sections out of order: " + ", ".join(dict(SECTIONS)[k][0] for k in order))
    for key in ("values", "rules", "choices", "open"):
        for item in found.get(key, []):
            if "<" in item and ">" in item and "…" in item: continue   # an untouched template line
            if not SOURCE.search(item) and not ASSUMPTION.search(item):
                problems.append(f"no source and not marked as an assumption: {item[:80]}")
    nxt = [i for i in found.get("next", []) if not ("<" in i and ">" in i)]
    if "next" in found and len(nxt) != 1: problems.append(f"'Next' holds {len(nxt)} items; it is one line")
    return problems, notes


def next_line(text: str) -> str | None:
    nxt = sections(text).get("next") or []
    return nxt[0][2:].strip() if nxt else None


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python3 -m kb carryover", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    pp = sub.add_parser("path"); pp.add_argument("--project", required=True); pp.add_argument("--project-dir")
    pt = sub.add_parser("template"); pt.add_argument("--locale", default="en", choices=sorted(TEMPLATES))
    pc = sub.add_parser("check"); pc.add_argument("file")
    a = ap.parse_args(argv)
    if a.cmd == "path":
        print(carryover_path(a.project, Path(a.project_dir) if a.project_dir else None)); return 0
    if a.cmd == "template":
        print(TEMPLATES[a.locale], end=""); return 0
    f = Path(a.file)
    if not f.is_file():
        print(f"carryover: no file at {f}"); return 1
    problems, notes = check(f.read_text(encoding="utf-8"))
    for n in notes: print("note:", n)
    for p in problems: print("PROBLEM:", p)
    print(f"carryover check: {len(problems)} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
