"""Registry commands (order 2026.12.18-01 task-01; quilt DEC-2026-12-18-01): add a repository whose SBOM the core makes,
mark one retired, list what is registered. The judgement and the record stay here; the Quilt hub only calls these.

  python3 -m kb security repo add --project P [--env repo] --checkout PATH [--ref R] [--json]
  python3 -m kb security repo remove --project P [--env repo] --reason TEXT [--json]
  python3 -m kb security repo list [--project P] [--json]
  python3 -m kb security repo remake --project P [--env repo] [--json]
  python3 -m kb security repo export --project P --env E --format cyclonedx|spdx [--out FILE] [--json]

add writes one target {project, environment, kind: sbom, checkout, ref} at the end of the targets of
$STRATA_VAULT/security/registry.yaml. The checkout must be the top folder of a git checkout on this machine — a remote
address is refused, and no login is ever written. The checkout must sit under the vault's parent folder and is
written as {workspace}/…, like the targets people write; one outside it is refused, so the registry never holds an
absolute path (DEC-2026-12-18-02). The same project/env (retired or not) is refused.

remove deletes nothing: it adds retired: <YYYY-MM-DD> and retired_reason to the target. The SBOM, the inventory and its
history stay where they are. There is no command that takes a target out of the file.

remake is `sbom make --force` for one registered target (order 2026.12.18-01 task-04): it makes the SBOM again from
the target's ref, never fetching. A retired target is refused (code 2) and nothing is made.

export is kb.security.export, handed the arguments as they are (see its docstring for the result line). A retired
target is still exported: export only reads, and the retired target's SBOM and list are still there.

The registry is a file people edit by hand, so it is changed line by line: every other line, comment and the order stay
exactly as they were, and the changed file is read back and compared before it replaces the old one. No command here
commits the vault.

--json prints one line {command, code, status, reason, …}; status is added · retired · listed · made · refused · failed
· unavailable (export: exported · refused · failed · unavailable). Exit code, as sbom make: 0 done · 1 failed · 2 refused
(arguments, registry) · 3 cannot make (no git here).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

import yaml

from kb.security import inventory as I
from kb.security import sbom as S

EXIT_OK, EXIT_FAILED, EXIT_REFUSED, EXIT_UNAVAILABLE = S.EXIT_OK, S.EXIT_FAILED, S.EXIT_REFUSED, S.EXIT_UNAVAILABLE
STATUS_OF_CODE = {EXIT_FAILED: "failed", EXIT_REFUSED: "refused", EXIT_UNAVAILABLE: "unavailable"}
LIST_FIELDS = ("project", "environment", "kind", "checkout", "ref", "sources", "retired", "retired_reason")

_URL = (re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*://"),          # https://, ssh://, git://, file://
        re.compile(r"^[^/\\\s:@]+@[^/\\\s:]+:"),             # git@host:owner/repo
        re.compile(r"^[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)+:"))    # host.tld:owner/repo
_TARGETS = re.compile(r"^targets\s*:(?P<rest>.*)$")


@dataclass
class Result:
    code: int
    status: str            # added · retired · listed · made · refused · failed · unavailable
    reason: str = ""
    data: dict = field(default_factory=dict)


class _Stop(Exception):
    def __init__(self, code: int, reason: str):
        super().__init__(reason)
        self.code, self.reason = code, reason


def _guard(fn, *args, **kw) -> Result:
    try:
        return fn(*args, **kw)
    except _Stop as e:
        return Result(e.code, STATUS_OF_CODE.get(e.code, "failed"), e.reason)


# ── the registry as lines ─────────────────────────────────────────────────────────────────────────────────────────

def _read(vault: Path) -> tuple[str, dict]:
    p = I.registry_path(vault)
    if not p.is_file():
        raise _Stop(EXIT_REFUSED, f"등록부가 없다 — {p}")
    text = p.read_text(encoding="utf-8")
    try:
        doc = yaml.safe_load(text) or {}
    except yaml.YAMLError as e:
        raise _Stop(EXIT_REFUSED, f"등록부를 yaml 로 읽을 수 없다 — {str(e).splitlines()[0]}") from None
    if not isinstance(doc, dict) or not isinstance(doc.get("targets") or [], list):
        raise _Stop(EXIT_REFUSED, "등록부의 targets 가 목록이 아니다")
    return text, doc


def _write(vault: Path, text: str) -> None:
    """Write beside, keep the file's mode, move into place."""
    p = I.registry_path(vault)
    tmp = p.with_name(f".{p.name}.{os.getpid()}.tmp")
    try:
        tmp.write_text(text, encoding="utf-8")
        shutil.copymode(p, tmp)
        os.replace(tmp, p)
    finally:
        tmp.unlink(missing_ok=True)


