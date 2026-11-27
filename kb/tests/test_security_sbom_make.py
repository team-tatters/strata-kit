"""Security core, order 2026.11.11-01 task-02 (quilt DEC-2026-11-11-01): `kb security sbom make` — the input is one
commit taken out of git (a dirty working copy or another branch changes nothing), the container gets it read-only with
no network unless the content has a go.mod and with nothing of the caller's environment, the checked result lands under
.kb where git does not see it, and a day it cannot be made (no docker, daemon down, no checkout) leaves the last result
as it was. docker is never started here: the place it would be started records the arguments and plays the image."""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from unittest import mock

import yaml

KIT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KIT))

from kb import security as SEC  # noqa: E402
from kb.security import sbom as S  # noqa: E402

MARK = "MARK-7f3a-do-not-leak"
GIT_ENV = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid",
           "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_SYSTEM": os.devnull}


def git(repo: Path, *args: str) -> str:
    p = subprocess.run(["git", "-C", str(repo), *args], env={**os.environ, **GIT_ENV}, capture_output=True, text=True)
    if p.returncode != 0:
        raise AssertionError(f"git {' '.join(args)}: {p.stderr}")
    return p.stdout.strip()


def tree_of(folder: Path) -> dict[str, str]:
    return {p.relative_to(folder).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(folder.rglob("*")) if p.is_file()}


class FakeDocker:
    """Stands where programs are started. git goes to the real git; docker is recorded and played: the image is
    'there' or not, the daemon 'up' or not, and a run writes a CycloneDX file whose components are the files it was
    given — so two runs give the same bytes exactly when they were given the same content."""

    def __init__(self, daemon="up", image_present=True, run_code=0, wrong_commit=False):
        self.daemon, self.image_present, self.run_code, self.wrong_commit = daemon, image_present, run_code, wrong_commit
        self.calls: list[tuple[list[str], dict]] = []
        self.git_calls: list[list[str]] = []
        self.seen_src: dict[str, str] | None = None
        self.work: Path | None = None

    def __call__(self, cmd, env, timeout=None):
        if cmd[0] == "git":
            self.git_calls.append(cmd[3:])
            p = subprocess.run(cmd, env={**env, **GIT_ENV}, stdin=subprocess.DEVNULL, capture_output=True, text=True)
            return S.Done(p.returncode, p.stdout, p.stderr)
        assert cmd[0] == "docker", cmd
        if self.daemon == "missing":
            raise FileNotFoundError("docker")
        self.calls.append((cmd[1:], dict(env)))
        if cmd[1] == "version":
            return S.Done(0, "28.4.0\n") if self.daemon == "up" else S.Done(1, "", "Cannot connect to the Docker daemon")
        if cmd[1:3] == ["image", "inspect"]:
            return S.Done(0 if self.image_present else 1, "sha256:0\n")
        if cmd[1] == "build":
            self.image_present = True
            return S.Done(0)
        if cmd[1] == "run":
            return self._run(cmd[1:])
        raise AssertionError(f"docker 에 넘기면 안 되는 명령: {cmd[1:]}")

    def _run(self, args):
        mounts = {v.split(":")[1]: v.split(":") for v in (args[i + 1] for i, a in enumerate(args) if a == "-v")}
        envs = dict(v.split("=", 1) for v in (args[i + 1] for i, a in enumerate(args) if a == "-e"))
        src, out = Path(mounts["/src"][0]), Path(mounts["/out"][0])
        self.work = src.parent
        self.seen_src = tree_of(src)
        if self.run_code:
            return S.Done(self.run_code, "", "the generator failed")
        commit = "0" * 40 if self.wrong_commit else envs["SBOM_COMMIT"]
        doc = {"bomFormat": "CycloneDX", "specVersion": "1.6",
               "metadata": {"component": {"type": "application", "name": envs["SBOM_REPO"], "version": commit,
                                          "pedigree": {"commits": [{"uid": commit, "committer": {"timestamp": envs["SBOM_COMMITTED_AT"]}}]}}},
               "components": [{"type": "file", "name": n, "hashes": [{"alg": "SHA-256", "content": h}]} for n, h in self.seen_src.items()]}
        (out / "sbom.cdx.json").write_text(json.dumps(doc, indent=1), encoding="utf-8")
        return S.Done(0, json.dumps({"components": len(doc["components"])}) + "\n")

    def of(self, verb) -> list[list[str]]:
        return [a for a, _ in self.calls if a[0] == verb]

    def run_call(self) -> tuple[list[str], dict]:
        runs = [(a, e) for a, e in self.calls if a[0] == "run"]
        assert len(runs) == 1, runs
        return runs[0]


