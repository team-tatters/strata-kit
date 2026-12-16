"""The manual distribution is opt-in and contains no Kit runtime."""
import importlib.util
import json
import shutil
import tempfile
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("workflows", ROOT / "adapters/claude/workflows.py")
wf = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(wf)


class WorkflowTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        shutil.copytree(ROOT / "adapters/claude", self.root / "adapters/claude")
        for name in wf.SKILLS:
            path = Path("skills") / ("strata." + name) / "SKILL.md"
            (self.root / path).parent.mkdir(parents=True)
            shutil.copyfile(ROOT / path, self.root / path)

    def test_opt_in_only(self):
        entry = wf.generate(self.root, "1.2.3")
        dest = self.root / entry.pop("source")
        manifest = json.loads((dest / ".claude-plugin/plugin.json").read_text())
        self.assertEqual(entry, {key: manifest[key] for key in entry})
        self.assertEqual(manifest["license"], "MIT")
        self.assertIn("/strata-workflows:planning", (dest / "README.md").read_text())
        self.assertEqual(manifest["displayName"], "Strata Workflows")
        self.assertTrue(manifest["keywords"])
        self.assertEqual(manifest["supportUrl"], manifest["repository"] + "/issues")
        self.assertEqual(manifest["homepage"], "https://strata.tatters.io/")
        readme = (dest / "README.md").read_text()
        for key in ("privacyPolicyUrl", "termsOfServiceUrl"):
            guide, anchor = manifest[key].split("#")
            self.assertEqual(guide, manifest["documentationUrl"])
            self.assertIn("## " + anchor.replace("-", " "), readme.lower())
        self.assertEqual(entry["name"], "strata-workflows")
        self.assertEqual(len([p for p in dest.rglob("*") if p.is_file()]), 10)
        for name in wf.SKILLS:
            body = (dest / "skills" / name / "SKILL.md").read_text()
            meta = yaml.safe_load(body.split("---")[1])
            self.assertEqual(meta["name"], name)
            self.assertIs(meta["disable-model-invocation"], True)
            self.assertIn("3. ", body)
        with self.assertRaises(FileExistsError):
            wf.generate(self.root, "1.2.3")

    def test_reject_unsafe_or_oversize_text(self):
        src = self.root / "adapters/claude/workflows.yaml"
        original = src.read_text()
        for bad in ["!unsafe", "uvx", "https://example.org", "x" * 260000]:
            src.write_text(original + "    " + bad + "\n")
            with self.assertRaises(ValueError):
                wf.generate(self.root, "1.2.3")
