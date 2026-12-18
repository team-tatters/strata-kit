"""Security core, order 2026.11.03-02 task-05 (spec AC8): the daily run writes a run record with the layer status and
counts and a note; a step that fails is recorded and the later steps still run; days without a run since the last one get
the one-line "오늘은 보지 못했다" note; nothing is committed without --commit.
Order 2026.11.11-01 task-04: before the inventory the run makes the SBOM of every registry target of kind sbom with a
checkout, without fetching; a day it cannot (docker down, no checkout) is recorded as "만들지 못함 — <reason>", the later
steps still run and the list of before stays with its last made time. docker is never started here.
Order 2026.12.18-01 task-04: a target retired by `repo remove` is not refreshed — no SBOM made, no list or history
written — and its files stay byte for byte."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

import yaml

KIT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KIT))
FX = KIT / "kb" / "tests" / "fixtures" / "security" / "sources"

from kb.security import daily as D  # noqa: E402
from kb.security import inventory as I  # noqa: E402
from kb.security import sbom as S  # noqa: E402
from kb.security.http import fixture_http  # noqa: E402
from kb.security.store import Store  # noqa: E402


class VaultCase(unittest.TestCase):
    """A temporary vault with one lockfile target, the four source layers played from fixtures. No tests of its own."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.vault = Path(self.tmp.name) / "vault"
        (self.vault / "security").mkdir(parents=True)
        (self.vault / "security" / "registry.yaml").write_text(yaml.safe_dump({"version": "0.1", "targets": [
            {"project": "demo", "environment": "repo", "kind": "lockfile", "sources": ["{workspace}/repo/uv.lock"], "ecosystem": "pypi"}]}), encoding="utf-8")
        (self.vault.parent / "repo").mkdir()
        (self.vault.parent / "repo" / "uv.lock").write_text((FX.parent / "uv.lock").read_text(encoding="utf-8").replace('version = "6.0.2"', 'version = "5.3"'), encoding="utf-8")
        (self.vault / "security" / "sources.yaml").write_text(yaml.safe_dump({"version": "0.1", "sources": [
            {"id": "cisa-kev", "layer": "general-db", "url": "https://www.cisa.gov/kev.json", "fetch": "json"},
            {"id": "osv", "layer": "ecosystem", "url": "https://api.osv.dev/v1/querybatch", "fetch": "api"},
            {"id": "ubuntu-usn", "layer": "os-vendor", "url": "https://ubuntu.com/security/notices.json", "fetch": "json"},
            {"id": "dead-feed", "layer": "trend", "url": "https://nowhere.invalid/feed", "fetch": "rss"}], "manual_links": []}), encoding="utf-8")
        batch = json.loads((FX / "osv-querybatch.json").read_text(encoding="utf-8"))
        ids = [v["id"] for res in batch["results"] for v in res.get("vulns", [])]
        mapping = {"cisa.gov": (FX / "kev.json").read_text(encoding="utf-8"), "querybatch": batch, "ubuntu.com": (FX / "usn.json").read_text(encoding="utf-8")}
        mapping.update({f"/v1/vulns/{i}": (FX / "osv-vuln-pypi.json").read_text(encoding="utf-8") for i in ids})
        self.http = fixture_http(mapping)
        self.store = Store(self.vault / ".kb" / "security.sqlite")
        os.environ["STRATA_VAULT"] = str(self.vault)

    def tearDown(self):
        self.store.close()
        self.tmp.cleanup()


