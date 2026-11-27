"""Security core grading (DEC-2026-11-10-02·03, quilt planning security-visibility spec): a KEV entry is urgent whatever
its scores; EPSS at the default threshold 0.1 is urgent and just below it advisory; CVSS never grades (10.0 without KEV
and with low EPSS stays advisory); a notice bundling several vulnerabilities is urgent when one is on KEV and the reason
names it; the threshold is set per repository and overridden per environment with one history row (who, when, from,
to); a candidate on no list and without EPSS is advisory with reason no-score; out-of-range matches and accepted risks
inside their term are filtered with their reason; a CVSS threshold left in an older file is reported, not used."""
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

import yaml

KIT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KIT))

from kb.security import grade as G  # noqa: E402

DAY = "2026-11-03"


def rec(cvss3=None, cna=None, vendor=None, kev=None, epss=None, kind="vuln", **extra):
    return {"id": "r", "kind": kind, "scores": {"cvss_v4": None, "cvss_v3": cvss3, "cna": cna, "vendor": vendor}, "kev": kev, "epss": epss, **extra}


def m(target="demo/dev/x", vuln="CVE-1", in_range=True):
    return {"id": f"{DAY}:{target}|{vuln}", "target_ref": target, "record_id": "r", "vuln_id": vuln, "matched_by": "identifier", "version_in_range": in_range, "detail": {}}


class GradeTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.vault = Path(self.tmp.name)
        self.g = G.load_grading(self.vault, "demo")

    def tearDown(self):
        self.tmp.cleanup()

    def test_kev_is_urgent_whatever_the_scores(self):
        g = G.grade_match(m(), rec(cvss3=4.0, kev=True, epss=0.001), self.g, [], DAY)
        self.assertEqual(g["grade"], "urgent")
        self.assertTrue(g["reason"].startswith("kev"))
        self.assertEqual(g["sort_key"][:2], [1, 0.001])
        self.assertEqual(G.grade_match(m(), rec(kev=True), self.g, [], DAY)["grade"], "urgent")          # KEV without any score

    def test_default_epss_threshold_splits_at_point_one(self):
        self.assertEqual(self.g["default"]["epss_threshold"], 0.1)
        g = G.grade_match(m(), rec(epss=0.1), self.g, [], DAY)
        self.assertEqual((g["grade"], g["threshold"], g["threshold_from"]), ("urgent", 0.1, "default"))
        self.assertEqual(G.grade_match(m(), rec(epss=0.0999), self.g, [], DAY)["grade"], "advisory")
        self.assertEqual(G.grade_match(m(), rec(epss=0.36, cvss3=8.6), self.g, [], DAY)["grade"], "urgent")

    def test_cvss_never_grades_but_is_shown(self):
        g = G.grade_match(m(), rec(cvss3=10.0, epss=0.01), self.g, [], DAY)
        self.assertEqual(g["grade"], "advisory")
        self.assertIn("cvss_v3 10.0", g["reason"])
        self.assertEqual((g["severity"], g["severity_from"]), (10.0, "cvss_v3"))
        g = G.grade_match(m(), rec(cna=9.8, epss=0.02), self.g, [], DAY)
        self.assertEqual((g["grade"], g["severity_from"]), ("advisory", "cna"))

    def test_bundled_notice_is_urgent_when_one_is_listed_and_names_it(self):
        r = rec(kev=True, epss=0.002, cvss3=10.0, vuln_id="USN-1", aliases=["CVE-10", "CVE-11", "CVE-12"])
        g = G.grade_match(m(vuln="USN-1"), r, self.g, [], DAY, kev_ids={"CVE-11", "CVE-99"})
        self.assertEqual(g["grade"], "urgent")
        self.assertEqual(g["kev_listed"], ["CVE-11"])
        self.assertIn("CVE-11", g["reason"])
        self.assertNotIn("CVE-10", g["reason"])
        many = rec(kev=True, vuln_id="USN-2", aliases=[f"CVE-{i}" for i in range(6)])
        g = G.grade_match(m(vuln="USN-2"), many, self.g, [], DAY, kev_ids={f"CVE-{i}" for i in range(5)})
        self.assertIn("외 2", g["reason"])
        self.assertEqual(len(g["kev_listed"]), 5)

    def test_repository_threshold_change_is_applied_and_recorded(self):
        doc = G.set_threshold(self.vault, "demo", 0.05, by="tester", at="2026-11-10T10:00:00")
        self.assertEqual(G.grade_match(m(), rec(epss=0.07), doc, [], DAY)["grade"], "urgent")
        self.assertEqual(len(doc["history"]), 1)
        h = doc["history"][0]
        self.assertEqual((h["field"], h["from"], h["to"], h["by"], h["at"]), ("epss_threshold", 0.1, 0.05, "tester", "2026-11-10T10:00:00"))
        on_disk = yaml.safe_load(G.grading_path(self.vault, "demo").read_text(encoding="utf-8"))
        self.assertEqual(on_disk["default"]["epss_threshold"], 0.05)
        self.assertEqual(len(on_disk["history"]), 1)
        with self.assertRaises(ValueError):
            G.set_threshold(self.vault, "demo", 8.0, by="tester")                       # a CVSS-sized value is not a probability

    def test_environment_override(self):
        doc = G.set_threshold(self.vault, "demo", 0.03, by="tester", environment="prod")
        g = G.grade_match(m("demo/prod/x"), rec(epss=0.04), doc, [], DAY)
        self.assertEqual((g["grade"], g["threshold_from"]), ("urgent", "environments.prod"))
        self.assertEqual(G.grade_match(m("demo/dev/x"), rec(epss=0.04), doc, [], DAY)["grade"], "advisory")

    def test_no_score_out_of_range_accepted_and_new_post(self):
        g = G.grade_match(m(), rec(), self.g, [], DAY)
        self.assertEqual((g["grade"], g["reason"]), ("advisory", "no-score"))
        g = G.grade_match(m(), rec(cvss3=7.0), self.g, [], DAY)                          # moderate severity alone is still no-score
        self.assertEqual(g["grade"], "advisory")
        self.assertTrue(g["reason"].startswith("no-score"))
        g = G.grade_match(m(in_range=False), rec(kev=True, epss=0.9), self.g, [], DAY)
        self.assertEqual((g["grade"], g["reason"]), ("filtered", "out-of-range"))
        acc = [{"target_ref": "demo/dev/x", "vuln_id": "CVE-1", "until": "2026-12-31", "status": "active"}]
        self.assertEqual(G.grade_match(m(), rec(kev=True), self.g, acc, DAY)["grade"], "filtered")
        acc[0]["until"] = "2026-11-02"
        g = G.grade_match(m(), rec(kev=True), self.g, acc, DAY)                          # expired → shows again
        self.assertEqual(g["grade"], "urgent")
        self.assertIn("수용 기한 만료", g["reason"])
        g = G.grade_match(m(), rec(kind="release", security_mentioned=True), self.g, [], DAY)
        self.assertEqual((g["grade"], g["reason"]), ("advisory", "new-post security-mentioned"))
        nr = m(); nr["detail"] = {"not_running": True, "running_kernel": "6.8.0-137-generic"}
        g = G.grade_match(nr, rec(kev=True, cvss3=9.8), self.g, [], DAY)
        self.assertEqual(g["grade"], "advisory")
        self.assertIn("installed-not-running", g["reason"])
        g = G.grade_match(m(in_range=None), rec(epss=0.5), self.g, [], DAY)
        self.assertEqual(g["grade"], "urgent")
        self.assertIn("version-unknown", g["reason"])

    def test_priority_levels_follow_the_table(self):
        lv = lambda r: G.grade_match(m(), r, self.g, [], DAY)
        self.assertEqual((lv(rec(kev=True, epss=0.001))["grade"], lv(rec(kev=True, epss=0.001))["priority_level"]), ("urgent", "P0"))
        self.assertEqual((lv(rec(epss=0.2, cvss3=9.0))["grade"], lv(rec(epss=0.2, cvss3=9.0))["priority_level"]), ("urgent", "P1"))
        self.assertEqual((lv(rec(epss=0.2, cvss3=8.9))["grade"], lv(rec(epss=0.2, cvss3=8.9))["priority_level"]), ("urgent", "P2"))
        self.assertEqual(lv(rec(epss=0.2))["priority_level"], "P2")                       # EPSS high, severity unknown
        self.assertEqual((lv(rec(epss=0.05, cvss3=9.8))["grade"], lv(rec(epss=0.05, cvss3=9.8))["priority_level"]), ("advisory", "P3"))
        self.assertEqual((lv(rec(epss=0.05, cvss3=5.0))["grade"], lv(rec(epss=0.05, cvss3=5.0))["priority_level"]), ("advisory", "P4"))

    def test_unknown_epss_is_p4_whatever_the_severity(self):
        for r in (rec(cvss3=10.0), rec(vendor=9.8), rec(severity_label="critical"), rec(cvss3=8.9), rec()):
            g = G.grade_match(m(), r, self.g, [], DAY)
            self.assertEqual((g["grade"], g["priority_level"]), ("advisory", "P4"))
            self.assertTrue(g["reason"].startswith("no-score"))
        self.assertIn("cvss_v3 10.0", G.grade_match(m(), rec(cvss3=10.0), self.g, [], DAY)["reason"])            # shown, so a person can promote
        self.assertIn("label critical", G.grade_match(m(), rec(severity_label="critical"), self.g, [], DAY)["reason"])

    def test_due_days_by_level(self):
        from kb.security import orders as O
        d = date(2026, 11, 10)
        self.assertEqual(O.due_for(self.vault, "demo", rec(kev=True), d, "P0"), "2026-11-12")
        self.assertEqual(O.due_for(self.vault, "demo", rec(), d, "P1"), "2026-11-15")
        self.assertEqual(O.due_for(self.vault, "demo", rec(), d, "P2"), "2026-11-20")
        self.assertEqual(O.due_for(self.vault, "demo", rec(), d, None), "2026-11-24")     # a promoted advisory keeps 14 days

    def test_legacy_cvss_threshold_is_reported_and_not_used(self):
        p = G.grading_path(self.vault, "demo")
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(yaml.safe_dump({"version": "0.1", "default": {"threshold": 8.0}, "environments": {"prod": {"threshold": 7.0}}}), encoding="utf-8")
        doc = G.load_grading(self.vault, "demo")
        self.assertEqual(G.legacy_thresholds(doc), [("default", 8.0), ("environments.prod", 7.0)])
        self.assertEqual(G.threshold_for(doc, "prod"), (0.1, "default"))
        self.assertEqual(G.grade_match(m("demo/prod/x"), rec(cvss3=9.9, epss=0.01), doc, [], DAY)["grade"], "advisory")

    def test_run_reports_unused_settings_and_names_listed_from_the_store(self):
        class FakeStore:
            def matches_on(self, d): return [m(vuln="USN-1")]
            def record(self, rid): return rec(kev=True, vuln_id="USN-1", aliases=["CVE-7", "CVE-8"])
            def kev_set(self): return {"CVE-8"}
            def replace_matches(self, d, graded): self.saved = graded
        p = G.grading_path(self.vault, "demo")
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(yaml.safe_dump({"default": {"threshold": 8.0}}), encoding="utf-8")
        s = FakeStore()
        res = G.run(self.vault, date(2026, 11, 3), s)
        self.assertEqual(res["counts"]["urgent"], 1)
        self.assertEqual(s.saved[0]["kev_listed"], ["CVE-8"])
        self.assertEqual(res["unused_settings"], [{"project": "demo", "scope": "default", "value": 8.0}])


if __name__ == "__main__":
    unittest.main()
