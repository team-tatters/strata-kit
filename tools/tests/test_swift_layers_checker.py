"""frontend.swiftui check-swift-layers template: a run that cannot check fails instead of passing.

It used to print a warning and exit 0 when PyYAML was missing, so `kb enforce run` recorded an empty run as clean.
Now every way of not checking (PyYAML missing, layer-map or layer-rules missing or unreadable, --all finding no
.swift file) exits 1 with a `[strata] indeterminate:` line, a real violation still exits 2, and a clean run 0."""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

KIT = Path(__file__).resolve().parents[2]
CHECKER = KIT / "profiles" / "frontend.swiftui" / "enforcement" / "check-swift-layers.py.template"

LAYER_MAP = """variant: mobile
swift:
  sources: ["Sources"]
mappings:
  - { path: "Sources/Foundation/", layer: Foundation }
  - { path: "Sources/Contract/", layer: Contract }
"""


class SwiftLayersCheckerTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / ".strata").mkdir()
        (self.root / ".strata" / "layer-map.yaml").write_text(LAYER_MAP, encoding="utf-8")
        for rel, body in {"Sources/Foundation/Token.swift": "struct Token {}\n",
                          "Sources/Contract/Order.swift": "struct Order { let t: Token }\n"}.items():
            (self.root / rel).parent.mkdir(parents=True, exist_ok=True)
            (self.root / rel).write_text(body, encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def run_checker(self, *args, python=(sys.executable,)):
        return subprocess.run([*python, str(CHECKER), "--project-root", str(self.root), "--kit-root", str(KIT), *args],
                              capture_output=True, text=True, stdin=subprocess.DEVNULL)

    def test_clean_run_passes(self):
        r = self.run_checker("--all")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("checked 2 files · 0 violations", r.stdout)

    def test_violation_exits_2(self):
        (self.root / "Sources/Foundation/Token.swift").write_text("struct Token { let o: Order }\n", encoding="utf-8")
        r = self.run_checker("--all")
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("Foundation → Contract", r.stderr)

    def test_missing_pyyaml_fails(self):
        # -S: no site-packages, so the interpreter has no PyYAML — the state of a system python3
        r = self.run_checker("--all", python=(sys.executable, "-I", "-S"))
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("[strata] indeterminate: PyYAML is not installed", r.stderr)

    def test_missing_layer_map_fails(self):
        (self.root / ".strata" / "layer-map.yaml").unlink()
        r = self.run_checker("--all")
        self.assertEqual(r.returncode, 1)
        self.assertIn("[strata] indeterminate: layer-map not found", r.stderr)

    def test_unreadable_layer_rules_fail(self):
        (self.root / ".strata" / "layer-rules.yaml").write_text("frontend: [unclosed\n", encoding="utf-8")
        r = self.run_checker("--all")
        self.assertEqual(r.returncode, 1)
        self.assertIn("[strata] indeterminate: layer-rules unreadable", r.stderr)

    def test_missing_layer_rules_fail(self):
        r = self.run_checker("--all", "--kit-root", str(self.root / "nowhere"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("[strata] indeterminate: layer-rules.yaml not found", r.stderr)

    def test_all_without_swift_files_fails(self):
        for f in (self.root / "Sources").rglob("*.swift"):
            f.unlink()
        r = self.run_checker("--all")
        self.assertEqual(r.returncode, 1)
        self.assertIn("[strata] indeterminate: no .swift file", r.stderr)

    def test_enforce_records_missing_pyyaml_as_indeterminate_not_clean(self):
        from kb.gates import enforce
        with tempfile.TemporaryDirectory() as vault:
            (self.root / ".strata" / "profile.yaml").write_text("profile: embedded\nproject: swiftfixture\n", encoding="utf-8")
            old = os.environ.get("STRATA_VAULT")
            os.environ["STRATA_VAULT"] = vault
            try:
                rc, _ = enforce.run(self.root, "layers", [sys.executable, "-I", "-S", str(CHECKER), "--project-root",
                                                          str(self.root), "--kit-root", str(KIT), "--all"],
                                    violation_exit="2")
                ledger = enforce.entries(enforce.ledger_path(self.root))
            finally:
                if old is None:
                    os.environ.pop("STRATA_VAULT", None)
                else:
                    os.environ["STRATA_VAULT"] = old
        self.assertNotEqual(rc, 0)
        self.assertEqual(ledger[-1]["kind"], "checker_error")
        self.assertTrue(ledger[-1].get("indeterminate"))


if __name__ == "__main__":
    unittest.main()