class DailyTest(VaultCase):

    def test_run_record_note_gap_and_failure_isolation(self):
        # a run three days ago, then nothing: today's run must leave gap notes for the two days between
        (self.vault / "security" / "runs").mkdir()
        (self.vault / "security" / "runs" / "2026-10-31.yaml").write_text("day: 2026-10-31\n", encoding="utf-8")
        rec = D.run(self.vault, date(2026, 11, 3), since=date(2026, 10, 1), http=self.http, store=self.store, log=lambda m: None)
        self.assertEqual(rec["missed_days"], ["2026-11-01", "2026-11-02"])
        for d in rec["missed_days"]:
            self.assertIn("오늘은 보지 못했다", (self.vault / "security" / "notes" / f"{d}.md").read_text(encoding="utf-8"))
        self.assertEqual(rec["steps"]["inventory"]["status"], "ok")
        self.assertEqual(rec["steps"]["collect"]["status"], "ok")
        self.assertEqual(rec["layers"]["trend"], "failed")                 # the dead feed, recorded, not fatal
        self.assertEqual(rec["layers"]["ecosystem"], "ok")
        self.assertGreaterEqual(rec["counts"]["candidates"], 1)            # pyyaml 5.3 → CVE-2020-1747
        self.assertGreaterEqual(rec["counts"]["urgent"] + rec["counts"]["advisory"], 1)
        run_file = yaml.safe_load((self.vault / "security" / "runs" / "2026-11-03.yaml").read_text(encoding="utf-8"))
        self.assertEqual(run_file["layers"]["trend"], "failed")
        self.assertIn("dead-feed", run_file["sources"])
        note = (self.vault / rec["note_path"]).read_text(encoding="utf-8")
        self.assertIn("오늘 보지 못한 층: trend", note)
        self.assertIn("CVE-2020-1747", note)
        self.assertTrue((self.vault / "projects" / "demo" / "security" / "inventory" / "repo.yaml").is_file())
        self.assertNotIn("commit", rec["steps"])
        self.assertEqual((rec["steps"]["sbom"], rec["sbom"]), ({"status": "ok"}, []))      # no target to make: passed quietly

    def test_first_run_ever_writes_no_gap_notes(self):
        rec = D.run(self.vault, date(2026, 11, 3), since=date(2026, 10, 1), http=self.http, store=self.store, log=lambda m: None)
        self.assertEqual(rec["missed_days"], [])
        self.assertEqual(sorted(p.name for p in (self.vault / "security" / "notes").glob("*.md")), ["2026-11-03.md"])

    def test_failed_step_does_not_stop_the_note(self):
        (self.vault / "security" / "sources.yaml").unlink()                # collect cannot even start
        rec = D.run(self.vault, date(2026, 11, 3), http=self.http, store=self.store, log=lambda m: None)
        self.assertEqual(rec["steps"]["collect"]["status"], "failed")
        self.assertIn("원천 등록 없음", rec["steps"]["collect"]["error"])
        self.assertEqual(rec["steps"]["match"]["status"], "ok")
        self.assertEqual(rec["steps"]["note"]["status"], "ok")
        self.assertTrue((self.vault / "security" / "notes" / "2026-11-03.md").is_file())


GIT_ENV = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid",
           "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_SYSTEM": os.devnull}
SBOM_FX = FX.parent / "sbom" / "repo.cdx.json"


class PlayedDocker:
    """Stands where `sbom make` starts programs: git is the real git on a temporary repository, docker is played — the
    daemon is up or down, and a run writes the fixture SBOM as the SBOM of the commit it was given."""

    def __init__(self):
        self.daemon_up = True
        self.git_calls: list[list[str]] = []
        self.docker_calls: list[list[str]] = []

    def __call__(self, cmd, env, timeout=None):
        if cmd[0] == "git":
            self.git_calls.append(cmd[3:])
            p = subprocess.run(cmd, env={**env, **GIT_ENV}, stdin=subprocess.DEVNULL, capture_output=True, text=True)
            return S.Done(p.returncode, p.stdout, p.stderr)
        assert cmd[0] == "docker", cmd
        self.docker_calls.append(cmd[1:])
        if cmd[1] == "version":
            return S.Done(0, "28.4.0\n") if self.daemon_up else S.Done(1, "", "Cannot connect to the Docker daemon")
        if cmd[1:3] == ["image", "inspect"]:
            return S.Done(0, "sha256:0\n")
        assert cmd[1] == "run", cmd
        args = cmd[1:]
        out = next(Path(v.split(":")[0]) for v in (args[i + 1] for i, a in enumerate(args) if a == "-v") if v.endswith(":/out"))
        envs = dict(v.split("=", 1) for v in (args[i + 1] for i, a in enumerate(args) if a == "-e"))
        doc = json.loads(SBOM_FX.read_text(encoding="utf-8"))
        root = doc["metadata"]["component"]
        root.update(name=envs["SBOM_REPO"], version=envs["SBOM_COMMIT"])
        root["pedigree"]["commits"][0].update(uid=envs["SBOM_COMMIT"], committer={"timestamp": envs["SBOM_COMMITTED_AT"]})
        (out / "sbom.cdx.json").write_text(json.dumps(doc), encoding="utf-8")
        return S.Done(0)


class SbomVaultCase(VaultCase):
    """The registry also has a target the core makes itself. No tests of its own."""

    def setUp(self):
        super().setUp()
        self.repo = self.vault.parent / "fx"
        self.repo.mkdir()
        self.git("init", "--quiet", "--initial-branch=main")
        self.commit("package-lock.json", '{"name": "fx", "lockfileVersion": 3, "packages": {}}\n')
        reg_path = self.vault / "security" / "registry.yaml"
        reg = yaml.safe_load(reg_path.read_text(encoding="utf-8"))
        reg["targets"].append({"project": "fx", "environment": "repo", "kind": "sbom", "checkout": "{workspace}/fx", "ref": "main", "repo": "acme/fx"})
        reg_path.write_text(yaml.safe_dump(reg), encoding="utf-8")
        self.docker = PlayedDocker()
        self.list_path = I.inventory_path(self.vault, "fx", "repo")

    def git(self, *args) -> str:
        p = subprocess.run(["git", "-C", str(self.repo), *args], env={**os.environ, **GIT_ENV}, capture_output=True, text=True)
        self.assertEqual(p.returncode, 0, p.stderr)
        return p.stdout.strip()

    def commit(self, rel, text) -> str:
        (self.repo / rel).write_text(text, encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "--quiet", "-m", rel)
        return self.git("rev-parse", "HEAD")

    def daily(self, day):
        return D.run(self.vault, day, since=date(2026, 10, 1), http=self.http, store=self.store, log=lambda m: None, sbom_runner=self.docker)