def values(args, flag) -> list[str]:
    return [args[i + 1] for i, a in enumerate(args) if a == flag]


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="sbom-make-test-")).resolve()
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.vault = self.tmp / "vault"
        self.repo = self.tmp / "fixture-repo"
        (self.vault / "security").mkdir(parents=True)
        self.repo.mkdir()
        git(self.repo, "init", "--quiet", "--initial-branch=main")
        self.write("package.json", '{"name": "fx", "dependencies": {"left-pad": "1.3.0"}}\n')
        self.write("package-lock.json", '{"name": "fx", "lockfileVersion": 3, "packages": {}}\n')
        self.write("src/app.js", "console.log(1)\n")
        self.first = self.commit("first")
        self.target = {"project": "fx", "environment": "repo", "kind": "sbom", "checkout": str(self.repo), "ref": "main", "repo": "acme/fx"}
        self.lines: list[str] = []

    def write(self, rel, text):
        p = self.repo / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")

    def commit(self, msg) -> str:
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "--quiet", "-m", msg)
        return git(self.repo, "rev-parse", "HEAD")

    def make(self, fake, **kw):
        kw.setdefault("environ", {"PATH": os.environ.get("PATH", ""), "HOME": str(self.tmp)})
        return S.make(self.vault, {**self.target, **kw.pop("target", {})}, runner=fake, log=self.lines.append, **kw)

    def result(self) -> bytes:
        return S.result_path(self.vault, "fx", "repo").read_bytes()

    def log_lines(self) -> list[dict]:
        return [json.loads(l) for l in S.log_path(self.vault, "fx", "repo").read_text(encoding="utf-8").splitlines()]