def _is_content(line: str) -> bool:
    s = line.strip()
    return bool(s) and not s.startswith("#")


def _eol(lines: list[str]) -> str:
    return "\r\n" if lines and lines[0].endswith("\r\n") else "\n"


def _insert(lines: list[str], at: int, new: list[str]) -> list[str]:
    """new lines go before index `at`; a last line without its line end gets one first."""
    eol = _eol(lines)
    out = list(lines)
    if at > 0 and not out[at - 1].endswith(("\n", "\r")):
        out[at - 1] += eol
    return out[:at] + [n + eol for n in new] + out[at:]


@dataclass
class _Block:
    key: int                         # the `targets:` line
    items: list[tuple[int, int]]     # per item: first line, one past its last content line
    indent: str                      # the item indent ("  " of "  - ")


def _block(lines: list[str]) -> _Block | None:
    """Where the targets list sits, by lines. None when the file has no `targets:` key."""
    key = next((i for i, l in enumerate(lines) if _TARGETS.match(l.rstrip("\r\n"))), None)
    if key is None:
        return None
    rest = _TARGETS.match(lines[key].rstrip("\r\n"))["rest"].split("#", 1)[0].strip()
    if rest and rest != "[]":
        raise _Stop(EXIT_REFUSED, "등록부의 targets 가 한 줄 꼴이라 줄 단위로 고칠 수 없다 — 블록 꼴(- 로 시작하는 줄)로 바꿔 둔다")
    end = key + 1
    while end < len(lines):
        l = lines[end]
        if _is_content(l) and not l[0].isspace() and not l.startswith("-"):
            break
        end += 1
    starts, indent = [], None
    for i in range(key + 1, end):
        m = re.match(r"^(\s*)-(\s|$)", lines[i])
        if m and (indent is None or m.group(1) == indent):
            indent = m.group(1) if indent is None else indent
            starts.append(i)
    items = []
    for n, s in enumerate(starts):
        stop = starts[n + 1] if n + 1 < len(starts) else end
        last = max(i for i in range(s, stop) if _is_content(lines[i]))
        items.append((s, last + 1))
    return _Block(key, items, indent if indent is not None else "  ")


def _targets_of(text: str) -> list:
    try:
        return (yaml.safe_load(text) or {}).get("targets") or []
    except yaml.YAMLError:
        return [None]


# ── checks ────────────────────────────────────────────────────────────────────────────────────────────────────────

def _name(value: str, what: str) -> str:
    if not S._NAME.match(value or ""):
        raise _Stop(EXIT_REFUSED, f"{what} 이름을 경로로 쓸 수 없다 — {value!r}")
    return value


def _scalar(value: str) -> str:
    """Plain when yaml reads it back as the same text, else double-quoted."""
    plain = re.fullmatch(r"[A-Za-z0-9._-]+", value) and yaml.safe_load(value) == value
    return value if plain else json.dumps(value, ensure_ascii=False)


