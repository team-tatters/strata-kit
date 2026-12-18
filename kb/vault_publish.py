"""vault-git publish — put this session's paths on the remote when the vault has diverged (order 2026.12.16-01 task-09).

A vault checkout is shared by every session on the machine. When it is ahead of its remote (local commits of several
sessions) and behind it (pushes from other machines), a plain push is refused, and rebasing or merging would rewrite
or settle files other sessions own (strata.handoff step 7). This publishes only the listed paths:

  1. fetch the remote branch;
  2. if the remote is an ancestor of HEAD, push HEAD as usual; if HEAD is already on the remote, there is nothing to do;
  3. otherwise, for each tracked file under the paths, compare HEAD, the remote tip and their fork point. A file whose
     HEAD content is already on the remote is skipped. A file the remote changed since the fork point, to something
     other than HEAD's content, is an overlap: nothing is pushed and the overlaps are listed (exit 3);
  4. build one commit on top of the remote tip with a temporary index — the remote tree plus HEAD's content of those
     files — and push it. The checkout, its index and HEAD are not touched; the local divergence stays for the sessions
     that own the other commits.

  python3 -m kb vault-git publish MESSAGE PATH [PATH...]     0 published or nothing to do · 2 usage · 3 overlap · 1 git failure

Paths are git pathspecs relative to the vault (directories and ':(exclude)…' work as in commit-push). Only committed
content is published: run commit-push (or commit) first. A file deleted locally is not deleted on the remote.
"""
from __future__ import annotations

import os
import subprocess
import sys
import tempfile
from pathlib import Path


def _git(vault: Path, *args: str, env: dict | None = None, check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(vault), *args], capture_output=True, text=True, check=check,
                          env={**os.environ, **(env or {})})


def _blob(vault: Path, rev: str, path: str) -> str | None:
    r = _git(vault, "rev-parse", "--verify", "--quiet", f"{rev}:{path}", check=False)
    return r.stdout.strip() or None


def _upstream(vault: Path) -> tuple[str, str]:
    """(remote, branch) of the checkout's upstream, else origin and the current branch."""
    r = _git(vault, "rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{u}", check=False)
    if r.returncode == 0 and "/" in r.stdout.strip():
        remote, branch = r.stdout.strip().split("/", 1)
        return remote, branch
    return "origin", _git(vault, "rev-parse", "--abbrev-ref", "HEAD").stdout.strip()


def publish(vault: Path, message: str, pathspecs: list[str]) -> int:
    remote, branch = _upstream(vault)
    fetched = _git(vault, "fetch", "--quiet", remote, branch, check=False)
    if fetched.returncode:
        print(f"vault-git publish: fetch failed — {fetched.stderr.strip()}", file=sys.stderr)
        return 1
    tip = _git(vault, "rev-parse", "FETCH_HEAD").stdout.strip()
    head = _git(vault, "rev-parse", "HEAD").stdout.strip()
    if _git(vault, "merge-base", "--is-ancestor", head, tip, check=False).returncode == 0:
        print("vault-git publish: nothing to publish — HEAD is already on the remote")
        return 0
    if _git(vault, "merge-base", "--is-ancestor", tip, head, check=False).returncode == 0:
        pushed = _git(vault, "push", "--quiet", remote, f"HEAD:{branch}", check=False)
        if pushed.returncode:
            print(f"vault-git publish: push failed — {pushed.stderr.strip()}", file=sys.stderr)
            return 1
        print(f"vault-git publish: pushed HEAD ({head[:8]}) — the remote was behind, no divergence")
        return 0

    base = _git(vault, "merge-base", head, tip).stdout.strip()
    listed = _git(vault, "ls-tree", "-r", "--name-only", "HEAD").stdout.splitlines()
    wanted = set(_git(vault, "ls-files", "--", *pathspecs).stdout.splitlines())
    files = [f for f in listed if f in wanted]
    take, overlaps = [], []
    for f in files:
        ours, theirs, was = _blob(vault, head, f), _blob(vault, tip, f), _blob(vault, base, f)
        if ours == theirs:
            continue
        if theirs != was:            # the remote changed it since the fork point, to something else
            overlaps.append(f)
        else:
            take.append(f)
    if overlaps:
        print("vault-git publish: refused — the remote also changed these files since the fork point "
              f"({base[:8]}); settle them with their owner session, nothing was pushed:", file=sys.stderr)
        for f in overlaps:
            print(f"  {f}", file=sys.stderr)
        return 3
    if not take:
        print("vault-git publish: nothing to publish — the listed paths already match the remote")
        return 0

    with tempfile.TemporaryDirectory() as tmp:
        env = {"GIT_INDEX_FILE": str(Path(tmp) / "index")}
        _git(vault, "read-tree", tip, env=env)
        for f in take:
            mode = _git(vault, "ls-tree", head, "--", f).stdout.split()[0]
            _git(vault, "update-index", "--add", "--cacheinfo", f"{mode},{_blob(vault, head, f)},{f}", env=env)
        tree = _git(vault, "write-tree", env=env).stdout.strip()
    commit = _git(vault, "commit-tree", tree, "-p", tip, "-m", message).stdout.strip()
    pushed = _git(vault, "push", "--quiet", remote, f"{commit}:refs/heads/{branch}", check=False)
    if pushed.returncode:
        print(f"vault-git publish: push failed (the remote may have moved again; run it once more) — "
              f"{pushed.stderr.strip()}", file=sys.stderr)
        return 1
    print(f"vault-git publish: pushed {commit[:8]} on {remote}/{branch} — {len(take)} file(s): " + ", ".join(take))
    print("vault-git publish: the checkout still diverges from the remote; the other local commits stay with the "
          "sessions that wrote them")
    return 0


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print("usage: python3 -m kb vault-git publish MESSAGE PATH [PATH...]", file=sys.stderr)
        return 2
    vault_env = os.environ.get("STRATA_VAULT", "")
    if not vault_env or not (Path(vault_env) / ".git").exists():
        print("vault-git publish: STRATA_VAULT is not set or is not a git repository", file=sys.stderr)
        return 2
    return publish(Path(vault_env), argv[0], argv[1:])


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
