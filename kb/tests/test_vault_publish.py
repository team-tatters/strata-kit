"""vault-git publish (order 2026.12.16-01 task-09): when the vault is ahead and behind its remote, this session's
listed paths are published on top of the remote tip without rebasing, merging or touching the checkout; a path the
remote also changed since the fork point is an overlap and nothing is pushed."""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

KIT = Path(__file__).resolve().parents[2]


def git(cwd: Path, *a: str) -> str:
    return subprocess.run(["git", "-C", str(cwd), *a], capture_output=True, text=True, check=True).stdout.strip()


class PublishTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.origin, self.vault, self.other = root / "origin.git", root / "vault", root / "other"
        subprocess.run(["git", "init", "--quiet", "--bare", "-b", "main", str(self.origin)], check=True)
        for d in (self.vault,):
            subprocess.run(["git", "clone", "--quiet", str(self.origin), str(d)], check=True, capture_output=True)
            git(d, "config", "user.email", "t@t"); git(d, "config", "user.name", "t")
        for rel in ("projects/a/sessions/s.md", "projects/b/x.md", "shared.md"):
            self.write(self.vault, rel, "0\n")
        git(self.vault, "add", "."); git(self.vault, "commit", "--quiet", "-m", "init")
        git(self.vault, "push", "--quiet", "origin", "HEAD:main")
        git(self.vault, "branch", "--set-upstream-to=origin/main")
        subprocess.run(["git", "clone", "--quiet", str(self.origin), str(self.other)], check=True, capture_output=True)
        git(self.other, "config", "user.email", "o@o"); git(self.other, "config", "user.name", "o")

    def tearDown(self):
        self.tmp.cleanup()

    @staticmethod
    def write(repo: Path, rel: str, text: str) -> None:
        (repo / rel).parent.mkdir(parents=True, exist_ok=True)
        (repo / rel).write_text(text)

    def diverge(self, remote_rel: str = "projects/b/x.md") -> None:
        """Another machine pushes; this vault holds a local commit of another session (not ours) and one of ours."""
        self.write(self.other, remote_rel, "remote\n")
        git(self.other, "commit", "--quiet", "-am", "other machine"); git(self.other, "push", "--quiet")
        self.write(self.vault, "projects/b/x.md", "other session, local\n")
        git(self.vault, "commit", "--quiet", "-am", "other session")
        self.write(self.vault, "projects/a/sessions/s.md", "ours\n")
        self.write(self.vault, "projects/a/new.md", "new\n")
        git(self.vault, "add", "."); git(self.vault, "commit", "--quiet", "-m", "ours")

    def publish(self, *paths: str) -> subprocess.CompletedProcess:
        env = {**os.environ, "STRATA_VAULT": str(self.vault)}
        return subprocess.run([sys.executable, str(KIT / "kb"), "vault-git", "publish", "session a: test", *paths],
                              env=env, capture_output=True, text=True)

    def remote_file(self, rel: str) -> str:
        return git(self.origin, "show", f"main:{rel}")

    def test_publishes_only_listed_paths_on_remote_tip(self):
        self.diverge(remote_rel="shared.md")
        head, status = git(self.vault, "rev-parse", "HEAD"), git(self.vault, "status", "--porcelain")
        r = self.publish("projects/a")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual(self.remote_file("projects/a/sessions/s.md"), "ours")
        self.assertEqual(self.remote_file("projects/a/new.md"), "new")
        self.assertEqual(self.remote_file("shared.md"), "remote")            # the other machine's push is kept
        self.assertEqual(self.remote_file("projects/b/x.md"), "0")           # another session's local commit is not
        self.assertEqual(git(self.origin, "log", "-1", "--format=%s", "main"), "session a: test")
        self.assertEqual(git(self.vault, "rev-parse", "HEAD"), head)          # the checkout is untouched
        self.assertEqual(git(self.vault, "status", "--porcelain"), status)

    def test_overlap_pushes_nothing(self):
        self.diverge(remote_rel="projects/a/sessions/s.md")                  # the remote changed our file too
        before = git(self.origin, "rev-parse", "main")
        r = self.publish("projects/a")
        self.assertEqual(r.returncode, 3)
        self.assertIn("projects/a/sessions/s.md", r.stderr)
        self.assertEqual(git(self.origin, "rev-parse", "main"), before)

    def test_already_published_content_is_not_an_overlap(self):
        self.diverge(remote_rel="shared.md")
        self.assertEqual(self.publish("projects/a").returncode, 0)
        before = git(self.origin, "rev-parse", "main")
        r = self.publish("projects/a")                                       # same content already on the remote
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(git(self.origin, "rev-parse", "main"), before)
        self.assertIn("nothing to publish", r.stdout)

    def test_not_diverged_pushes_normally(self):
        self.write(self.vault, "projects/a/sessions/s.md", "ours\n")
        git(self.vault, "commit", "--quiet", "-am", "ours")
        r = self.publish("projects/a")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(git(self.origin, "rev-parse", "main"), git(self.vault, "rev-parse", "HEAD"))

    def test_needs_paths(self):
        self.assertEqual(self.publish().returncode, 2)


if __name__ == "__main__":
    unittest.main()