class InputIsOneCommitTest(Base):
    def test_made_from_the_commit_and_placed_with_a_log_line(self):
        fake = FakeDocker()
        o = self.make(fake)
        self.assertEqual((o.code, o.status), (0, "made"), o.reason)
        self.assertEqual(sorted(fake.seen_src), ["package-lock.json", "package.json", "src/app.js"])
        doc = json.loads(self.result())
        self.assertEqual(doc["metadata"]["component"], {**doc["metadata"]["component"], "name": "acme/fx", "version": self.first})
        (rec,) = self.log_lines()
        self.assertEqual(tuple(rec), S.LOG_FIELDS)
        self.assertEqual((rec["commit"], rec["image"], rec["network"], rec["components"]), (self.first, S.image_name(), "none", 3))
        self.assertEqual(rec["committed_at"], git(self.repo, "show", "-s", "--format=%cI", self.first))
        self.assertEqual(rec["sha256"], hashlib.sha256(self.result()).hexdigest())
        self.assertRegex(rec["made_at"], r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$")
        self.assertEqual(S.last_made(self.vault, "fx", "repo"), rec)
        self.assertEqual(o.path, S.result_path(self.vault, "fx", "repo"))

    def test_a_dirty_working_copy_or_another_branch_gives_the_same_sbom(self):
        clean = FakeDocker()
        self.make(clean)
        before = self.result()
        # dirty it every way: a tracked file changed, one deleted, one staged, one untracked, and another branch checked out
        git(self.repo, "checkout", "--quiet", "-b", "other")
        self.write("extra.txt", "only on the other branch\n")
        self.commit("other")
        self.write("package-lock.json", '{"name": "fx", "lockfileVersion": 3, "packages": {"node_modules/evil": {"version": "9.9.9"}}}\n')
        (self.repo / "src" / "app.js").unlink()
        self.write("staged.lock", "staged\n")
        git(self.repo, "add", "staged.lock")
        self.write("go.mod", "module untracked\n")
        dirty = FakeDocker()
        o = self.make(dirty, force=True)
        self.assertEqual((o.code, o.status), (0, "made"), o.reason)
        self.assertEqual(dirty.seen_src, clean.seen_src)
        self.assertEqual(self.result(), before)
        self.assertIn("none", values(dirty.run_call()[0], "--network"))   # the untracked go.mod is not the commit's
        self.assertEqual(o.record["commit"], self.first)

    def test_only_reading_git_commands_and_the_checkout_is_left_as_it_was(self):
        self.write("untracked.txt", "x\n")
        status = git(self.repo, "status", "--porcelain")
        fs_before = tree_of(self.repo)
        fake = FakeDocker()
        self.make(fake)
        verbs = [c[0] for c in fake.git_calls]
        self.assertEqual(set(verbs) - {"rev-parse", "show", "archive"}, set(), verbs)
        self.assertIn("archive", verbs)
        self.assertEqual(git(self.repo, "status", "--porcelain"), status)
        self.assertEqual(tree_of(self.repo), fs_before)                    # .git included: nothing written

    def test_fetch_only_when_asked(self):
        fake = FakeDocker()
        o = self.make(fake, fetch=True)                                    # no origin in the fixture: the fetch fails
        self.assertEqual((o.code, o.status), (1, "failed"))
        self.assertIn(["fetch", "--quiet", "origin"], fake.git_calls)
        self.assertEqual(fake.of("run"), [])

    def test_the_temporary_folder_is_gone_afterwards(self):
        for fake in (FakeDocker(), FakeDocker(run_code=1)):
            self.make(fake, force=True)
            self.assertIsNotNone(fake.work)
            self.assertFalse(fake.work.exists(), fake.work)

    def test_links_in_the_commit_are_not_taken_out(self):
        os.symlink("/etc/hosts", self.repo / "hosts-link")
        self.commit("link")
        fake = FakeDocker()
        o = self.make(fake)
        self.assertEqual(o.code, 0, o.reason)
        self.assertNotIn("hosts-link", fake.seen_src)
        self.assertTrue(any("꺼내지 않았다" in l for l in self.lines), self.lines)

    def test_repository_name_from_origin_when_the_target_has_none(self):
        git(self.repo, "remote", "add", "origin", f"https://someone:{MARK}@example.invalid/acme/from-origin.git")
        fake = FakeDocker()
        buf = StringIO()
        with redirect_stdout(buf), redirect_stderr(buf):
            o = self.make(fake, target={"repo": None})
        self.assertEqual(o.code, 0, o.reason)
        self.assertIn("SBOM_REPO=acme/from-origin", values(fake.run_call()[0], "-e"))
        self.assertIn(["config", "--get", "remote.origin.url"], fake.git_calls)
        everything = buf.getvalue() + "\n".join(self.lines) + self.result().decode() + S.log_path(self.vault, "fx", "repo").read_text() + repr(fake.calls)
        self.assertNotIn(MARK, everything)

    def test_no_name_to_read_is_refused(self):
        o = self.make(FakeDocker(), target={"repo": None})
        self.assertEqual((o.code, o.status), (2, "refused"))
        self.assertEqual(S.repo_from_url("git@example.invalid:acme/fx.git"), "acme/fx")
        self.assertEqual(S.repo_from_url("ssh://git@example.invalid:22/acme/fx"), "acme/fx")
        self.assertIsNone(S.repo_from_url("/srv/git/fx.git"))
        self.assertIsNone(S.repo_from_url("https://example.invalid/fx"))


class ContainerArgumentsTest(Base):
    def test_input_read_only_root_read_only_not_root_no_privileges(self):
        fake = FakeDocker()
        self.make(fake)
        args, _ = fake.run_call()
        vols = values(args, "-v")
        self.assertEqual(len(vols), 2, vols)
        src_mount = next(v for v in vols if ":/src" in v)
        self.assertTrue(src_mount.endswith(":/src:ro"), src_mount)
        self.assertTrue(next(v for v in vols if ":/out" in v).endswith(":/out"))
        self.assertIn("--read-only", args)
        self.assertEqual(values(args, "--tmpfs"), ["/tmp"])
        self.assertEqual(values(args, "--cap-drop"), ["ALL"])
        self.assertEqual(values(args, "--security-opt"), ["no-new-privileges"])
        self.assertIn("--rm", args)
        self.assertNotIn("--privileged", args)
        users = values(args, "--user")                                     # none given = the image's own user, 65532
        self.assertTrue(all(u.split(":")[0] not in ("0", "root") for u in users), users)
        if hasattr(os, "getuid") and os.getuid():
            self.assertEqual(users, [f"{os.getuid()}:{os.getgid()}"])
        self.assertEqual(args[-1], S.image_name())
        self.assertNotIn(str(self.repo), " ".join(args))                   # the checkout itself is never mounted

    def test_as_root_no_user_is_given_so_the_image_user_runs(self):
        self.assertNotIn("--user", S.run_args("i", Path("/s"), Path("/o"), "a/b", "c" * 40, "2026-11-11T00:00:00Z", False, user=None))

    def test_no_network_without_a_go_module(self):
        fake = FakeDocker()
        o = self.make(fake)
        args, _ = fake.run_call()
        self.assertEqual(values(args, "--network"), ["none"])
        self.assertFalse(any(e.startswith("SBOM_NETWORK") for e in values(args, "-e")))
        self.assertEqual(o.record["network"], "none")

    def test_network_on_only_for_a_go_module_and_the_log_says_so(self):
        self.write("tools/gen/go.mod", "module example.invalid/gen\n\ngo 1.22\n")
        self.commit("go")
        fake = FakeDocker()
        o = self.make(fake)
        args, _ = fake.run_call()
        self.assertNotIn("none", values(args, "--network"))
        self.assertIn("SBOM_NETWORK=on", values(args, "-e"))
        self.assertEqual((o.record["network"], self.log_lines()[-1]["network"]), ("on", "on"))

    def test_a_go_mod_where_the_image_does_not_look_keeps_the_network_off(self):
        self.write("node_modules/dep/go.mod", "module x\n")
        self.write(".cache/go.mod", "module y\n")
        self.commit("vendored")
        fake = FakeDocker()
        self.make(fake)
        self.assertEqual(values(fake.run_call()[0], "--network"), ["none"])

    def test_nothing_of_the_callers_environment_reaches_the_container(self):
        secrets = {"GITHUB_TOKEN": MARK, "GH_TOKEN": MARK, "NPM_TOKEN": MARK, "AWS_SECRET_ACCESS_KEY": MARK, "GOPROXY": f"https://u:{MARK}@proxy.invalid",
                   "SBOM_REPO": f"{MARK}/x", "DOCKER_AUTH_CONFIG": MARK, "SSH_AUTH_SOCK": f"/tmp/{MARK}"}
        fake = FakeDocker(image_present=False)
        buf = StringIO()
        with mock.patch.dict(os.environ, secrets), redirect_stdout(buf), redirect_stderr(buf):
            o = S.make(self.vault, self.target, runner=fake, log=self.lines.append)      # environ: the real os.environ
        self.assertEqual(o.code, 0, o.reason)
        args, _ = fake.run_call()
        passed = values(args, "-e")
        self.assertEqual([e.split("=", 1)[0] for e in passed], ["SBOM_REPO", "SBOM_COMMIT", "SBOM_COMMITTED_AT"])
        self.assertTrue(all("=" in e for e in passed), passed)             # NAME alone would copy the caller's value in
        self.assertEqual([a for a in args if a.startswith("--env")], [])
        self.assertEqual(passed[0], "SBOM_REPO=acme/fx")
        for call_args, env in fake.calls:                                  # every docker call: build and inspect too
            self.assertLessEqual(set(env), set(S.DOCKER_CLIENT_ENV), sorted(env))
            self.assertNotIn(MARK, repr(env) + repr(call_args))
        self.assertGreaterEqual(len(fake.of("build")), 1)
        written = self.result().decode() + S.log_path(self.vault, "fx", "repo").read_text()
        self.assertNotIn(MARK, written + buf.getvalue() + "\n".join(self.lines))
        self.assertEqual(set(S.CONTAINER_ENV), {"SBOM_REPO", "SBOM_COMMIT", "SBOM_COMMITTED_AT", "SBOM_NETWORK"})


class ImageTest(Base):
    def test_built_when_missing_and_never_pushed(self):
        fake = FakeDocker(image_present=False)
        o = self.make(fake)
        self.assertEqual(o.code, 0, o.reason)
        (build,) = fake.of("build")
        self.assertEqual(build, ["build", "--tag", S.image_name(), str(S.IMAGE_DIR)])
        self.assertEqual({a[0] for a, _ in fake.calls}, {"version", "image", "build", "run"})
        present = FakeDocker()
        self.make(present, force=True)
        self.assertEqual(present.of("build"), [])

    def test_name_follows_what_goes_into_the_image_only(self):
        copy = self.tmp / "image"
        shutil.copytree(S.IMAGE_DIR, copy, ignore=shutil.ignore_patterns("node_modules", "test"))
        name = S.image_name(copy)
        self.assertRegex(name, r"^strata-sbom:[0-9a-f]{12}$")
        self.assertEqual(name, S.image_name())                             # node_modules and test are not part of it
        (copy / "node_modules" / "x").mkdir(parents=True)
        (copy / "node_modules" / "x" / "index.js").write_text("1\n")
        (copy / "test").mkdir(exist_ok=True)
        (copy / "test" / "new.test.mjs").write_text("1\n")
        (copy / "README.md").write_text("changed\n")
        self.assertEqual(S.image_name(copy), name)
        (copy / "lib" / "make-run.mjs").write_text((copy / "lib" / "make-run.mjs").read_text() + "\n// changed\n")
        self.assertNotEqual(S.image_name(copy), name)
        other = FakeDocker()
        self.make(FakeDocker())
        o = self.make(other, image_dir=copy)                               # same commit, another image: made again
        self.assertEqual(o.status, "made")
        self.assertEqual(len(self.log_lines()), 2)


class PlacingTest(Base):
    def test_same_commit_and_image_is_not_made_again_unless_forced(self):
        self.make(FakeDocker())
        again = FakeDocker(daemon="missing")                               # not even docker is asked
        o = self.make(again)
        self.assertEqual((o.code, o.status), (0, "exists"))
        self.assertEqual(o.record, self.log_lines()[0])
        self.assertEqual(len(self.log_lines()), 1)
        forced = FakeDocker()
        self.assertEqual(self.make(forced, force=True).status, "made")
        self.assertEqual(len(self.log_lines()), 2)
        self.write("src/app.js", "console.log(2)\n")
        second = self.commit("second")
        o = self.make(FakeDocker())
        self.assertEqual((o.status, o.record["commit"]), ("made", second))
        self.assertEqual(S.last_made(self.vault, "fx", "repo")["commit"], second)

    def test_a_result_that_was_changed_by_hand_is_made_again(self):
        self.make(FakeDocker())
        S.result_path(self.vault, "fx", "repo").write_text("{}", encoding="utf-8")
        self.assertEqual(self.make(FakeDocker()).status, "made")

    def test_cannot_make_is_3_and_the_last_result_stays(self):
        self.make(FakeDocker())
        before, log_before = self.result(), S.log_path(self.vault, "fx", "repo").read_bytes()
        self.write("src/app.js", "console.log(2)\n")
        self.commit("second")
        for label, fake, target in (("no docker", FakeDocker(daemon="missing"), {}), ("daemon down", FakeDocker(daemon="down"), {}),
                                    ("no checkout", FakeDocker(), {"checkout": str(self.tmp / "nowhere")}),
                                    ("not a repository root", FakeDocker(), {"checkout": str(self.repo / "src")})):
            with self.subTest(label):
                o = self.make(fake, target=target)
                self.assertEqual((o.code, o.status), (3, "unavailable"), o.reason)
                self.assertTrue(o.reason)
                self.assertEqual(fake.of("run"), [])
                self.assertEqual(self.result(), before)
                self.assertEqual(S.log_path(self.vault, "fx", "repo").read_bytes(), log_before)

    def test_a_failed_or_wrong_result_is_1_and_the_last_result_stays(self):
        self.make(FakeDocker())
        before, log_before = self.result(), S.log_path(self.vault, "fx", "repo").read_bytes()
        for label, fake, kw in (("image failed", FakeDocker(run_code=1), {}), ("go without network", FakeDocker(run_code=4), {}),
                                ("another commit in the file", FakeDocker(wrong_commit=True), {}), ("no such ref", FakeDocker(), {"ref": "nope"})):
            with self.subTest(label):
                o = self.make(fake, force=True, **kw)
                self.assertEqual((o.code, o.status), (1, "failed"), o.reason)
                self.assertEqual(self.result(), before)
                self.assertEqual(S.log_path(self.vault, "fx", "repo").read_bytes(), log_before)
        self.assertEqual([p.name for p in S.result_path(self.vault, "fx", "repo").parent.iterdir() if p.name.endswith(".tmp")], [])

    def test_check_result(self):
        c = "a" * 40
        ok = {"bomFormat": "CycloneDX", "metadata": {"component": {"version": c}}, "components": []}
        self.assertEqual(S.check_result(json.dumps(ok).encode(), c), ok)
        for bad in (b"not json", b"[]", json.dumps({**ok, "bomFormat": "SPDX"}).encode(), json.dumps({**ok, "metadata": {}}).encode(),
                    json.dumps({**ok, "components": {}}).encode()):
            with self.assertRaises(Exception):
                S.check_result(bad, c)

    def test_refused_values(self):
        for target, kw in (({"project": "../x"}, {}), ({"environment": "a/b"}, {}), ({"checkout": None}, {}), ({"kind": "lockfile"}, {}),
                           ({"repo": "no-owner"}, {}), ({}, {"ref": "--output=/tmp/x"})):
            with self.subTest(target=target, kw=kw):
                fake = FakeDocker()
                o = self.make(fake, target=target, **kw)
                self.assertEqual((o.code, o.status), (2, "refused"), o.reason)
                self.assertEqual(fake.calls, [])

    def test_placed_under_kb_where_the_vaults_git_does_not_see_it(self):
        git(self.vault, "init", "--quiet", "--initial-branch=main")
        (self.vault / ".gitignore").write_text(".kb/store.sqlite\n", encoding="utf-8")   # like the real vault: .kb is not ignored whole
        (self.vault / ".kb").mkdir()
        (self.vault / ".kb" / "link-baseline.json").write_text("{}\n", encoding="utf-8")
        git(self.vault, "add", "-A")
        git(self.vault, "commit", "--quiet", "-m", "vault")
        o = self.make(FakeDocker())
        self.assertEqual(o.code, 0, o.reason)
        self.assertEqual(o.path, self.vault / ".kb" / "security" / "sbom" / "fx" / "repo.cdx.json")
        self.assertEqual(S.log_path(self.vault, "fx", "repo"), self.vault / ".kb" / "security" / "sbom" / "fx" / "repo.log.jsonl")
        self.assertEqual(git(self.vault, "status", "--porcelain", "--untracked-files=all"), "")
        self.assertTrue(git(self.vault, "check-ignore", str(o.path)))

    def test_last_made_reads_the_last_good_line(self):
        self.assertIsNone(S.last_made(self.vault, "fx", "repo"))
        p = S.log_path(self.vault, "fx", "repo")
        p.parent.mkdir(parents=True)
        p.write_text('{"commit": "a"}\n{"commit": "b"}\nnot json\n\n', encoding="utf-8")
        self.assertEqual(S.last_made(self.vault, "fx", "repo"), {"commit": "b"})


class CommandTest(Base):
    def run_cli(self, *argv, fake=None):
        (self.vault / "security" / "registry.yaml").write_text(yaml.safe_dump({"targets": [
            self.target, {"project": "api", "environment": "repo", "kind": "sbom", "sources": ["x.json"]}]}), encoding="utf-8")
        out, err = StringIO(), StringIO()
        with mock.patch.dict(os.environ, {"STRATA_VAULT": str(self.vault)}), mock.patch.object(S, "run", fake or FakeDocker()), \
                redirect_stdout(out), redirect_stderr(err):
            code = SEC.main(["sbom", "make", *argv])
        return code, out.getvalue(), err.getvalue()

    def test_registered_under_security_and_reads_the_registry(self):
        self.assertEqual(SEC.COMMANDS["sbom"], "kb.security.sbom")
        code, out, err = self.run_cli("--project", "fx")
        self.assertEqual(code, 0, err)
        self.assertIn("fx/repo: 만듦", out)
        self.assertIn(self.first[:12], out)
        self.assertIn(".kb/security/sbom/fx/repo.cdx.json", out)
        code, out, _ = self.run_cli("--project", "fx")
        self.assertEqual(code, 0)
        self.assertIn("이미 있음", out)

    def test_exit_codes(self):
        code, _, err = self.run_cli("--project", "fx", "--force", fake=FakeDocker(daemon="down"))
        self.assertEqual(code, 3)
        self.assertIn("만들 수 없음", err)
        code, _, err = self.run_cli("--project", "fx", "--ref", "nope")
        self.assertEqual(code, 1)
        code, _, err = self.run_cli("--project", "nobody")
        self.assertEqual(code, 2)
        code, _, err = self.run_cli("--project", "api")                    # a read-only target (sources): nothing to make
        self.assertEqual(code, 2)
        self.assertIn("만드는 대상이 아니다", err)


if __name__ == "__main__":
    unittest.main()
