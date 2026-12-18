import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

KIT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KIT))

from kb.legacy import gen_decision_notes  # noqa: E402


def _add(project: Path, *extra: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(KIT / "kb"), "decision", "add", "--project-dir", str(project), "--no-notes",
         "--slug", "demo", "--topic", "t", "--decision", "d", "--reason", "r", "--date", "2026-10-30", *extra],
        capture_output=True, text=True)


class DecisionRetroMaterialTest(unittest.TestCase):
    """DEC-2026-10-30-03: a record keeps the alternatives weighed (and why they lost) and the background consulted."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.project = Path(self.tmp.name)
        (self.project / ".strata" / "decisions").mkdir(parents=True)

    def tearDown(self):
        self.tmp.cleanup()

    def record(self) -> dict:
        (f,) = (self.project / ".strata" / "decisions").glob("DEC-*.yaml")
        return yaml.safe_load(f.read_text(encoding="utf-8"))["decision"]

    def test_alternatives_and_background_are_written(self):
        r = _add(self.project, "--alternative", "A: 비용이 커서", "--alternative", 'B: "따옴표" 포함',
                 "--background", "개념 X")
        self.assertEqual(r.returncode, 0, r.stderr)
        body = self.record()
        self.assertEqual(body["alternatives"], ["A: 비용이 커서", 'B: "따옴표" 포함'])
        self.assertEqual(body["background"], ["개념 X"])
        self.assertNotIn("검토한 대안이 없음", r.stderr)

    def test_without_alternatives_warns_but_passes(self):
        r = _add(self.project)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("검토한 대안이 없음", r.stderr)
        body = self.record()
        self.assertNotIn("alternatives", body)
        self.assertNotIn("background", body)

    def test_note_shows_both_sections(self):
        _add(self.project, "--alternative", "A: 진 이유", "--background", "자료 Y")
        (f,) = (self.project / ".strata" / "decisions").glob("DEC-*.yaml")
        text = gen_decision_notes.note_text(f, self.record(), "demo")
        self.assertIn("## Alternatives\n\n- A: 진 이유\n", text)
        self.assertIn("## Background\n\n- 자료 Y\n", text)
        self.assertLess(text.index("## Reason"), text.index("## Alternatives"))

    def test_asked_keeps_the_persons_words(self):
        """DEC-2026-12-16-06: the person's own words stay beside the decision, so a narrowed scope shows against them."""
        r = _add(self.project, "--asked", "Quilt 가 설치된 데스크톱을 제어", "--alternative", "A: 진 이유")
        self.assertEqual(r.returncode, 0, r.stderr)
        body = self.record()
        self.assertEqual(body["asked"].strip(), "Quilt 가 설치된 데스크톱을 제어")
        (f,) = (self.project / ".strata" / "decisions").glob("DEC-*.yaml")
        text = gen_decision_notes.note_text(f, body, "demo")
        self.assertIn("## Asked\n\nQuilt 가 설치된 데스크톱을 제어", text)
        self.assertLess(text.index("## Asked"), text.index("## Decision"))

    def test_without_asked_has_no_field(self):
        self.assertEqual(_add(self.project).returncode, 0)
        self.assertNotIn("asked", self.record())



class WithdrawnSupersederTest(unittest.TestCase):
    """A withdrawn record does not retire what it named in supersedes: the old decision stays active unless a live
    record supersedes it (2026-11-02 — DEC-2026-11-02-04 was withdrawn and re-recorded as -05)."""

    def test_withdrawn_record_does_not_supersede(self):
        from pathlib import Path
        from kb.legacy.decision import derive_status
        recs = [(Path("a"), {"id": "D-1"}),
                (Path("b"), {"id": "D-2", "supersedes": ["D-1"], "status": "withdrawn"})]
        self.assertEqual(derive_status(recs)["D-1"], ("active", []))
        self.assertEqual(derive_status(recs)["D-2"], ("withdrawn", []))
        recs.append((Path("c"), {"id": "D-3", "supersedes": ["D-1"]}))
        self.assertEqual(derive_status(recs)["D-1"], ("superseded", ["D-3"]))

    def test_store_side_derivation_agrees(self):
        from pathlib import Path
        from kb import decisions
        recs = [(Path("a"), {"id": "D-1"}), (Path("b"), {"id": "D-2", "supersedes": ["D-1"], "status": "withdrawn"})]
        self.assertEqual(decisions.derive_status(recs)["D-1"], ("active", []))


if __name__ == "__main__":
    unittest.main()


class DecisionIdAcrossRefsTest(unittest.TestCase):
    """Numbering skips ids held by other local branches and fetched remote refs, not only this checkout's records —
    ids collided three times between branches. Outside git it numbers from the checkout alone."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.project = Path(self.tmp.name)
        self.dec = self.project / ".strata" / "decisions"
        self.dec.mkdir(parents=True)

    def tearDown(self):
        self.tmp.cleanup()

    def git(self, *args: str) -> None:
        subprocess.run(["git", "-C", str(self.project), "-c", "user.name=t", "-c", "user.email=t@t", *args],
                       check=True, capture_output=True)

    def ids(self) -> list[str]:
        return sorted(f.name[:17] for f in self.dec.glob("DEC-*.yaml"))

    def test_outside_git_numbers_from_checkout(self):
        self.assertEqual(_add(self.project).returncode, 0)
        self.assertEqual(_add(self.project, "--slug", "second").returncode, 0)
        self.assertEqual(self.ids(), ["DEC-2026-10-30-01", "DEC-2026-10-30-02"])

    def test_skips_ids_on_other_branch_and_remote_ref(self):
        self.git("init", "-q", "-b", "main")
        (self.dec / ".keep").write_text("")   # the records directory survives checkouts
        self.git("add", "-A"); self.git("commit", "-q", "-m", "init")
        self.git("checkout", "-q", "-b", "feature")
        (self.dec / "DEC-2026-10-30-01-on-feature.yaml").write_text("decision:\n  id: DEC-2026-10-30-01\n")
        self.git("add", "-A"); self.git("commit", "-q", "-m", "feature decision")
        self.git("checkout", "-q", "-b", "pushed", "main")
        (self.dec / "DEC-2026-10-30-02-on-remote.yaml").write_text("decision:\n  id: DEC-2026-10-30-02\n")
        self.git("add", "-A"); self.git("commit", "-q", "-m", "remote decision")
        self.git("update-ref", "refs/remotes/origin/pushed", "HEAD")
        self.git("checkout", "-q", "main")
        self.git("branch", "-q", "-D", "pushed")   # only the remote-tracking ref holds 02 now
        self.assertEqual(self.ids(), [])
        r = _add(self.project)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.ids(), ["DEC-2026-10-30-03"])

    def test_unrelated_dates_on_other_branches_do_not_count(self):
        self.git("init", "-q", "-b", "main")
        (self.dec / "DEC-2026-10-29-01-old.yaml").write_text("decision:\n  id: DEC-2026-10-29-01\n")
        self.git("add", "-A"); self.git("commit", "-q", "-m", "init")
        r = _add(self.project)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("DEC-2026-10-30-01", self.ids())
