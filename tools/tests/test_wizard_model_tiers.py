"""Reasoning tier → model routing on Claude Code (DEC-2026-12-09-15): a profile manifest field `model_tiers`, off by
default. Off: nothing the wizard or the plugin generates changes. On: the manifest says `model_tiers: on` and CLAUDE.md
carries the Claude adapter's table (gen_claude_plugin.MODEL_TIERS) and the dispatch rules."""
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

import yaml

KIT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KIT / "tools"))

import gen_claude_plugin  # noqa: E402
import wizard  # noqa: E402

CORE_VERSION = yaml.safe_load((KIT / "core" / "constitution" / "constitution.yaml").read_text(encoding="utf-8"))["constitution"]["version"]
WRITE_PATHS = ["AGENTS.md", "CLAUDE.md", ".strata/profile.yaml", ".strata/kit/registry.yaml",
               ".strata/kit/quilt-charter.{loc}.md", ".strata/kit/quilt-piece.{loc}.md"]
TIER_WORDS = ("model_tier", "opus", "sonnet", "haiku", "Model tiers", "추론 등급")


def proposal(locale="ko", **extra) -> dict:
    p = {"project": "demo", "domain": "personal", "profile": "core.generic", "locale": locale, "constitution_version": CORE_VERSION,
         "cards": [{"id": "rec.x", "strength": "must", "title": "X", "claim": "x"}], "waived": [], "approved": True,
         "write_paths": [w.format(loc=locale) for w in WRITE_PATHS]}
    p.update(extra)
    return p


