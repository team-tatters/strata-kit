"""The naming hook accepts a suffix-less name in L2 — the entity carries the entity's own name and sits in its
domain's data layer (DEC-2026-12-11-02·04) — and still warns for a name that belongs to another layer."""
import importlib.util
import unittest
from pathlib import Path

import yaml

KIT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("validate_naming", KIT / "kb" / "legacy" / "validate_naming.py")
validate_naming = importlib.util.module_from_spec(spec); spec.loader.exec_module(validate_naming)
RULES = yaml.safe_load((KIT / "core" / "rules" / "naming-convention.yaml").read_text(encoding="utf-8"))


def warn(path, layer):
    return validate_naming.validate_file_name(path, layer, RULES, "backend")


class L2PlainNamesTest(unittest.TestCase):
    def test_entity_and_result_type_pass_in_l2(self):
        for name in ("data/order/Order.kt", "data/order/OrderSummary.kt", "data/order/OrderRepository.kt", "data/order/OrderCommandService.kt"):
            self.assertEqual(warn(name, "L2_DataLayer"), [], name)

    def test_another_layers_role_is_still_named(self):
        self.assertTrue(any("Coordinator" in w for w in warn("data/order/OrderQueryCoordinator.kt", "L2_DataLayer")))
        self.assertTrue(any("Controller" in w for w in warn("data/order/OrderController.kt", "L2_DataLayer")))
        self.assertTrue(warn("data/order/OrderManager.kt", "L2_DataLayer"))   # the forbidden word, in every layer

    def test_other_layers_keep_their_patterns(self):
        self.assertTrue(warn("composite/order/Order.kt", "L3_Composite"))
        self.assertEqual(warn("inherite/BaseEntity.kt", "LM1_Inherite"), [])

    def test_rule_file_puts_the_entity_in_l2(self):
        layers = yaml.safe_load((KIT / "core" / "rules" / "layer-rules.yaml").read_text(encoding="utf-8"))
        text = (KIT / "core" / "rules" / "layer-rules.yaml").read_text(encoding="utf-8")
        self.assertIsInstance(layers, dict)
        self.assertNotIn('- "{Name}Entity.{ext}"', text)
        self.assertIn('- "{Entity}.kt"', text)


if __name__ == "__main__":
    unittest.main()
