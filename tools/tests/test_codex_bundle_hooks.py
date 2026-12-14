"""The Codex bundle carries hooks.json: the header at session start and the snapshot before compaction, both through
the kit's runner named by STRATA_KIT (the runner's own root is the kit when it is started from tools/)."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

KIT = Path(__file__).resolve().parents[2]


class CodexBundleHooksTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.out = Path(cls.tmp.name) / "bundle"
        r = subprocess.run([sys.executable, str(KIT / "tools" / "gen_codex_bundle.py"), "--allow-dirty", "--out", str(cls.out)], capture_output=True, text=True)
        assert r.returncode == 0, r.stderr

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_hooks_file(self):
        h = json.loads((self.out / "hooks.json").read_text())["hooks"]
        self.assertEqual(sorted(h), ["PostToolUse", "PreCompact", "SessionStart"])
        self.assertEqual(h["PostToolUse"][0]["hooks"][0]["command"], 'STRATA_HARNESS=codex sh "$STRATA_KIT/tools/plugin_run.sh" tool-hook')
        start = h["SessionStart"][0]["hooks"][0]
        self.assertEqual(start["command"], 'STRATA_HARNESS=codex sh "$STRATA_KIT/tools/plugin_run.sh" header')   # the header names its harness in the delivery line
        self.assertEqual(start["additionalContextLimit"], 0)
        self.assertIn("pre-compact", h["PreCompact"][0]["hooks"][0]["command"])

    def test_the_command_prints_a_header_from_the_session_folder(self):
        cmd = json.loads((self.out / "hooks.json").read_text())["hooks"]["SessionStart"][0]["hooks"][0]["command"]
        r = subprocess.run(["sh", "-c", cmd], cwd=self.tmp.name, capture_output=True, text=True, input="{}",
                           env={"PATH": "/usr/bin:/bin:/usr/sbin:/sbin", "HOME": self.tmp.name, "STRATA_KIT": str(KIT), "STRATA_PYTHON": sys.executable})
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("strata", r.stdout)   # a folder with no profile: the one line that says so


if __name__ == "__main__":
    unittest.main()
