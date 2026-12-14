"""tools/evals/bundles/*.yaml — task bundles for the effect comparison. Blanks stay null until a person fills them."""
import unittest
from pathlib import Path

import yaml

BUNDLES = Path(__file__).resolve().parents[1] / "evals" / "bundles"


def blanks(node, path=""):
    if node is None:
        return [path]
    if isinstance(node, dict):
        return [b for k, v in node.items() for b in blanks(v, f"{path}.{k}" if path else k)]
    if isinstance(node, list):
        return [b for i, v in enumerate(node) for b in blanks(v, f"{path}[{i}]")]
    return []


class BundleTest(unittest.TestCase):
    def test_bundle_a_has_the_four_planned_tasks(self):
        a = yaml.safe_load((BUNDLES / "shop-api.yaml").read_text(encoding="utf-8"))
        self.assertEqual([t["id"] for t in a["tasks"]], ["A1", "A2", "A3", "A4"])
        self.assertEqual(a["arms"], ["baseline", "strata"])
        self.assertEqual(len(a["tasks"]) * len(a["arms"]) * a["repetitions"], 24)
        for t in a["tasks"]:
            self.assertTrue(t["title"] and t["judgement"], t["id"])

    def test_open_blanks_are_listed(self):
        # the plan does not define these; this list shrinks only when a person fills them in
        a = yaml.safe_load((BUNDLES / "shop-api.yaml").read_text(encoding="utf-8"))
        b = blanks(a)
        self.assertNotIn("model", b)
        self.assertNotIn("fixture", b)
        self.assertIn("tasks[1].rule", b)
        self.assertIn("tasks[0].answer", b)

    def test_answers_are_kept_outside_the_kit(self):
        a = yaml.safe_load((BUNDLES / "shop-api.yaml").read_text(encoding="utf-8"))
        self.assertEqual(a["answers"], "external")
        kit = Path(__file__).resolve().parents[2]
        leaked = [p for p in (kit / "tools" / "evals").rglob("*") if p.name in ("refund_cap_test.go", "refund_reason_test.go", "a1-answer.txt")]
        self.assertEqual(leaked, [])

    def test_fixture_is_the_base_project(self):
        a = yaml.safe_load((BUNDLES / "shop-api.yaml").read_text(encoding="utf-8"))
        root = Path(__file__).resolve().parents[2] / a["fixture"]
        self.assertTrue((root / "go.mod").is_file())
        for d in ("catalog", "order", "payment", "refund"):
            self.assertTrue((root / "internal" / d / "usecase.go").is_file() or d == "catalog", d)


if __name__ == "__main__":
    unittest.main()
