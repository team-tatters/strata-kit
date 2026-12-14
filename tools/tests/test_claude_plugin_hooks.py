"""The Claude plugin installs with one line and carries its engine (DEC-2026-12-09-08).

Generator: the plugin bundles the engine (core, kb, tools, profiles, skills, pyproject.toml, uv.lock) without tests or
caches, its hooks and MCP server go through hooks/run.sh under ${CLAUDE_PLUGIN_ROOT}, no workspace path is named, every
skill carries its localized bodies and the line that sends the agent there, and the marketplace resolves
strata-kit@strata-kit. Runner (tools/plugin_run.sh): the engine is STRATA_KIT or the plugin root; the python is
STRATA_PYTHON, else the kit's own environment under ~/.strata/runtime made by the person's uv (--frozen, nothing written
into the plugin), else one line on installing uv; a first run that takes long says so and exits quickly. PreCompact
registers next to SessionStart (planning/active-file-and-compact-hooks acceptance 3·8)."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

KIT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KIT / "tools"))

import gen_claude_plugin  # noqa: E402
import wizard  # noqa: E402

BASE_PATH = "/usr/bin:/bin:/usr/sbin:/sbin"   # sh, cat, cksum, awk, mkdir, sleep — and no uv


class GeneratedPluginTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.out = Path(cls.tmp.name) / "strata-kit"
        r = subprocess.run([sys.executable, str(KIT / "tools" / "gen_claude_plugin.py"), "--allow-dirty", "--out", str(cls.out)],
                           capture_output=True, text=True)
        assert r.returncode == 0, r.stderr

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_engine_is_bundled_without_tests_or_caches(self):
        for rel in ("core/constitution/constitution.yaml", "kb/__main__.py", "kb/mcp.py", "tools/wizard.py", "tools/plugin_run.sh",
                    "profiles", "skills/registry.yaml", "pyproject.toml", "uv.lock", "hooks/run.sh"):
            self.assertTrue((self.out / rel).exists(), rel)
        parts = {p for f in self.out.rglob("*") for p in f.relative_to(self.out).parts}
        self.assertFalse({"tests", "__pycache__", ".venv", ".git"} & parts)
        self.assertFalse(list((self.out / "skills").glob("*/evals")) or (self.out / "tools" / "evals").exists())
        self.assertTrue((self.out / "kb" / "evals" / "search_eval.py").is_file())   # `kb eval` is a command
        self.assertFalse(list(self.out.rglob("*.pyc")))
        self.assertTrue(os.access(self.out / "hooks" / "run.sh", os.X_OK))

    def test_hooks_and_mcp_resolve_the_plugin_root(self):
        hooks = json.loads((self.out / "hooks" / "hooks.json").read_text(encoding="utf-8"))["hooks"]
        self.assertEqual(hooks["SessionStart"][0]["hooks"][0]["command"], gen_claude_plugin.HEADER_HOOK)
        self.assertEqual(hooks["PreCompact"][0]["hooks"][0]["command"], gen_claude_plugin.PRECOMPACT_HOOK)
        for ev in ("PostToolUse", "PostToolUseFailure"):   # a command that exits 0 and one that does not arrive as two events
            self.assertEqual((hooks[ev][0]["matcher"], hooks[ev][0]["hooks"][0]["command"]), ("Bash", gen_claude_plugin.TOOL_HOOK))
        for cmd in (gen_claude_plugin.HEADER_HOOK, gen_claude_plugin.PRECOMPACT_HOOK):
            self.assertIn("${CLAUDE_PLUGIN_ROOT}/hooks/run.sh", cmd)
        mcp = json.loads((self.out / ".mcp.json").read_text(encoding="utf-8"))["knowledge-base"]
        self.assertEqual((mcp["command"], mcp["args"]), ("sh", ["${CLAUDE_PLUGIN_ROOT}/hooks/run.sh", "mcp"]))

    def test_no_workspace_path_in_what_runs(self):
        for rel in ("hooks/hooks.json", ".mcp.json", "hooks/run.sh", ".claude-plugin/plugin.json"):
            text = (self.out / rel).read_text(encoding="utf-8")
            self.assertNotIn("workspace/strata-kit", text, rel)
            self.assertNotIn("/Users/", text, rel)

    def test_one_plugin_every_locale(self):
        for sk in sorted((KIT / "skills").glob("*/SKILL.md")):
            got = (self.out / "skills" / sk.parent.name / "SKILL.md").read_text(encoding="utf-8")
            self.assertIn(gen_claude_plugin.LOCALE_LINE, got)
            self.assertTrue(got.startswith("---\nname: "))
            for loc in (KIT / "skills" / sk.parent.name / "i18n").glob("*.md"):
                self.assertTrue((self.out / "skills" / sk.parent.name / "i18n" / loc.name).is_file(), loc)
        self.assertIn("locale: all", (self.out / "README.md").read_text(encoding="utf-8").splitlines()[0])

    def test_marketplace_resolves_strata_kit_at_strata_kit(self):
        market = json.loads((self.out.parent / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
        meta = json.loads((self.out / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(market["name"], "strata-kit")
        self.assertEqual([(p["name"], p["source"]) for p in market["plugins"]], [("strata-kit", "./strata-kit")])
        self.assertEqual(meta["name"], "strata-kit")


def fake(path: Path, body: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("#!/bin/sh\n" + body + "\n")
    path.chmod(0o755)
    return path


class RunnerTest(unittest.TestCase):
    """hooks/run.sh against a fake plugin: its wizard and kb only say which python ran them."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name).resolve()
        self.plugin, self.home, self.bin = root / "plugin", root / "home", root / "bin"
        (self.plugin / "tools").mkdir(parents=True); (self.plugin / "kb").mkdir(); (self.plugin / "hooks").mkdir()
        self.home.mkdir(); self.bin.mkdir()
        shutil.copy2(KIT / "tools" / "plugin_run.sh", self.plugin / "hooks" / "run.sh")
        (self.plugin / "tools" / "wizard.py").write_text("strata header\n")
        (self.plugin / "kb" / "__main__.py").write_text("kb\n")
        (self.plugin / "pyproject.toml").write_text("[project]\nname='x'\n")
        (self.plugin / "uv.lock").write_text("version = 1\n")
        self.env = {"HOME": str(self.home), "PATH": BASE_PATH, "STRATA_PREPARE_WAIT": "5"}

    def tearDown(self):
        self.tmp.cleanup()

    def run_hook(self, mode="header", env=None):
        return subprocess.run(["sh", str(self.plugin / "hooks" / "run.sh"), mode], env={**self.env, **(env or {})},
                              input="{}", capture_output=True, text=True, cwd=self.home, timeout=60)

    def with_uv(self, **extra):
        return {"PATH": f"{self.bin}:{BASE_PATH}", **extra}

    def fake_uv(self, delay=0):
        # records its arguments and makes a venv whose python says it is the runtime python
        return fake(self.bin / "uv", f'echo "$@" > "{self.bin}/uv.args"; echo "$UV_PROJECT_ENVIRONMENT" > "{self.bin}/uv.env"; '
                    f'sleep {delay}; mkdir -p "$UV_PROJECT_ENVIRONMENT/bin"; '
                    'printf \'#!/bin/sh\\necho "runtime python $*"\\n\' > "$UV_PROJECT_ENVIRONMENT/bin/python"; '
                    'chmod +x "$UV_PROJECT_ENVIRONMENT/bin/python"')

    def runtime_dirs(self):
        base = self.home / ".strata" / "runtime"
        return sorted(p for p in base.iterdir() if p.is_dir()) if base.is_dir() else []

    def test_strata_python_comes_first(self):
        chosen = fake(Path(self.tmp.name) / "chosen" / "python", 'echo "chosen python $*"')
        self.fake_uv()
        r = self.run_hook(env=self.with_uv(STRATA_PYTHON=str(chosen)))
        self.assertEqual(r.returncode, 0)
        self.assertIn("chosen python", r.stdout)
        self.assertIn("wizard.py header", r.stdout)
        self.assertFalse((self.bin / "uv.args").exists())     # uv was not asked for anything
        self.assertEqual(self.runtime_dirs(), [])

    def test_no_uv_is_one_line_and_changes_nothing(self):
        r = self.run_hook()
        self.assertEqual(r.returncode, 0)
        self.assertEqual(len(r.stdout.strip().splitlines()), 1, r.stdout)
        self.assertIn("uv is not installed", r.stdout)
        self.assertIn("https://docs.astral.sh/uv/getting-started/installation/", r.stdout)
        self.assertIn("STRATA_PYTHON", r.stdout)
        self.assertFalse((self.home / ".strata").exists())
        self.assertEqual(self.run_hook("pre-compact").returncode, 0)
        m = self.run_hook("mcp")
        self.assertEqual(m.returncode, 1)
        self.assertIn("uv is not installed", m.stderr)

    def test_first_run_makes_the_kit_env_with_uv_then_prints_the_header(self):
        self.fake_uv()
        env_file = Path(self.tmp.name) / "claude.env"
        r = self.run_hook(env=self.with_uv(CLAUDE_ENV_FILE=str(env_file)))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("runtime python", r.stdout)
        (env_dir,) = self.runtime_dirs()
        self.assertEqual((self.bin / "uv.env").read_text().strip(), str(env_dir))
        args = (self.bin / "uv.args").read_text().split()
        self.assertEqual(args[:3], ["sync", "--frozen", "--no-install-project"])
        self.assertIn(str(self.plugin), args)
        self.assertNotIn("--default", args)
        self.assertTrue((env_dir / ".strata-ready").is_file())
        # nothing written into the plugin folder
        self.assertEqual(sorted(p.name for p in self.plugin.iterdir()), ["hooks", "kb", "pyproject.toml", "tools", "uv.lock"])
        exports = env_file.read_text()
        self.assertIn(f"export STRATA_KIT='{self.plugin}'", exports)
        self.assertIn(f"export STRATA_PYTHON='{env_dir}/bin/python'", exports)
        # the next run uses the ready env without asking uv again
        (self.bin / "uv.args").unlink()
        self.assertIn("runtime python", self.run_hook(env=self.with_uv()).stdout)
        self.assertFalse((self.bin / "uv.args").exists())
        self.assertIn("runtime python -P -m kb.mcp", self.run_hook("mcp", self.with_uv()).stdout)

    def test_a_slow_first_run_says_preparing_and_finishes_quickly(self):
        self.fake_uv(delay=4)
        r = self.run_hook(env=self.with_uv(STRATA_PREPARE_WAIT="1"))
        self.assertEqual(r.returncode, 0)
        self.assertEqual(len(r.stdout.strip().splitlines()), 1)
        self.assertIn("preparing the kit's Python environment (first run)", r.stdout)
        self.assertIn(str(self.home / ".strata" / "runtime"), r.stdout)

    def test_embed_gets_its_own_env(self):
        self.fake_uv()
        self.run_hook("sync", self.with_uv())
        self.run_hook("sync", self.with_uv(STRATA_KB_EMBED="1"))
        names = [p.name for p in self.runtime_dirs()]
        self.assertEqual(len(names), 2)
        self.assertTrue(any(n.endswith("-embed") for n in names))
        self.assertIn("--extra embed", (self.bin / "uv.args").read_text())

    def test_strata_kit_names_a_developer_clone(self):
        clone = Path(self.tmp.name).resolve() / "clone"
        (clone / "tools").mkdir(parents=True); (clone / "kb").mkdir()
        (clone / "tools" / "wizard.py").write_text(""); (clone / "kb" / "__main__.py").write_text("")
        fake(clone / ".venv" / "bin" / "python", 'echo "clone python $*"')
        r = self.run_hook(env={"STRATA_KIT": str(clone)})
        self.assertIn(f"clone python {clone}/tools/wizard.py header", r.stdout)
        bad = self.run_hook(env={"STRATA_KIT": "/nonexistent/strata-kit"})
        self.assertEqual(bad.returncode, 0)
        self.assertEqual(len(bad.stdout.strip().splitlines()), 1)
        self.assertIn("unset STRATA_KIT", bad.stdout)

    def test_header_failure_names_the_python(self):
        chosen = fake(Path(self.tmp.name) / "chosen" / "python", 'echo "PyYAML is required" >&2; exit 1')
        r = self.run_hook(env={"STRATA_PYTHON": str(chosen)})
        self.assertEqual(r.returncode, 0)
        self.assertEqual(len(r.stdout.strip().splitlines()), 1)
        self.assertIn("PyYAML is required", r.stdout)
        self.assertIn(str(chosen), r.stdout)
        self.assertIn("STRATA_PYTHON", r.stdout)
        self.assertIn("NOT active in this session", r.stdout)   # a failed header says the kit is off (DEC-2026-12-10-10)


