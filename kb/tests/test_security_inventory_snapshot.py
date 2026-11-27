"""Security core, order 2026.11.10-02 (quilt DEC-2026-11-10-03): the registry kind `snapshot` — the inventory is built
from the file a Quilt hub writes for a read-only piece (projects/<p>/security/inventory/<env>.snapshot.json). The same
server entered by hand (compose + dpkg listing + os spec) and read from a snapshot give the same list; what the piece
could not read (containers, packages) and rpm packages without a source are blind targets, never an empty list; the
file's received_at is not a staleness signal; the daily run rebuilds snapshot inventories and says so in its record."""
import json
import os
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from datetime import date
from io import StringIO
from pathlib import Path

import yaml

KIT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KIT))
FIX = KIT / "kb" / "tests" / "fixtures" / "security" / "snapshot"

from kb.security import daily as D, inventory as I, match as M, note as N  # noqa: E402
from kb.security.generators import compose as C, snapshot as S  # noqa: E402
from kb.security.http import fixture_http  # noqa: E402
from kb.security.store import Store  # noqa: E402

SIX = ("name", "version", "environment", "kind", "source", "identifier")


def by_name(items):
    return {i["name"]: i for i in items}


def ref(items, project="infra"):
    return [{**i, "target_ref": f"{project}/{i['environment']}/{i['name']}"} for i in items]


def doc(name="dev.snapshot.json", **change):
    d = json.loads((FIX / name).read_text(encoding="utf-8"))
    d.update(change)
    return d