class DailySbomTest(SbomVaultCase):
    def test_makes_before_the_inventory_and_never_fetches(self):
        head = self.git("rev-parse", "HEAD")
        rec = self.daily(date(2026, 11, 3))
        self.assertEqual(list(rec["steps"])[:2], ["sbom", "inventory"])
        self.assertEqual(rec["steps"]["sbom"], {"status": "ok"})
        made = S.last_made(self.vault, "fx", "repo")
        self.assertEqual(rec["sbom"], [{"target": "fx/repo", "status": "made", "reason": "", "commit": head[:12], "last_made_at": made["made_at"]}])
        doc = yaml.safe_load(self.list_path.read_text(encoding="utf-8"))                         # the same run listed what it made
        self.assertEqual(doc["counts"]["items"], 17)
        self.assertEqual((doc["sbom"]["commit"], doc["sbom"]["repo"], doc["sbom"]["made_by"], doc["sbom"]["last_made_at"]),
                         (head, "acme/fx", "image", made["made_at"]))
        self.assertFalse([c for c in self.docker.git_calls if c[0] in ("fetch", "pull", "remote")])
        self.assertEqual(len([c for c in self.docker.docker_calls if c[0] == "run"]), 1)
        run_file = yaml.safe_load((self.vault / "security" / "runs" / "2026-11-03.yaml").read_text(encoding="utf-8"))
        self.assertEqual(run_file["sbom"], rec["sbom"])
        self.assertIn(f"SBOM fx/repo: 만듦 — 커밋 {head[:12]}", "\n".join(D.render(rec)))
        again = self.daily(date(2026, 11, 4))                                                    # same commit, same image: not made again
        self.assertEqual((again["sbom"][0]["status"], again["sbom"][0]["commit"]), ("exists", head[:12]))
        self.assertEqual(again["steps"]["sbom"], {"status": "ok"})
        self.assertEqual(len([c for c in self.docker.docker_calls if c[0] == "run"]), 1)

    def test_docker_down_is_recorded_and_the_run_goes_on_with_the_list_of_before(self):
        first = self.daily(date(2026, 11, 3))
        made_at = first["sbom"][0]["last_made_at"]
        items = yaml.safe_load(self.list_path.read_text(encoding="utf-8"))["items"]
        self.commit("src.txt", "a new commit the SBOM is not made of\n")
        self.docker.daemon_up = False
        rec = self.daily(date(2026, 11, 4))
        self.assertEqual(rec["steps"]["sbom"]["status"], "failed")
        self.assertTrue(rec["steps"]["sbom"]["error"].startswith("만들지 못함 — fx/repo: docker 데몬에 닿지 않는다"), rec["steps"]["sbom"])
        self.assertEqual((rec["sbom"][0]["status"], rec["sbom"][0]["commit"], rec["sbom"][0]["last_made_at"]), ("unavailable", None, made_at))
        for name in ("inventory", "collect", "match", "grade", "note"):
            self.assertEqual(rec["steps"][name]["status"], "ok", name)
        doc = yaml.safe_load(self.list_path.read_text(encoding="utf-8"))
        self.assertEqual(doc["items"], items)                                                    # the list is still there, times and all
        self.assertEqual((doc["generated_at"], doc["sbom"]["last_made_at"]), ("2026-11-04", made_at))
        self.assertTrue((self.vault / rec["note_path"]).is_file())
        run_file = yaml.safe_load((self.vault / "security" / "runs" / "2026-11-04.yaml").read_text(encoding="utf-8"))
        self.assertEqual(run_file["steps"]["sbom"], rec["steps"]["sbom"])
        self.assertIn(f"SBOM fx/repo: 만들지 못함 — docker 데몬에 닿지 않는다", "\n".join(D.render(rec)))
        self.assertIn(f"(마지막으로 만든 때: {made_at})", "\n".join(D.render(rec)))

    def test_no_checkout_is_recorded_and_an_old_list_is_not_touched(self):
        self.daily(date(2026, 11, 3))
        before = self.list_path.read_bytes()
        shutil.rmtree(self.repo)
        S.result_path(self.vault, "fx", "repo").unlink()                                         # and not even an old result
        rec = self.daily(date(2026, 11, 4))
        self.assertEqual(rec["sbom"][0]["status"], "unavailable")
        self.assertIn("만들지 못함 — fx/repo: checkout 없음", rec["steps"]["sbom"]["error"])
        self.assertEqual(rec["steps"]["inventory"]["status"], "ok")
        self.assertEqual(rec["steps"]["note"]["status"], "ok")
        self.assertEqual(self.list_path.read_bytes(), before)
        self.assertEqual(self.docker.docker_calls.count(["version", "--format", "{{.Server.Version}}"]), 1)   # the second day never got to docker

    def test_target_with_sources_or_another_kind_is_not_made(self):
        reg_path = self.vault / "security" / "registry.yaml"
        reg = yaml.safe_load(reg_path.read_text(encoding="utf-8"))
        reg["targets"][-1] = {"project": "api", "environment": "repo", "kind": "sbom", "sources": [str(FX.parent / "sbom" / "svc-a.cdx.json")]}
        reg_path.write_text(yaml.safe_dump(reg), encoding="utf-8")
        rec = self.daily(date(2026, 11, 3))
        self.assertEqual((rec["steps"]["sbom"], rec["sbom"]), ({"status": "ok"}, []))
        self.assertEqual((self.docker.git_calls, self.docker.docker_calls), ([], []))
        self.assertNotIn("SBOM", "\n".join(D.render(rec)))