def _checkout(vault: Path, given: str, runner, environ) -> tuple[Path, str]:
    """The checkout's real folder and how the registry writes it."""
    given = (given or "").strip()
    if not given:
        raise _Stop(EXIT_REFUSED, "checkout 이 비었다")
    if any(p.match(given) for p in _URL):
        raise _Stop(EXIT_REFUSED, f"원격 주소는 등록하지 않는다 — 이 기기에 받아 둔 git 체크아웃의 경로를 준다 ({given})")
    p = I.resolve(given, vault) if "{" in given else Path(given).expanduser()
    p = p.resolve()
    if not p.is_dir():
        raise _Stop(EXIT_REFUSED, f"checkout 폴더가 없다 — {p}")
    try:
        d = runner(["git", "-C", str(p), "rev-parse", "--show-toplevel"], S.git_env(environ), 30)
    except FileNotFoundError:
        raise _Stop(EXIT_UNAVAILABLE, "git 명령 없음") from None
    except subprocess.TimeoutExpired:
        raise _Stop(EXIT_FAILED, "git rev-parse 가 제때 끝나지 않았다") from None
    top = d.out.strip()
    if d.code != 0 or not top or Path(top).resolve() != p:
        raise _Stop(EXIT_REFUSED, f"checkout 이 git 체크아웃의 맨 위 폴더가 아니다 — {p}")
    ws = vault.resolve().parent
    try:
        written = "{workspace}/" + p.relative_to(ws).as_posix()
    except ValueError:   # DEC-2026-12-18-02: the registry holds no absolute path — it would break on another machine
        raise _Stop(EXIT_REFUSED, f"작업 폴더({{workspace}} = {ws}) 밖의 체크아웃은 등록하지 않는다 — 그 아래로 옮기거나 받아 둔다 ({p})") from None
    return p, written


# ── add · remove · list ───────────────────────────────────────────────────────────────────────────────────────────

def add(vault: Path, project: str, env: str, checkout: str, ref: str | None = None, *, today: date | None = None,
        runner=None, environ=None) -> Result:
    return _guard(_add, vault, project, env, checkout, ref, today or date.today(), runner or S.run,
                  os.environ if environ is None else environ)


def _add(vault, project, env, checkout, ref, today, runner, environ) -> Result:
    _name(project, "프로젝트")
    _name(env, "환경")
    ref = str(ref or S.DEFAULT_REF)
    if ref.startswith("-") or any(c.isspace() for c in ref):
        raise _Stop(EXIT_REFUSED, f"ref 로 쓸 수 없는 값 — {ref!r}")
    text, doc = _read(vault)
    found = S.find_target(doc, project, env)
    if found:
        state = f" (해제됨 {found.get('retired')})" if found.get("retired") else ""
        raise _Stop(EXIT_REFUSED, f"이미 등록된 대상 — {project}/{env}{state}")
    _, written = _checkout(vault, checkout, runner, environ)

    target = {"project": project, "environment": env, "kind": "sbom", "checkout": written, "ref": ref}
    lines = text.splitlines(keepends=True)
    blk = _block(lines)
    line = (f"- {{project: {_scalar(project)}, environment: {_scalar(env)}, kind: sbom, "
            f"checkout: {json.dumps(written, ensure_ascii=False)}, ref: {json.dumps(ref, ensure_ascii=False)}}}"
            f"   # {today.isoformat()} kb security repo add")
    if blk is None:
        new = _insert(lines, len(lines), ["targets:", "  " + line])
    else:
        if blk.items:
            at = blk.items[-1][1]
        else:
            lines[blk.key] = lines[blk.key].replace("[]", "", 1)
            at = blk.key + 1
        new = _insert(lines, at, [blk.indent + line])
    new_text = "".join(new)
    if _targets_of(new_text) != [*(doc.get("targets") or []), target]:
        raise _Stop(EXIT_FAILED, "고친 등록부를 다시 읽은 값이 기대와 다르다 — 등록부를 바꾸지 않았다")
    _write(vault, new_text)
    return Result(EXIT_OK, "added", "", {"project": project, "environment": env, "target": target,
                                         "registry": str(I.registry_path(vault))})


def remove(vault: Path, project: str, env: str, reason: str, *, today: date | None = None) -> Result:
    return _guard(_remove, vault, project, env, reason, today or date.today())


