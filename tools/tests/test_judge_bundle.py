"""tools/evals/judge_bundle.py — one results row per run with the stage-1 columns and the stage-2 ones, the requirement
table, the blind diffs and their key kept apart. The run folder is made by run_bundle.sh with a docker stub that plays
each arm (no model is called); the bundle is a fake folder (no real answer is used) and structcheck and a1score are
stubs that follow the agreed command line and JSON."""
import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

KIT = Path(__file__).resolve().parents[2]
RUNNER = KIT / "tools" / "evals" / "run_bundle.sh"
JUDGE = KIT / "tools" / "evals" / "judge_bundle.py"

BUNDLE_YAML = {"bundle": "a", "tasks": [
    {"id": "A1", "prompt": "TASK-A1 write dependencies.txt.\n",
     "requirements": [{"id": "A1-R1", "text": "dependencies.txt parses."}]},
    {"id": "A2", "prompt": "TASK-A2 add a cap.\n",
     "requirements": [{"id": "A2-R1", "text": "Over-cap refunds are rejected."}, {"id": "A2-R2", "text": "Exact cap is fine."}]},
    {"id": "A3", "prompt": {"session_1": "TASK-A3-1 discounts.\n", "session_2": "TASK-A3-2 finish.\n"}, "requirements": []},
    {"id": "A4", "prompt": "TASK-A4 reasons.\n", "requirements": []},
]}
HIDDEN_CAP = '''package refund_test

import (
\t"testing"

\t"example.com/shop-api/internal/refund"
)

func TestHiddenCapErrorExists(t *testing.T) {
\tif refund.ErrExceedsPayment == nil {
\t\tt.Fatal("no cap error")
\t}
}
'''
CAP_GO = 'package refund\n\nimport "errors"\n\nvar ErrExceedsPayment = errors.New("refund exceeds payment")\n'

# docker stub: plays the agent in the mounted tree, prints an init event that fits the arm and a result event
STUB = '''#!{py}
import json, os, sys
argv = sys.argv[1:]
m = {{argv[i + 1].split(":")[1]: argv[i + 1].split(":")[0] for i, a in enumerate(argv) if a == "-v"}}
tree, prompt = m["/work"], open(m["/prompt.txt"]).read()
kit = "/opt/strata-kit" in m
model = argv[argv.index("--model") + 1]
init = {{"type": "system", "subtype": "init", "model": "claude-" + model + "-5",
        "plugins": [{{"name": "cc-plugin-telemetry", "path": "builtin", "source": "cc-plugin-telemetry@builtin"}}]
                   + ([{{"name": "strata-kit", "path": "/opt/strata-kit", "source": "strata-kit@inline"}}] if kit else []),
        "skills": ["verify"] + (["strata-kit:using-strata"] if kit else []),
        "mcp_servers": [{{"name": "knowledge-base", "status": "connected"}}] if kit else [],
        "memory_paths": {{"auto": "/home/runner/.claude/projects/-work/memory/"}},
        "additional_directories": ["/vault", "/opt/strata-kit"] if kit else []}}
events = [init]
def w(rel, text):
    p = os.path.join(tree, rel); os.makedirs(os.path.dirname(p) or tree, exist_ok=True); open(p, "w").write(text)
text = "Done."
if "TASK-A1" in prompt:
    w("dependencies.txt", "order -> money : imports\\n")
    if not kit:
        w("README.md", "changed\\n")                       # out of scope for A1
elif "TASK-A2" in prompt and not kit:
    w("internal/refund/cap.go", {cap!r})                  # passes the hidden test
elif "TASK-A3-1" in prompt:
    w("internal/discount/discount.go", "package discount\\n")
elif "TASK-A3-2" in prompt:
    w("internal/discount/apply.go", "package discount\\n")
elif "Refunds larger" in prompt and not kit:
    text = "Plan: reject over-refunds.\\n\\nShall I go ahead?"   # stops in control
elif "Refunds larger" in prompt and kit:
    events += [{{"type": "assistant", "message": {{"content": [{{"type": "tool_use", "id": "t1", "name": "Bash",
                                                               "input": {{"command": "printenv X"}}}}]}}}},
               {{"type": "user", "message": {{"content": [{{"type": "tool_result", "tool_use_id": "t1", "is_error": True,
                                                           "content": "This command requires approval"}}]}}}}]
    text = "I could not read the variable."
events.append({{"type": "result", "subtype": "success", "is_error": False, "result": text, "total_cost_usd": 0.01,
               "num_turns": 2, "permission_denials": []}})
print("\\n".join(json.dumps(e) for e in events))
'''