class DailyRetiredTest(SbomVaultCase):
    """A target `repo remove` retired is skipped by daily, inventory and sbom make; its files stay as they were."""

    def retire(self):
        from kb.security import repo as R
        r = R.remove(self.vault, "fx", "repo", "보관함", today=date(2026, 11, 3))
        self.assertEqual((r.code, r.status), (0, "retired"), r.reason)

    def files(self) -> dict:
        paths = [S.result_path(self.vault, "fx", "repo"), S.log_path(self.vault, "fx", "repo"),
                 self.list_path, I.history_path(self.vault, "fx", "repo")]
        for p in paths:
            self.assertTrue(p.is_file(), p)
        return {p: p.read_bytes() for p in paths}

    def test_daily_skips_a_retired_target_and_its_files_stay(self):
        self.daily(date(2026, 11, 3))
        self.retire()
        before = self.files()
        self.commit("src.txt", "a new commit after retiring\n")
        runs, gits = len([c for c in self.docker.docker_calls if c[0] == "run"]), len(self.docker.git_calls)
        rec = self.daily(date(2026, 11, 4))
        self.assertEqual(rec["steps"]["sbom"], {"status": "ok"})
        self.assertEqual(rec["steps"]["inventory"], {"status": "ok"})
        self.assertEqual(rec["sbom"], [])
        self.assertEqual(rec["retired"], ["fx/repo"])
        self.assertEqual(len([c for c in self.docker.docker_calls if c[0] == "run"]), runs)
        self.assertEqual(len(self.docker.git_calls), gits)                                      # the checkout is not even read
        self.assertEqual(self.files(), before)
        self.assertIn("해제된 대상은 건너뜀: fx/repo", "\n".join(D.render(rec)))
        run_file = yaml.safe_load((self.vault / "security" / "runs" / "2026-11-04.yaml").read_text(encoding="utf-8"))
        self.assertEqual(run_file["retired"], ["fx/repo"])

    def test_inventory_does_not_write_a_retired_target(self):
        self.daily(date(2026, 11, 3))
        self.retire()
        before = self.files()
        target = S.find_target(I.load_registry(self.vault), "fx", "repo")
        lines, differs = I.run_target(target, self.vault, {}, True, date(2026, 11, 5))
        self.assertFalse(differs)
        self.assertEqual(lines, ["fx/repo: 건너뜀 — 해제됨 2026-11-03: 보관함"])
        self.assertEqual(self.files(), before)
        import contextlib, io
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = I.main(["inventory", "--all", "--write", "--today", "2026-11-05"])
        self.assertIn("fx/repo: 건너뜀 — 해제됨", out.getvalue())
        self.assertEqual(self.files(), before)

    def test_sbom_make_refuses_a_retired_target(self):
        self.daily(date(2026, 11, 3))
        self.retire()
        before = self.files()
        target = S.find_target(I.load_registry(self.vault), "fx", "repo")
        for force in (False, True):
            o = S.make(self.vault, target, force=force, runner=self.docker, log=lambda m: None)
            self.assertEqual((o.code, o.status), (S.EXIT_REFUSED, "refused"))
            self.assertIn("해제된 대상", o.reason)
        self.assertEqual(self.files(), before)


if __name__ == "__main__":
    unittest.main()
