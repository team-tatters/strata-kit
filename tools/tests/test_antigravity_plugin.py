"""The Antigravity plugin carries the Claude Code plugin's content with Antigravity's manifests, and its start hook
hands the header over as JSON from the workspace named on stdin (DEC-2026-12-10-22)."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

KIT = Path(__file__).resolve().parents[2]


class AntigravityPluginTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.out = Path(cls.tmp.name) / "strata-kit"
        r = subprocess.run([sys.executable, str(KIT / "tools" / "gen_antigravity_plugin.py"), "--allow-dirty", "--out", str(cls.out)],
                           capture_output=True, text=True)
        assert r.returncode == 0, r.stderr

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_manifests_are_antigravitys(self):
        m = json.loads((self.out / "plugin.json").read_text())
        self.assertEqual(m["name"], "strata-kit"); self.assertIsInstance(m["author"], str)
        for gone in (".claude-plugin", ".mcp.json", "hooks/hooks.json"): self.assertFalse((self.out / gone).exists(), gone)
        hooks = json.loads((self.out / "hooks.json").read_text())
        self.assertEqual(list(hooks["strata-kit"]), ["SessionStart", "PostToolUse"])   # no PreCompact: Antigravity has no such event
        post = hooks["strata-kit"]["PostToolUse"][0]   # tool hooks take the matcher form; a hook there answers JSON
        self.assertIn("./hooks/antigravity_tool_hook.sh", post["hooks"][0]["command"])
        self.assertTrue((self.out / "hooks" / "antigravity_tool_hook.sh").is_file())
        cmd = hooks["strata-kit"]["SessionStart"][0]["command"]
        self.assertIn("./hooks/antigravity_header.sh", cmd); self.assertNotIn("CLAUDE_PLUGIN_ROOT", cmd)
        mcp = json.loads((self.out / "mcp_config.json").read_text())["mcpServers"]["knowledge-base"]
        self.assertEqual(mcp["command"], "sh"); self.assertIn("$PLUGIN_ROOT/hooks/run.sh", mcp["args"][-1])

    def test_content_is_the_claude_plugins(self):
        self.assertTrue((self.out / "skills" / "using-strata" / "SKILL.md").is_file())
        self.assertTrue((self.out / "agents" / "strata-worker.md").is_file())
        self.assertTrue((self.out / "hooks" / "run.sh").is_file())
        self.assertTrue((self.out / "kb" / "__main__.py").is_file())

    def _hook(self, stdin: str, cwd: str) -> dict:
        r = subprocess.run(["sh", str(self.out / "hooks" / "antigravity_header.sh")], input=stdin, cwd=cwd, capture_output=True, text=True,
                           env={"PATH": "/usr/bin:/bin:/usr/sbin:/sbin", "HOME": self.tmp.name, "STRATA_PYTHON": sys.executable})
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(r.stdout)

    def test_header_is_json_and_comes_from_the_workspace(self):
        # the hook is started in the plugin folder; the workspace is the stdin's cwd — a folder with no profile says so
        d = self._hook(json.dumps({"hookEventName": "SessionStart", "cwd": str(Path(self.tmp.name))}), str(self.out))
        text = d["injectSteps"][0]["systemMessage"]["systemMessage"]
        self.assertIn("strata", text)
        self.assertNotIn("\n\n\n", text)

    def test_every_shell_reads_the_workspace_and_writes_valid_json(self):
        # 2026-12-11 review: under dash the hook did not read stdin (a background reader's stdin is /dev/null there)
        # and ran the header in the plugin folder; under mawk a backslash in the header broke the JSON. A stub runner
        # prints the folder it runs in and the characters that need escaping.
        import shutil
        plug = Path(self.tmp.name) / "stub-plugin"; (plug / "hooks").mkdir(parents=True)
        ws = Path(self.tmp.name) / "stub-workspace"; ws.mkdir()
        shutil.copy2(self.out / "hooks" / "antigravity_header.sh", plug / "hooks" / "antigravity_header.sh")
        (plug / "hooks" / "run.sh").write_text('printf \'in %s\\nregex \\\\d+ C:\\\\work "q"\\ttab\\n\' "$(basename "$(pwd)")"\n')
        env = {"PATH": "/usr/bin:/bin:/usr/sbin:/sbin", "HOME": self.tmp.name}
        tried = 0
        for shell in ("/bin/sh", "/bin/dash", "/bin/bash", "/bin/zsh", "/usr/bin/dash"):
            if not Path(shell).exists(): continue
            tried += 1
            r = subprocess.run([shell, "./hooks/antigravity_header.sh"], input=json.dumps({"cwd": str(ws)}), cwd=plug, capture_output=True, text=True, env=env)
            text = json.loads(r.stdout)["injectSteps"][0]["systemMessage"]["systemMessage"]
            self.assertEqual(text, 'in stub-workspace\nregex \\d+ C:\\work "q"\ttab', shell)
            none = subprocess.run([shell, "./hooks/antigravity_header.sh"], input="{}", cwd=plug, capture_output=True, text=True, env=env)
            self.assertEqual(json.loads(none.stdout), {}, shell + ": no workspace on stdin must give {} and not the plugin folder's header")
        self.assertGreaterEqual(tried, 1)

    def test_workspace_is_the_folder_with_the_profile_not_an_added_folder(self):
        # measured 2026-12-11: with an added folder Antigravity names that folder as cwd; the project is in workspacePaths
        import shutil
        plug = Path(self.tmp.name) / "stub-plugin-ws"; (plug / "hooks").mkdir(parents=True)
        added = Path(self.tmp.name) / "added"; added.mkdir()
        proj = Path(self.tmp.name) / "proj with space"; (proj / ".strata").mkdir(parents=True); (proj / ".strata" / "profile.yaml").write_text("project: p\n")
        shutil.copy2(self.out / "hooks" / "antigravity_header.sh", plug / "hooks" / "antigravity_header.sh")
        (plug / "hooks" / "run.sh").write_text('printf \'in %s\\n\' "$(basename "$(pwd)")"\n')
        env = {"PATH": "/usr/bin:/bin:/usr/sbin:/sbin", "HOME": self.tmp.name}
        tried = 0
        for shell in ("/bin/sh", "/bin/dash", "/bin/bash", "/bin/zsh", "/usr/bin/dash"):
            if not Path(shell).exists(): continue
            tried += 1
            for stdin in ({"cwd": str(added), "hookEventName": "SessionStart", "workspacePaths": [str(added), str(proj)]},
                          {"workspacePaths": [str(added), str(proj)], "cwd": str(added)},
                          {"cwd": str(proj), "workspacePaths": [str(added), str(proj)]}):
                r = subprocess.run([shell, "./hooks/antigravity_header.sh"], input=json.dumps(stdin), cwd=plug, capture_output=True, text=True, env=env)
                self.assertEqual(json.loads(r.stdout)["injectSteps"][0]["systemMessage"]["systemMessage"], "in proj with space", shell)
            r = subprocess.run([shell, "./hooks/antigravity_header.sh"], input=json.dumps({"cwd": str(added), "workspacePaths": [str(added)]}), cwd=plug, capture_output=True, text=True, env=env)
            self.assertEqual(json.loads(r.stdout)["injectSteps"][0]["systemMessage"]["systemMessage"], "in added", shell + ": no profile anywhere → cwd")
        self.assertGreaterEqual(tried, 1)

    def test_stdin_left_open_does_not_hang(self):
        # run by hand from a shell: stdin is open and nothing ever comes
        p = subprocess.Popen(["sh", str(self.out / "hooks" / "antigravity_header.sh")], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True,
                             cwd=self.tmp.name, env={"PATH": "/usr/bin:/bin:/usr/sbin:/sbin", "HOME": self.tmp.name, "STRATA_PYTHON": sys.executable})
        try:
            out = p.stdout.readline()   # the JSON line arrives although stdin is never closed
            self.assertIsInstance(json.loads(out), dict)
        finally:
            p.stdin.close(); p.wait(timeout=10)

    def test_bad_stdin_never_blocks(self):
        d = self._hook("not json", str(self.out))
        self.assertIsInstance(d, dict)


if __name__ == "__main__":
    unittest.main()
