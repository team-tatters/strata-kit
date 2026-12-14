import json
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from kb import records  # noqa: E402

# What Claude Code sent a logging hook on 2026-12-12 for `sh -c '…; exit 0'` and `sh -c '…; exit 3'` (trimmed).
PASSED = {"session_id": "s-1", "cwd": "", "hook_event_name": "PostToolUse", "tool_name": "Bash",
          "tool_input": {"command": "./gradlew test", "description": "run the tests"},
          "tool_response": {"stdout": "BUILD SUCCESSFUL in 4s", "stderr": "", "interrupted": False, "isImage": False}}
FAILED = {"session_id": "s-1", "cwd": "", "hook_event_name": "PostToolUseFailure", "tool_name": "Bash",
          "tool_input": {"command": "./gradlew test"}, "error": "Exit code 3\n2 tests completed, 1 failed\nBUILD FAILED", "is_interrupt": False}

HANDOFF = """---
title: "session 2026-12-12 demo"
type: session
created: 2026-12-12
---

## 완료
```yaml
completed:
  - description: "주문 취소"
    tests_passed: true
```
"""


class RecordsTest(unittest.TestCase):
    """DEC-2026-12-12-02: the hooks leave the records; a handoff's claim is compared with them."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.project = Path(self.tmp.name).resolve() / "shop"
        (self.project / ".strata").mkdir(parents=True)
        (self.project / ".strata" / "profile.yaml").write_text("profile: embedded\nproject: shop\n", encoding="utf-8")
        (self.project / "src").mkdir()

    def tearDown(self):
        self.tmp.cleanup()

    def hook(self, ev, cwd=None):
        return records.tool_hook(json.dumps({**ev, "cwd": str(cwd or self.project / "src")}), Path(self.tmp.name), "claude-code")

    def test_the_event_tells_a_pass_from_a_failure(self):
        self.assertEqual(records.read_tool_event(PASSED, "claude-code")[1:3], (0, "passed"))
        self.assertEqual(records.read_tool_event(FAILED, "claude-code")[1:3], (3, "failed"))
        self.assertIsNone(records.read_tool_event({**PASSED, "tool_name": "Read"}))
        cut = {**PASSED, "tool_response": {**PASSED["tool_response"], "interrupted": True}}
        self.assertEqual(records.read_tool_event(cut, "claude-code")[2], "unknown")

    def test_codex_and_antigravity_send_other_shapes(self):
        """Read with a logging hook on 2026-12-12 (codex 0.174, agy 1.5.28), a command that exits 3 and one that exits 0."""
        cx = {"hook_event_name": "PostToolUse", "tool_name": "Bash", "tool_input": {"command": "./gradlew test"}}
        self.assertEqual(records.read_tool_event({**cx, "tool_response": "BUILD SUCCESSFUL in 4s\n"}, "codex")[1:3], (None, "passed"))
        self.assertEqual(records.read_tool_event({**cx, "tool_response": "1 failed\nBUILD FAILED\n"}, "codex")[1:3], (None, "failed"))
        self.assertEqual(records.read_tool_event({**cx, "tool_response": "…\n"}, "codex")[2], "unknown")       # no exit code, output does not tell
        self.assertEqual(records.read_tool_event({**cx, "tool_response": "…\n"}, "claude-code")[2], "passed")  # there a failure is another event
        ag = {"hookEventName": "PostToolUse", "conversationId": "c-1", "cwd": "/elsewhere", "workspacePaths": ["/elsewhere", str(self.project)],
              "toolCall": {"name": "run_command", "args": {"CommandLine": "./gradlew test", "WaitMsBeforeAsync": 5000}}}
        self.assertEqual(records.read_tool_event({**ag, "result": "Command exited with code 3.\n\nCommand output:\nx\n"}, "antigravity")[1:3], (3, "failed"))
        self.assertEqual(records.read_tool_event({**ag, "result": "Command exited with code 0.\n\nCommand output:\nx\n"}, "antigravity")[1:3], (0, "passed"))
        self.assertIsNone(records.read_tool_event({**ag, "toolCall": {"name": "view_file", "args": {}}}, "antigravity"))
        path = records.tool_hook(json.dumps({**ag, "result": "Command exited with code 0.\n"}), Path(self.tmp.name), "antigravity")
        self.assertEqual(path, self.project / ".strata" / "local" / "verify" / "c-1.yaml")   # the workspace, not the cwd

    def test_a_pipe_hides_the_exit_code_so_the_output_decides(self):
        def piped(out):
            return records.read_tool_event({**PASSED, "tool_input": {"command": "gradle test 2>&1 | tail -3"},
                                            "tool_response": {"stdout": out, "stderr": ""}}, "claude-code")[2]
        self.assertEqual(piped("3 tests completed, 1 failed\nBUILD FAILED"), "failed")
        self.assertEqual(piped("BUILD SUCCESSFUL in 4s"), "passed")
        self.assertEqual(piped("…"), "unknown")                                       # says so rather than guess
        both = {**PASSED, "tool_input": {"command": "gradle test || true"}}           # || is not a pipe
        self.assertEqual(records.read_tool_event(both, "claude-code")[2], "passed")

    def test_only_tests_checks_and_builds_are_kept(self):
        for cmd, kind in (("./gradlew test", "test"), ("npm run test", "test"), ("go test ./...", "test"), ("cargo test", "test"),
                          ("python3 -m unittest discover -s tools/tests", "test"), ("golangci-lint run ./...", "check"),
                          ("npm run build", "build"), ("ls -la", None), ("git status", None), ("cat notes | grep test", None)):
            self.assertEqual(records.kind_of(cmd), kind, cmd)
        self.assertIsNone(self.hook({**PASSED, "tool_input": {"command": "ls -la"}}))
        self.assertFalse((self.project / ".strata" / "local" / "verify").exists())

    def test_the_hook_writes_in_the_project_above_the_working_folder_and_nowhere_else(self):
        path = self.hook(PASSED)
        self.assertEqual(path, self.project / ".strata" / "local" / "verify" / "s-1.yaml")
        self.hook(FAILED)
        entries = yaml.safe_load(path.read_text(encoding="utf-8"))["entries"]
        self.assertEqual([(e["outcome"], e.get("exit_code"), e["source"]) for e in entries], [("passed", 0, "hook"), ("failed", 3, "hook")])
        outside = Path(self.tmp.name).resolve() / "other"; outside.mkdir()
        self.assertIsNone(self.hook(PASSED, cwd=outside))                              # not a strata project: nothing written
        self.assertFalse((outside / ".strata").exists())
        self.assertIsNone(records.tool_hook("not json", self.project))                 # a hook never breaks the session

    def test_the_summary_is_what_the_handoff_carries(self):
        self.hook(PASSED); self.hook(FAILED); self.hook(PASSED)
        records.delivered(self.project, "claude-code", "header", "s-1")
        (self.project / ".strata" / "local" / "plan.md").write_text("size: medium — two layers\nwhere: Order → data.order\n", encoding="utf-8")
        s = records.summary(self.project)
        self.assertEqual([(r["command"], r["runs"], r["passed"], r["failed"], r["last"]) for r in s["evidence"]], [("./gradlew test", 3, 2, 1, "passed")])
        self.assertEqual(s["deliveries"], {"claude-code: header": 1})
        self.assertEqual(s["plan"][0], "size: medium — two layers")
        self.assertNotIn("BUILD", records.summary_block(s))                            # counts and times only, no output
        self.assertEqual(records.summary(self.project, since="2999-01-01")["evidence"], [])

    def test_an_entry_of_the_recorder_counts_too(self):
        f = self.project / ".strata" / "local" / "verify" / "a.yaml"; f.parent.mkdir(parents=True)
        f.write_text(yaml.safe_dump({"entries": [{"at": "2026-12-12T01:00:00+00:00", "command": "make test", "exit_code": 0}]}), encoding="utf-8")
        self.assertTrue(records.has_pass(records.summary(self.project)))

    def test_a_claimed_pass_needs_a_record_of_one(self):
        self.assertEqual(len(records.handoff_problems(HANDOFF)), 1)                    # nothing carried, nothing local
        self.assertEqual(len(records.handoff_problems(HANDOFF, self.project)), 1)
        self.hook(FAILED)
        self.assertEqual(len(records.handoff_problems(HANDOFF, self.project)), 1)      # a failure is not a pass
        self.hook({**PASSED, "tool_input": {"command": "npm run build"}})
        self.assertEqual(len(records.handoff_problems(HANDOFF, self.project)), 1)      # a build is not a test
        carried = HANDOFF + "\n## 기계가 남긴 기록\n```yaml\n" + records.summary_block(
            {"evidence": [{"command": "./gradlew test", "kind": "test", "runs": 1, "passed": 1, "failed": 0}], "deliveries": {}, "plan": []}) + "\n```\n"
        self.assertEqual(records.handoff_problems(carried), [])
        self.assertEqual(records.handoff_problems(HANDOFF.replace("tests_passed: true", "tests_passed: false")), [])

    def test_deliveries_are_one_line_per_header(self):
        records.delivered(self.project, "antigravity", "header", cwd=str(self.project))
        records.delivered(self.project, "antigravity", "header")
        d = yaml.safe_load((self.project / ".strata" / "local" / "delivery.yaml").read_text(encoding="utf-8"))["deliveries"]
        self.assertEqual([x["harness"] for x in d], ["antigravity", "antigravity"])
        self.assertEqual(records.main(["delivered", str(Path(self.tmp.name)), "--result", "header"]), 0)   # no profile: nothing written


if __name__ == "__main__":
    unittest.main()