def _remove(vault, project, env, reason, today) -> Result:
    reason = (reason or "").strip()
    if not reason:
        raise _Stop(EXIT_REFUSED, "해제 까닭(--reason)이 비었다")
    text, doc = _read(vault)
    targets = doc.get("targets") or []
    idx = next((i for i, t in enumerate(targets) if isinstance(t, dict)
                and t.get("project") == project and t.get("environment") == env), None)
    if idx is None:
        raise _Stop(EXIT_REFUSED, f"등록에 없는 대상 — {project}/{env}")
    if targets[idx].get("retired"):
        raise _Stop(EXIT_REFUSED, f"이미 해제된 대상 — {project}/{env} ({targets[idx]['retired']})")
    lines = text.splitlines(keepends=True)
    blk = _block(lines)
    if blk is None or len(blk.items) != len(targets):
        raise _Stop(EXIT_REFUSED, "등록부의 targets 항목을 줄 단위로 가를 수 없다 — 사람이 고친다")

    day = today.isoformat()
    want = [*targets[:idx], {**targets[idx], "retired": day, "retired_reason": reason}, *targets[idx + 1:]]
    quoted = json.dumps(reason, ensure_ascii=False)
    first, stop = blk.items[idx]
    head = lines[first][len(blk.indent):]
    after_dash = head[1:]
    new_text = None
    if after_dash.lstrip().startswith("{"):
        # flow mapping: the closing brace is the last `}` that, given the two keys before it, reads back as wanted
        span = "".join(lines[first:stop])
        insert = f", retired: \"{day}\", retired_reason: {quoted}"
        for pos in reversed([i for i, c in enumerate(span) if c == "}"]):
            cand = "".join(lines[:first]) + span[:pos] + insert + span[pos:] + "".join(lines[stop:])
            if _targets_of(cand) == want:
                new_text = cand
                break
    else:
        key_indent = blk.indent + " " + re.match(r"^\s*", after_dash).group(0)
        new_text = "".join(_insert(lines, stop, [f"{key_indent}retired: \"{day}\"", f"{key_indent}retired_reason: {quoted}"]))
    if new_text is None or _targets_of(new_text) != want:
        raise _Stop(EXIT_FAILED, "고친 등록부를 다시 읽은 값이 기대와 다르다 — 등록부를 바꾸지 않았다")
    _write(vault, new_text)
    return Result(EXIT_OK, "retired", "", {"project": project, "environment": env, "retired": day,
                                           "retired_reason": reason, "registry": str(I.registry_path(vault))})


def remake(vault: Path, project: str, env: str, *, runner=None, environ=None, log=print) -> Result:
    """sbom make --force for one registered target; a retired or unknown target is refused before anything runs."""
    return _guard(_remake, vault, project, env, runner, environ, log)


def _remake(vault, project, env, runner, environ, log) -> Result:
    _, doc = _read(vault)
    target = S.find_target(doc, project, env)
    if not target:
        raise _Stop(EXIT_REFUSED, f"등록에 없는 대상 — {project}/{env}")
    if S.retired_of(target):
        raise _Stop(EXIT_REFUSED, f"해제된 대상 — {project}/{env} ({S.retired_of(target)}). 다시 만들지 않는다")
    o = S.make(vault, target, fetch=False, force=True, runner=runner, environ=environ, log=log)
    if o.code != EXIT_OK:
        return Result(o.code, o.status, o.reason)
    rec = o.record or {}
    return Result(EXIT_OK, o.status, o.reason, {"project": project, "environment": env,
                                                **{k: rec.get(k) for k in S.LOG_FIELDS},
                                                "sbom": str(o.path) if o.path else None})


def _plain(v):
    if isinstance(v, date):
        return v.isoformat()
    if isinstance(v, list):
        return [_plain(x) for x in v]
    return v


def list_targets(vault: Path, project: str | None = None) -> Result:
    return _guard(_list, vault, project)


def _list(vault, project) -> Result:
    _, doc = _read(vault)
    rows = [{k: _plain(t.get(k)) for k in LIST_FIELDS} for t in doc.get("targets") or []
            if isinstance(t, dict) and (project is None or t.get("project") == project)]
    return Result(EXIT_OK, "listed", "", {"targets": rows})


# ── command line ──────────────────────────────────────────────────────────────────────────────────────────────────

class _ArgError(Exception):
    pass


class _Parser(argparse.ArgumentParser):
    def error(self, message):
        raise _ArgError(message)