class SupportedPythonsTest(unittest.TestCase):
    """The start hook runs on every Python pyproject.toml supports (DEC-2026-12-10-10): a 3.12-only f-string in
    tools/wizard.py made the header fail on 3.11 in 94 measured sessions and nobody saw it. Each supported interpreter
    that uv can find parses every kit source file; the oldest one must be there."""
    VERSIONS = ("3.11", "3.12", "3.13")
    CHECK = ("import ast, sys\n"
             "bad = []\n"
             "for f in sys.argv[1:]:\n"
             "    try: ast.parse(open(f, encoding='utf-8').read(), f)\n"
             "    except SyntaxError as e: bad.append(f'{f}:{e.lineno}: {e.msg}')\n"
             "print('\\n'.join(bad)); sys.exit(1 if bad else 0)\n")

    def sources(self):
        return sorted(str(p) for d in ("tools", "kb") for p in (KIT / d).rglob("*.py")
                      if "__pycache__" not in p.parts and "fixtures" not in p.parts and "projects" not in p.parts)

    def interpreter(self, version):
        uv = shutil.which("uv")
        if not uv: return None
        r = subprocess.run([uv, "python", "find", version], capture_output=True, text=True)
        return r.stdout.strip() if r.returncode == 0 and r.stdout.strip() else None

    def test_oldest_supported_python_is_what_pyproject_says(self):
        text = (KIT / "pyproject.toml").read_text(encoding="utf-8")
        self.assertIn(f'requires-python = ">={self.VERSIONS[0]}"', text)

    def test_every_supported_python_parses_the_kit(self):
        found = {v: self.interpreter(v) for v in self.VERSIONS}
        if not any(found.values()): self.skipTest("uv finds no supported interpreter")
        if not found[self.VERSIONS[0]] and os.environ.get("CI"): self.fail(f"Python {self.VERSIONS[0]} is not installed")
        for v, py in found.items():
            if not py: continue
            with self.subTest(python=v):
                r = subprocess.run([py, "-c", self.CHECK, *self.sources()], capture_output=True, text=True)
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