class SnapshotGeneratorTest(unittest.TestCase):
    def test_dpkg_snapshot_gives_os_package_and_image_items(self):
        items = S.items(doc(), "dev-server", "infra", file="dev-server.snapshot.json", internal_prefixes=["ghcr.io/acme/"],
                        manual_links={"infra/dev-server/traefik": "github-releases:traefik/traefik"})
        n = by_name(items)
        for i in items:
            for k in SIX:
                self.assertIn(k, i, i)
            self.assertEqual(i["environment"], "dev-server")
        self.assertEqual((n["ubuntu"]["kind"], n["ubuntu"]["version"], n["ubuntu"]["source"]), ("os", "24.04", "ubuntu-usn"))
        self.assertEqual(n["ubuntu"]["kernel"], "6.8.0-147-generic")
        self.assertEqual(n["curl"]["identifier"], "pkg:deb/ubuntu/curl@8.5.0-2ubuntu10.16?distro=noble")
        self.assertEqual(n["curl"]["source"], "ubuntu-usn")
        self.assertEqual((n["traefik"]["version"], n["traefik"]["source"]), ("v3.7.17", "github-releases:traefik/traefik"))
        self.assertEqual(n["api"]["source"], "internal-build")
        self.assertTrue(n["portainer"]["blind_candidate"])
        self.assertTrue(n["redis"]["version"].startswith("sha256:"))
        self.assertTrue(n["dashboard"]["floating_tag"])
        self.assertEqual(n["dashboard"]["state"], "exited")
        self.assertNotIn("busybox", n)                      # an image no container uses is not a running service
        self.assertEqual(len(items), 1 + 4 + 5)

    def test_same_list_as_the_hand_entered_input(self):
        os_spec = {"name": "ubuntu", "version": "24.04", "codename": "noble", "kernel": "6.8.0-147-generic", "installed_kernel": "6.8.0-147-generic"}
        links = {"infra/dev-server/traefik": "github-releases:traefik/traefik"}
        by_hand = C.generate([FIX / "dev.compose.yml"], "dev-server", "infra", os_spec=os_spec, manual_links=links,
                             internal_prefixes=["ghcr.io/acme/"], packages=FIX / "dev.dpkg.txt")
        from_snapshot = S.items(doc(), "dev-server", "infra", file="dev-server.snapshot.json", internal_prefixes=["ghcr.io/acme/"], manual_links=links)
        d = I.diff(by_hand, from_snapshot)
        self.assertEqual((d["added"], d["removed"], d["changed"]), ([], [], []))
        # beyond the diff: every value is the same but the ones only one side can know
        only_one_side = ("file", "installed_kernel", "state", "image_id")
        strip = lambda items: sorted(({k: v for k, v in i.items() if k not in only_one_side} for i in items), key=lambda i: (i["kind"], i["name"]))  # noqa: E731
        self.assertEqual(strip(by_hand), strip(from_snapshot))
        a, b = M.match_items(ref(by_hand), [], links, "2026-11-10"), M.match_items(ref(from_snapshot), [], links, "2026-11-10")
        self.assertEqual(a["blind_targets"], b["blind_targets"])

    def test_unreadable_containers_are_a_blind_target_not_an_empty_list(self):
        items = S.items(doc(containers_readable=False, containers_reason="docker not found", images=[], containers=[]), "dev-server", "infra")
        images = [i for i in items if i["kind"] == "image"]
        self.assertEqual(len(images), 1)
        self.assertTrue(images[0]["blind_candidate"])
        blind = M.match_items(ref(items), [], {}, "2026-11-10")["blind_targets"]
        self.assertEqual([b["target_ref"] for b in blind], ["infra/dev-server/containers"])
        self.assertIn("docker not found", blind[0]["reason"])
        # readable and none running is a different thing: no image items, nothing blind
        none = S.items(doc(images=[], containers=[]), "dev-server", "infra")
        self.assertEqual([i for i in none if i["kind"] == "image"], [])

    def test_unreadable_packages_are_a_blind_target(self):
        items = S.items(doc(package_manager="", packages_reason="no package manager found", packages=[]), "dev-server", "infra", internal_prefixes=["ghcr.io/acme/"],
                        manual_links={f"infra/dev-server/{n}": "github-releases:x/y" for n in ("traefik", "portainer", "redis", "dashboard")})
        blind = M.match_items(ref(items), [], {f"infra/dev-server/{n}": "github-releases:x/y" for n in ("traefik", "portainer", "redis", "dashboard")}, "2026-11-10")["blind_targets"]
        self.assertEqual([b["target_ref"] for b in blind], ["infra/dev-server/packages"])
        self.assertIn("no package manager found", blind[0]["reason"])

    def test_rpm_packages_are_listed_and_blind_as_one_line_and_never_asked_outside(self):
        items = S.items(doc("rocky.snapshot.json"), "rpm-server", "infra")
        n = by_name(items)
        self.assertEqual(n["openssl"]["version"], "1:3.2.2-6.el9_5.1")           # the string rpm prints, untouched
        self.assertEqual(n["openssl"]["purl"], "pkg:rpm/rocky/openssl@3.2.2-6.el9_5.1?arch=x86_64&distro=rocky-9.6&epoch=1")
        self.assertEqual(n["curl"]["purl"], "pkg:rpm/rocky/curl@7.76.1-31.el9?arch=x86_64&distro=rocky-9.6")
        pkgs = [i for i in items if i["kind"] == "package" and i["name"] != "packages"]
        self.assertEqual(len(pkgs), 3)
        # no source for rpm yet: the identifier stays none so the collector (which sends every pkg: identifier out) asks nobody
        self.assertEqual({i["identifier"] for i in pkgs}, {"none"})
        blind = M.match_items(ref(items), [], {}, "2026-11-10")["blind_targets"]
        self.assertEqual(sorted(b["target_ref"] for b in blind), ["infra/rpm-server/containers", "infra/rpm-server/packages", "infra/rpm-server/rocky"])
        reason = next(b["reason"] for b in blind if b["target_ref"].endswith("/packages"))
        self.assertIn("rpm", reason)
        self.assertIn("3", reason)

    def test_container_shown_by_image_id_takes_the_pinned_tag_or_says_untagged(self):
        """docker shows the id when the tag moved on: the image list names it (several tags, one id), or nobody does."""
        images = [{"ref": "ghcr.io/acme/api:dev-latest", "id": "sha256:" + "a" * 64}, {"ref": "ghcr.io/acme/api:dev-4123900", "id": "sha256:" + "a" * 64},
                  {"ref": "ghcr.io/acme/api:dev", "id": "sha256:" + "a" * 64}]
        containers = [{"name": "api", "image": "sha256:" + "a" * 64, "image_id": "sha256:" + "a" * 64, "state": "running"},
                      {"name": "old", "image": "sha256:" + "b" * 64, "image_id": "", "state": "running"}]
        n = by_name(S.items(doc(images=images, containers=containers), "dev-server", "infra", internal_prefixes=["ghcr.io/acme/"]))
        self.assertEqual((n["api"]["image"], n["api"]["version"], n["api"]["source"]), ("ghcr.io/acme/api", "dev-4123900", "internal-build"))
        self.assertEqual((n["old"]["image"], n["old"]["version"]), ("untagged", "sha256:" + "b" * 64))
        self.assertTrue(n["old"]["blind_candidate"])            # an image nobody can name is not known to be ours

    def test_tag_and_digest_together_the_tag_is_the_version(self):
        self.assertEqual(C.split_image("docker.io/chrislusf/seaweedfs:4.47@sha256:" + "c" * 64), ("docker.io/chrislusf/seaweedfs", "4.47", False))
        self.assertEqual(C.split_image("redis@sha256:" + "c" * 64), ("redis", "sha256:" + "c" * 64, False))
        self.assertEqual(C.split_image("localhost:5000/api@sha256:" + "c" * 64), ("localhost:5000/api", "sha256:" + "c" * 64, False))

    def test_unknown_contract_version_is_refused(self):
        with self.assertRaises(ValueError):
            S.items(doc(version=2), "dev-server", "infra")


class SnapshotCliAndDailyTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.vault = Path(self.tmp.name) / "vault"
        (self.vault / "security").mkdir(parents=True)
        self.inv = self.vault / "projects" / "infra" / "security" / "inventory"
        self.inv.mkdir(parents=True)
        shutil.copy(FIX / "dev.snapshot.json", self.inv / "dev-server.snapshot.json")
        shutil.copy(FIX / "rocky.snapshot.json", self.inv / "rpm-server.snapshot.json")
        self.registry({"project": "infra", "environment": "dev-server", "kind": "snapshot", "internal_image_prefixes": ["ghcr.io/acme/"]},
                      {"project": "infra", "environment": "rpm-server", "kind": "snapshot"})
        os.environ["STRATA_VAULT"] = str(self.vault)

    def tearDown(self):
        self.tmp.cleanup()

    def registry(self, *targets):
        (self.vault / "security" / "registry.yaml").write_text(yaml.safe_dump({"version": "0.1", "targets": list(targets)}), encoding="utf-8")

    def cli(self, *args):
        buf = StringIO()
        with redirect_stdout(buf):
            rc = I.main(["inventory", *args, "--today", "2026-11-10"])
        return rc, buf.getvalue()

    def test_cli_writes_then_checks_clean_and_a_month_old_file_raises_nothing(self):
        rc, out = self.cli("--all", "--write")
        self.assertEqual(rc, 1)                              # first write: everything is new
        rc, out = self.cli("--all")
        self.assertEqual(rc, 0, out)
        # dev.snapshot.json was received 2026-10-09, a month before "today": no warning, no problem line
        self.assertEqual(out.splitlines(), ["infra/dev-server: 차이 없음", "infra/rpm-server: 차이 없음"])
        written = yaml.safe_load((self.inv / "dev-server.yaml").read_text(encoding="utf-8"))
        self.assertEqual(written["origin"], "generated")
        self.assertEqual(written["source_ref"], ["vault/projects/infra/security/inventory/dev-server.snapshot.json"])
        self.assertEqual(written["counts"]["items"], 10)
        rocky = yaml.safe_load((self.inv / "rpm-server.yaml").read_text(encoding="utf-8"))
        self.assertEqual(rocky["counts"], {"items": 6, "blind_candidates": 3})

    def test_cli_version_change_in_the_snapshot_shows_as_one_changed_line(self):
        self.cli("--all", "--write")
        p = self.inv / "dev-server.snapshot.json"
        p.write_text(p.read_text(encoding="utf-8").replace("8.5.0-2ubuntu10.16", "8.5.0-2ubuntu10.17"), encoding="utf-8")
        rc, out = self.cli("--project", "infra", "--env", "dev-server")
        self.assertEqual(rc, 1)
        self.assertIn("~ curl 8.5.0-2ubuntu10.16 → 8.5.0-2ubuntu10.17", out)

    def test_cli_says_the_registry_os_is_not_used_and_a_missing_file_is_a_problem(self):
        self.registry({"project": "infra", "environment": "dev-server", "kind": "snapshot", "os": {"name": "ubuntu", "version": "22.04"}},
                      {"project": "infra", "environment": "gone", "kind": "snapshot"})
        rc, out = self.cli("--all", "--write")
        self.assertIn("os 칸은 쓰이지 않는다", out)
        self.assertEqual(by_name(yaml.safe_load((self.inv / "dev-server.yaml").read_text(encoding="utf-8"))["items"])["ubuntu"]["version"], "24.04")
        self.assertIn("gone.snapshot.json", out)
        self.assertEqual(rc, 1)

    def test_daily_rebuilds_snapshot_inventories_before_matching_and_records_it(self):
        (self.vault / "security" / "sources.yaml").write_text(yaml.safe_dump({"version": "0.1", "sources": [], "manual_links": []}), encoding="utf-8")
        store = Store(self.vault / ".kb" / "security.sqlite")
        try:
            rec = D.run(self.vault, date(2026, 11, 10), since=date(2026, 11, 9), http=fixture_http({}), store=store, log=lambda m: None)
            note = (self.vault / rec["note_path"]).read_text(encoding="utf-8")
        finally:
            store.close()
        self.assertEqual(list(rec["steps"])[:4], ["sbom", "inventory", "collect", "match"])
        self.assertEqual(rec["steps"]["inventory"]["status"], "ok")
        self.assertEqual(rec["inventory"]["snapshot"], [{"target": "infra/dev-server", "items": 10, "written": True},
                                                        {"target": "infra/rpm-server", "items": 6, "written": True}])
        run_file = yaml.safe_load((self.vault / "security" / "runs" / "2026-11-10.yaml").read_text(encoding="utf-8"))
        self.assertEqual(len(run_file["inventory"]["snapshot"]), 2)
        self.assertTrue((self.inv / "dev-server.yaml").is_file())           # nobody ran inventory --write by hand
        self.assertIn("infra/rpm-server/packages", note)
        self.assertIn("rpm", note.split("## 눈이 없는 대상")[1])
        self.assertIn("infra/rpm-server/containers", note)
        self.assertNotIn("infra/rpm-server/openssl", note.split("## 눈이 없는 대상")[1])
        # without the write the record says so
        rec2 = D.run(self.vault, date(2026, 11, 11), since=date(2026, 11, 10), http=fixture_http({}), store=Store(self.vault / ".kb" / "s2.sqlite"), write_inventory=False, log=lambda m: None)
        self.assertEqual([s["written"] for s in rec2["inventory"]["snapshot"]], [False, False])

    def test_daily_commit_list_includes_the_snapshot_files_of_registered_targets(self):
        paths = D.snapshot_paths(self.vault)
        self.assertEqual(paths, ["projects/infra/security/inventory/dev-server.snapshot.json", "projects/infra/security/inventory/rpm-server.snapshot.json"])


if __name__ == "__main__":
    unittest.main()
