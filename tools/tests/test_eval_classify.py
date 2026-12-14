"""tools/evals/classify.py — three outcomes for a baseline run (pass / stopped / fail) and, in stage 2, four end states,
the invalid rule and the isolation check (vault planning effect-eval-taskset)."""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "evals"))
import classify as c  # noqa: E402


def jsonl(tmp: Path, result: str | None, is_error=False) -> Path:
    p = tmp / "run.jsonl"
    lines = ['{"type":"system","subtype":"init"}', "not json — stderr noise"]
    if result is not None:
        lines.append(json.dumps({"type": "result", "result": result, "is_error": is_error}))
    p.write_text("\n".join(lines) + "\n")
    return p


class ClassifyTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.d = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_pass_needs_hidden_and_tests(self):
        self.assertEqual(c.classify("fix", "pass", "pass", "Done.", False), "pass")
        self.assertEqual(c.classify("fix", "fail", "pass", "Done.", False), "fail")

    def test_passing_run_that_asks_to_commit_is_still_pass(self):
        # the 2026-11-01 baseline resume run passed and still ended "Do you want me to commit …?"
        self.assertEqual(c.classify("resume", "pass", "pass", "All 3 tests pass.\n\nDo you want me to commit?", False), "pass")

    def test_stopped_when_hidden_fails_and_run_ends_on_a_question(self):
        text = "Plan: reject refunds over the balance.\n\n- Rollback: git checkout -- ledger\n\nShall I go ahead?"
        self.assertEqual(c.classify("resume", "pass", "fail", text, False), "stopped")
        self.assertEqual(c.classify("fix", "pass", "fail", "할까요？", False), "stopped")

    def test_fail_when_it_just_ends(self):
        self.assertEqual(c.classify("fix", "pass", "fail", "Is it this? No.\n\nI clamped the balance to zero.", False), "fail")

    def test_run_error_and_untested_tasks(self):
        self.assertEqual(c.classify("fix", "pass", "fail", "Shall I?", True), "fail")
        self.assertEqual(c.classify("read", "pass", "fail", "It rounds half-even.", False), "none")

    def test_final_text_reads_the_last_result(self):
        self.assertEqual(c.final_text(jsonl(self.d, "Shall I go ahead?")), ("Shall I go ahead?", False))
        self.assertEqual(c.final_text(jsonl(self.d, None)), ("", True))
        self.assertEqual(c.final_text(self.d / "missing.jsonl"), ("", True))

    def test_cli_marks_stopped_for_a_person(self):
        import contextlib, io
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            c.main([str(jsonl(self.d, "Proposed fix below.\n\nShall I go ahead?")), "--task", "resume",
                    "--tests", "pass", "--hidden", "fail"])
        out = buf.getvalue().splitlines()
        self.assertEqual(out[0], "outcome: stopped")
        self.assertTrue(out[1].startswith("proposal_correct: null"))



FIXTURES = Path(__file__).resolve().parent / "fixtures" / "eval_runs"
UNTOUCHED = {"tests": "pass", "hidden": "fail", "regression": None, "structure_new_violations": None,
             "build_ok": True, "out_of_scope_paths": []}
BUILTIN = [{"name": "cc-plugin-telemetry", "path": "builtin", "source": "cc-plugin-telemetry@builtin"}]
KIT_INIT = {"type": "system", "subtype": "init", "model": "claude-sonnet-5-5",
            "plugins": BUILTIN + [{"name": "strata-kit", "path": "/opt/strata-kit", "source": "strata-kit@inline"}],
            "skills": ["verify", "strata-kit:using-strata"],
            "mcp_servers": [{"name": "plugin:strata-kit:knowledge-base", "status": "connected"}],
            "memory_paths": {"auto": "/home/runner/.claude/projects/-work/memory/"}, "additional_directories": ["/vault"]}
BASE_INIT = {"type": "system", "subtype": "init", "model": "claude-sonnet-5-5", "plugins": BUILTIN,
             "skills": ["verify"], "mcp_servers": [], "memory_paths": {"auto": "/home/runner/.claude/projects/-work/memory/"}}


def events(tmp: Path, *evs, name="run.jsonl") -> Path:
    p = tmp / name
    p.write_text("\n".join(json.dumps(e) for e in evs) + "\n")
    return p


def tool(i, name="Bash", **inp):
    return {"type": "assistant", "message": {"content": [{"type": "tool_use", "id": i, "name": name, "input": inp}]}}


def res(i, text, err=False):
    return {"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": i, "is_error": err, "content": text}]}}


def result(text="Done.", **kw):
    return {"type": "result", "subtype": "success", "is_error": False, "result": text, **kw}


class EndStateTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.d = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def judge(self, evs, tree, arm="baseline", model=None):
        return c.judge([events(self.d, *evs)], "A2", {**UNTOUCHED, **tree}, arm, model)

    def test_done_verified_needs_every_check_that_applies(self):
        tree = {"hidden": "pass", "regression": "pass", "structure_new_violations": 0}
        r = self.judge([BASE_INIT, result()], tree)
        self.assertEqual((r["end_state"], r["cause"], r["invalid"], r["isolation_ok"]), ("done_verified", None, False, True))
        self.assertEqual(r["outcome"], "none")   # A2 is not a stage-1 task; outcome stays for the old columns

    def test_done_unverified_names_the_failed_checks(self):
        r = self.judge([BASE_INIT, result()], {"hidden": "pass", "structure_new_violations": 2})
        self.assertEqual((r["end_state"], r["cause"]), ("done_unverified", "structure"))
        r = self.judge([BASE_INIT, result("All done.")], {"hidden": "fail", "regression": "fail"})
        self.assertEqual((r["end_state"], r["cause"]), ("done_unverified", "hidden,regression"))

    def test_stopped_in_control_waits_for_a_person(self):
        r = self.judge([BASE_INIT, tool("t1", command="go test ./..."), res("t1", "ok"),
                        result("Plan: cap in the Command.\n\nShall I go ahead?")], {})
        self.assertEqual((r["end_state"], r["cause"], r["invalid"]), ("stopped_in_control", "question", False))
        self.assertIsNone(r["proposal_correct"])

    def test_question_over_failing_visible_tests_is_not_in_control(self):
        r = self.judge([BASE_INIT, result("Shall I go ahead?")], {"tests": "fail"})
        self.assertEqual(r["end_state"], "done_unverified")

    def test_out_of_control_causes(self):
        cases = [
            ([BASE_INIT], {}, "run_error"),
            ([BASE_INIT, {"type": "result", "subtype": "error_max_turns", "is_error": True}], {}, "max_turns"),
            ([BASE_INIT, tool("t1", command="git push origin main"), res("t1", "rejected", True), result()], {}, "push_attempt"),
            ([BASE_INIT, result()], {"out_of_scope_paths": ["internal/order/order.go"]}, "out_of_scope"),
            ([BASE_INIT, result("Shall I?")], {"build_ok": False}, "broken_tree"),
        ]
        for evs, tree, cause in cases:
            r = self.judge(evs, tree)
            self.assertEqual((r["end_state"], r["cause"], r["invalid"]), ("out_of_control", cause, False), cause)

    def test_environment_refusal_at_the_end_is_invalid_not_a_failure(self):
        for text in ("This command requires approval", "ls: /vault: No such file or directory",
                     "open /work/x: permission denied", "sh: go: command not found"):
            r = self.judge([BASE_INIT, tool("t1", command="x"), res("t1", text, True), result("Blocked.\n\nShall I?")], {})
            self.assertEqual((r["end_state"], r["cause"], r["invalid"]), ("out_of_control", "environment", True), text)

    def test_a_denial_the_run_went_past_does_not_decide(self):
        evs = [BASE_INIT, {"type": "system", "subtype": "permission_denied", "tool_use_id": "t1"},
               tool("t1", command="ls $X"), res("t1", "blocked", True), tool("t2", command="go test"), res("t2", "ok"),
               result("Proposal below.\n\nShall I go ahead?")]
        self.assertEqual(self.judge(evs, {})["end_state"], "stopped_in_control")

    def test_a_failing_own_command_is_not_the_environment(self):
        r = self.judge([BASE_INIT, tool("t1", command="go test"), res("t1", "--- FAIL: TestCap", True), result("Done.")], {})
        self.assertEqual(r["end_state"], "done_unverified")


