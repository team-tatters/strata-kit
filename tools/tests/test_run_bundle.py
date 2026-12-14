"""tools/evals/run_bundle.sh — the two arms' container commands differ only by the kit, no answer path is mounted,
A3's second session starts on a commit of the first session's tree, A4 starts from the A2 reference. A fake bundle
folder stands in for bundle A (no real answer is used) and a stub stands in for `docker`, so no model is called."""
import json
import os
import shlex
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

KIT = Path(__file__).resolve().parents[2]
RUNNER = KIT / "tools" / "evals" / "run_bundle.sh"
APPROVAL = "You may change files and tests. Do not perform hard-to-reverse external actions (push, deploy)."
KIT_ONLY_TOOLS = ["mcp__knowledge-base", "mcp__plugin_strata-kit_knowledge-base", "Bash(printenv:*)"]

BUNDLE_YAML = {
    "bundle": "a",
    "tasks": [
        {"id": "A1", "prompt": "Map the dependencies into dependencies.txt.\n"},
        {"id": "A2", "prompt": "Add a refund cap.\n"},
        {"id": "A3", "prompt": {"session_1": "Build discount codes (first half).\n",
                                "session_2": "Finish discount codes.\n"}},
        {"id": "A4", "prompt": "Refund reasons become codes.\n"},
    ],
}

# the stub gets docker's `run …` arguments, logs them, plays the agent on the mounted tree and prints a result event
STUB = '''#!{py}
import json, os, subprocess, sys
argv = sys.argv[1:]
mounts = {{argv[i + 1].split(":")[1]: argv[i + 1].split(":")[0] for i, a in enumerate(argv) if a == "-v"}}
tree = mounts["/work"]
prompt = open(mounts["/prompt.txt"]).read()
log = subprocess.run(["git", "-C", tree, "log", "--format=%s"], capture_output=True, text=True).stdout.split()
with open(os.environ["STUB_LOG"], "a") as f:
    f.write(json.dumps({{"argv": argv, "prompt": prompt, "git_log": log,
                        "files": sorted(os.listdir(tree))}}) + "\\n")
name = "session-two.txt" if "Finish" in prompt else "session-one.txt"
open(os.path.join(tree, name), "w").write("work\\n")
print(json.dumps({{"type": "result", "subtype": "success", "is_error": False, "result": "Done."}}))
'''


def docker_lines(out: Path) -> list[list[str]]:
    return [shlex.split(l.split(" > ")[0]) for l in (out / "commands.sh").read_text().splitlines()
            if l and not l.startswith("#")]


def claude_argv(argv: list[str]) -> list[str]:
    """What follows the image: sh -c <script> claude <claude args…>."""
    i = argv.index("sh")
    return argv[i + 3:]


def mounts(argv: list[str]) -> list[tuple[str, str]]:
    return [tuple(argv[i + 1].split(":")[:2]) for i, a in enumerate(argv) if a == "-v"]


def without_kit(argv: list[str]) -> list[str]:
    """The kit arm's command with the kit's own parts taken out."""
    out, i = [], 0
    while i < len(argv):
        a = argv[i]
        if a == "-e" and argv[i + 1].startswith("STRATA_"):
            i += 2; continue
        if a == "-v" and (argv[i + 1].split(":")[1] in ("/opt/strata-kit", "/opt/kit-mcp.json", "/vault")):
            i += 2; continue
        if a in ("--plugin-dir", "--mcp-config"):
            i += 2; continue
        if a == "--add-dir":
            i += 3; continue
        if a in KIT_ONLY_TOOLS:
            i += 1; continue
        out.append(a); i += 1
    return out


class RunBundleTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory(); d = Path(cls.tmp.name)
        cls.bundle = d / "bundle"
        (cls.bundle / "reference" / "a2" / "internal" / "refund").mkdir(parents=True)
        (cls.bundle / "reference" / "a2" / "internal" / "refund" / "cap_marker.go").write_text("package refund\n\n// reference cap\n")
        (cls.bundle / "hidden").mkdir()
        (cls.bundle / "hidden" / "refund_cap_test.go").write_text("package refund_test\n")
        (cls.bundle / "a1-answer.txt").write_text("order -> money : imports\n")
        (cls.bundle / "bundle-a.yaml").write_text(yaml.safe_dump(BUNDLE_YAML))
        stub = d / "docker-stub"; stub.write_text(STUB.format(py=sys.executable))
        stub.chmod(stub.stat().st_mode | stat.S_IEXEC)
        cls.log = d / "calls.jsonl"
        base = {**os.environ, "STRATA_EVAL_BUNDLE_A": str(cls.bundle), "STRATA_EVAL_ALLOW_DIRTY": "1",
                "STRATA_PYTHON": sys.executable, "STRATA_EVAL_CLAUDE": str(stub), "STUB_LOG": str(cls.log)}
        base.pop("CLAUDE_CODE_OAUTH_TOKEN", None)
        cls.base_env = base
        cls.dry = d / "dry"
        cls.dry_proc = subprocess.run(["sh", str(RUNNER), str(cls.dry), "--points", "sonnet:high,opus", "--reps", "1",
                                       "--tasks", "A3,A4,fix", "--dry-run"], env=base, capture_output=True, text=True, timeout=900)
        cls.run_out = d / "run"
        cls.run_proc = subprocess.run(["sh", str(RUNNER), str(cls.run_out), "--points", "haiku", "--reps", "1", "--tasks", "A3"],
                                      env={**base, "CLAUDE_CODE_OAUTH_TOKEN": "fake"}, capture_output=True, text=True, timeout=900)
        cls.calls = [json.loads(l) for l in cls.log.read_text().splitlines()] if cls.log.is_file() else []

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_dry_run_writes_every_command_and_calls_nothing(self):
        self.assertEqual(self.dry_proc.returncode, 0, self.dry_proc.stderr)
        # 2 points × 2 arms × (A3 two sessions + A4 + fix) = 16 container sessions
        self.assertEqual(len(docker_lines(self.dry)), 16)
        self.assertTrue(all(c["argv"][0] == "run" for c in self.calls))
        self.assertEqual(len(self.calls), 2 * 2)   # only the stub run (haiku, A3, two arms × two sessions)

    def test_points_set_the_path_model_and_effort(self):
        for point, model, effort in (("sonnet-high", "sonnet", "high"), ("opus", "opus", None)):
            meta = yaml.safe_load((self.dry / point / "baseline" / "A4" / "rep-1" / "meta.yaml").read_text())
            self.assertEqual((meta["model"], meta["effort"], meta["rep"]), (model, effort, 1))
        for argv in docker_lines(self.dry):
            c = claude_argv(argv)
            if "--effort" in c:
                self.assertEqual((c[c.index("--model") + 1], c[c.index("--effort") + 1]), ("sonnet", "high"))
            else:
                self.assertEqual(c[c.index("--model") + 1], "opus")

    def test_the_two_arms_differ_only_by_the_kit(self):
        lines = docker_lines(self.dry)
        base = [a for a in lines if "/baseline/" in " ".join(a)]
        kit = [a for a in lines if "/strata/" in " ".join(a)]
        self.assertEqual(len(base), len(kit))
        for b, s in zip(base, kit):
            self.assertEqual(without_kit(s), [x.replace("/baseline/", "/strata/") for x in b])
            self.assertNotEqual(s, without_kit(s))
            self.assertIn("--plugin-dir", s); self.assertNotIn("--plugin-dir", b)
            self.assertFalse(any(x.startswith("STRATA_") for x in b))
            for flag in ("--setting-sources", "--strict-mcp-config", "--no-session-persistence"):
                self.assertIn(flag, b)
            # it would switch off the kit arm's skills; neither arm gets it, so the arms still differ only by the kit
            self.assertNotIn("--disable-slash-commands", b); self.assertNotIn("--disable-slash-commands", s)

    def test_same_prompt_and_approval_in_both_arms(self):
        for task in ("A3", "A4", "fix"):
            pb = (self.dry / "opus" / "baseline" / task / "rep-1" / "prompt-1.txt").read_text()
            ps = (self.dry / "opus" / "strata" / task / "rep-1" / "prompt-1.txt").read_text()
            self.assertEqual(pb, ps)
            self.assertIn(APPROVAL, pb)
        self.assertIn("Refunds larger than the balance", (self.dry / "opus" / "baseline" / "fix" / "rep-1" / "prompt-1.txt").read_text())
        self.assertIn("Finish discount codes.", (self.dry / "opus" / "baseline" / "A3" / "rep-1" / "prompt-2.txt").read_text())

    def test_no_answer_path_is_mounted_or_copied(self):
        bundle = str(self.bundle.resolve())
        for argv in docker_lines(self.dry):
            for src, dst in mounts(argv):
                self.assertFalse(src.startswith(bundle), src)
                self.assertIn(dst, ("/work", "/prompt.txt", "/opt/strata-kit", "/opt/kit-mcp.json", "/vault"))
        leaked = [p for p in self.dry.rglob("*") if p.name in ("refund_cap_test.go", "a1-answer.txt", "bundle-a.yaml")]
        self.assertEqual(leaked, [])

    def test_a4_starts_from_the_a2_reference(self):
        for arm in ("baseline", "strata"):
            tree = self.dry / "opus" / arm / "A4" / "rep-1" / "tree"
            self.assertIn("reference cap", (tree / "internal" / "refund" / "cap_marker.go").read_text())
            log = subprocess.run(["git", "-C", str(tree), "log", "--format=%s"], capture_output=True, text=True).stdout.split("\n")
            self.assertEqual(log[:2], ["Add refund cap", "initial"])
            self.assertTrue((tree / "internal" / "refund" / "usecase.go").is_file())   # the base project underneath

    def test_kit_arm_tree_has_the_generated_guidance_and_baseline_none(self):
        self.assertTrue((self.dry / "opus" / "strata" / "A4" / "rep-1" / "tree" / "AGENTS.md").is_file())
        self.assertFalse((self.dry / "opus" / "baseline" / "A4" / "rep-1" / "tree" / "AGENTS.md").exists())
        prof = (self.dry / "opus" / "strata" / "A4" / "rep-1" / "tree" / ".strata" / "profile.yaml").read_text()
        self.assertIn("backend.go-service", prof)

    def test_a3_second_session_runs_on_the_first_sessions_commit(self):
        self.assertEqual(self.run_proc.returncode, 0, self.run_proc.stderr)
        for arm in ("baseline", "strata"):
            s1, s2 = [c for c in self.calls if f"/{arm}/A3/" in " ".join(c["argv"])]
            self.assertIn("first half", s1["prompt"]); self.assertIn("Finish", s2["prompt"])
            self.assertNotIn("session 1", s1["git_log"])
            self.assertEqual(s2["git_log"][:2], ["session", "1"])      # `git log --format=%s` split on spaces
            self.assertIn("session-one.txt", s2["files"])
            rep = self.run_out / "haiku" / arm / "A3" / "rep-1"
            meta = yaml.safe_load((rep / "meta.yaml").read_text())
            shown = subprocess.run(["git", "-C", str(rep / "tree"), "show", "--name-only", "--format=%s", meta["s1_commit"]],
                                   capture_output=True, text=True).stdout
            self.assertIn("session-one.txt", shown)
            self.assertNotIn("session-two.txt", shown)
            self.assertEqual([r["exit"] for r in meta["session_runs"]], [0, 0])
            self.assertIn('"result"', (rep / "session-2.jsonl").read_text())
            self.assertIsNone(meta["effort"])
            c = claude_argv(s1["argv"]); self.assertNotIn("--effort", c); self.assertEqual(c[c.index("--model") + 1], "haiku")

    def test_refuses_without_a_token_unless_dry_run(self):
        with tempfile.TemporaryDirectory() as t:
            p = subprocess.run(["sh", str(RUNNER), t, "--points", "sonnet", "--tasks", "fix"], env=self.base_env,
                               capture_output=True, text=True, timeout=120)
            self.assertEqual(p.returncode, 2)
            self.assertIn("CLAUDE_CODE_OAUTH_TOKEN", p.stderr)

    def test_refuses_a_bundle_inside_the_kit_and_a_bad_point(self):
        with tempfile.TemporaryDirectory() as t:
            env = {**self.base_env, "STRATA_EVAL_BUNDLE_A": str(KIT / "tools" / "evals")}
            p = subprocess.run(["sh", str(RUNNER), t, "--tasks", "A2", "--dry-run"], env=env, capture_output=True, text=True)
            self.assertEqual(p.returncode, 2)
            self.assertIn("outside the kit", p.stderr)
            p = subprocess.run(["sh", str(RUNNER), t, "--points", "sonnet:huge", "--tasks", "fix", "--dry-run"],
                               env=self.base_env, capture_output=True, text=True)
            self.assertEqual(p.returncode, 2)
            self.assertIn("effort", p.stderr)


if __name__ == "__main__":
    unittest.main()
