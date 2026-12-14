"""Constitution 1.3.0 (DEC-2026-12-13-03): the handoff says what the agent decided on its own or did differently from
the instruction, with why — or says none. kb ledger validate warns; it never blocks."""
import unittest

from kb.legacy.session_ledger import deviation_problems

BASE = "## 판단 과정\n```yaml\njudgement:\n  - asked: q\n    answered: a\n{extra}```\n"


def body(extra: str) -> str:
    return BASE.format(extra=extra)


class DeviationsTest(unittest.TestCase):
    def test_missing_is_named(self):
        self.assertIn("deviations 칸이 없다", deviation_problems(body(""))[0])

    def test_empty_list_is_named(self):
        self.assertIn("비어 있다", deviation_problems(body("deviations: []\n"))[0])

    def test_none_said_is_enough(self):
        self.assertEqual(deviation_problems(body('deviations: "없음"\n')), [])

    def test_item_with_what_and_why_passes(self):
        x = 'deviations:\n  - what: "test file moved"\n    instruction: "keep layout"\n    why: "the old path collided"\n'
        self.assertEqual(deviation_problems(body(x)), [])

    def test_item_without_why_is_named(self):
        x = 'deviations:\n  - what: "skipped the e2e run"\n'
        self.assertIn("deviations[0]", deviation_problems(body(x))[0])

    def test_a_separate_block_counts_too(self):
        b = body("") + "\n```yaml\ndeviations: \"none\"\n```\n"
        self.assertEqual(deviation_problems(b), [])


if __name__ == "__main__":
    unittest.main()
