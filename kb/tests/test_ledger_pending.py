"""rec.handoff.pending-has-blocker: `kb ledger validate` rejects a pending item without blocker and unblocked_by — in a
handoff document (type: session, the file `kb handoff` writes) and in a shared ledger's entries. A handoff is checked
as a handoff: it used to fail on the ledger-only fields (session_id, status, actors — 4 errors on a normal handoff)."""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

KB = Path(__file__).resolve().parents[1]

HANDOFF = """---
title: "session 2026-12-08 demo"
id: "session-demo-2026-12-08-demo"
type: session
project: demo
machine: mac
created: 2026-12-08
topic: "demo"
nodes: []
orders: []
kb_updates: []
next_session: "none"
---

# 세션 핸드오프 — 2026-12-08 demo

## 완료
```yaml
completed:
  - description: "x"
    tests_passed: true
```

## 진행 중
```yaml
in_progress:
{pending}
  # - description: ""
  #   blocker: ""
```

## next_session
```yaml
next: "none"
reason: "끝"
```
"""

LEDGER = """---
session_id: s1
project: demo
status: open
actors: [primary]
topic: t
created: 2026-12-08
next_session: pending
nodes: []
---

## [primary] 2026-12-08T10:00:00
```yaml
{body}
```
"""

GOOD = '  - description: "결제 명세"\n    blocker: "PG사 답변 대기"\n    unblocked_by: "PG사 회신"'


class PendingHasBlockerTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.env = {**os.environ, "STRATA_VAULT": str(self.dir / "vault"), "STRATA_LINK_CHECK": "warn"}

    def tearDown(self):
        self.tmp.cleanup()

    def validate(self, name, text):
        f = self.dir / name
        f.write_text(text, encoding="utf-8")
        return subprocess.run([sys.executable, str(KB), "ledger", "validate", str(f), "--project-dir", str(self.dir)],
                              cwd=self.dir, env=self.env, capture_output=True, text=True)

    def test_a_normal_handoff_is_valid(self):
        r = self.validate("session-2026-12-08-demo.md", HANDOFF.replace("{pending}", GOOD))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("session_id", r.stderr)
        self.assertIn("핸드오프", r.stdout)
        empty = self.validate("session-2026-12-08-empty.md", HANDOFF.replace("in_progress:\n{pending}", "in_progress: []"))
        self.assertEqual(empty.returncode, 0, empty.stderr)

    def test_handoff_pending_without_blocker_is_rejected(self):
        for pending, missing in (('  - description: "대기"', "blocker"),
                                 ('  - description: "대기"\n    blocker: "답변"', "unblocked_by"),
                                 ('  - description: "대기"\n    blocker: ""\n    unblocked_by: "회신"', "blocker"),
                                 ('  - "사용자 답변 대기"', "blocker")):
            r = self.validate("session-2026-12-08-bad.md", HANDOFF.replace("{pending}", pending))
            self.assertEqual(r.returncode, 2, (pending, r.stderr))
            self.assertIn("미결", r.stderr)
            self.assertIn(missing, r.stderr)

    def test_handoff_missing_required_field_is_rejected(self):
        r = self.validate("session-2026-12-08-x.md", HANDOFF.replace("{pending}", GOOD).replace("project: demo\n", ""))
        self.assertEqual(r.returncode, 2)
        self.assertIn("project", r.stderr)

    def test_ledger_entry_pending_without_blocker_is_rejected(self):
        ok = self.validate("ledger.md", LEDGER.replace("{body}", "in_progress:\n" + GOOD))
        self.assertEqual(ok.returncode, 0, ok.stderr)
        bad = self.validate("ledger.md", LEDGER.replace("{body}", 'pending:\n  - description: "대기"\n    blocker: "x"'))
        self.assertEqual(bad.returncode, 2, bad.stderr)
        self.assertIn("unblocked_by", bad.stderr)


if __name__ == "__main__":
    unittest.main()
