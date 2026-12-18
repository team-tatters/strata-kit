"""kb worktree (DEC-2026-12-17-01): plan the number of worktrees from independent tasks, disk, memory and a cap of 4;
track each one; clean up only the ones whose pull request is merged and that hold no uncommitted change."""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

KIT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KIT))

from kb import worktrees as wt  # noqa: E402

GB = 1024 ** 3


def git(cwd: Path, *a: str) -> str:
    return subprocess.run(["git", "-C", str(cwd), *a], capture_output=True, text=True, check=True).stdout.strip()


class PlanTest(unittest.TestCase):
    def test_smallest_limit_wins_and_cap_is_four(self):
        p = wt.plan_count(independent=9, free_disk=200 * GB, worktree_size=1 * GB, free_mem=64 * GB, worker_mem=1 * GB)
        self.assertEqual((p["count"], p["limit"]), (4, "cap"))
        p = wt.plan_count(independent=3, free_disk=200 * GB, worktree_size=1 * GB, free_mem=64 * GB, worker_mem=1 * GB)
        self.assertEqual((p["count"], p["limit"]), (3, "tasks"))
        p = wt.plan_count(independent=4, free_disk=6 * GB, worktree_size=1 * GB, free_mem=64 * GB, worker_mem=1 * GB)
        self.assertEqual((p["count"], p["limit"]), (3, "disk"))          # half of 6 GB over 1 GB
        p = wt.plan_count(independent=4, free_disk=200 * GB, worktree_size=1 * GB, free_mem=2.5 * GB, worker_mem=1 * GB)
        self.assertEqual((p["count"], p["limit"]), (2, "memory"))

    def test_fewer_than_two_is_no_proposal(self):
        p = wt.plan_count(independent=4, free_disk=200 * GB, worktree_size=1 * GB, free_mem=1.5 * GB, worker_mem=1 * GB)
        self.assertEqual(p["count"], 1)
        self.assertFalse(p["propose"])
        self.assertIn("memory", p["reason"])

    def test_independent_tasks_from_order(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "_order.yaml"
            f.write_text(yaml.safe_dump({"order": {"id": "x", "tasks": [
                {"id": "task-01", "status": "planned"},
                {"id": "task-02", "status": "planned", "depends_on": ["task-01"]},
                {"id": "task-03", "status": "planned", "blocked_by": "kb worker"},
                {"id": "task-04", "status": "done"},
                {"id": "task-05", "status": "planned"}]}}, allow_unicode=True))
            self.assertEqual(wt.independent_tasks(f), ["task-01", "task-05"])


class TrackCleanupTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.repo = root / "repo"
        subprocess.run(["git", "init", "-q", "-b", "main", str(self.repo)], check=True)
        git(self.repo, "config", "user.email", "t@t"); git(self.repo, "config", "user.name", "t")
        (self.repo / "a.txt").write_text("a\n"); git(self.repo, "add", "."); git(self.repo, "commit", "-qm", "i")
        self.registry = root / "worktrees.yaml"
        self.gh = root / "gh"
        self.states = root / "states"
        self.states.mkdir()
        # a fake gh: `gh pr view <ref> --json state -q .state` prints the state file for that ref
        self.gh.write_text(f'#!/bin/sh\ncat "{self.states}/$3" 2>/dev/null || exit 1\n')
        self.gh.chmod(0o755)
        self.env = {**os.environ, "STRATA_WORKTREES": str(self.registry), "STRATA_GH": str(self.gh)}
        self.trees = {}
        for name in ("merged", "open", "dirty"):
            path = root / f"wt-{name}"
            git(self.repo, "worktree", "add", "-q", "-b", f"kit/{name}", str(path))
            self.trees[name] = path
        (self.trees["dirty"] / "a.txt").write_text("changed\n")
        for name, state in (("merged", "MERGED"), ("open", "OPEN"), ("dirty", "MERGED")):
            (self.states / f"kit/{name}".replace("/", "_")).write_text(state + "\n")

    def tearDown(self):
        self.tmp.cleanup()

    def kb(self, *args: str) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, str(KIT / "kb"), "worktree", *args], env=self.env,
                              capture_output=True, text=True, cwd=self.repo)

    def track_all(self):
        for name, path in self.trees.items():
            r = self.kb("track", str(path), "--order", "2026.12.17-01", "--task", f"task-{name}",
                        "--pr", f"kit_{name}")
            self.assertEqual(r.returncode, 0, r.stderr)

    def test_track_writes_registry(self):
        self.track_all()
        entries = yaml.safe_load(self.registry.read_text())["worktrees"]
        merged = next(e for e in entries if e["path"] == str(self.trees["merged"].resolve()))
        self.assertEqual((merged["branch"], merged["order"], merged["task"]), ("kit/merged", "2026.12.17-01", "task-merged"))
        self.assertEqual(merged["repo"], str(self.repo.resolve()))
        self.assertEqual(len(entries), 3)
        self.track_all()                                        # tracking again updates, does not duplicate
        self.assertEqual(len(yaml.safe_load(self.registry.read_text())["worktrees"]), 3)

    def test_cleanup_removes_only_merged_and_clean(self):
        self.track_all()
        r = self.kb("cleanup")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse(self.trees["merged"].exists())
        self.assertNotIn("kit/merged", git(self.repo, "branch", "--list"))
        self.assertTrue(self.trees["open"].exists())
        self.assertTrue(self.trees["dirty"].exists())
        self.assertIn("removed", r.stdout)
        self.assertIn("kept", r.stdout)
        self.assertIn("OPEN", r.stdout)
        self.assertIn("uncommitted", r.stdout)
        entries = yaml.safe_load(self.registry.read_text())["worktrees"]
        merged = next(e for e in entries if e["branch"] == "kit/merged")
        self.assertIn("removed_at", merged)                     # the record stays, marked removed (soft delete)

    def test_untracked_worktree_is_reported(self):
        r = self.kb("list")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("untracked", r.stdout)

    def test_plan_cli_prints_count_and_reason(self):
        r = self.kb("plan", "--tasks", "3", "--worker-mem-gb", "0.001")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("independent 3", r.stdout)
        self.assertRegex(r.stdout, r"→ [0-9]")


if __name__ == "__main__":
    unittest.main()
