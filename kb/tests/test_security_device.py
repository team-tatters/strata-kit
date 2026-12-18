"""Security core, quilt order 2026.12.09-01 task-16: the device is part of a target's name. Nine Macs of one environment,
all macOS at different versions, are nine targets — project/environment/device/name — through matching, grading, the
note (one line per device, each with its own version) and urgent orders (one per device). An inventory without device
names keeps project/environment/name. Records written before devices were told apart still apply: a manual link, an
accepted risk, a first-seen pair and an open order named project/environment/name reach every device of the
environment, and closing such an order closes the devices' pairs. Nothing in the old records is rewritten."""
import shutil
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

import yaml

KIT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KIT))
FX = KIT / "kb" / "tests" / "fixtures" / "security" / "devices"

from kb.security import close as CL, grade as G, match as M, note as N, orders as O  # noqa: E402
from kb.security.collect import inventory_items, legacy_ref, target_ref_of  # noqa: E402
from kb.security.sources import record  # noqa: E402
from kb.security.store import Store  # noqa: E402

D0, D1 = "2026-12-10", "2026-12-18"
MACS = {"mac-a": "26.5", "mac-b": "26.5.1", "mac-c": "26.5.2", "mac-d": "26.6.2", "mac-e": "26.6.2",
        "mac-f": "15.8.2", "mac-g": "15.6.1", "mac-h": "27.0.1", "mac-i": "27.2"}
RECORDS = [
    record("apple:macOS-Tahoe-26.7.2", "release", "os-vendor", "apple-security-releases", version="26.7.2", published="2026-12-15",
           title="macOS Tahoe 26.7.2", affected=[{"kind": "product", "identifier": "macOS Tahoe"}]),
    record("apple:macOS-Sequoia-15.8.3", "release", "os-vendor", "apple-security-releases", version="15.8.3", published="2026-12-15",
           title="macOS Sequoia 15.8.3", affected=[{"kind": "product", "identifier": "macOS Sequoia"}]),
    record("apple:macOS-Golden-Gate-27.2", "release", "os-vendor", "apple-security-releases", version="27.2", published="2026-12-15",
           title="macOS Golden Gate 27.2", affected=[{"kind": "product", "identifier": "macOS Golden Gate"}]),
    record("github-advisories:GHSA-ts", "vuln", "ecosystem", "github-advisories", vuln_id="GHSA-ts", title="Tailscale client flaw",
           source_url="https://github.com/tailscale/tailscale/security/advisories/GHSA-ts", kev=True,
           scores={"cvss_v3": 8.1, "cvss_v4": None, "cna": None, "vendor": None},
           affected=[{"kind": "repo", "identifier": "tailscale/tailscale", "range_text": "< 1.90.0", "fixed": "v1.90.0"}]),
]
LEGACY_TS = "infra/desktop/Tailscale"


class DeviceTargetTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.vault = Path(self.tmp.name)
        for project, env, name in (("infra", "desktop", "nine-macs.yaml"), ("lab", "kiosk", "old-shape.yaml")):
            d = self.vault / "projects" / project / "security" / "inventory"
            d.mkdir(parents=True)
            shutil.copy(FX / name, d / f"{env}.yaml")
        (self.vault / "security").mkdir()
        # the manual link is written the old way, without a device — it must still give the devices' Tailscale its eyes
        (self.vault / "security" / "sources.yaml").write_text(yaml.safe_dump(
            {"sources": [], "manual_links": [{"target_ref": LEGACY_TS, "notice": "github-advisories:tailscale/tailscale"}]}), encoding="utf-8")
        self.store = Store(self.vault / ".kb" / "security.sqlite")
        self.store.upsert_records(RECORDS, collected_at=D1 + "T08:00:00")

    def tearDown(self):
        self.store.close()
        self.tmp.cleanup()

    def run_day(self, day=D1):
        res = M.run(self.vault, date.fromisoformat(day), self.store)
        graded = G.run(self.vault, date.fromisoformat(day), self.store)
        self.store.save_run(day, day + "T08:30:00", day + "T08:31:00", {"general-db": "ok", "ecosystem": "ok", "os-vendor": "ok", "trend": "ok"}, {}, None)
        return res, graded

    def note(self, res, day=D1):
        return N.write(self.vault, day, self.store, res["blind_targets"]).read_text(encoding="utf-8")

    def test_reference_shape_and_legacy(self):
        self.assertEqual(target_ref_of("infra", "desktop", "macOS", "mac-a"), "infra/desktop/mac-a/macOS")
        self.assertEqual(target_ref_of("infra", "desktop", "macOS"), "infra/desktop/macOS")
        self.assertEqual(legacy_ref("infra/desktop/mac-a/macOS", "mac-a"), "infra/desktop/macOS")
        self.assertIsNone(legacy_ref("infra/desktop/macOS", None))
        self.assertIsNone(legacy_ref("quilt/repo/golang.org/x/crypto", None))      # a name with slashes is not a device

    def test_nine_macs_are_nine_targets_and_the_old_shape_keeps_its_name(self):
        items = inventory_items(self.vault)
        macs = {i["target_ref"]: i for i in items if i["kind"] == "os" and i["project"] == "infra"}
        self.assertEqual(set(macs), {f"infra/desktop/{d}/macOS" for d in MACS})
        self.assertTrue(all(i["legacy_target_ref"] == "infra/desktop/macOS" for i in macs.values()))
        self.assertEqual({i["device"]: i["version"].split(" ")[0] for i in macs.values()}, MACS)
        old = [i for i in items if i["project"] == "lab"]
        self.assertEqual([i["target_ref"] for i in old], ["lab/kiosk/macOS"])
        self.assertNotIn("legacy_target_ref", old[0])
        self.assertNotIn("device", old[0])

    def test_matches_grading_and_note_keep_one_row_per_device(self):
        res, graded = self.run_day()
        mac = {m["target_ref"]: m for m in res["matches"] if m["matched_by"] == "version-line"}
        self.assertEqual(len(mac), 10)                                    # nine devices + the old-shape kiosk
        for dev, ver in MACS.items():
            m = mac[f"infra/desktop/{dev}/macOS"]
            self.assertEqual((m["detail"]["device"], m["detail"]["target_version"].split(" ")[0]), (dev, ver))
            self.assertNotIn("target_versions", m["detail"])             # nothing merged: each row has one version
        self.assertFalse(mac["infra/desktop/mac-i/macOS"]["version_in_range"])   # 27.2 is the newest of its line
        self.assertTrue(mac["infra/desktop/mac-h/macOS"]["version_in_range"])
        self.assertEqual(mac["infra/desktop/mac-f/macOS"]["detail"]["latest"], "15.8.3")
        self.assertNotIn("device", mac["lab/kiosk/macOS"]["detail"])
        # the old manual link (no device) reached each device's Tailscale; only the vulnerable versions are in range
        ts = {m["detail"]["device"]: m for m in res["matches"] if m["vuln_id"] == "GHSA-ts"}
        self.assertEqual({d: m["version_in_range"] for d, m in ts.items()}, {"mac-a": True, "mac-b": False, "mac-c": True})
        urgent = sorted(g["target_ref"] for g in graded["matches"] if g["grade"] == "urgent")
        self.assertEqual(urgent, ["infra/desktop/mac-a/Tailscale", "infra/desktop/mac-c/Tailscale"])
        text = self.note(res)
        for dev, ver in MACS.items():
            if dev != "mac-i":
                self.assertIn(f"infra/desktop/{dev}/macOS@{ver} (", text)
        self.assertIn("lab/kiosk/macOS@26.5 ·", text)
        self.assertIn("**긴급** · infra/desktop/mac-a/Tailscale@1.88.1 · GHSA-ts", text)
        self.assertIn("**긴급** · infra/desktop/mac-c/Tailscale@1.86.0 · GHSA-ts", text)
        self.assertNotIn("대상 2개", text)                               # devices are not folded into one line

    def test_urgent_orders_are_made_per_device(self):
        self.run_day()
        made = O.create_orders(self.vault, date.fromisoformat(D1), self.store)
        docs = [yaml.safe_load(p.read_text(encoding="utf-8").split("\n", 1)[1])["order"] for p in made]
        self.assertEqual(sorted(d["host"] for d in docs), ["infra/desktop/mac-a", "infra/desktop/mac-c"])
        self.assertEqual(sorted(t["target_ref"] for d in docs for t in d["targets"]), ["infra/desktop/mac-a/Tailscale", "infra/desktop/mac-c/Tailscale"])
        self.assertEqual(O.create_orders(self.vault, date.fromisoformat(D1), self.store), [])    # same day again: no second order

    def test_records_from_before_devices_still_apply(self):
        # an old first-seen pair and an open order, both keyed without the device, as an earlier run left them
        self.store.touch_first_seen(LEGACY_TS, "GHSA-ts", D0)
        old = O.write_order(self.vault / "projects" / "infra" / "tasks" / "2026.12.10" / "01-sec-ghsa-ts",
                            {"order": {"kind": "security-patch", "status": "open", "host": "infra/desktop", "vuln_id": "GHSA-ts",
                                       "targets": [{"target_ref": LEGACY_TS, "version": "1.88.1"}], "history": [], "last_seen": D0}})
        res, _ = self.run_day()
        self.assertEqual(O.create_orders(self.vault, date.fromisoformat(D1), self.store), [])   # the old open order covers the devices
        self.assertEqual(yaml.safe_load(old.read_text(encoding="utf-8").split("\n", 1)[1])["order"]["last_seen"], D1)
        fs = self.store.first_seen_all()
        for dev in ("mac-a", "mac-c"):
            e = fs[f"infra/desktop/{dev}/Tailscale|GHSA-ts"]
            self.assertEqual((e["first_seen"], e["legacy_ref"]), (D0, LEGACY_TS))
            self.assertEqual(e["order_ref"], str(old.relative_to(self.vault)))
        self.assertEqual(fs[f"{LEGACY_TS}|GHSA-ts"]["first_seen"], D0)            # the old pair is left as it was
        text = self.note(res)
        self.assertIn(f"infra/desktop/mac-a/Tailscale@1.88.1 · GHSA-ts · KEV · cvss_v3 8.1 · 처음 {D0}", text)
        # closing the old order (its target named without a device) closes the devices' pairs
        CL.close_order(self.vault, str(old.relative_to(self.vault)), "tester", "patched", self.store, date.fromisoformat(D1))
        fs = self.store.first_seen_all()
        self.assertTrue(all(fs[f"infra/desktop/{d}/Tailscale|GHSA-ts"]["closed"] == D1 for d in ("mac-a", "mac-c")))

    def test_risk_accepted_without_a_device_covers_every_device(self):
        CL.accept(self.vault, "infra", LEGACY_TS, "GHSA-ts", "망 안에서만 씀", "2027-01-31", "tester")
        CL.accept(self.vault, "infra", "infra/desktop/mac-h/macOS", "apple:macOS-Golden-Gate-27.2", "다음 주 올림", "2027-01-31", "tester")
        _, graded = self.run_day()
        by = {g["target_ref"]: g for g in graded["matches"]}
        for dev in ("mac-a", "mac-c"):
            self.assertEqual(by[f"infra/desktop/{dev}/Tailscale"]["reason"], "accepted-risk until 2027-01-31")
        self.assertEqual(by["infra/desktop/mac-h/macOS"]["grade"], "filtered")            # a device's own risk covers that device
        self.assertEqual(by["infra/desktop/mac-a/macOS"]["grade"], "advisory")            # and no other


if __name__ == "__main__":
    unittest.main()
