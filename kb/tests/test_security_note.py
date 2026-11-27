"""Security core, order 2026.11.03-02 task-04 (spec AC5·AC8·AC9): the note has the date and four sections; a pair seen on
two consecutive days appears on day two only under open items with its first day; a failed layer is named at the top;
every line carries the source → record → match link set; a closed pair appears once under closed items; blind targets
are listed; a missed day gets the one-line note; more than forty lines fold the advisories."""
import sys
import tempfile
import unittest
from pathlib import Path

KIT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KIT))

from kb.security import note as N  # noqa: E402
from kb.security.sources import record  # noqa: E402
from kb.security.store import Store  # noqa: E402

D1, D2, D3 = "2026-11-03", "2026-11-04", "2026-11-05"


def m(day, target, vuln, rid, grade="urgent", reason="epss 0.5 ≥ 0.1 (default) · cvss_v3 9.8", in_range=True):
    return {"id": f"{day}:{target}|{vuln}", "target_ref": target, "record_id": rid, "vuln_id": vuln, "matched_by": "identifier",
            "version_in_range": in_range, "grade": grade, "reason": reason, "sort_key": [0, 0.1, 9.8, 0], "detail": {"target_version": "1.0"}}


class LineTest(unittest.TestCase):
    def test_line_lists_the_versions_at_risk(self):
        x = m(D1, "demo/repo/next", "CVE-1", "nvd:CVE-1")
        x["detail"] = {"target_version": "15.2.4", "target_versions": {"15.2.4": True, "15.2.6": True, "15.5.28": False}}
        self.assertIn("demo/repo/next@15.2.4, 15.2.6 ·", N._line(x, {}, D1))
        x["detail"] = {"target_version": "1.0"}
        self.assertIn("demo/repo/next@1.0 ·", N._line(x, {}, D1))


class NoteTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.vault = Path(self.tmp.name)
        (self.vault / "security").mkdir()
        self.store = Store(self.vault / ".kb" / "security.sqlite")
        self.store.upsert_records([
            record("nvd:CVE-1", "vuln", "general-db", "nvd", vuln_id="CVE-1", title="thing one", source_url="https://nvd/CVE-1", scores={"cvss_v3": 9.8, "cvss_v4": None, "cna": None, "vendor": None}, epss=0.1),
            record("osv:X", "vuln", "ecosystem", "osv", vuln_id="CVE-2", title="thing two", source_url="https://osv/X", scores={"cvss_v3": None, "cvss_v4": None, "cna": None, "vendor": None}),
        ], collected_at=D1 + "T08:00:00")

    def tearDown(self):
        self.store.close()
        self.tmp.cleanup()

    def day(self, day, matches, layers=None, blind=None):
        for x in matches:
            if x["version_in_range"] is not False and x["grade"] != "filtered":
                self.store.touch_first_seen(x["target_ref"], x["vuln_id"], day)
        self.store.replace_matches(day, matches)
        self.store.save_run(day, day + "T08:30:00", day + "T08:31:00", layers or {"general-db": "ok", "ecosystem": "ok", "os-vendor": "ok", "trend": "ok"}, {}, None)
        # through write, as the daily job does: writing the note records which closed pairs it showed
        return N.write(self.vault, day, self.store, blind or []).read_text(encoding="utf-8")

    def test_two_consecutive_days_sections_links_and_failed_layer(self):
        t1 = self.day(D1, [m(D1, "demo/dev/lib", "CVE-1", "nvd:CVE-1"), m(D1, "demo/dev/lib2", "CVE-2", "osv:X", "advisory", "no-score")],
                      blind=[{"target_ref": "demo/dev/redis", "kind": "image", "version": "7", "reason": "식별자도 수동 연결도 없음"}])
        for sec in ("## 새 항목", "## 미조치", "## 닫힌 항목", "## 눈이 없는 대상"):
            self.assertIn(sec, t1)
        self.assertIn("date: '2026-11-03'", t1.replace('"', "'"))
        new = t1.split("## 새 항목")[1].split("## 미조치")[0]
        self.assertIn("demo/dev/lib@1.0 · CVE-1", new)
        self.assertIn("[원문](https://nvd/CVE-1)", new)
        self.assertIn(f"[레코드](../matches/{D1}.yaml#records.nvd:CVE-1)", new)
        self.assertIn(f"[대조](../matches/{D1}.yaml#{D1}:demo/dev/lib|CVE-1)", new)
        self.assertIn("점수 없는 항목 1", t1)
        self.assertNotIn("demo/dev/lib2", new)                # no-score goes to the folded list, not to new items
        self.assertIn("demo/dev/redis", t1.split("## 눈이 없는 대상")[1])
        t2 = self.day(D2, [m(D2, "demo/dev/lib", "CVE-1", "nvd:CVE-1")], layers={"general-db": "ok", "ecosystem": "failed", "os-vendor": "ok", "trend": "ok"})
        new2 = t2.split("## 새 항목")[1].split("## 미조치")[0]
        open2 = t2.split("## 미조치")[1].split("## 닫힌 항목")[0]
        self.assertIn("없음.", new2)
        self.assertNotIn("CVE-1", new2)
        self.assertIn("CVE-1", open2)
        self.assertIn(f"처음 {D1}", open2)
        self.assertIn("오늘 보지 못한 층: ecosystem", t2)
        self.assertIn("layers_failed:\n- ecosystem", t2)

    def test_closed_item_shows_once_then_disappears(self):
        self.day(D1, [m(D1, "demo/dev/lib", "CVE-1", "nvd:CVE-1")])
        self.store.set_closed("demo/dev/lib", "CVE-1", D2, "projects/infra/tasks/x/_order.yaml")
        t2 = self.day(D2, [m(D2, "demo/dev/lib", "CVE-1", "nvd:CVE-1")])
        closed = t2.split("## 닫힌 항목")[1].split("## 눈이 없는 대상")[0]
        self.assertIn("CVE-1", closed)
        self.assertIn("[오더](projects/infra/tasks/x/_order.yaml)", closed)
        self.assertNotIn("CVE-1", t2.split("## 미조치")[1].split("## 닫힌 항목")[0])
        t3 = self.day(D3, [])
        self.assertNotIn("CVE-1", t3.split("# 보안 노트")[1].split("<details>")[0])

    def test_pair_closed_after_the_days_note_shows_in_the_next_note_once(self):
        # 2026-11-14: three orders were closed in the afternoon, after that day's 08:30 note, and no note ever showed them
        self.day(D1, [m(D1, "demo/dev/lib", "CVE-1", "nvd:CVE-1")])
        self.store.set_closed("demo/dev/lib", "CVE-1", D1, "projects/infra/tasks/x/_order.yaml")
        t2 = self.day(D2, [])
        self.assertIn("CVE-1", t2.split("## 닫힌 항목")[1].split("## 눈이 없는 대상")[0])
        self.assertIn(f"닫힘 {D1}", t2)
        again = self.day(D2, [])                                 # the same day's note written again shows it again
        self.assertIn("CVE-1", again.split("## 닫힌 항목")[1].split("## 눈이 없는 대상")[0])
        t3 = self.day(D3, [])
        self.assertIn("없음.", t3.split("## 닫힌 항목")[1].split("## 눈이 없는 대상")[0])

    def test_store_made_before_closed_noted_gets_the_column(self):
        path = self.vault / ".kb" / "old.sqlite"
        import sqlite3
        db = sqlite3.connect(str(path))
        db.execute("CREATE TABLE first_seen (pair TEXT PRIMARY KEY, target_ref TEXT NOT NULL, vuln_id TEXT NOT NULL, "
                   "first_seen TEXT NOT NULL, last_seen TEXT NOT NULL, closed TEXT, order_ref TEXT)")
        db.execute("INSERT INTO first_seen VALUES ('a|CVE-9','a','CVE-9','2026-11-01','2026-11-02','2026-11-02',NULL)")
        db.commit()
        db.close()
        old = Store(path)
        try:
            row = old.first_seen_all()["a|CVE-9"]
            self.assertIsNone(row["closed_noted"])                # shows once in the next note
            self.assertEqual([row], N.closed_to_show(old.first_seen_all(), "2026-11-05"))
        finally:
            old.close()

    def test_store_round_trips_version_in_range_as_bool(self):
        self.store.replace_matches(D1, [m(D1, "demo/dev/a", "CVE-1", "nvd:CVE-1", in_range=False), m(D1, "demo/dev/b", "CVE-1", "nvd:CVE-1", in_range=None)])
        got = {x["target_ref"]: x["version_in_range"] for x in self.store.matches_on(D1)}
        self.assertIs(got["demo/dev/a"], False)
        self.assertIsNone(got["demo/dev/b"])

    def test_gap_note_and_folding(self):
        p = N.write_gap(self.vault, D3, "실행 기록 없음")
        self.assertIn("오늘은 보지 못했다", p.read_text(encoding="utf-8"))
        many = [m(D1, f"demo/dev/pkg{i}", f"CVE-{100 + i}", "osv:X", "advisory", "epss 0.01 < 0.1 (default) · cvss_v3 5") for i in range(50)]
        many.append(m(D1, "demo/dev/lib", "CVE-1", "nvd:CVE-1"))
        t = self.day(D1, many)
        new = t.split("## 새 항목")[1].split("## 미조치")[0]
        self.assertIn("접었다", new)
        self.assertIn("**긴급** · demo/dev/lib", new)
        self.assertLess(new.count("\n- "), 5)

    def test_package_matches_sharing_a_notice_are_grouped(self):
        self.store.upsert_records([record("ubuntu-usn:USN-1", "vuln", "os-vendor", "ubuntu-usn", vuln_id="USN-1", title="OpenSSH vulnerabilities", source_url="https://usn/1",
                                          scores={"cvss_v3": 9.1, "cvss_v4": None, "cna": None, "vendor": None})], collected_at=D1 + "T08:00:00")
        t = self.day(D1, [m(D1, f"infra/gpu-server/{n}", "USN-1", "ubuntu-usn:USN-1") for n in ("openssh-server", "openssh-client", "ssh")])
        new = t.split("## 새 항목")[1].split("## 미조치")[0]
        self.assertEqual(new.count("\n- "), 1)
        self.assertIn("대상 3개", new)
        self.assertIn("infra/gpu-server", new)


