#!/usr/bin/env python3
"""Build the public projection of strata-kit (DEC-2026-11-02-07).

The development repository is the source of truth. This reads public/projection.yaml, takes the tracked files at a
revision (HEAD by default — never the working tree, so a projection is reproducible from one commit), keeps those
that match an include glob and no exclude glob, places the public-only files listed under `map`, and scans every
projected file — its path and its text — for the `deny` patterns. Any hit fails the build and is listed as
file:line, which is the to-do list for neutralising the development sources; nothing is rewritten here.

  python3 tools/project_public.py scan                  # deny hits only, nothing written
  python3 tools/project_public.py scan --rev WORKTREE   # the same over the working tree, while neutralising
  python3 tools/project_public.py build --out DIR       # write the projection into DIR (its .git is kept)
  python3 tools/project_public.py build --out DIR --test   # and run the test suites inside DIR
  python3 tools/project_public.py fingerprint public/docs/ko/<page>.md   # translated_from for its en/ja/zh/es/fr pages
  python3 tools/project_public.py preview --out DIR     # working tree, draft pages included — for building the site
                                                        # locally (DEC-2026-11-02-10); never publish a preview
  python3 tools/project_public.py notes NOTES.md --out DIR      # release-notes draft for the sync in DIR
  python3 tools/project_public.py release NOTES.md --out DIR    # check the notes; --publish creates the release

Every public sync gets a GitHub release (DEC-2026-12-18-01): tag v<plugin version> (0.1.<commit count>, what
`claude plugin` shows) at the sync commit, title "strata-kit <version>", notes written for readers — English first,
then Korean, with no order, task, decision or private pull request ids. `notes` drafts them from the commits since the
previous sync (read from DIR's .strata-projection.yaml history); `release` refuses notes with a deny pattern, an
internal id, a TODO left in, or a missing language, and refuses a sync that is not committed and pushed.

`build` refuses to write when there are deny hits or a ready Korean page lacks its current English translation.
Japanese, Chinese, Spanish and French pages never block it: a missing or stale one is listed under "docs translations"
and left out, and the site shows the English page in its place (DEC-2026-12-08-04). DIR keeps its .git directory; everything else in it is replaced,
and DIR/.strata-projection.yaml records the source revision and the file count.

`build` also generates the Claude Code plugin from the projected tree (tools/gen_claude_plugin.py, engine included) at
plugins/strata-kit, the independent manual skills at plugins/strata-workflows, and .claude-plugin/marketplace.json at the root, so the public repository is its own marketplace:
`claude plugin marketplace add <owner>/strata-kit` then `claude plugin install strata-kit@strata-kit`
(DEC-2026-12-09-08). The generated files are deny-scanned too — `scan` generates them into a temporary folder for that;
a file the plugin copies from the kit is allowed where its source path is allowed.
"""
from __future__ import annotations

import argparse
import fnmatch
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import yaml

KIT = Path(__file__).resolve().parents[1]
MANIFEST = "public/projection.yaml"


def git(repo: Path, *args: str, text: bool = True):
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=text, check=True).stdout


def matches(path: str, globs: list[str]) -> bool:
    return any(fnmatch.fnmatchcase(path, g) or (g.endswith("/**") and path.startswith(g[:-2])) for g in globs)


WORKTREE = "WORKTREE"   # scan the working tree (tracked and new files) — for neutralising; build only from a commit


def load_manifest(repo: Path, rev: str) -> dict:
    if rev == WORKTREE:
        return yaml.safe_load((repo / MANIFEST).read_text(encoding="utf-8")) or {}
    return yaml.safe_load(git(repo, "show", f"{rev}:{MANIFEST}")) or {}


def listed(repo: Path, rev: str) -> list[str]:
    if rev == WORKTREE:
        files = git(repo, "ls-files", "--cached", "--others", "--exclude-standard").splitlines()
        return [p for p in files if p and (repo / p).is_file()]
    return [p for p in git(repo, "ls-tree", "-r", "--name-only", rev).splitlines() if p]


