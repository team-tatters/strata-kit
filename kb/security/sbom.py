"""Make a repository's SBOM (order 2026.11.11-01 task-02; quilt DEC-2026-11-11-01): resolve the registry target's ref to
one commit, take that commit's content out of git into a temporary folder, run the SBOM image (kb/security/sbom_image)
on it and place the checked result outside git.

  python3 -m kb security sbom make --project P [--env repo] [--ref R] [--fetch] [--force]

Reads the target {project, environment, kind: sbom, checkout, ref[, repo]} from $STRATA_VAULT/security/registry.yaml and
writes two files, both under a folder git ignores:

  $STRATA_VAULT/.kb/security/sbom/<project>/<env>.cdx.json    the latest result
  $STRATA_VAULT/.kb/security/sbom/<project>/<env>.log.jsonl   one line per result made:
                                                              {made_at, commit, committed_at, image, network, components, sha256}

The checkout is only read: git rev-parse, show and archive, plus one read of the origin address when the target has no
`repo`; git fetch only with --fetch. Files of the working copy are never read. The container gets the content read-only,
no network unless the content has a go.mod, and three facts (repository, commit, commit time) — nothing of the caller's
environment. The same commit with the same image is not made again (--force does). A target `repo remove` marked
retired is refused (code 2) and its files are left as they are.

Exit code: 0 made or already there · 1 failed · 2 refused (arguments, registry) · 3 cannot make (no docker, daemon
down, no checkout). Only a made result changes the two files.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath

EXIT_OK, EXIT_FAILED, EXIT_REFUSED, EXIT_UNAVAILABLE = 0, 1, 2, 3

IMAGE_DIR = Path(__file__).resolve().parent / "sbom_image"
IMAGE_REPOSITORY = "strata-sbom"
DEFAULT_ENV = "repo"
DEFAULT_REF = "origin/main"
NETWORK_ON, NETWORK_OFF = "on", "none"
LOG_FIELDS = ("made_at", "commit", "committed_at", "image", "network", "components", "sha256")

# What the container is told. Nothing else is handed in, and none of these is a login.
CONTAINER_ENV = ("SBOM_REPO", "SBOM_COMMIT", "SBOM_COMMITTED_AT", "SBOM_NETWORK")
# What the docker client itself needs from the caller to find its daemon. The rest of the caller's environment stays out.
DOCKER_CLIENT_ENV = ("PATH", "HOME", "DOCKER_HOST", "DOCKER_CONTEXT", "DOCKER_CONFIG", "DOCKER_CERT_PATH", "DOCKER_TLS_VERIFY", "XDG_RUNTIME_DIR")

_NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")
_REPO = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
_COMMIT = re.compile(r"^[0-9a-f]{40}([0-9a-f]{24})?$")
_SKIP_DIRS = {"node_modules"}   # the image does not look inside these either (sbom_image/lib/make-detect.mjs)
_TIMEOUT = {"git": 120, "fetch": 600, "docker": 60, "build": 1800, "run": 1800}


# ── where the result lives ────────────────────────────────────────────────────────────────────────────────────────

def sbom_root(vault: Path) -> Path:
    return vault / ".kb" / "security" / "sbom"


def result_path(vault: Path, project: str, env: str = DEFAULT_ENV) -> Path:
    """The latest SBOM made for this target."""
    return sbom_root(vault) / project / f"{env}.cdx.json"


def log_path(vault: Path, project: str, env: str = DEFAULT_ENV) -> Path:
    return sbom_root(vault) / project / f"{env}.log.jsonl"


def last_made(vault: Path, project: str, env: str = DEFAULT_ENV) -> dict | None:
    """The last line of the made log ({made_at, commit, committed_at, image, network, components, sha256}), or None
    when nothing was made yet. A line that is not a JSON object is passed over."""
    p = log_path(vault, project, env)
    if not p.is_file():
        return None
    for line in reversed(p.read_text(encoding="utf-8").splitlines()):
        try:
            rec = json.loads(line)
        except ValueError:
            continue
        if isinstance(rec, dict):
            return rec
    return None


# ── what a result says of itself ──────────────────────────────────────────────────────────────────────────────────

HEAD_FILE_FIELDS = ("repo", "commit", "committed_at", "generated_at")
HEAD_FIELDS = (*HEAD_FILE_FIELDS, "made_by", "image", "network", "last_made_at")
MADE_BY_IMAGE, MADE_BY_FILE = "image", "file"


def read_head(path: Path) -> dict:
    """What one CycloneDX file says of where it comes from, by its standard fields alone: repo (metadata.component.name
    when it is an owner/repo), commit (pedigree.commits[0].uid, else metadata.component.version when that is a commit
    id), committed_at (pedigree.commits[0].committer.timestamp), generated_at (metadata.timestamp). A value the file
    does not carry is None — nothing is filled in from elsewhere."""
    out = dict.fromkeys(HEAD_FILE_FIELDS)
    try:
        doc = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return out
    meta = doc.get("metadata") if isinstance(doc, dict) else None
    meta = meta if isinstance(meta, dict) else {}
    comp = meta.get("component") if isinstance(meta.get("component"), dict) else {}
    commits = (comp.get("pedigree") or {}).get("commits") if isinstance(comp.get("pedigree"), dict) else None
    first = commits[0] if isinstance(commits, list) and commits and isinstance(commits[0], dict) else {}
    committer = first.get("committer") if isinstance(first.get("committer"), dict) else {}

    def text(v):
        return v.strip() if isinstance(v, str) and v.strip() else None
    name, version = text(comp.get("name")), text(comp.get("version"))
    out["repo"] = name if name and _REPO.match(name) else None
    out["commit"] = text(first.get("uid")) or (version if version and _COMMIT.match(version) else None)
    out["committed_at"] = text(committer.get("timestamp"))
    out["generated_at"] = text(meta.get("timestamp"))
    return out


def head(vault: Path, target: dict, paths: list[Path]) -> dict:
    """The `sbom:` head of an inventory built from CycloneDX files: {repo, commit, committed_at, generated_at, made_by,
    image, network, last_made_at}.

    The first four come from the files. With several files a value is written only when every file says the same; a
    value they do not agree on (or one of them lacks) is None, and `files` lists what each file says. A target the core
    makes itself (no `sources`) is made_by image: image and network come from the made log's line for this very file
    (same sha256), last_made_at is the log's last made_at whatever file is there. A target with `sources` is made_by
    file and has none of the three."""
    paths = [Path(p) for p in paths]
    per = [read_head(p) for p in paths]
    out = {k: (per[0][k] if per and all(h[k] == per[0][k] for h in per) else None) for k in HEAD_FILE_FIELDS}
    made = not target.get("sources")
    out.update(made_by=MADE_BY_IMAGE if made else MADE_BY_FILE, image=None, network=None, last_made_at=None)
    if made:
        rec = last_made(vault, str(target.get("project")), str(target.get("environment") or DEFAULT_ENV))
        if rec:
            out["last_made_at"] = rec.get("made_at")
            if len(paths) == 1 and paths[0].is_file() and hashlib.sha256(paths[0].read_bytes()).hexdigest() == rec.get("sha256"):
                out["image"], out["network"] = rec.get("image"), rec.get("network")
    if len(paths) > 1:
        out["files"] = [{"file": p.name, **h} for p, h in zip(paths, per)]
    return out


# ── the image's name ──────────────────────────────────────────────────────────────────────────────────────────────

def image_files(image_dir: Path = IMAGE_DIR) -> list[Path]:
    """The files that go into the image: the folder without what its .dockerignore leaves out (and never node_modules),
    plus the Dockerfile. Sorted by their path inside the folder."""
    ignore = {"node_modules"}
    di = image_dir / ".dockerignore"
    if di.is_file():
        ignore |= {l.strip().strip("/") for l in di.read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")}
    out = []
    for root, dirs, files in os.walk(image_dir):
        rel = Path(root).relative_to(image_dir)
        dirs[:] = sorted(d for d in dirs if d not in _SKIP_DIRS and (rel / d).as_posix() not in ignore)
        out += [Path(root) / f for f in files if (rel / f).as_posix() not in ignore]
    return sorted(out, key=lambda p: p.relative_to(image_dir).as_posix())


def image_name(image_dir: Path = IMAGE_DIR) -> str:
    """strata-sbom:<first 12 of the hash of what goes into the image> — a changed folder is a new name, and the next
    run builds it."""
    h = hashlib.sha256()
    for p in image_files(image_dir):
        rel = p.relative_to(image_dir).as_posix().encode("utf-8")
        data = p.read_bytes()
        mode = b"x" if os.access(p, os.X_OK) else b"-"
        h.update(len(rel).to_bytes(8, "big") + rel + mode + len(data).to_bytes(8, "big") + data)
    return f"{IMAGE_REPOSITORY}:{h.hexdigest()[:12]}"


# ── the one place a program is started ────────────────────────────────────────────────────────────────────────────

@dataclass
class Done:
    code: int
    out: str = ""
    err: str = ""


def run(cmd: list[str], env: dict, timeout: float | None = None) -> Done:
    """Start one program (git or docker) with exactly this environment. Tests put their own function here."""
    p = subprocess.run(cmd, env=env, stdin=subprocess.DEVNULL, capture_output=True, text=True, errors="replace", timeout=timeout)
    return Done(p.returncode, p.stdout, p.stderr)


def git_env(environ) -> dict:
    """git runs as the caller (it may need the caller's ssh agent for --fetch) but never asks at a prompt."""
    return {**environ, "GIT_TERMINAL_PROMPT": "0", "GIT_OPTIONAL_LOCKS": "0"}


def docker_env(environ) -> dict:
    return {k: environ[k] for k in DOCKER_CLIENT_ENV if k in environ}


@dataclass
class Outcome:
    code: int
    status: str            # made · exists · failed · refused · unavailable
    reason: str = ""
    record: dict | None = None
    path: Path | None = None


class _Stop(Exception):
    def __init__(self, code: int, reason: str):
        super().__init__(reason)
        self.code, self.reason = code, reason


def _tail(text: str, n: int = 12) -> str:
    return " | ".join(l.strip() for l in text.strip().splitlines()[-n:] if l.strip())


# ── git: read only ────────────────────────────────────────────────────────────────────────────────────────────────

def repo_from_url(url: str) -> str | None:
    """owner/repo from a remote address (https, ssh or the scp-like form). Only the last two path parts are kept —
    a login written into the address goes nowhere."""
    u = url.strip()
    if "://" in u:
        scheme, rest = u.split("://", 1)
        if scheme == "file" or "/" not in rest:
            return None
        path = rest.split("/", 1)[1]
    elif ":" in u and not u.startswith(("/", ".")):
        path = u.split(":", 1)[1]
    else:
        return None      # a folder on this machine has no owner to read
    path = path.split("?", 1)[0].split("#", 1)[0].strip("/")
    if path.endswith(".git"):
        path = path[:-4]
    parts = [p for p in path.split("/") if p]
    if len(parts) < 2:
        return None
    name = "/".join(parts[-2:])
    return name if _REPO.match(name) and "." not in (parts[-2], parts[-1]) and ".." not in parts[-2:] else None


class _Git:
    def __init__(self, checkout: Path, runner, environ):
        self.checkout, self.runner, self.env = checkout, runner, git_env(environ)

    def __call__(self, *args: str, timeout: float = _TIMEOUT["git"]) -> Done:
        try:
            return self.runner(["git", "-C", str(self.checkout), *args], self.env, timeout)
        except FileNotFoundError:
            raise _Stop(EXIT_UNAVAILABLE, "git 명령 없음") from None
        except subprocess.TimeoutExpired:
            raise _Stop(EXIT_FAILED, f"git {args[0]} 이 {timeout}초 안에 끝나지 않았다") from None

    def require_checkout(self) -> None:
        if not self.checkout.is_dir():
            raise _Stop(EXIT_UNAVAILABLE, f"checkout 없음 — {self.checkout}")
        d = self("rev-parse", "--show-toplevel")
        top = d.out.strip()
        if d.code != 0 or not top or Path(top).resolve() != self.checkout.resolve():
            raise _Stop(EXIT_UNAVAILABLE, f"checkout 이 git 저장소의 뿌리가 아니다 — {self.checkout}")

    def fetch(self) -> None:
        d = self("fetch", "--quiet", "origin", timeout=_TIMEOUT["fetch"])
        if d.code != 0:
            raise _Stop(EXIT_FAILED, f"git fetch 실패 — {_tail(d.err, 3)}")

    def commit_of(self, ref: str) -> str:
        d = self("rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}")
        commit = d.out.strip()
        if d.code != 0 or not _COMMIT.match(commit):
            raise _Stop(EXIT_FAILED, f"ref 를 커밋으로 풀 수 없다 — {ref}")
        return commit

    def committed_at(self, commit: str) -> str:
        d = self("show", "-s", "--format=%cI", commit)
        when = d.out.strip()
        if d.code != 0 or not when:
            raise _Stop(EXIT_FAILED, f"커밋 시각을 읽을 수 없다 — {commit}")
        return when

    def origin_repo(self) -> str | None:
        d = self("config", "--get", "remote.origin.url")
        return repo_from_url(d.out) if d.code == 0 and d.out.strip() else None

    def archive(self, commit: str, tar_path: Path) -> None:
        d = self("archive", "--format=tar", f"--output={tar_path}", commit)
        if d.code != 0 or not tar_path.is_file():
            raise _Stop(EXIT_FAILED, f"git archive 실패 — {_tail(d.err, 3)}")


def unpack(tar_path: Path, dest: Path) -> int:
    """Folders and regular files only, each strictly under dest. Links and anything else are left out (the image
    neither follows nor reads them); returns how many were left out."""
    left_out = 0
    with tarfile.open(tar_path) as tf:
        for m in tf:
            name = PurePosixPath(m.name)
            if name.is_absolute() or ".." in name.parts:
                raise _Stop(EXIT_FAILED, "커밋의 내용에 폴더 밖을 가리키는 경로가 있다")
            target = dest.joinpath(*name.parts)
            if m.isdir():
                target.mkdir(parents=True, exist_ok=True)
            elif m.isreg():
                target.parent.mkdir(parents=True, exist_ok=True)
                with tf.extractfile(m) as src, open(target, "wb") as out:
                    shutil.copyfileobj(src, out)
            else:
                left_out += 1
    return left_out


def has_go_module(src: Path) -> bool:
    """Whether the content has a go.mod where the image looks: anywhere but under dot folders and node_modules."""
    for root, dirs, files in os.walk(src):
        dirs[:] = [d for d in dirs if not d.startswith(".") and d not in _SKIP_DIRS]
        if "go.mod" in files:
            return True
    return False


# ── docker ────────────────────────────────────────────────────────────────────────────────────────────────────────

class _Docker:
    def __init__(self, runner, environ):
        self.runner, self.env = runner, docker_env(environ)

    def __call__(self, *args: str, timeout: float = _TIMEOUT["docker"]) -> Done:
        try:
            return self.runner(["docker", *args], self.env, timeout)
        except FileNotFoundError:
            raise _Stop(EXIT_UNAVAILABLE, "docker 명령 없음") from None

    def require_daemon(self) -> None:
        try:
            d = self("version", "--format", "{{.Server.Version}}")
        except subprocess.TimeoutExpired:
            raise _Stop(EXIT_UNAVAILABLE, "docker 데몬이 답하지 않는다") from None
        if d.code != 0 or not d.out.strip():
            raise _Stop(EXIT_UNAVAILABLE, f"docker 데몬에 닿지 않는다 — {_tail(d.err, 2)}")

    def ensure_image(self, name: str, image_dir: Path, log) -> None:
        try:
            if self("image", "inspect", "--format", "{{.Id}}", name).code == 0:
                return
            log(f"  이미지 {name} 없음 — 빌드한다 ({image_dir})")
            d = self("build", "--tag", name, str(image_dir), timeout=_TIMEOUT["build"])
        except subprocess.TimeoutExpired:
            raise _Stop(EXIT_FAILED, "이미지 빌드가 제때 끝나지 않았다") from None
        if d.code != 0:
            raise _Stop(EXIT_FAILED, f"이미지 빌드 실패 — {_tail(d.err)}")


def run_args(image: str, src: Path, out: Path, repo: str, commit: str, committed_at: str, network: bool,
             user: str | None = None, name: str | None = None) -> list[str]:
    """The arguments after `docker`. Input read-only, root file system read-only, the only writable places a tmpfs and
    /out, no capability, no privilege gain, not root, and no network unless asked."""
    args = ["run", "--rm"]
    if name:
        args += ["--name", name]
    args += ["--network", "bridge" if network else "none",
             "--read-only", "--tmpfs", "/tmp", "--cap-drop", "ALL", "--security-opt", "no-new-privileges"]
    if user:
        args += ["--user", user]
    args += ["-v", f"{src}:/src:ro", "-v", f"{out}:/out",
             "-e", f"SBOM_REPO={repo}", "-e", f"SBOM_COMMIT={commit}", "-e", f"SBOM_COMMITTED_AT={committed_at}"]
    if network:
        args += ["-e", f"SBOM_NETWORK={NETWORK_ON}"]
    return args + [image]


def check_result(data: bytes, commit: str) -> dict:
    """The made file must be JSON, a CycloneDX document, and say it is of this commit."""
    try:
        doc = json.loads(data)
    except ValueError:
        raise _Stop(EXIT_FAILED, "결과가 JSON 이 아니다") from None
    if not isinstance(doc, dict) or doc.get("bomFormat") != "CycloneDX":
        raise _Stop(EXIT_FAILED, "결과가 CycloneDX 가 아니다 (bomFormat)")
    comp = (doc.get("metadata") or {}).get("component") or {}
    if comp.get("version") != commit:
        raise _Stop(EXIT_FAILED, "결과의 metadata.component.version 이 만든 커밋과 다르다")
    if not isinstance(doc.get("components", []), list):
        raise _Stop(EXIT_FAILED, "결과의 components 가 목록이 아니다")
    return doc


def place(vault: Path, project: str, env: str, data: bytes, record: dict) -> Path:
    """Write under a temporary name, move into place, then add the log line. The folder ignores itself in git, so the
    SBOM cannot be committed with the vault whatever the vault's own ignore file says."""
    root = sbom_root(vault)
    dest = result_path(vault, project, env)
    dest.parent.mkdir(parents=True, exist_ok=True)
    ignore = root / ".gitignore"
    if not ignore.is_file():
        ignore.write_text("# SBOM 원본은 git 에 넣지 않는다 (kb security sbom make)\n*\n", encoding="utf-8")
    tmp = dest.with_name(f".{dest.name}.{os.getpid()}.tmp")
    try:
        tmp.write_bytes(data)
        os.replace(tmp, dest)
    finally:
        tmp.unlink(missing_ok=True)
    with open(log_path(vault, project, env), "a", encoding="utf-8") as f:
        f.write(json.dumps({k: record[k] for k in LOG_FIELDS}, ensure_ascii=False) + "\n")
    return dest


def _already_made(vault: Path, project: str, env: str, commit: str, image: str) -> dict | None:
    rec = last_made(vault, project, env)
    dest = result_path(vault, project, env)
    if not rec or rec.get("commit") != commit or rec.get("image") != image or not dest.is_file():
        return None
    return rec if hashlib.sha256(dest.read_bytes()).hexdigest() == rec.get("sha256") else None


# ── make ──────────────────────────────────────────────────────────────────────────────────────────────────────────

def make(vault: Path, target: dict, ref: str | None = None, fetch: bool = False, force: bool = False, *,
         runner=None, image_dir: Path = IMAGE_DIR, environ=None, log=print) -> Outcome:
    """Make the SBOM of one registry target. Never raises for the expected ways of not making it: the Outcome says
    which (code 3 = cannot make here and now; nothing was touched)."""
    environ = os.environ if environ is None else environ
    try:
        return _make(vault, target, ref, fetch, force, runner or run, image_dir, environ, log)
    except _Stop as e:
        status = {EXIT_UNAVAILABLE: "unavailable", EXIT_REFUSED: "refused"}.get(e.code, "failed")
        return Outcome(e.code, status, e.reason)


def _make(vault, target, ref, fetch, force, runner, image_dir, environ, log) -> Outcome:
    from kb.security import inventory as I   # here, not at the top: inventory reads this module's paths
    project, env = str(target.get("project") or ""), str(target.get("environment") or DEFAULT_ENV)
    if not _NAME.match(project) or not _NAME.match(env):
        raise _Stop(EXIT_REFUSED, f"프로젝트·환경 이름을 경로로 쓸 수 없다 — {project!r}/{env!r}")
    if retired_of(target):
        raise _Stop(EXIT_REFUSED, f"해제된 대상 — {project}/{env} ({retired_of(target)}). 만들지 않고 파일은 그대로 둔다")
    if target.get("kind") != "sbom" or not target.get("checkout"):
        raise _Stop(EXIT_REFUSED, "만드는 대상이 아니다 — 등록부에 kind: sbom 과 checkout 이 있어야 한다")
    ref = str(ref or target.get("ref") or DEFAULT_REF)
    if ref.startswith("-") or any(c.isspace() for c in ref):
        raise _Stop(EXIT_REFUSED, f"ref 로 쓸 수 없는 값 — {ref!r}")
    repo = str(target.get("repo") or "")
    if repo and not _REPO.match(repo):
        raise _Stop(EXIT_REFUSED, f"등록부의 repo 가 owner/repo 꼴이 아니다 — {repo!r}")

    git = _Git(I.resolve(target["checkout"], vault), runner, environ)
    git.require_checkout()
    if fetch:
        git.fetch()
    commit = git.commit_of(ref)
    committed_at = git.committed_at(commit)
    repo = repo or git.origin_repo() or ""
    if not repo:
        raise _Stop(EXIT_REFUSED, "저장소 이름을 알 수 없다 — origin 주소에서 owner/repo 가 읽히지 않는다. 등록부 대상에 repo 를 적는다")

    image = image_name(image_dir)
    dest = result_path(vault, project, env)
    if not force:
        rec = _already_made(vault, project, env, commit, image)
        if rec:
            return Outcome(EXIT_OK, "exists", "같은 커밋·같은 이미지로 이미 만들었다", rec, dest)

    docker = _Docker(runner, environ)
    docker.require_daemon()
    docker.ensure_image(image, image_dir, log)

    work = Path(tempfile.mkdtemp(prefix="strata-sbom-")).resolve()
    container = f"strata-sbom-{os.getpid()}-{work.name[-8:].lower().strip('_-') or 'run'}"
    try:
        src, out = work / "src", work / "out"
        src.mkdir()
        out.mkdir()
        tar_path = work / "commit.tar"
        git.archive(commit, tar_path)
        left_out = unpack(tar_path, src)
        tar_path.unlink()
        if left_out:
            log(f"  링크 등 파일이 아닌 것 {left_out}개는 꺼내지 않았다")
        network = has_go_module(src)
        uid = os.getuid() if hasattr(os, "getuid") else 0
        user = f"{uid}:{os.getgid()}" if uid else None
        if not user:        # run as root: the image's own user (65532) has to get in and write
            work.chmod(0o755)
            out.chmod(0o777)
        args = run_args(image, src, out, repo, commit, committed_at, network, user=user, name=container)
        try:
            d = docker(*args, timeout=_TIMEOUT["run"])
        except subprocess.TimeoutExpired:
            try:
                docker("rm", "--force", container)
            except (subprocess.TimeoutExpired, _Stop):
                pass
            raise _Stop(EXIT_FAILED, "이미지 실행이 제때 끝나지 않았다") from None
        if d.code != 0:
            raise _Stop(EXIT_FAILED, f"이미지가 종료 코드 {d.code} 로 끝났다 — {_tail(d.err)}")
        made = out / "sbom.cdx.json"
        if not made.is_file():
            raise _Stop(EXIT_FAILED, "이미지가 결과 파일을 내지 않았다")
        data = made.read_bytes()
        doc = check_result(data, commit)
        record = {"made_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "commit": commit, "committed_at": committed_at,
                  "image": image, "network": NETWORK_ON if network else NETWORK_OFF,
                  "components": len(doc.get("components") or []), "sha256": hashlib.sha256(data).hexdigest()}
        place(vault, project, env, data, record)
        return Outcome(EXIT_OK, "made", "", record, dest)
    finally:
        shutil.rmtree(work, ignore_errors=True)


def retired_of(target: dict) -> str | None:
    """The retired date `repo remove` wrote on the target, as text; None when it is not retired. A daily, inventory or
    sbom run does not refresh a retired target — its SBOM, list and history stay as they are."""
    v = (target or {}).get("retired")
    return (v.isoformat() if hasattr(v, "isoformat") else str(v)) if v else None


def find_target(registry: dict, project: str, env: str) -> dict | None:
    for t in registry.get("targets") or []:
        if t.get("project") == project and t.get("environment") == env:
            return t
    return None


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="python3 -m kb security", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sb = sub.add_parser("sbom").add_subparsers(dest="action", required=True)
    mk = sb.add_parser("make", help="저장소의 SBOM 을 한 커밋에서 만든다")
    mk.add_argument("--project", required=True)
    mk.add_argument("--env", default=DEFAULT_ENV)
    mk.add_argument("--ref", help=f"등록부의 ref 대신 쓸 것 (등록부에도 없으면 {DEFAULT_REF})")
    mk.add_argument("--fetch", action="store_true", help="먼저 git fetch origin 을 한다 (checkout 의 .git 에 쓴다)")
    mk.add_argument("--force", action="store_true", help="같은 커밋·같은 이미지로 만든 것이 있어도 다시 만든다")
    a = ap.parse_args(argv)
    from kb import vault_root
    from kb.security import inventory as I
    vault = vault_root()
    if not vault:
        print("STRATA_VAULT 없음", file=sys.stderr)
        return EXIT_REFUSED
    try:
        target = find_target(I.load_registry(vault), a.project, a.env)
    except FileNotFoundError as e:
        print(e, file=sys.stderr)
        return EXIT_REFUSED
    label = f"{a.project}/{a.env}"
    if not target:
        print(f"등록에 없는 대상: {label} — {I.registry_path(vault).relative_to(vault)}", file=sys.stderr)
        return EXIT_REFUSED
    o = make(vault, target, ref=a.ref, fetch=a.fetch, force=a.force)
    if o.code != EXIT_OK:
        word = "만들 수 없음" if o.code == EXIT_UNAVAILABLE else "거부" if o.code == EXIT_REFUSED else "실패"
        print(f"{label}: {word} — {o.reason}", file=sys.stderr)
        return o.code
    r = o.record or {}
    word = "만듦" if o.status == "made" else "이미 있음"
    print(f"{label}: {word} — 커밋 {str(r.get('commit'))[:12]} ({r.get('committed_at')}), 구성요소 {r.get('components')}, "
          f"network {r.get('network')}, 이미지 {r.get('image')}")
    print(f"  → {o.path.relative_to(vault)}")
    return EXIT_OK
