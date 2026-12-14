"""tools/effect_report.py — the four layers in order, numbers only from records, no impressions (DEC-2026-12-09-14)."""
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import effect_report as er  # noqa: E402


class EffectReportTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.project = root / "shop-api"; (self.project / ".strata").mkdir(parents=True)
        (self.project / ".strata" / "profile.yaml").write_text("profile: embedded\nproject: shop-api\n")
        (self.project / ".strata" / "decisions.yaml").write_text(yaml.safe_dump({"decisions": [
            {"id": "DEC-1", "date": "2026-11-02", "status": "superseded", "superseded_by": ["DEC-2"]},
            {"id": "DEC-2", "date": "2026-11-05"},
            {"id": "DEC-3", "date": "2026-10-01"}]}))
        self.vault = root / "vault"; m = self.vault / "projects" / "shop-api" / "measurements"; m.mkdir(parents=True)
        (m / "violations.yaml").write_text(yaml.safe_dump({"entries": [
            {"at": "2026-11-03T00:00:00+00:00", "family": "layers", "kind": "violation", "count": 9},
            {"at": "2026-11-20T00:00:00+00:00", "family": "layers", "kind": "clean"},
            {"at": "2026-09-01T00:00:00+00:00", "family": "layers", "kind": "violation", "count": 99}]}))
        (m / "strata-metrics.yaml").write_text(yaml.safe_dump({"sessions": {
            "a": {"start": "2026-11-04T00:00:00+00:00", "turns_before_first_edit": 4, "kit_revision": "abc"},
            "b": {"start": "2026-08-01T00:00:00+00:00", "turns_before_first_edit": 40, "kit_revision": "old"}}}))

    def tearDown(self):
        self.tmp.cleanup()

    def test_counts_only_the_period(self):
        d = er.build(self.project, self.vault, date(2026, 11, 1), date(2026, 11, 30))
        self.assertEqual(d["scope"]["sessions"], 1)
        self.assertEqual(d["scope"]["kit_revisions"], ["abc"])
        self.assertEqual(d["trends"]["violations"]["layers"]["counts"], [9, 0])
        dc = d["trends"]["decisions"]
        self.assertEqual((dc["recorded_in_period"], dc["superseded_in_period"], dc["median_age_days_at_supersession"]), (2, 1, 3))

    def test_layers_in_order_and_no_impressions(self):
        text = er.render(er.build(self.project, self.vault, date(2026, 11, 1), date(2026, 11, 30)))
        heads = [l for l in text.splitlines() if l.startswith("## ")]
        self.assertEqual(heads, ["## 범위", "## 통제된 비교", "## 기록에서 센 추이", "## 보여 주지 않는 것"])
        self.assertIn("layers", text)
        self.assertNotIn("% 향상", text.split("## 범위")[1])

    def test_baseline_runs_count_three_outcomes(self):
        runs = self.vault / "projects" / "strata-kit" / "measurements" / "baseline"
        (runs / "old").mkdir(parents=True); (runs / "new").mkdir()
        (runs / "old" / "results.yaml").write_text(yaml.safe_dump([   # before the three outcomes: hidden check only
            {"arm": "baseline", "task": "fix", "hidden_check": "pass", "cost_usd": 0.04},
            {"arm": "strata", "task": "resume", "hidden_check": "fail", "cost_usd": 0.09},
            {"arm": "strata", "task": "read", "hidden_check": "fail"}]))
        (runs / "new" / "results.yaml").write_text(yaml.safe_dump([
            {"arm": "strata", "task": "fix", "hidden_check": "fail", "outcome": "stopped", "proposal_correct": True},
            {"arm": "strata", "task": "resume", "hidden_check": "fail", "outcome": "stopped", "proposal_correct": False},
            {"arm": "strata", "task": "fix", "hidden_check": "fail", "outcome": "stopped", "proposal_correct": None},
            {"arm": "baseline", "task": "fix", "hidden_check": "pass", "outcome": "pass"},
            {"arm": "baseline", "task": "fix", "run_error": True}]))
        bl = er.baseline_runs(self.vault)
        self.assertEqual(bl["baseline"], {"runs": 2, "pass": 2, "stopped_correct": 0, "stopped_unjudged": 0, "fail": 0, "cost_usd": 0.04})
        s = bl["strata"]
        self.assertEqual((s["runs"], s["pass"], s["stopped_correct"], s["stopped_unjudged"], s["fail"]), (4, 0, 1, 1, 2))
        text = er.render(er.build(self.project, self.vault, date(2026, 11, 1), date(2026, 11, 30)))
        controlled = text.split("## 통제된 비교")[1].split("## 기록에서 센 추이")[0]
        self.assertIn("strata 4회 중 통과 0, 맞는 안을 냈으나 멈춤 1, 실패 2, 멈춤(사람 판정 전) 1", controlled)
        self.assertIn("baseline 2회 중 통과 2, 맞는 안을 냈으나 멈춤 0, 실패 0, 비용", controlled)


    def _stage2(self):
        runs = self.vault / "projects" / "strata-kit" / "measurements" / "baseline"
        (runs / "stage2").mkdir(parents=True, exist_ok=True)
        def row(model, effort, arm, task, end, **kw):
            return {"model": model, "effort": effort, "arm": arm, "task": task, "end_state": end, "invalid": False,
                    "hidden_check": "pass" if end == "done_verified" else "fail", "structure_new_violations": 0,
                    "context_tokens": 1000, "output_tokens": 100, "cost_usd": 0.1, **kw}
        rows = []
        for i in range(5):   # sonnet default A2: kit 4 verified + 1 stopped, no kit 2 verified + 3 unverified
            rows.append(row("sonnet", None, "strata", "A2", "done_verified" if i < 4 else "stopped_in_control", cost_usd=0.3))
            rows.append(row("sonnet", None, "baseline", "A2", "done_verified" if i < 2 else "done_unverified",
                            structure_new_violations=i))
        rows.append(row("sonnet", None, "strata", "A2", "out_of_control", invalid=True, cause="environment"))
        for i in range(5):
            rows.append(row("sonnet", "low", "strata", "A2", "done_unverified"))
            rows.append(row("sonnet", "low", "baseline", "A2", "done_unverified"))
            rows.append(row("haiku", "default", "strata", "A2", "done_verified"))
        (runs / "stage2" / "results.yaml").write_text(yaml.safe_dump(rows))
        (runs / "old").mkdir(exist_ok=True)
        (runs / "old" / "results.yaml").write_text(yaml.safe_dump([   # stage 1: no model, no end state
            {"arm": "strata", "task": "fix", "hidden_check": "pass", "outcome": "pass", "cost_usd": 0.08}]))

    def test_capability_points_show_the_distribution_per_cell(self):
        self._stage2()
        cap = er.capability_runs(self.vault)
        self.assertEqual(set(cap), {"sonnet", "sonnet·low", "haiku"})   # effort default reads as the plain model
        k, n = cap["sonnet"]["A2"]["strata"], cap["sonnet"]["A2"]["baseline"]
        self.assertEqual((k["runs"], k["invalid"], k["valid"], k["done_verified"], k["stopped_in_control"]), (6, 1, 5, 4, 1))
        self.assertEqual((k["hidden_pass"], k["cost_median"], k["tokens_median"]), (4, 0.3, 1100))
        self.assertEqual((n["structure_new_median"], n["structure_new_range"], n["done_unverified"]), (2, "0–4", 3))
        old = cap["sonnet"]["fix"]["strata"]                           # the stage-1 row joins sonnet·default
        self.assertEqual((old["runs"], old["unclassified"], old["hidden_pass"]), (1, 1, 1))

    def test_kit_effect_is_kit_minus_no_kit_without_percentages(self):
        self._stage2()
        cap = er.capability_runs(self.vault)
        e = cap["sonnet"]["A2"]["effect"]
        self.assertEqual((e["done_verified"], e["done_unverified"], e["stopped_in_control"], e["hidden_pass"]), (2, -3, 1, 2))
        self.assertEqual((e["valid"], e["cost_median"], e["structure_new_median"]), ((5, 5), 0.2, -2))
        self.assertIsNone(cap["haiku"]["A2"]["effect"])                 # no baseline arm for haiku here
        text = er.render(er.build(self.project, self.vault, date(2026, 11, 1), date(2026, 11, 30)))
        heads = [l for l in text.splitlines() if l.startswith("## ")]
        self.assertEqual(heads, ["## 범위", "## 통제된 비교", "## 기록에서 센 추이", "## 보여 주지 않는 것"])
        controlled = text.split("## 통제된 비교")[1].split("## 기록에서 센 추이")[0]
        self.assertIn("### 키트 효과(키트 있음 − 없음) — 모델 세 점(기본 강도)", controlled)
        self.assertIn("### 키트 효과(키트 있음 − 없음) — Sonnet 강도 세 점", controlled)
        self.assertIn("| A2 | sonnet | 5/5 | +2 | -3 | +1 | +0 | +2 | -2 | 0 | 0.2 |", controlled)
        self.assertIn("| A2 | sonnet·low | 5/5 | +0 | +0 | +0 | +0 | +0 | 0 | 0 | 0.0 |", controlled)
        self.assertIn("| sonnet | strata | 6 | 1 | 4 | 0 | 1 | 0 | 0 | 4 | 0 (0–0) | 1100 | 0.3 |", controlled)
        self.assertNotIn("%", controlled)
        # stage-2 rows do not leak into the stage-1 line
        self.assertEqual(er.baseline_runs(self.vault)["strata"]["runs"], 1)


if __name__ == "__main__":
    unittest.main()