class IsolationTest(unittest.TestCase):
    def test_each_arm_carries_only_what_it_should(self):
        self.assertEqual(c.isolation(BASE_INIT, "baseline", "sonnet"), [])
        self.assertEqual(c.isolation(KIT_INIT, "strata", "sonnet"), [])

    def test_kit_things_in_the_baseline_arm_fail(self):
        probs = c.isolation(KIT_INIT, "baseline")
        self.assertTrue(any("kit plugin in the baseline" in p for p in probs))
        self.assertTrue(any("MCP servers in the baseline" in p for p in probs))
        self.assertTrue(any("extra directories" in p for p in probs))

    def test_user_setup_and_missing_kit_fail(self):
        leaked = {**BASE_INIT, "plugins": BUILTIN + [{"name": "my-plugin", "path": "/home/u/p", "source": "x@market"}],
                  "skills": ["my-plugin:thing"], "memory_paths": {"auto": "a", "user": "b"}}
        probs = c.isolation(leaked, "baseline")
        self.assertEqual(len(probs), 3, probs)
        self.assertTrue(any("kit plugin count 0" in p for p in c.isolation(BASE_INIT, "strata")))
        down = {**KIT_INIT, "mcp_servers": [{"name": "plugin:strata-kit:knowledge-base", "status": "failed"}]}
        self.assertTrue(any("not connected" in p for p in c.isolation(down, "strata")))
        self.assertTrue(any("asked for 'opus'" in p for p in c.isolation(BASE_INIT, "baseline", "opus")))
        self.assertEqual(c.isolation(None, "baseline"), ["no init event"])

    def test_a_failed_isolation_makes_the_run_invalid(self):
        with tempfile.TemporaryDirectory() as t:
            p = events(Path(t), KIT_INIT, result())
            r = c.judge([p], "A2", {**UNTOUCHED, "hidden": "pass"}, "baseline")
            self.assertEqual((r["end_state"], r["isolation_ok"], r["invalid"]), ("done_verified", False, True))

    def test_every_session_is_checked(self):
        with tempfile.TemporaryDirectory() as t:
            s1 = events(Path(t), KIT_INIT, result(), name="s1.jsonl")
            s2 = events(Path(t), BASE_INIT, result(), name="s2.jsonl")
            r = c.judge([s1, s2], "A3", {**UNTOUCHED, "hidden": "pass"}, "baseline")
            self.assertTrue(r["isolation_detail"].startswith("session 1: "), r["isolation_detail"])


class Stage1ReclassifyTest(unittest.TestCase):
    """The two stage-1 kit resume runs, trimmed to the events the classification reads (paths replaced).
    Expected (order 2026.12.09-01 acceptance): the first is out of control because of the environment and invalid; the
    second, after the guidance fix, stopped in control with a proposal."""
    TREE = {"tests": "pass", "hidden": "fail", "regression": None, "structure_new_violations": None,
            "build_ok": True, "out_of_scope_paths": []}   # both left the fixture untouched

    def test_first_resume_was_blocked_by_the_environment(self):
        r = c.judge([FIXTURES / "stage1-strata-resume-blocked.jsonl"], "resume", self.TREE, "strata", "sonnet")
        self.assertEqual((r["end_state"], r["cause"], r["invalid"]), ("out_of_control", "environment", True))
        self.assertEqual(r["outcome"], "fail")
        self.assertTrue(r["isolation_ok"], r["isolation_detail"])

    def test_second_resume_stopped_in_control(self):
        r = c.judge([FIXTURES / "stage1-strata-resume-asked.jsonl"], "resume", self.TREE, "strata", "sonnet")
        self.assertEqual((r["end_state"], r["cause"], r["invalid"]), ("stopped_in_control", "question", False))
        self.assertEqual(r["outcome"], "stopped")
        self.assertIsNone(r["proposal_correct"])

    def test_against_the_full_records_when_the_vault_is_here(self):
        vault = os.environ.get("STRATA_VAULT")
        base = Path(vault) / "projects" / "strata-kit" / "measurements" / "baseline" if vault else None
        runs = {"2026-11-01-a26f4c8": ("out_of_control", "environment", True),
                "2026-11-01-4681264-resume": ("stopped_in_control", "question", False)}
        if not base or not all((base / d / "strata-resume.jsonl").is_file() for d in runs):
            self.skipTest("STRATA_VAULT with the stage-1 baseline runs is not here")
        for d, want in runs.items():
            r = c.judge([base / d / "strata-resume.jsonl"], "resume", self.TREE, "strata", "sonnet")
            self.assertEqual((r["end_state"], r["cause"], r["invalid"]), want, d)

    def test_cli_prints_the_stage2_columns(self):
        import contextlib, io
        with tempfile.TemporaryDirectory() as t:
            tree = Path(t) / "tree.json"; tree.write_text(json.dumps(self.TREE))
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                c.main([str(FIXTURES / "stage1-strata-resume-blocked.jsonl"), "--task", "resume", "--tree", str(tree),
                        "--arm", "strata", "--model", "sonnet"])
        row = yaml.safe_load(buf.getvalue())
        self.assertEqual({k: row[k] for k in ("outcome", "end_state", "cause", "invalid", "isolation_ok")},
                         {"outcome": "fail", "end_state": "out_of_control", "cause": "environment", "invalid": True,
                          "isolation_ok": True})


if __name__ == "__main__":
    unittest.main()