def plan(repo: Path, rev: str = "HEAD", drafts: bool = False) -> tuple[dict, list[tuple[str, str]]]:
    """(manifest, [(source path, target path)]) for the tracked files at rev."""
    m = load_manifest(repo, rev)
    tracked = listed(repo, rev)
    inc, exc = m.get("include") or [], m.get("exclude") or []
    pairs = [(p, p) for p in tracked if matches(p, inc) and not matches(p, exc)]
    have = set(tracked)
    dpairs, m["_docs_problems"], m["_docs_translations"] = docs_plan(repo, rev, tracked, drafts)
    pairs += dpairs
    for src, dst in (m.get("map") or {}).items():
        if src.endswith("/**"):   # a whole folder (DEC-2026-11-02-10): public/site/** -> site/
            prefix = src[:-2]
            under = [p for p in tracked if p.startswith(prefix)]
            if not under:
                raise SystemExit(f"map source {src} has no tracked files at {rev}")
            pairs += [(p, dst.rstrip("/") + "/" + p[len(prefix):]) for p in under]
            continue
        if src not in have:
            raise SystemExit(f"map source {src} is not tracked at {rev}")
        pairs.append((src, dst))
    targets = [d for _, d in pairs]
    dup = sorted({d for d in targets if targets.count(d) > 1})
    if dup:
        raise SystemExit("two sources project to the same path: " + ", ".join(dup))
    return m, sorted(pairs, key=lambda x: x[1])


DOCS = "public/docs"


def front(text: str) -> dict:
    if not text.startswith("---"):
        return {}
    try:
        return yaml.safe_load(text.split("---", 2)[1]) or {}
    except yaml.YAMLError:
        return {}


def fingerprint(data: bytes) -> str:
    """The ko source fingerprint an en translation records as translated_from (first 12 hex of sha256)."""
    import hashlib
    return hashlib.sha256(data).hexdigest()[:12]


SOURCE, DEFAULT = "ko", "en"
FOLLOWERS = ("ja", "zh", "es", "fr")   # DEC-2026-12-08-04: published when current, otherwise the English page stands in


def target_of(loc: str) -> str:
    """Where a locale's pages go in the public tree: English at docs/ (the default), the others at docs/<locale>/."""
    return "docs/" if loc == DEFAULT else f"docs/{loc}/"


def docs_plan(repo: Path, rev: str, tracked: list[str], drafts: bool = False):
    """Public docs (DEC-2026-11-02-09, DEC-2026-12-08-04): (pairs, problems, translations).

    Ready ko pages go to docs/ko/, ready en pages to docs/ (English is the default), drafts stay out. A ready ko page
    needs its en page, and the en page's translated_from must match the ko content — otherwise the page is
    'translation pending' and the build stops. ja · zh · es · fr follow the same path and translated_from rule but do
    not stop the build: a page is published in that locale only when it exists, is marked ready and its
    translated_from matches the ready ko page; otherwise it is left out (the site shows the English page there with a
    'not translated yet' notice) and `translations` lists it per locale as missing or stale. Files that are not pages
    (images/) go with their locale whatever the pages' status (DEC-2026-11-02-10). drafts=True (preview) takes every
    page that exists and stops nothing; `translations` is still reported."""
    pairs, problems = [], []
    pages: dict[str, dict[str, str]] = {loc: {} for loc in (SOURCE, DEFAULT, *FOLLOWERS)}
    for p in tracked:
        for loc in pages:
            prefix = f"{DOCS}/{loc}/"
            if not p.startswith(prefix):
                continue
            rel = p[len(prefix):]
            if p.endswith(".md"):
                pages[loc][rel] = p
            else:
                pairs.append((p, target_of(loc) + rel))
    ko, en = pages[SOURCE], pages[DEFAULT]
    translations: dict[str, dict[str, list[str]]] = {loc: {"current": [], "missing": [], "stale": []} for loc in FOLLOWERS}
    ready_fp: dict[str, str] = {}
    for rel, src in sorted(ko.items()):
        data = read(repo, rev, src)
        if drafts or front(data.decode("utf-8", "replace")).get("status") == "ready":
            ready_fp[rel] = fingerprint(data)
    if drafts:
        pairs += [(p, f"docs/ko/{rel}") for rel, p in ko.items()]
        # an English page not written yet: the Korean draft stands in, so the preview's links still resolve
        pairs += [(en.get(rel, p), f"docs/{rel}") for rel, p in ko.items()]
        pairs += [(p, f"docs/{rel}") for rel, p in en.items() if rel not in ko]
    else:
        for rel, src in sorted(ko.items()):
            if rel not in ready_fp:
                continue
            pairs.append((src, f"docs/ko/{rel}"))
            if rel not in en:
                problems.append(f"translation pending: {src} is ready but {DOCS}/en/{rel} does not exist")
                continue
            fm = front(read(repo, rev, en[rel]).decode("utf-8", "replace"))
            if str(fm.get("translated_from", "")) != ready_fp[rel]:
                problems.append(f"translation pending: {DOCS}/en/{rel} was translated from {fm.get('translated_from') or 'nothing'}, "
                                f"the ko page is now {ready_fp[rel]} — re-translate, then set translated_from")
                continue
            if fm.get("status") == "ready":
                pairs.append((en[rel], f"docs/{rel}"))
            else:
                problems.append(f"translation pending: {DOCS}/en/{rel} is not marked ready")
    for loc in FOLLOWERS:
        for rel, fp in sorted(ready_fp.items()):
            src = pages[loc].get(rel)
            if src is None:
                translations[loc]["missing"].append(rel)
                continue
            fm = front(read(repo, rev, src).decode("utf-8", "replace"))
            current = str(fm.get("translated_from", "")) == fp and fm.get("status") == "ready"
            translations[loc]["current" if current else "stale"].append(rel)
            if current or drafts:
                pairs.append((src, f"docs/{loc}/{rel}"))
        if drafts:   # the preview shows every translation written, also those whose source page is not there
            pairs += [(p, f"docs/{loc}/{rel}") for rel, p in pages[loc].items() if rel not in ready_fp]
    return pairs, problems, translations