class EventTableTest(unittest.TestCase):
    def test_event_table_shows_plugin_hooks(self):
        with tempfile.TemporaryDirectory() as d:
            table = "\n".join(wizard._claude_hooks_section(Path(d), "en"))
        self.assertIn("| `session.start` | `SessionStart` | plugin: wizard header |", table)
        self.assertIn("| `before.context.compact` | `PreCompact` | plugin: kb pre-compact |", table)


class PluginRevisionTest(unittest.TestCase):
    def test_an_installed_plugin_names_its_stamp(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "README.md").write_text("<!-- strata-kit adapter | core_revision: abc123def456 | locale: all | 2026-12-09 -->\n# x\n")
            self.assertEqual(wizard.kit_revision(Path(d)), "abc123def456 (plugin)")


class ActiveLocaleTest(unittest.TestCase):
    """The skills' language: STRATA_LOCALE, else the project's proposal, else ~/.strata/config.yaml, else en."""

    def test_order(self):
        with tempfile.TemporaryDirectory() as d:
            project, cfg = Path(d) / "p", Path(d) / "config.yaml"
            (project / ".strata" / "kit").mkdir(parents=True)
            with mock.patch.dict(os.environ, {"STRATA_USER_CONFIG": str(cfg)}):
                os.environ.pop("STRATA_LOCALE", None)
                self.assertEqual(wizard.active_locale(project), ("en", "default"))
                cfg.write_text("locale: ja\n")
                self.assertEqual(wizard.active_locale(project), ("ja", "user config"))
                (project / ".strata" / "kit" / "proposal.yaml").write_text("locale: ko\n")
                self.assertEqual(wizard.active_locale(project), ("ko", "proposal"))
                os.environ["STRATA_LOCALE"] = "fr"
                self.assertEqual(wizard.active_locale(project), ("fr", "STRATA_LOCALE"))
                self.assertIn("locale fr", wizard.header(project, KIT, "en"))


if __name__ == "__main__":
    unittest.main()