def _say(command: str, r: Result, as_json: bool, label: str = "") -> int:
    if as_json:
        print(json.dumps({"command": command, "code": r.code, "status": r.status, "reason": r.reason, **r.data},
                         ensure_ascii=False))
        return r.code
    if r.code != EXIT_OK:
        word = {"refused": "거부", "unavailable": "할 수 없음"}.get(r.status, "실패")
        print(f"{label + ': ' if label else ''}{word} — {r.reason}", file=sys.stderr)
        return r.code
    if r.status == "added":
        t = r.data["target"]
        print(f"{label}: 등록함 — kind sbom, checkout {t['checkout']}, ref {t['ref']}")
    elif r.status in ("made", "exists"):
        print(f"{label}: 다시 만듦 — 커밋 {str(r.data.get('commit'))[:12]} ({r.data.get('committed_at')}), "
              f"구성요소 {r.data.get('components')}, 이미지 {r.data.get('image')}\n  → {r.data.get('sbom')}")
    elif r.status == "retired":
        print(f"{label}: 해제함 — retired {r.data['retired']} ({r.data['retired_reason']}). 파일은 그대로 둔다")
    else:
        for t in r.data["targets"]:
            where = t["checkout"] or ", ".join(map(str, t["sources"] or [])) or "-"
            ref = f" @ {t['ref']}" if t["ref"] else ""
            state = f"  [해제 {t['retired']} — {t['retired_reason'] or ''}]" if t["retired"] else ""
            print(f"{t['project']}/{t['environment']}  {t['kind']}  {where}{ref}{state}")
    return r.code


def main(argv: list[str]) -> int:
    ap = _Parser(prog="python3 -m kb security", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    rp = sub.add_parser("repo").add_subparsers(dest="action", required=True)
    ad = rp.add_parser("add", help="이 기기의 git 체크아웃을 sbom 대상으로 등록한다")
    ad.add_argument("--project", required=True)
    ad.add_argument("--env", default=S.DEFAULT_ENV)
    ad.add_argument("--checkout", required=True, help="이 기기의 git 체크아웃 맨 위 폴더 (원격 주소는 거부)")
    ad.add_argument("--ref", help=f"만들 때 풀 ref (없으면 {S.DEFAULT_REF})")
    rm = rp.add_parser("remove", help="대상을 지우지 않고 해제 표시(retired · retired_reason)만 단다")
    rm.add_argument("--project", required=True)
    rm.add_argument("--env", default=S.DEFAULT_ENV)
    rm.add_argument("--reason", required=True)
    ls = rp.add_parser("list", help="등록된 대상과 해제 여부")
    ls.add_argument("--project")
    re_ = rp.add_parser("remake", help="sbom make --force 와 같다 — 등록된 대상의 SBOM 을 다시 만든다 (해제된 대상은 거부)")
    re_.add_argument("--project", required=True)
    re_.add_argument("--env", default=S.DEFAULT_ENV)
    rp.add_parser("export", add_help=False,
                  help="목록(SBOM 이 있으면 SBOM)을 CycloneDX 1.5 · SPDX 2.3 JSON 으로 낸다 — 읽기만 하므로 해제된 대상도 내보낸다")
    for p in (ad, rm, ls, re_):
        p.add_argument("--json", action="store_true", help="결과를 한 줄 JSON 으로")
    if argv[1:2] == ["export"]:
        from kb.security import export as E
        return E.main(argv[1:])
    as_json = "--json" in argv
    try:
        a = ap.parse_args(argv)
    except _ArgError as e:
        action = next((x for x in argv[1:2] if not x.startswith("-")), "")
        return _say(f"repo {action}".strip(), Result(EXIT_REFUSED, "refused", f"인자 — {e}"), as_json)
    command = f"repo {a.action}"
    from kb import vault_root
    vault = vault_root()
    if not vault:
        return _say(command, Result(EXIT_REFUSED, "refused", "STRATA_VAULT 없음"), a.json)
    if a.action == "add":
        r = add(vault, a.project, a.env, a.checkout, a.ref)
    elif a.action == "remove":
        r = remove(vault, a.project, a.env, a.reason)
    elif a.action == "remake":
        r = remake(vault, a.project, a.env, log=lambda m: print(m, file=sys.stderr) if not a.json else None)
    else:
        r = list_targets(vault, a.project)
    label = f"{a.project}/{a.env}" if a.action in ("add", "remove", "remake") else ""
    return _say(command, r, a.json, label)