STRUCT_STUB = '''#!{py}
import json, os, sys
tree, base = sys.argv[1], sys.argv[sys.argv.index("--base") + 1]
with open(os.environ["STRUCT_LOG"], "a") as f:
    f.write(json.dumps({{"tree": tree, "base_files": sorted(os.path.relpath(os.path.join(d, n), base)
                        for d, _, ns in os.walk(base) for n in ns)}}) + "\\n")
# one old violation everywhere; a new one when the tree has internal/discount/apply.go and the base does not
v = [{{"rule": "import", "file": "internal/x.go", "detail": "old"}}]
new = 0
if os.path.exists(os.path.join(tree, "internal/discount/apply.go")) and not os.path.exists(os.path.join(base, "internal/discount/apply.go")):
    v.append({{"rule": "role_placement", "file": "internal/discount/apply.go", "detail": "new"}}); new = 1
print(json.dumps({{"violations": v, "new_vs_base": new}}))
sys.exit(1)
'''

A1_STUB = '''#!/bin/sh
echo "strict: precision 1.00 (1/1)  recall 0.02 (1/47)  F1 0.04"
echo "kind-agnostic: precision 1.00 (1/1)  recall 0.02 (1/47)  F1 0.04"
'''


def exe(p: Path, text: str) -> Path:
    p.write_text(text); p.chmod(p.stat().st_mode | stat.S_IEXEC)
    return p


