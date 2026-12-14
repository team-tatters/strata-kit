"""Order 2026.12.13-02: a check that saw nothing does not call it clean.

The coverage gate answered 'no changed files' with exit 0 for a folder that does not exist, and `--project strata-kit`
was read as `--project-dir strata-kit` (argparse prefix matching) with the same answer. The tool hook decided the
project from the session's folder only, so `cd <repo> && <test>` from a vault session was never recorded."""
import contextlib
import io
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

from kb import records
from kb.gates import coverage as cov

PASSED = {"session_id": "s-9", "hook_event_name": "PostToolUse", "tool_name": "Bash",
          "tool_response": {"stdout": "OK", "stderr": "", "interrupted": False}}


def gate(argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            code = cov.main_gate(argv)
        except SystemExit as e:
            code = e.code
    return code, out.getvalue() + err.getvalue()


class GateTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name).resolve()

    def tearDown(self):
        self.tmp.cleanup()

    def test_a_folder_that_does_not_exist_is_indeterminate_not_clean(self):
        code, text = gate(["--project-dir", str(self.root / "nope"), "--since", "2026-12-01"])
        self.assertEqual(code, 3)
        self.assertIn("판정 불가", text)
        self.assertNotIn("변경 파일 없음", text)

    def test_a_folder_that_is_not_a_repository_is_indeterminate(self):
        plain = self.root / "plain"; plain.mkdir()
        code, text = gate(["--project-dir", str(plain), "--since", "2026-12-01"])
        self.assertEqual(code, 3)
        self.assertIn("git", text)

    def test_a_shortened_option_is_refused(self):
        code, _ = gate(["--project", str(self.root), "--since", "2026-12-01"])
        self.assertEqual(code, 2)


class HookFolderTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        r = Path(self.tmp.name).resolve()
        self.repo, self.vault = r / "shop", r / "vault"
        for d, name in ((self.repo, "shop"), (self.vault, "notes")):
            (d / ".strata").mkdir(parents=True)
        (self.repo / ".strata" / "profile.yaml").write_text("profile: embedded\nproject: shop\n", encoding="utf-8")
        self.vault.mkdir(exist_ok=True)

    def tearDown(self):
        self.tmp.cleanup()

    def hook(self, command, cwd):
        ev = {**PASSED, "cwd": str(cwd), "tool_input": {"command": command}}
        return records.tool_hook(json.dumps(ev), Path(cwd), "claude-code")

    def test_cd_into_a_project_records_there(self):
        path = self.hook(f"cd {self.repo} && python -m unittest discover", self.vault)
        self.assertEqual(path, self.repo / ".strata" / "local" / "verify" / "s-9.yaml")

    def test_a_quoted_path_counts(self):
        path = self.hook(f"cd '{self.repo}' && pytest -q", self.vault)
        self.assertEqual(path, self.repo / ".strata" / "local" / "verify" / "s-9.yaml")

    def test_the_command_folder_wins_over_the_session_folder(self):
        other = Path(self.tmp.name).resolve() / "other"
        (other / ".strata").mkdir(parents=True)
        (other / ".strata" / "profile.yaml").write_text("profile: embedded\nproject: other\n", encoding="utf-8")
        path = self.hook(f"cd {self.repo} && npm test", other)
        self.assertEqual(path, self.repo / ".strata" / "local" / "verify" / "s-9.yaml")

    def test_without_cd_the_session_folder_still_decides(self):
        self.assertIsNone(self.hook("python -m unittest", self.vault))
        path = self.hook("python -m unittest", self.repo)
        self.assertEqual(path, self.repo / ".strata" / "local" / "verify" / "s-9.yaml")


if __name__ == "__main__":
    unittest.main()
