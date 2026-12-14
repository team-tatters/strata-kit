import sys
import tempfile
import unittest
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from kb import orders  # noqa: E402

ORDER = """order:
  id: "2026.10.29-09"
  title: "demo"
  status: "planned"
  tasks:
    - {id: "task-01", title: "x"}
"""


class OrderClaimTest(unittest.TestCase):
    """MB-strata-kit-2026-009: an order is claimed (machine · session · time) before work starts, so another machine sees it."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.vault = Path(self.tmp.name)
        self.path = self.vault / "projects" / "demo" / "tasks" / "2026.10.29" / "09-demo" / "_order.yaml"
        self.path.parent.mkdir(parents=True)
        self.path.write_text(ORDER, encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def load(self):
        return yaml.safe_load(self.path.read_text(encoding="utf-8"))["order"]

    def test_find_by_id(self):
        self.assertEqual(orders.find(self.vault, "2026.10.29-09"), self.path)
        self.assertEqual(orders.find(self.vault, str(self.path.parent)), self.path)
        self.assertIsNone(orders.find(self.vault, "2026.10.29-08"))

    def test_claim_free_order_then_same_session_again(self):
        r = orders.claim(self.path, "work-laptop", "s1", now="2026-10-29T10:00")
        self.assertEqual(r["result"], "claimed")
        o = self.load()
        self.assertEqual(o["status"], "in-progress")
        self.assertEqual(o["claimed_by"], {"machine": "work-laptop", "session": "s1", "at": "2026-10-29T10:00", "status_before": "planned"})
        self.assertEqual(o["tasks"], [{"id": "task-01", "title": "x"}])               # the rest of the file is kept
        self.assertEqual(orders.claim(self.path, "work-laptop", "s1", now="2026-10-29T11:00")["result"], "claimed")
        self.assertEqual(self.load()["claimed_by"]["status_before"], "planned")       # a second claim keeps what the first replaced

    def test_other_holder_is_refused_unless_forced(self):
        orders.claim(self.path, "macbook", "s0", now="2026-10-28T21:00")
        r = orders.claim(self.path, "work-laptop", "s1", now="2026-10-29T10:00")
        self.assertEqual(r["result"], "held")
        self.assertEqual(r["holder"]["machine"], "macbook")
        self.assertEqual(self.load()["claimed_by"]["machine"], "macbook")              # unchanged
        self.assertEqual(orders.claim(self.path, "work-laptop", "s1", now="2026-10-29T10:00", force=True)["result"], "claimed")
        self.assertEqual(self.load()["claimed_by"]["previous"], {"machine": "macbook", "session": "s0", "at": "2026-10-28T21:00"})
        self.assertEqual(self.load()["claimed_by"]["status_before"], "planned")       # taken over with the status the first claim replaced

    def test_release(self):
        orders.claim(self.path, "work-laptop", "s1", now="2026-10-29T10:00")
        self.assertEqual(orders.release(self.path, "work-laptop", "s1")["result"], "released")
        self.assertNotIn("claimed_by", self.load())
        self.assertEqual(self.load()["status"], "planned")                            # the claim set in-progress, so release puts it back

    def test_release_keeps_a_status_the_claim_did_not_set(self):
        orders.claim(self.path, "work-laptop", "s1", now="2026-10-29T10:00")
        self.assertEqual(orders.release(self.path, "work-laptop", "s1", keep_status=True)["result"], "released")
        self.assertEqual(self.load()["status"], "in-progress")                        # work started: asked to keep it
        orders.claim(self.path, "work-laptop", "s1", now="2026-10-29T12:00")          # already in-progress: nothing to put back
        self.assertNotIn("status_before", self.load()["claimed_by"])
        orders.release(self.path, "work-laptop", "s1")
        self.assertEqual(self.load()["status"], "in-progress")
        self.path.write_text(ORDER, encoding="utf-8")
        orders.claim(self.path, "work-laptop", "s1", now="2026-10-29T13:00")
        self.path.write_text(self.path.read_text(encoding="utf-8").replace('"in-progress"', '"blocked"'), encoding="utf-8")
        orders.release(self.path, "work-laptop", "s1")
        self.assertEqual(self.load()["status"], "blocked")                            # changed since the claim: the order's own

    def test_an_id_is_looked_up_in_its_project_only(self):
        other = self.vault / "projects" / "other" / "tasks" / "2026.10.29" / "09-something-else" / "_order.yaml"
        other.parent.mkdir(parents=True); other.write_text(ORDER, encoding="utf-8")
        self.assertIsNone(orders.find(self.vault, "2026.10.29-09"))                   # two projects, none named: not guessed
        self.assertEqual(orders.find(self.vault, "2026.10.29-09", "demo"), self.path)
        self.assertEqual(orders.find(self.vault, "2026.10.29-09", "other"), other)
        self.assertIsNone(orders.find(self.vault, "2026.10.29-09", "third"))          # never another project's order
        self.assertEqual(orders.find(self.vault, str(other)), other)                  # a path is still a path

    def test_the_project_comes_from_the_working_directory(self):
        repo = self.vault / "repo"; (repo / ".strata").mkdir(parents=True); (repo / "src").mkdir()
        (repo / ".strata" / "profile.yaml").write_text("profile: embedded\nproject: demo\n", encoding="utf-8")
        self.assertEqual(orders.current_project(repo / "src"), "demo")
        self.assertIsNone(orders.current_project(Path(self.tmp.name).parent))

    def test_closed_order_is_not_claimed(self):
        self.path.write_text(ORDER.replace('"planned"', '"closed"'), encoding="utf-8")
        self.assertEqual(orders.claim(self.path, "work-laptop", "s1", now="2026-10-29T10:00")["result"], "closed")


    def test_show_says_not_claimed_instead_of_an_empty_map(self):
        import io, os
        from contextlib import redirect_stdout
        from unittest import mock
        def show():
            out = io.StringIO()
            with mock.patch.dict(os.environ, {"STRATA_VAULT": str(self.vault)}), redirect_stdout(out):
                self.assertEqual(orders.main(["show", "2026.10.29-09", "--project", "demo"]), 0)
            return out.getvalue().strip()
        free = show()
        self.assertNotIn("{}", free)
        self.assertTrue(free.startswith("not claimed: ") and free.endswith("_order.yaml (status planned)"), free)
        orders.claim(self.path, "work-laptop", "s1", now="2026-10-29T10:00")
        self.assertIn("machine: work-laptop", show())

    def test_an_id_of_another_project_is_refused_and_nothing_is_written(self):
        """2026-12-12: a session in one project claimed the order another project had under the same id."""
        import io, os
        from contextlib import redirect_stderr
        from unittest import mock
        before = self.path.read_text(encoding="utf-8")
        err = io.StringIO()
        with mock.patch.dict(os.environ, {"STRATA_VAULT": str(self.vault)}), redirect_stderr(err):
            self.assertEqual(orders.main(["claim", "2026.10.29-09", "--project", "elsewhere", "--no-sync", "--session", "s1"]), 2)
        self.assertIn("not found in project elsewhere", err.getvalue())
        self.assertIn("exists in demo", err.getvalue())
        self.assertEqual(self.path.read_text(encoding="utf-8"), before)

if __name__ == "__main__":
    unittest.main()