class Fixture(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.env = mock.patch.dict("os.environ", {"STRATA_VAULT": "", "STRATA_USER_CONFIG": str(self.root / "none.yaml")})
        self.env.start()

    def tearDown(self):
        self.env.stop()
        self.tmp.cleanup()

    def generated(self, name: str, **extra) -> dict[str, bytes]:
        """Generate into a fresh project and return every written file's bytes."""
        project = self.root / name / "demo"
        (project / ".strata" / "kit").mkdir(parents=True)
        (project / ".strata" / "kit" / "proposal.yaml").write_text(yaml.safe_dump(proposal(**extra), allow_unicode=True), encoding="utf-8")
        wizard.generate(project, KIT, apply=True)
        (project / ".strata" / "kit" / "proposal.yaml").unlink()
        return {p.relative_to(project).as_posix(): p.read_bytes() for p in sorted(project.rglob("*")) if p.is_file()}


class OffIsUnchangedTest(Fixture):
    def test_off_is_byte_identical_to_no_field(self):
        for loc in ("en", "ko"):
            absent = self.generated(f"absent-{loc}", locale=loc)
            for off in (False, "off", None):
                self.assertEqual(absent, self.generated(f"off-{loc}-{off}", locale=loc, model_tiers=off), (loc, off))

    def test_off_output_carries_no_tier_text(self):
        for loc in ("en", "ko"):
            for rel, body in self.generated(f"off-{loc}", locale=loc).items():
                text = body.decode("utf-8")
                for w in TIER_WORDS:
                    self.assertNotIn(w, text, (loc, rel, w))

    def test_off_adapter_revision_keeps_its_old_formula(self):
        p = proposal(model_tiers=False)
        old = hashlib.sha256(json.dumps({k: p.get(k) for k in ("profile", "cards", "waived", "locale")}, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:12]
        self.assertEqual(wizard._adapter_revision(p), old)
        self.assertEqual(wizard._adapter_revision(proposal()), old)

    def test_plugin_does_not_depend_on_the_field(self):
        """One plugin serves every project: its skills, agents, hooks and README carry no tier routing."""
        out = self.root / "plugin"
        gen_claude_plugin.generate(KIT, out, "REV", "0.0.0")
        for p in [*(out / "agents").glob("*.md"), *(out / "skills").glob("*/SKILL.md"), out / "README.md",
                  out / "hooks" / "hooks.json", out / ".mcp.json", out / ".claude-plugin" / "plugin.json"]:
            text = p.read_text(encoding="utf-8")
            self.assertNotIn("model_tiers", text, p)
            self.assertNotRegex(text, r"(?m)^model:", p)


class OnAddsRoutingTest(Fixture):
    def test_claude_md_carries_the_table_and_rules(self):
        for loc in ("en", "ko"):
            claude = self.generated(f"on-{loc}", locale=loc, model_tiers=True)["CLAUDE.md"].decode("utf-8")
            for tier, model in gen_claude_plugin.MODEL_TIERS.items():
                self.assertIn(f"| {tier} | `{model}` |", claude, loc)
            self.assertIn("`model_tier`", claude)
            self.assertIn("`model_reason`", claude)
            self.assertIn("`strata.order`", claude)
            self.assertIn("`strata-supporter` → light (`sonnet`)", claude)
            self.assertIn("`/model`", claude)   # the main session keeps its model
            self.assertIn("Agent", claude)

    def test_table_is_the_adapter_one(self):
        self.assertEqual(gen_claude_plugin.MODEL_TIERS, {"deep": "opus", "standard": "sonnet", "light": "sonnet"})
        self.assertEqual(gen_claude_plugin.ROLE_TIERS["supporter"], "light")

    def test_manifest_says_on_and_only_claude_md_changes(self):
        off, on = self.generated("off", model_tiers=False), self.generated("on", model_tiers="on")
        self.assertIs(yaml.safe_load(on[".strata/profile.yaml"])["model_tiers"], True)
        self.assertTrue(on[".strata/profile.yaml"].startswith(off[".strata/profile.yaml"]))
        strip = lambda b: b.decode("utf-8").split("\n", 1)[1]   # header line names the adapter revision
        self.assertEqual(strip(off["AGENTS.md"]), strip(on["AGENTS.md"]))   # AGENTS.md is tool-neutral
        self.assertNotEqual(off["CLAUDE.md"], on["CLAUDE.md"])
        self.assertNotEqual(wizard._adapter_revision(proposal(model_tiers=True)), wizard._adapter_revision(proposal()))

    def test_recommend_reads_the_manifest_and_the_flag_wins(self):
        project = self.root / "rec" / "demo"
        (project / ".strata").mkdir(parents=True)
        (project / ".strata" / "profile.yaml").write_text("profile: embedded\nproject: demo\nkit_profile: core.generic\ndomain: personal\n"
                                                         "model_tiers: on   # comment\n", encoding="utf-8")
        rec = lambda **kw: wizard.recommend(project, KIT, "core.generic", {}, "en", "personal", **kw)
        self.assertIs(rec().get("model_tiers"), True)
        self.assertNotIn("model_tiers", rec(model_tiers=False))
        (project / ".strata" / "profile.yaml").write_text("profile: embedded\nproject: demo\nkit_profile: core.generic\ndomain: personal\n", encoding="utf-8")
        self.assertNotIn("model_tiers", rec())
        self.assertIs(rec(model_tiers=True).get("model_tiers"), True)


class DetachedManifestTest(Fixture):
    def run_detached(self, manifest: str, **extra) -> str:
        project = self.root / "repo" / "demo"
        tier_root = self.root / "vault" / "strata"
        (project / ".strata" / "kit").mkdir(parents=True, exist_ok=True)
        tier_root.mkdir(parents=True, exist_ok=True)
        (tier_root / "profile.yaml").write_text(manifest, encoding="utf-8")
        p = proposal(**extra); p["write_paths"] = []
        (project / ".strata" / "kit" / "proposal.yaml").write_text(yaml.safe_dump(p, allow_unicode=True), encoding="utf-8")
        with mock.patch.object(wizard, "tier_of", return_value=SimpleNamespace(root=tier_root, profile="detached")):
            wizard.generate(project, KIT, apply=True)
        return (tier_root / "profile.yaml").read_text(encoding="utf-8")

    BASE = "profile: detached\nproject: demo\nkit_profile: core.generic\ndomain: personal\n"

    def test_on_adds_and_off_removes_the_line(self):
        on = self.run_detached(self.BASE, model_tiers=True)
        self.assertIs(yaml.safe_load(on)["model_tiers"], True)
        self.assertEqual(self.run_detached(on, model_tiers=True), on)   # idempotent
        self.assertEqual(self.run_detached(on), self.BASE)

    def test_off_leaves_the_manifest_alone(self):
        self.assertEqual(self.run_detached(self.BASE), self.BASE)


if __name__ == "__main__":
    unittest.main()
