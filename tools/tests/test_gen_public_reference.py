"""Public reference pages (DEC-2026-11-02-09): generated from the sources in the six site locales, one row per active
card, skill and profile, and no decision or backlog id in the text. Each locale uses the fields its sources carry and
falls back to English where a source lacks it."""
import re
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

KIT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KIT / "tools"))

import gen_public_reference as g  # noqa: E402


class GenPublicReferenceTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pages = g.generate(KIT)

    LOCALES = ("ko", "en", "ja", "zh", "es", "fr")

    def test_six_locales_and_four_pages(self):
        self.assertEqual(sorted(self.pages), sorted(f"{l}/reference/{k}.md" for l in self.LOCALES for k in ("cards", "skills", "cli", "profiles")))

    def test_every_active_card_and_profile_has_a_row(self):
        active = [c["card"]["id"] for c in (yaml.safe_load(p.read_text(encoding="utf-8")) for p in (KIT / "core/cards").glob("*.yaml"))
                  if c["card"].get("status") == "active"]
        for l in self.LOCALES:
            for cid in active:
                self.assertIn(f"`{cid}`", self.pages[f"{l}/reference/cards.md"])
            self.assertEqual(self.pages[f"{l}/reference/profiles.md"].count("\n| `"), len(list((KIT / "profiles").glob("*/profile.yaml"))))

    def test_localized_fields_are_used(self):
        card = yaml.safe_load((KIT / "core/cards/rec.architecture.no-layer-violation.yaml").read_text(encoding="utf-8"))["card"]
        profile = yaml.safe_load((KIT / "profiles/cli.go/profile.yaml").read_text(encoding="utf-8"))["profile"]
        verify = g._overview(KIT / "skills/strata.verify/i18n/ja.md")
        self.assertTrue(verify)
        for l in self.LOCALES:
            self.assertIn(g.clean(card["short_claim"][l]), self.pages[f"{l}/reference/cards.md"], l)
            self.assertIn(f"| `cli.go` | {g.clean(profile['title'][l])} |", self.pages[f"{l}/reference/profiles.md"], l)
        self.assertIn(g.clean(verify), self.pages["ja/reference/skills.md"])
        self.assertIn(g.T["fr"]["cards_lede"], self.pages["fr/reference/cards.md"])

    def test_missing_locale_falls_back_to_english(self):
        with tempfile.TemporaryDirectory() as d:
            kit = Path(d)
            (kit / "skills/demo.skill/i18n").mkdir(parents=True)
            (kit / "skills/demo.skill/SKILL.md").write_text("---\nname: demo.skill\n---\n\n## Overview\n\nEnglish overview.\n", encoding="utf-8")
            (kit / "skills/demo.skill/i18n/ko.md").write_text("## 개요\n\n한국어 개요.\n", encoding="utf-8")
            (kit / "profiles/x").mkdir(parents=True)
            (kit / "profiles/x/profile.yaml").write_text("profile: {id: x, title: {en: Only English, ko: 영어만}, status: draft}\n", encoding="utf-8")
            self.assertIn("English overview.", g.skills(kit, "zh"))
            self.assertIn("한국어 개요.", g.skills(kit, "ko"))
            self.assertIn("| `x` | Only English |", g.profiles(kit, "es"))

    def test_no_private_ids(self):
        for rel, text in self.pages.items():
            self.assertIsNone(re.search(r"\b(DEC|MB)-\d{4}", text), rel)

    def test_pages_are_ready(self):
        for text in self.pages.values():
            self.assertIn("status: ready", text.split("---")[1])


if __name__ == "__main__":
    unittest.main()