class DirectFirstTest(unittest.TestCase):
    """Order 2026.11.11-01 task-05: among lines of one grade and priority level the direct dependencies come first, then
    the transitive ones, then the ones nobody could tell; a line without a depth keeps its place; nothing crosses a
    grade or a level; a transitive line names the direct dependencies to raise first."""

    ADV = "epss 0.01 < 0.1 (default) · cvss_v3 5"
    setUp, tearDown = NoteTest.setUp, NoteTest.tearDown           # the same temporary vault and two records

    def dm(self, name, grade="urgent", level="P2", depth=None, via=None, vuln=None, reason=None):
        x = m(D1, f"demo/repo/{name}", vuln or f"CVE-{name}", "nvd:CVE-1", grade, reason or (self.ADV if grade == "advisory" else "epss 0.5 ≥ 0.1 (default) · cvss_v3 9.8"))
        x["priority_level"] = level                       # the store drops it; the day's match record keeps it
        if depth:
            x["detail"]["depth"] = depth
        if via:
            x["detail"]["via"] = via
        return x

    def note(self, matches, record=True):
        for x in matches:
            self.store.touch_first_seen(x["target_ref"], x["vuln_id"], D1)
        self.store.replace_matches(D1, matches)
        if record:
            from kb.security import match as M
            M.write_matches(self.vault, {"day": D1, "counts": {}, "matches": matches, "blind_targets": []}, self.store, graded=matches)
        return N.build(self.vault, D1, self.store, [])

    def names(self, text):
        new = text.split("## 새 항목")[1].split("## 미조치")[0]
        return [l.split("demo/repo/")[1].split("@")[0] for l in new.splitlines() if l.startswith("- ")]

    STORED = [("kev-t", "urgent", "P0", "transitive"), ("t", "urgent", "P2", "transitive"), ("plain", "urgent", "P2", None),
              ("u", "urgent", "P2", "unknown"), ("d", "urgent", "P2", "direct"), ("t2", "urgent", "P2", "transitive"),
              ("adv-t", "advisory", "P4", "transitive"), ("adv-d", "advisory", "P4", "direct")]

    def test_direct_first_inside_one_grade_and_level_only(self):
        t = self.note([self.dm(n, g, lv, dp, ["next"] if dp == "transitive" else None) for n, g, lv, dp in self.STORED])
        #                       P0 stays ahead | P2: direct, (the line without depth where it was), transitive in their order, unknown | advisory after urgent
        self.assertEqual(self.names(t), ["kev-t", "d", "plain", "t", "t2", "u", "adv-d", "adv-t"])
        self.assertIn("긴급 6 · 전체 8", t)                                                       # counts are what they were
        self.assertIn("urgent: 6", t)

    def test_without_the_days_match_record_peers_are_the_grade(self):
        t = self.note([self.dm(n, g, lv, dp) for n, g, lv, dp in self.STORED], record=False)
        self.assertEqual(self.names(t), ["d", "kev-t", "plain", "t", "t2", "u", "adv-d", "adv-t"])

    def test_lines_without_depth_are_the_note_they_were(self):
        ms = [self.dm(n, g, lv, None) for n, g, lv, _ in self.STORED]
        t = self.note(ms)
        self.assertEqual(self.names(t), [n for n, *_ in self.STORED])
        self.assertNotIn("간접 의존", t)
        keep = N._direct_first
        N._direct_first = lambda entries: [e[0] for e in entries]                               # the rule taken out
        try:
            self.assertEqual(N.build(self.vault, D1, self.store, []), t)
        finally:
            N._direct_first = keep

    def test_transitive_line_names_what_to_raise_first(self):
        many = [f"direct-{n}" for n in range(8)]
        t = self.note([self.dm("d", depth="direct"), self.dm("t", depth="transitive", via=["next", "react-dom"]), self.dm("wide", depth="transitive", via=many),
                       self.dm("u", depth="unknown")])
        line = {l.split("demo/repo/")[1].split("@")[0]: l for l in t.splitlines() if l.startswith("- **")}
        self.assertIn(" · 간접 의존 — 끌어온 직접 의존: next, react-dom. 먼저 그것을 올리고, 고친 판이 없으면 이 항목을 직접 고정한다 · [원문]", line["t"])
        self.assertIn("끌어온 직접 의존: direct-0, direct-1, direct-2, direct-3, direct-4 외 3. 먼저", line["wide"])
        self.assertNotIn("direct-5", line["wide"])
        self.assertNotIn("간접 의존", line["d"])
        self.assertNotIn("간접 의존", line["u"])
        import yaml
        from kb.security import match as M
        kept = {x["target_ref"]: x for x in yaml.safe_load(M.matches_path(self.vault, D1).read_text(encoding="utf-8"))["matches"]}
        self.assertEqual(kept["demo/repo/wide"]["detail"]["via"], many)                          # the record keeps all eight

    def test_notice_shared_by_several_targets_takes_the_best_depth(self):
        shared = [self.dm("a", depth="transitive", via=["next"], vuln="CVE-S"), self.dm("b", depth="transitive", via=["vite", "next"], vuln="CVE-S")]
        mixed = [self.dm("c", depth="transitive", via=["next"], vuln="CVE-M"), self.dm("e", depth="direct", vuln="CVE-M")]
        t = self.note(shared + mixed)
        new = [l for l in t.split("## 새 항목")[1].split("## 미조치")[0].splitlines() if l.startswith("- ")]
        self.assertEqual(len(new), 2)
        self.assertIn("CVE-M", new[0])                                                           # one direct target makes it a direct line
        self.assertNotIn("간접 의존", new[0])
        self.assertIn("대상 2개(a, b) · CVE-S", new[1])
        self.assertIn("끌어온 직접 의존: next, vite. 먼저", new[1])


if __name__ == "__main__":
    unittest.main()
