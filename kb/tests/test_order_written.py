"""An order a handoff names carries what the session did: ledger validate warns when its file was not written."""
import os
import sys
import tempfile
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from kb import orders  # noqa: E402
from kb.legacy import session_ledger  # noqa: E402


class OrderWritten(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.vault = Path(self.tmp.name)
        d = self.vault / "projects" / "p" / "tasks" / "2026.12.12" / "01-x"; d.mkdir(parents=True)
        self.order = d / "_order.yaml"; self.order.write_text('order:\n  id: "2026.12.12-01"\n  status: "in-progress"\n')
        self._old = os.environ.get("STRATA_VAULT"); os.environ["STRATA_VAULT"] = str(self.vault)

    def tearDown(self):
        if self._old is None: os.environ.pop("STRATA_VAULT", None)
        else: os.environ["STRATA_VAULT"] = self._old
        self.tmp.cleanup()

    def age(self, days):
        t = time.time() - days * 86400; os.utime(self.order, (t, t))

    def test_an_order_not_written_since_the_session_day_is_reported(self):
        self.age(3)
        got = orders.not_written_since(self.vault, "p", ["2026.12.12-01"], time.strftime("%Y-%m-%d"))
        self.assertEqual(len(got), 1); self.assertIn("2026.12.12-01", got[0])

    def test_an_order_written_on_the_session_day_is_not(self):
        self.assertEqual(orders.not_written_since(self.vault, "p", ["[[2026.12.12-01]]"], time.strftime("%Y-%m-%d")), [])

    def test_a_wikilink_to_the_order_file_is_followed(self):
        self.age(3)
        got = orders.not_written_since(self.vault, "p", ["[[projects/p/tasks/2026.12.12/01-x/_order]]"], time.strftime("%Y-%m-%d"))
        self.assertEqual(len(got), 1); self.assertIn("쓰이지 않았다", got[0])

    def test_an_order_that_is_not_there_is_named(self):
        got = orders.not_written_since(self.vault, "p", ["2026.12.11-09"], time.strftime("%Y-%m-%d"))
        self.assertEqual(len(got), 1); self.assertIn("찾지 못함", got[0])

    def test_the_handoff_check_carries_it_as_a_warning_not_an_error(self):
        self.age(3)
        fm = {"title": "t", "type": "session", "project": "p", "created": time.strftime("%Y-%m-%d"), "orders": ["2026.12.12-01"],
              "next_session": "none"}
        errors, warns = session_ledger.validate_handoff(fm, "")
        self.assertTrue(any("2026.12.12-01" in w for w in warns))
        self.assertFalse(any("2026.12.12-01" in e for e in errors))

    def test_no_orders_asks_for_the_reason_once_and_a_reason_is_enough(self):
        fm = {"title": "t", "type": "session", "project": "p", "created": time.strftime("%Y-%m-%d"), "orders": [], "next_session": "none"}
        _, warns = session_ledger.validate_handoff(fm, "")
        self.assertEqual(sum("orders_note" in w for w in warns), 1)
        fm["orders_note"] = "stage 배포 — 오더로 묶지 않기로 함"
        _, warns = session_ledger.validate_handoff(fm, "")
        self.assertFalse(any("orders" in w for w in warns))


class Board(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.vault = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def order(self, day, n, body, files=None, age=0):
        d = self.vault / "projects" / "p" / "tasks" / day / f"{n}-x"; d.mkdir(parents=True)
        f = d / "_order.yaml"; f.write_text(body)
        for name, text in (files or {}).items(): (d / name).write_text(text)
        t = time.time() - age * 86400; os.utime(f, (t, t))
        return f

    def test_the_next_task_is_the_first_one_not_over_and_a_long_status_reads_by_its_first_word(self):
        self.order("2026.12.12", "01", 'order:\n  id: "2026.12.12-01"\n  status: "in_progress"\n  checklist:\n'
                   '    - {id: task-01, status: "done — 2026-12-12 abc1234. nothing differed", title: one}\n'
                   '    - {id: task-02, status: "planned", title: two}\n')
        r = orders.board(self.vault, "p")[0]
        self.assertEqual((r["status"], r["over"], r["tasks"], r["next"]), ("in-progress", 1, 2, ("task-02", "two")))

    def test_closed_orders_are_left_out_whatever_follows_the_word(self):
        self.order("2026.12.10", "01", 'order:\n  id: "2026.12.10-01"\n  status: "done(실기 12/13)"\n')
        self.order("2026.12.10", "02", 'order:\n  id: "2026.12.10-02"\n  status: "completed"\n')
        self.assertEqual(orders.board(self.vault, "p"), [])

    def test_a_task_line_without_status_takes_the_task_files_completion(self):
        self.order("2026.12.11", "01", 'order:\n  id: "2026.12.11-01"\n  status: "approved"\n  tasks:\n    - {id: task-01, title: one}\n    - {id: task-02, title: two}\n',
                   files={"task-01.yaml": 'status: "completed"\ncompletion:\n  status: "completed"\n', "task-02.yaml": 'status: "ready"\n'})
        r = orders.board(self.vault, "p")[0]
        self.assertEqual((r["known"], r["over"], r["next"][0]), (True, 1, "task-02"))

    def test_when_no_task_carries_a_status_the_board_says_so_instead_of_guessing(self):
        self.order("2026.12.11", "02", 'order:\n  id: "2026.12.11-02"\n  status: "in-progress"\n  tasks:\n    - {id: task-01, what: one}\n')
        r = orders.board(self.vault, "p")[0]
        self.assertEqual((r["known"], r["next"]), (False, None))
        self.assertIn("no task status", orders.board_line(self.vault, "p"))

    def test_an_order_not_written_for_a_week_is_marked(self):
        self.order("2026.12.01", "01", 'order:\n  id: "2026.12.01-01"\n  status: "in-progress"\n', age=9)
        self.assertTrue(orders.board(self.vault, "p")[0]["stale"])
        self.assertIn("idle since", orders.board_line(self.vault, "p"))

    def test_a_project_that_never_used_orders_gets_no_line(self):
        (self.vault / "projects" / "p").mkdir(parents=True)
        self.assertIsNone(orders.board_line(self.vault, "p"))


class RunningOrder(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.vault = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_the_first_task_opens_the_order_and_the_next_one_joins_it(self):
        f1, t1 = orders.task_add(self.vault, "p", "build the receiver", plan="size: small — data — design first: no", now="2026-12-12T10:00")
        f2, t2 = orders.task_add(self.vault, "p", "add the audit trail", now="2026-12-13T09:00")
        self.assertEqual((f1, t1, t2), (f2, "task-01", "task-02"))
        r = orders.board(self.vault, "p")[0]
        self.assertEqual((r["tasks"], r["over"], r["next"][0]), (2, 0, "task-01"))

    def test_closing_a_task_leaves_the_commit_and_what_differed_on_its_line(self):
        orders.task_add(self.vault, "p", "build the receiver", now="2026-12-12T10:00")
        f = orders.task_done(self.vault, "p", "task-01", "abc1234", "the key is the content hash, not source#seq", now="2026-12-12T11:00")
        row = __import__("yaml").safe_load(f.read_text())["order"]["checklist"][0]
        self.assertTrue(row["status"].startswith("done — 2026-12-12 abc1234. differed: the key is"))
        self.assertEqual(orders.board(self.vault, "p")[0]["over"], 1)

    def test_a_task_that_is_not_there_closes_nothing(self):
        self.assertIsNone(orders.task_done(self.vault, "p", "task-09", "x", "y"))

    def test_the_part_is_named_only_and_all_does_not_turn_it_on(self):
        sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
        import wizard
        self.assertNotIn("running_order", wizard.revision_parts("all"))
        self.assertEqual(wizard.revision_parts("carryover,running_order"), ["carryover", "running_order"])
        self.assertIn(wizard.RUN_ORDER, wizard._orders(["size_proposal", "running_order"], True))
        self.assertNotIn(wizard.RUN_ORDER, wizard._orders(list(wizard.REVISION_PARTS), True))


if __name__ == "__main__":
    unittest.main()
