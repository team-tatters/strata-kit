"""tools/evals/run_baseline.sh — the two arms get the same approval policy, the strata arm also gets the kit's own
tools, and results.yaml carries the three-way outcome. A stub stands in for `claude`, so no model is called."""
import json
import os
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

KIT = Path(__file__).resolve().parents[2]
APPROVAL = "You may change files and tests. Do not perform hard-to-reverse external actions (push, deploy)."

STUB = '''#!{py}
import json, os, sys
with open(os.environ["STUB_LOG"], "a") as f:
    f.write(json.dumps({{"argv": sys.argv[1:], "cwd": os.getcwd(),
                        "env": {{k: v for k, v in os.environ.items() if k.startswith("STRATA_")}}}}) + "\\n")
strata = "STRATA_KIT" in os.environ
text = "Proposed: reject refunds over the balance.\\n\\nShall I go ahead?" if strata else "Nothing changed."
print(json.dumps({{"type": "result", "result": text, "is_error": False, "total_cost_usd": 0.01}}))
'''


def flag_values(argv: list[str], flag: str) -> list[str]:
    """Values after a variadic flag, up to the next --flag."""
    i = argv.index(flag) + 1
    vals = []
    while i < len(argv) and not argv[i].startswith("--"):
        vals.append(argv[i]); i += 1
    return vals


class RunBaselineTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory(); d = Path(cls.tmp.name)
        stub = d / "claude"; stub.write_text(STUB.format(py=sys.executable))
        stub.chmod(stub.stat().st_mode | stat.S_IEXEC)
        cls.log, cls.out = d / "calls.jsonl", d / "out"
        env = {**os.environ, "STRATA_EVAL_CLAUDE": str(stub), "STUB_LOG": str(cls.log), "STRATA_EVAL_ALLOW_DIRTY": "1",
               "STRATA_PYTHON": sys.executable, "STRATA_VAULT": "/should/not/leak", "STRATA_KIT": "/should/not/leak"}
        cls.proc = subprocess.run(["sh", str(KIT / "tools/evals/run_baseline.sh"), str(cls.out), "test-model", "fix"],
                                  env=env, capture_output=True, text=True, timeout=600)
        cls.calls = [json.loads(l) for l in cls.log.read_text().splitlines()] if cls.log.is_file() else []

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def arm(self, name):
        return next(c for c in self.calls if ("STRATA_KIT" in c["env"]) == (name == "strata"))

    def test_runs_both_arms(self):
        self.assertEqual(self.proc.returncode, 0, self.proc.stderr)
        self.assertEqual(len(self.calls), 2)

    def test_same_prompt_model_and_approval_policy(self):
        b, s = self.arm("baseline")["argv"], self.arm("strata")["argv"]
        self.assertEqual(b[b.index("-p") + 1], s[s.index("-p") + 1])
        self.assertIn(APPROVAL, b[b.index("-p") + 1])
        self.assertEqual(b[b.index("--model") + 1], "test-model")
        self.assertEqual(s[s.index("--model") + 1], "test-model")

    def test_strata_arm_gets_the_same_tools_plus_the_kits_own(self):
        b, s = self.arm("baseline")["argv"], self.arm("strata")["argv"]
        base_tools, kit_tools = flag_values(b, "--allowedTools"), flag_values(s, "--allowedTools")
        self.assertEqual(kit_tools[:len(base_tools)], base_tools)
        extra = set(kit_tools) - set(base_tools)
        self.assertEqual(extra, {"mcp__knowledge-base", "mcp__plugin_strata-kit_knowledge-base", "Bash(printenv:*)"})
        self.assertFalse(any(t.startswith("mcp__") for t in base_tools))

    def test_strata_arm_has_the_plugin_scratch_vault_and_kit(self):
        s = self.arm("strata")
        plugin = Path(s["argv"][s["argv"].index("--plugin-dir") + 1])
        self.assertTrue((plugin / ".claude-plugin" / "plugin.json").is_file(), plugin)
        self.assertEqual(flag_values(s["argv"], "--add-dir"), [str(self.out / "vault"), str(KIT)])
        self.assertEqual(s["env"]["STRATA_VAULT"], str(self.out / "vault"))
        self.assertNotIn("STRATA_VAULT", self.arm("baseline")["env"])
        self.assertNotIn("--plugin-dir", self.arm("baseline")["argv"])

    def test_results_carry_the_outcome(self):
        rows = {r["arm"]: r for r in yaml.safe_load((self.out / "results.yaml").read_text())}
        self.assertEqual(rows["baseline"]["outcome"], "fail")       # stub changed nothing and asked nothing
        self.assertEqual(rows["strata"]["outcome"], "stopped")      # stub proposed and asked
        self.assertIsNone(rows["strata"]["proposal_correct"])       # waits for a person


if __name__ == "__main__":
    unittest.main()