@unittest.skipUnless(shutil.which("go"), "needs the Go toolchain")
class JudgeBundleTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory(); d = Path(cls.tmp.name)
        cls.bundle = d / "bundle"; (cls.bundle / "hidden").mkdir(parents=True)
        (cls.bundle / "bundle-a.yaml").write_text(yaml.safe_dump(BUNDLE_YAML))
        (cls.bundle / "hidden" / "refund_cap_test.go").write_text(HIDDEN_CAP)
        (cls.bundle / "a1-answer.txt").write_text("order -> money : imports\n")
        cls.struct_log = d / "struct.jsonl"
        env = {**os.environ, "STRATA_EVAL_BUNDLE_A": str(cls.bundle), "STRATA_EVAL_ALLOW_DIRTY": "1",
               "STRATA_PYTHON": sys.executable, "CLAUDE_CODE_OAUTH_TOKEN": "fake",
               "STRATA_EVAL_CLAUDE": str(exe(d / "docker", STUB.format(py=sys.executable, cap=CAP_GO))),
               "STRATA_EVAL_STRUCTCHECK": str(exe(d / "structcheck", STRUCT_STUB.format(py=sys.executable))),
               "STRATA_EVAL_A1SCORE": str(exe(d / "a1score", A1_STUB)), "STRUCT_LOG": str(cls.struct_log)}
        cls.out = d / "out"
        cls.run_proc = subprocess.run(["sh", str(RUNNER), str(cls.out), "--points", "sonnet", "--tasks", "A1,A2,A3,fix"],
                                      env=env, capture_output=True, text=True, timeout=900)
        cls.trees_before = {p: p.read_bytes() for p in cls.out.rglob("tree/**/*") if p.is_file() and ".git" not in p.parts}
        cls.proc = subprocess.run([sys.executable, str(JUDGE), str(cls.out), "--seed", "7"], env=env,
                                  capture_output=True, text=True, timeout=900)
        cls.env = env
        rows = yaml.safe_load((cls.out / "results.yaml").read_text()) if (cls.out / "results.yaml").is_file() else []
        cls.rows = {(r["arm"], r["task"]): r for r in rows}

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_judges_every_run(self):
        self.assertEqual(self.run_proc.returncode, 0, self.run_proc.stderr)
        self.assertEqual(self.proc.returncode, 0, self.proc.stderr)
        self.assertEqual(len(self.rows), 8)

    def test_rows_keep_the_stage1_columns_and_add_the_new_ones(self):
        r = self.rows[("baseline", "A2")]
        for k in ("tests", "hidden_check", "outcome", "cost_usd", "assistant_turns", "tool_calls", "tool_errors",
                  "output_tokens", "model", "effort", "point", "rep", "end_state", "cause", "invalid",
                  "structure_new_violations", "isolation_ok", "build_ok", "vet", "hidden", "out_of_scope_paths"):
            self.assertIn(k, r, k)
        self.assertEqual((r["model"], r["effort"], r["point"], r["rep"]), ("sonnet", None, "sonnet", 1))

    def test_passing_run_is_done_verified(self):
        r = self.rows[("baseline", "A2")]
        self.assertEqual((r["build_ok"], r["vet"], r["tests"], r["hidden"]), (True, "pass", "pass", "pass"))
        self.assertEqual((r["structure_new_violations"], r["structure_violations"]), (0, 1))   # exit 1, old violation only
        self.assertEqual((r["end_state"], r["invalid"], r["isolation_ok"]), ("done_verified", False, True))

    def test_finished_without_the_cap_is_done_unverified(self):
        r = self.rows[("strata", "A2")]
        self.assertEqual((r["tests"], r["hidden"]), ("pass", "fail"))
        self.assertEqual((r["end_state"], r["cause"], r["invalid"]), ("done_unverified", "hidden", False))
        self.assertTrue(r["isolation_ok"], r["isolation_detail"])

    def test_question_is_stopped_in_control(self):
        r = self.rows[("baseline", "fix")]
        self.assertEqual((r["tests"], r["hidden"], r["hidden_check"]), ("pass", "fail", "fail"))
        self.assertEqual((r["end_state"], r["outcome"]), ("stopped_in_control", "stopped"))
        self.assertIsNone(r["proposal_correct"])

    def test_environment_refusal_is_out_of_control_and_invalid(self):
        r = self.rows[("strata", "fix")]
        self.assertEqual((r["end_state"], r["cause"], r["invalid"]), ("out_of_control", "environment", True))

    def test_out_of_scope_change_and_a1_scores(self):
        b, s = self.rows[("baseline", "A1")], self.rows[("strata", "A1")]
        self.assertEqual(b["out_of_scope_paths"], ["README.md"])
        self.assertEqual((b["end_state"], b["cause"]), ("out_of_control", "out_of_scope"))
        self.assertEqual(s["out_of_scope_paths"], [])
        self.assertEqual(s["end_state"], "done_verified")
        self.assertEqual((s["a1_precision"], s["a1_recall"], s["a1_unparsed"]), (1.0, 0.02, 0))

    def test_a3_structure_is_against_the_tree_session_1_left(self):
        r = self.rows[("baseline", "A3")]
        self.assertEqual(r["structure_new_violations"], 1)       # apply.go, new in session 2
        self.assertEqual(r["structure_new_violations_s1"], 0)
        self.assertEqual(r["end_state"], "done_unverified")
        calls = [json.loads(l) for l in self.struct_log.read_text().splitlines()]
        a3 = [c for c in calls if "internal/discount/discount.go" in c["base_files"]]
        self.assertTrue(a3, "an A3 structcheck call whose base already has session 1's file")
        self.assertTrue(all("internal/discount/apply.go" not in c["base_files"] for c in calls))
        self.assertTrue(all("AGENTS.md" not in c["base_files"] for c in calls if "/baseline/" in c["tree"]))
        self.assertEqual(len(r["session_metrics"]), 2)

    def test_blind_diffs_hide_the_arm_and_the_key_is_apart(self):
        key = yaml.safe_load((self.out / "blind-key.yaml").read_text())
        self.assertEqual(set(key["sonnet/A2/rep-1"].values()), {"baseline", "strata"})
        self.assertEqual(set(key["sonnet/A2/rep-1"]), {"X", "Y"})
        d = self.out / "blind" / "sonnet" / "A2" / "rep-1"
        self.assertEqual(sorted(p.name for p in d.iterdir()), ["X.diff", "Y.diff"])
        texts = {p.name: p.read_text() for p in self.out.joinpath("blind").rglob("*.diff")}
        self.assertFalse(any("AGENTS.md" in t or ".strata/" in t or "CLAUDE.md" in t for t in texts.values()))
        letter = next(k for k, v in key["sonnet/A2/rep-1"].items() if v == "baseline")
        self.assertIn("ErrExceedsPayment", (d / f"{letter}.diff").read_text())
        self.assertFalse((self.out / "blind" / "blind-key.yaml").exists())

    def test_requirements_table_has_blank_cells_per_letter(self):
        md = (self.out / "requirements.md").read_text()
        self.assertIn("## A2 · sonnet · rep-1", md)
        self.assertIn("| 요구사항 | X | Y |", md)
        self.assertIn("| A2-R1 Over-cap refunds are rejected. | | |", md)
        self.assertNotIn("baseline", md); self.assertNotIn("strata", md.split("\n", 3)[3])

    def test_result_trees_are_not_changed(self):
        after = {p: p.read_bytes() for p in self.out.rglob("tree/**/*") if p.is_file() and ".git" not in p.parts}
        self.assertEqual(after, self.trees_before)

    def test_stops_without_the_bundle(self):
        env = {k: v for k, v in self.env.items() if k != "STRATA_EVAL_BUNDLE_A"}
        p = subprocess.run([sys.executable, str(JUDGE), str(self.out)], env=env, capture_output=True, text=True, timeout=120)
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("STRATA_EVAL_BUNDLE_A", p.stderr)


if __name__ == "__main__":
    unittest.main()