def translation_report(translations: dict) -> list[str]:
    """One line per follower locale: how many pages fall back to English, and which (missing, stale)."""
    lines = []
    for loc, t in translations.items():
        missing, stale = t["missing"], t["stale"]
        total = len(t["current"]) + len(missing) + len(stale)
        if not total:
            continue   # no ready Korean page yet: nothing to translate
        lines.append(f"  {loc}: {len(t['current'])} of {total} pages translated"
                     + (f", {len(missing)} missing, {len(stale)} stale — shown in English with a 'not translated yet' notice"
                        if missing or stale else ""))
        lines += [f"    stale    {DOCS}/{loc}/{rel}" for rel in stale]
        lines += [f"    missing  {DOCS}/{loc}/{rel}" for rel in missing]
    return lines


def read(repo: Path, rev: str, path: str) -> bytes:
    if rev == WORKTREE:
        return (repo / path).read_bytes()
    return git(repo, "show", f"{rev}:{path}", text=False)


def scan(repo: Path, rev: str, m: dict, pairs: list[tuple[str, str]]) -> list[dict]:
    rules = [(re.compile(d["pattern"], re.I), d) for d in m.get("deny") or []]
    hits = []
    for src, dst in pairs:
        data = read(repo, rev, src)
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError:
            text = None   # binary: the path is still scanned
        for rx, d in rules:
            if dst in (d.get("allow") or []):
                continue
            if rx.search(dst):
                hits.append({"file": dst, "line": 0, "pattern": d["pattern"], "why": d.get("why", ""), "text": dst})
            if text is None:
                continue
            for i, line in enumerate(text.splitlines(), 1):
                if rx.search(line):
                    hits.append({"file": dst, "line": i, "pattern": d["pattern"], "why": d.get("why", ""), "text": line.strip()[:160]})
    return hits


def scan_tree(out: Path, m: dict) -> list[dict]:
    """Deny scan over generated pages in the built tree (docs/**/reference)."""
    rules = [(re.compile(d["pattern"], re.I), d) for d in m.get("deny") or []]
    hits = []
    for p in sorted(out.glob("docs/**/reference/*.md")):
        rel = str(p.relative_to(out))
        for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            for rx, d in rules:
                if rel not in (d.get("allow") or []) and rx.search(line):
                    hits.append({"file": rel, "line": i, "why": d.get("why", ""), "text": line.strip()[:160]})
    return hits


def summary(hits: list[dict]) -> list[str]:
    by_dir: dict[str, set] = {}
    for h in hits:
        top = "/".join(h["file"].split("/")[:2]) if "/" in h["file"] else h["file"]
        by_dir.setdefault(top, set()).add(h["file"])
    L = [f"deny hits: {len(hits)} lines in {len({h['file'] for h in hits})} files"]
    L += [f"  {len(fs):4d} files  {d}" for d, fs in sorted(by_dir.items(), key=lambda kv: (-len(kv[1]), kv[0]))]
    return L


