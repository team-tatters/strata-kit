"""DEC-2026-12-10-07: the carry-over summary is one file with five sections, at most 60 lines, rewritten whole, and every
item says where it comes from or is marked as an assumption."""
import unittest

from kb.carryover import MAX_LINES, TEMPLATES, check, next_line, sections

GOOD = """# Carry-over summary

## Values in force

- batch size 29, set in internal/collector/collector.go and the counts spec (src: docs/decisions/0032)
- outbox holds 58 (src: docs/decisions/0033)

## Rules given only by instruction

- refused records are listed newest first; now written in docs/spec/relay.md (src: session 2026-12-10)

## Choices and assumptions

- a mirror's copy of an older version is answered duplicate, not stale (assumption)

## Open items

- export schedule: blocked on the sizing notes, unblocked when the data owners answer (src: docs/notes/open-items.md)

## Next

- wire the relay into the simulated transfer
"""


class CarryoverCheckTest(unittest.TestCase):
    def test_a_complete_summary_passes(self):
        problems, notes = check(GOOD)
        self.assertEqual(problems, [])
        self.assertTrue(any("lines" in n for n in notes))   # short is reported, not failed
        self.assertEqual(next_line(GOOD), "wire the relay into the simulated transfer")
        self.assertEqual(list(sections(GOOD)), ["values", "rules", "choices", "open", "next"])

    def test_korean_headings_and_marks(self):
        ko = (GOOD.replace("## Values in force", "## 지금 유효한 값").replace("## Rules given only by instruction", "## 지시로만 받은 규칙")
              .replace("## Choices and assumptions", "## 일부러 한 선택과 가정").replace("## Open items", "## 열린 일").replace("## Next", "## 다음 할 일")
              .replace("(src:", "(출처:").replace("(assumption)", "(가정)"))
        self.assertEqual(check(ko)[0], [])

    def test_an_item_without_a_source_fails(self):
        bad = GOOD.replace(" (src: docs/decisions/0033)", "")
        self.assertTrue(any("no source" in p and "outbox holds 58" in p for p in check(bad)[0]))

    def test_a_missing_section_and_two_next_lines_fail(self):
        self.assertTrue(any("missing sections: open items" in p for p in check(GOOD.replace("## Open items", "## Other"))[0]))
        self.assertTrue(any("'Next' holds 2 items" in p for p in check(GOOD + "- and then the README\n")[0]))

    def test_more_than_the_limit_fails(self):
        long = GOOD.replace("## Rules given", "\n".join(f"- value {i} (src: x)" for i in range(MAX_LINES)) + "\n\n## Rules given")
        self.assertTrue(any("rewrite, do not append" in p for p in check(long)[0]))

    def test_templates_have_the_five_sections_and_frontmatter_is_skipped(self):
        for text in TEMPLATES.values():
            self.assertEqual(list(sections(text)), ["values", "rules", "choices", "open", "next"])
        self.assertEqual(check("---\ntitle: x\n---\n" + GOOD)[0], [])


if __name__ == "__main__":
    unittest.main()