PLUGIN_DIR = "plugins/strata-kit"
MARKETPLACE = ".claude-plugin/marketplace.json"
PLUGIN_SOURCES = ("core/", "kb/", "tools/", "profiles/", "skills/", "pyproject.toml", "uv.lock", "LICENSE")   # what the generator may bundle


def _load(path: Path, name: str):
    import importlib.util
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod


def emit_plugin(repo: Path, rev: str, out: Path, pairs: list[tuple[str, str]]) -> dict | None:
    """Generate plugins/strata-kit and the root marketplace.json from the projected tree in out, with the generator
    the projection itself carries. Stamped with the source revision; versioned 0.1.<commit count> like a local build."""
    gen_file = out / "tools" / "gen_claude_plugin.py"
    if not gen_file.is_file():
        return None
    gen = _load(gen_file, "gen_claude_plugin_projected")
    # a commit is named by its sha, so the working tree's state never marks a projection -dev
    head = "HEAD" if rev == WORKTREE else git(repo, "rev-parse", rev).strip()
    core_rev = git(repo, "rev-parse", "--short=12", head).strip() + ("+worktree" if rev == WORKTREE else "")
    counts = gen.generate(out, out / PLUGIN_DIR, core_rev, gen.plugin_version(repo, head), files=[d for _, d in pairs])
    gen.write_marketplace(out, core_rev, "./" + PLUGIN_DIR, out / PLUGIN_DIR)
    # Earlier revisions and fixture repositories may only contain the original adapter.
    adapter = out / "adapters/claude/workflows.py"
    if adapter.is_file():
        workflows = _load(adapter, "projected_workflows")
        market = json.loads((out / MARKETPLACE).read_text(encoding="utf-8"))
        entry = workflows.generate(out, market["plugins"][0]["version"])
        market["plugins"].append(entry)
        (out / MARKETPLACE).write_text(json.dumps(market, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    counts["bytes"] = gen.tree_size(out / PLUGIN_DIR)
    return counts


def _allowed(rel: str, d: dict) -> bool:
    allow = d.get("allow") or []
    return rel in allow or (rel.startswith(PLUGIN_DIR + "/") and rel[len(PLUGIN_DIR) + 1:] in allow)


def scan_generated(out: Path, m: dict) -> list[dict]:
    """Deny scan over the generated plugin and marketplace (paths and text). A copied kit file is allowed where its
    source is: plugins/strata-kit/pyproject.toml takes pyproject.toml's allow."""
    rules = [(re.compile(d["pattern"], re.I), d) for d in m.get("deny") or []]
    files = [p for p in sorted((out / "plugins").rglob("*")) if p.is_file()] + ([out / MARKETPLACE] if (out / MARKETPLACE).is_file() else [])
    hits = []
    for p in files:
        rel = str(p.relative_to(out))
        try:
            text = p.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            text = ""
        for rx, d in rules:
            if _allowed(rel, d):
                continue
            if rx.search(rel):
                hits.append({"file": rel, "line": 0, "pattern": d["pattern"], "why": d.get("why", ""), "text": rel})
            for i, line in enumerate(text.splitlines(), 1):
                if rx.search(line):
                    hits.append({"file": rel, "line": i, "pattern": d["pattern"], "why": d.get("why", ""), "text": line.strip()[:160]})
    return hits


def plugin_scan(repo: Path, rev: str, m: dict, pairs: list[tuple[str, str]]) -> tuple[list[dict], dict | None]:
    """scan's view of the generated plugin: generate it into a temporary folder from the projected engine files."""
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        tmp = Path(d)
        for src, dst in pairs:
            if dst.startswith("adapters/claude/") or dst.startswith(PLUGIN_SOURCES[:5]) or dst in PLUGIN_SOURCES[5:]:
                (tmp / dst).parent.mkdir(parents=True, exist_ok=True)
                (tmp / dst).write_bytes(read(repo, rev, src))
        counts = emit_plugin(repo, rev, tmp, [(s_, d_) for s_, d_ in pairs if (tmp / d_).is_file()])
        return (scan_generated(tmp, m) if counts else []), counts


def build(repo: Path, rev: str, out: Path, pairs: list[tuple[str, str]], preview: bool = False) -> int:
    out.mkdir(parents=True, exist_ok=True)
    for child in out.iterdir():
        if child.name == ".git":
            continue
        shutil.rmtree(child) if child.is_dir() and not child.is_symlink() else child.unlink()
    for src, dst in pairs:
        target = out / dst
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(read(repo, rev, src))
        if rev == WORKTREE:
            target.chmod((repo / src).stat().st_mode & 0o777)
        elif git(repo, "ls-tree", rev, "--", src).split()[0] == "100755":
            target.chmod(0o755)
    # reference tables are generated from the projected sources themselves, so they match this revision exactly
    import importlib.util
    gen_file = out / "tools" / "gen_public_reference.py"
    gen = None
    if gen_file.is_file():
        spec = importlib.util.spec_from_file_location("gen_public_reference", gen_file)
        gen = importlib.util.module_from_spec(spec); spec.loader.exec_module(gen)
    for rel, text in (gen.generate(out).items() if gen else []):
        locale, rest = rel.split("/", 1)
        target = out / (target_of(locale) + rest)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
    plugin = emit_plugin(repo, rev, out, pairs)
    full = git(repo, "rev-parse", "HEAD" if rev == WORKTREE else rev).strip()
    (out / ".strata-projection.yaml").write_text(
        f"# generated by tools/project_public.py — do not edit; regenerate from the development repository\n"
        f"source_revision: {full}{' + working tree' if rev == WORKTREE else ''}\nfiles: {len(pairs)}\n"
        + (f"plugin: {PLUGIN_DIR} ({plugin['engine_files']} engine files, {plugin['skills']} skills, {plugin['bytes']} bytes)\n" if plugin else "")
        + ("preview: true   # draft pages included — not for publishing\n" if preview else ""), encoding="utf-8")
    return len(pairs)


def run_tests(out: Path) -> int:
    rc = 0
    for args in (["-m", "unittest", "discover", "-s", "kb/tests", "-t", "."], ["-m", "unittest", "discover", "-s", "tools/tests"]):
        p = subprocess.run([sys.executable, *args], cwd=out, capture_output=True, text=True)
        tail = (p.stdout + p.stderr).strip().splitlines()[-3:]
        print(f"{' '.join(args[2:5])}: exit {p.returncode} — " + " | ".join(tail))
        rc = rc or p.returncode
    return rc


RECORD = ".strata-projection.yaml"
# Internal references that mean nothing outside the development repository (DEC-2026-12-18-01): order and task ids,
# decision ids, pull request numbers of the private repository, and the draft's own to-do marker.
INTERNAL_REFS = [
    (r"\bDEC-\d{4}-\d{2}-\d{2}-\d+", "decision id"),
    (r"\d{4}\.\d{2}\.\d{2}-\d{2}", "order id"),
    (r"\btask-\d+", "task id"),
    (r"(?<![\w/])#\d+\b", "pull request number"),
    (r"(?:오더|order)\s+\d", "order reference"),
    (r"\bTODO\b", "draft marker left in"),
]
# a trailing parenthetical that only carries such references, e.g. "(오더 2026.12.17-01 task-02)"
_TRAILING_REF = re.compile(r"\s*\((?:[^()]*?(?:오더|order|task-\d|DEC-\d|#\d|PR\s*#?\d)[^()]*)\)\s*$", re.I)


def _record(text: str) -> str | None:
    m = re.search(r"^source_revision:\s*([0-9a-f]{7,40})", text or "", re.M)
    return m.group(1) if m else None


def _git_show(out: Path, ref: str) -> str:
    p = subprocess.run(["git", "-C", str(out), "show", f"{ref}:{RECORD}"], capture_output=True, text=True)
    return p.stdout if p.returncode == 0 else ""


def released_version(out: Path, ref: str | None = None) -> str:
    """The plugin version the public tree carries — at a commit (ref) or in the working tree (None)."""
    rel = f"{PLUGIN_DIR}/.claude-plugin/plugin.json"
    if ref is None:
        text = (out / rel).read_text(encoding="utf-8")
    else:
        text = subprocess.run(["git", "-C", str(out), "show", f"{ref}:{rel}"], capture_output=True, text=True, check=True).stdout
    return json.loads(text)["version"]


def sync_range(out: Path, since: str | None = None) -> tuple[str, str]:
    """(previous source revision, this source revision) for the sync in out. Before the commit the working tree's
    record is this sync and HEAD's the previous one; after it, HEAD's is this sync and HEAD~1's the previous one."""
    work = _record((out / RECORD).read_text(encoding="utf-8")) if (out / RECORD).is_file() else None
    head = _record(_git_show(out, "HEAD"))
    if work and work != head:
        cur, prev = work, head
    else:
        cur, prev = head, _record(_git_show(out, "HEAD~1"))
    if not cur:
        raise SystemExit(f"{out} has no {RECORD}: build the projection first")
    prev = since or prev
    if not prev:
        raise SystemExit("no previous sync recorded: give --since <development revision>")
    return prev, cur


def clean_subject(subject: str) -> str:
    """A commit subject without the trailing parenthetical of internal references."""
    return _TRAILING_REF.sub("", subject).strip()


def notes_draft(repo: Path, out: Path, since: str | None = None) -> str:
    """A release-notes draft for the sync in out (DEC-2026-12-18-01): the commits since the previous sync, cleaned of
    internal references, under English and Korean sections to be rewritten for readers. Never published as is —
    the TODO markers make `release` refuse it until they are gone."""
    prev, cur = sync_range(out, since)
    log = git(repo, "log", "--no-merges", "--format=%h %s", f"{prev}..{cur}").splitlines()
    version = released_version(out)
    lines = [f"<!-- strata-kit {version} · source {prev[:7]}..{cur[:7]} · {len(log)} commits — rewrite for readers, "
             f"English first then Korean; no order, task, decision or pull request ids; then remove every TODO -->", "",
             "<!-- commits (cleaned):"]
    lines += [f"  - {clean_subject(s.split(' ', 1)[1] if ' ' in s else s)}" for s in log]
    lines += ["-->", "", "Changes since the previous sync.", "", "## TODO: a heading per change readers notice", "- TODO", "",
              "---", "", "이전 동기화 이후 바뀐 것.", "", "- **TODO**: 읽는 사람이 알아챌 변화마다 한 줄", "",
              "Install / update: `claude plugin marketplace update strata-kit && claude plugin update strata-kit@strata-kit`", ""]
    return "\n".join(lines)


def check_notes(text: str, m: dict) -> list[str]:
    """Problems that keep release notes from being published: a deny pattern, an internal reference, a draft marker,
    or a missing English or Korean part."""
    body = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    probs = []
    for d in m.get("deny") or []:
        if re.search(d["pattern"], body, re.I):
            probs.append(f"deny pattern {d['pattern']} ({d.get('why', '')})")
    for pat, why in INTERNAL_REFS:
        hit = re.search(pat, body, re.I if why != "draft marker left in" else 0)
        if hit:
            probs.append(f"{why}: {hit.group(0)!r}")
    if not re.search(r"[A-Za-z]{4,}\s+[A-Za-z]{3,}", body):
        probs.append("no English part")
    if not re.search(r"[가-힣]", body):
        probs.append("no Korean part")
    return probs


def remote_slug(out: Path) -> str:
    url = git(out, "remote", "get-url", "origin").strip()
    m = re.search(r"[:/]([^/:]+/[^/]+?)(?:\.git)?$", url)
    if not m:
        raise SystemExit(f"cannot read owner/name from the origin of {out}: {url}")
    return m.group(1)


def release(repo: Path, out: Path, notes: Path, m: dict, publish: bool) -> int:
    """Check the notes and create the GitHub release v<plugin version> at the public HEAD (DEC-2026-12-18-01).
    The sync must be committed and pushed first; without --publish it only prints what it would run."""
    if git(out, "status", "--porcelain").strip():
        print(f"release refused: {out} has uncommitted changes — commit and push the sync first", file=sys.stderr)
        return 1
    head = git(out, "rev-parse", "HEAD").strip()
    remote = subprocess.run(["git", "-C", str(out), "ls-remote", "origin", "HEAD"], capture_output=True, text=True).stdout.split()
    if publish and (not remote or remote[0] != head):
        print(f"release refused: the public HEAD {head[:7]} is not on origin — push the sync first", file=sys.stderr)
        return 1
    probs = check_notes(notes.read_text(encoding="utf-8"), m)
    if probs:
        print("release refused: the notes are not ready", file=sys.stderr)
        for p in probs:
            print(f"  {p}", file=sys.stderr)
        return 1
    version = released_version(out, "HEAD")
    cmd = ["gh", "release", "create", f"v{version}", "-R", remote_slug(out), "--target", head,
           "--title", f"strata-kit {version}", "--notes-file", str(notes), "--latest"]
    print("notes: ok · " + " ".join(cmd))
    if not publish:
        print("(not published — add --publish)")
        return 0
    return subprocess.run(cmd).returncode


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("action", choices=["scan", "build", "preview", "fingerprint", "notes", "release"])
    ap.add_argument("path", nargs="?", help="fingerprint: a public/docs/ko page — prints the translated_from value for its translations; "
                    "notes: where to write the draft (default: print); release: the finished notes file")
    ap.add_argument("--since", help="notes: the development revision of the previous sync, when the public history does not say")
    ap.add_argument("--publish", action="store_true", help="release: create the release (otherwise only check and print)")
    ap.add_argument("--repo", default=str(KIT))
    ap.add_argument("--rev", default="HEAD")
    ap.add_argument("--out", help="build: the public working tree")
    ap.add_argument("--test", action="store_true", help="build: run kb and tools tests inside the projection")
    ap.add_argument("--all", action="store_true", help="scan: list every hit, not the first 40")
    a = ap.parse_args(argv)
    repo = Path(a.repo).resolve()
    if a.action == "fingerprint":
        if not a.path:
            ap.error("fingerprint needs a public/docs/ko page")
        print(fingerprint((repo / a.path).read_bytes()))
        return 0
    if a.action in ("notes", "release"):
        if not a.out:
            ap.error(f"{a.action} needs --out (the public working tree)")
        out = Path(a.out).resolve()
        if a.action == "notes":
            draft = notes_draft(repo, out, a.since)
            if a.path:
                Path(a.path).write_text(draft, encoding="utf-8")
                print(f"draft written to {a.path} — rewrite it, then: release {a.path} --out {a.out}")
            else:
                print(draft)
            return 0
        if not a.path:
            ap.error("release needs the notes file")
        return release(repo, out, Path(a.path), load_manifest(repo, a.rev), a.publish)
    if a.action == "preview":
        a.rev = WORKTREE
    m, pairs = plan(repo, a.rev, drafts=a.action == "preview")
    hits = scan(repo, a.rev, m, pairs)
    if a.action == "scan":
        phits, pc = plugin_scan(repo, a.rev, m, pairs)
        hits += phits
        if pc:
            print(f"plugin {PLUGIN_DIR}: {pc['engine_files']} engine files, {pc['skills']} skills, {pc['bytes'] / 1e6:.1f} MB (generated for the scan)")
    label = "working tree" if a.rev == WORKTREE else git(repo, "rev-parse", "--short", a.rev).strip()
    print(f"projection of {repo.name}@{label}: {len(pairs)} files")
    if hits:
        for line in summary(hits):
            print(line)
        for h in hits if a.all else hits[:40]:
            print(f"  {h['file']}:{h['line']}  [{h['why']}]  {h['text']}")
        if not a.all and len(hits) > 40:
            print(f"  … {len(hits) - 40} more (--all)")
    else:
        print("deny hits: 0")
    problems = m.get("_docs_problems") or []
    for pr in problems:
        print(f"  docs: {pr}")
    report = translation_report(m.get("_docs_translations") or {})
    if report:
        print("docs translations (ja · zh · es · fr — reported, never blocking):")
        for line in report:
            print(line)
    if a.action == "fingerprint":
        return 0
    if a.action == "scan":
        return 1 if hits or problems else 0
    if not a.out:
        ap.error("build needs --out")
    if a.rev == WORKTREE and a.action == "build":
        ap.error("build reads a commit, not the working tree — commit first (a projection must be reproducible)")
    if hits or problems:
        print("build refused: " + ("neutralise the deny hits" if hits else "") + (" and " if hits and problems else "")
              + ("finish the pending translations" if problems else "") + " in the development sources first", file=sys.stderr)
        return 1
    out = Path(a.out).resolve()
    if out == repo or repo in out.parents:
        ap.error("--out must be outside the development repository")
    n = build(repo, a.rev, out, pairs, preview=a.action == "preview")
    print(f"wrote {n} files to {out} (+ generated reference pages)")
    late = scan_tree(out, m) + scan_generated(out, m)
    if late:
        for h in late[:20]:
            print(f"  {h['file']}:{h['line']}  [{h['why']}]  {h['text']}")
        print("build failed: a generated page carries a deny hit — fix its source", file=sys.stderr)
        return 1
    return run_tests(out) if a.test else 0


if __name__ == "__main__":
    sys.exit(main())
