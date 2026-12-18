"""Registry commands, order 2026.12.18-01 task-01: kb security repo add · remove · list.

add puts one sbom target with a local git checkout at the end of the registry's targets; remove only marks the target
retired (retired · retired_reason) and deletes nothing; list shows every target with its retired state. The registry is a
file people edit by hand, so every other line, comment and the order stay exactly as they were. Every subcommand prints
one line with --json and exits like sbom make: 0 done · 1 failed · 2 refused · 3 cannot make.
Task-04: remake is sbom make --force for one target and refuses a retired one; export is handed whole to
kb.security.export and still exports a retired target (read only, its files are there)."""
import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
from datetime import date
from pathlib import Path

import yaml

KIT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KIT))

from kb.security import inventory as I  # noqa: E402
from kb.security import repo as R  # noqa: E402
from kb.security import sbom as S  # noqa: E402

TODAY = date(2026, 12, 18)

REGISTRY = """\
# 목록 생성 등록 — 사람이 고치는 파일 (시험용)
# kind: lockfile · sbom · manual
version: "0.1"
environments: [repo, dev, stage]   # repo 는 저장소 자체
targets:
  - {project: strata-kit, environment: repo, kind: lockfile, sources: ["{workspace}/strata-kit/uv.lock"], ecosystem: pypi}
  - {project: quilt, environment: repo, kind: sbom, checkout: "{workspace}/quilt", ref: "origin/main"}   # 전환 메모 {괄호} 포함
  - {project: assessment, environment: repo, kind: lockfile, sources: ["{workspace}/a/pnpm-lock.yaml"], ecosystem: npm,
     note: "두 줄에 걸친 항목. 쉼표, 괄호 } 도 들어 있다"}
  - project: shop-api
    environment: repo
    kind: sbom
    sources:
      - "{workspace}/shop-api/sbom/a.cdx.json"
    note: "블록 꼴 항목"
  # 블록 항목 뒤의 사람 주석
  - project: infra
    environment: dev-server
    kind: snapshot   # 줄 끝 주석

# 끝 주석
"""


def git_init(path: Path) -> Path:
    path.mkdir(parents=True)
    subprocess.run(["git", "init", "-q", str(path)], check=True, capture_output=True)
    return path


class RepoCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.ws = Path(self.tmp.name).resolve()
        self.vault = self.ws / "vault"
        (self.vault / "security").mkdir(parents=True)
        self.reg = I.registry_path(self.vault)
        self.reg.write_text(REGISTRY, encoding="utf-8")
        self.demo = git_init(self.ws / "code" / "demo")
        self._env = os.environ.get("STRATA_VAULT")
        os.environ["STRATA_VAULT"] = str(self.vault)

    def tearDown(self):
        if self._env is None:
            os.environ.pop("STRATA_VAULT", None)
        else:
            os.environ["STRATA_VAULT"] = self._env
        self.tmp.cleanup()

    def text(self) -> str:
        return self.reg.read_text(encoding="utf-8")

    def targets(self) -> list[dict]:
        return I.load_registry(self.vault)["targets"]

    def cli(self, *argv: str) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = R.main(["repo", *argv])
        return code, out.getvalue(), err.getvalue()

    def cli_json(self, *argv: str) -> tuple[int, dict]:
        code, out, _ = self.cli(*argv, "--json")
        lines = out.splitlines()
        self.assertEqual(len(lines), 1, out)
        return code, json.loads(lines[0])

    def assert_only_added(self, before: str, after: str, n: int = 1) -> list[str]:
        """after is before with n lines added and nothing else moved."""
        b, a = before.splitlines(), after.splitlines()
        self.assertEqual(len(a), len(b) + n)
        it = iter(a)
        added = []
        for line in b:
            for got in it:
                if got == line:
                    break
                added.append(got)
        added += list(it)
        self.assertEqual(len(added), n, added)
        return added


class ExitCodes(unittest.TestCase):
    def test_same_as_sbom(self):
        self.assertEqual((R.EXIT_OK, R.EXIT_FAILED, R.EXIT_REFUSED, R.EXIT_UNAVAILABLE),
                         (S.EXIT_OK, S.EXIT_FAILED, S.EXIT_REFUSED, S.EXIT_UNAVAILABLE))
        self.assertEqual((0, 1, 2, 3), (R.EXIT_OK, R.EXIT_FAILED, R.EXIT_REFUSED, R.EXIT_UNAVAILABLE))


class Add(RepoCase):
    def test_adds_one_sbom_target_at_the_end_of_targets(self):
        before = self.text()
        o = R.add(self.vault, "demo", "repo", str(self.demo), ref="origin/dev", today=TODAY)
        self.assertEqual((o.code, o.status), (0, "added"), o.reason)
        added = self.assert_only_added(before, self.text())
        self.assertTrue(added[0].startswith("  - {project: demo, environment: repo, kind: sbom"), added)
        t = self.targets()
        self.assertEqual(len(t), 6)
        self.assertEqual(t[-1], {"project": "demo", "environment": "repo", "kind": "sbom",
                                 "checkout": "{workspace}/code/demo", "ref": "origin/dev"})
        self.assertEqual(I.resolve(t[-1]["checkout"], self.vault), self.demo)
        self.assertEqual(S.find_target(I.load_registry(self.vault), "demo", "repo"), t[-1])
        # it sits after the last target, before the closing comment
        lines = self.text().splitlines()
        self.assertEqual(lines.index(added[0]), lines.index("    kind: snapshot   # 줄 끝 주석") + 1)
        self.assertEqual(lines[-1], "# 끝 주석")

    def test_default_ref_and_env_are_those_of_sbom_make(self):
        code, out = self.cli_json("add", "--project", "demo", "--checkout", str(self.demo))
        self.assertEqual(code, 0)
        self.assertEqual({k: out[k] for k in ("code", "status", "project", "environment")},
                         {"code": 0, "status": "added", "project": "demo", "environment": S.DEFAULT_ENV})
        self.assertEqual(self.targets()[-1]["ref"], S.DEFAULT_REF)

    def test_a_checkout_outside_the_workspace_is_refused(self):
        # DEC-2026-12-18-02: the registry never holds an absolute path — it would break on another machine
        before = self.reg.read_bytes()
        with tempfile.TemporaryDirectory() as other:
            far = git_init(Path(other).resolve() / "far")
            o = R.add(self.vault, "far", "repo", str(far), today=TODAY)
        self.assertEqual((o.code, o.status), (R.EXIT_REFUSED, "refused"))
        self.assertIn("{workspace}", o.reason)
        self.assertEqual(o.reason.count("\n"), 0)
        self.assertEqual(self.reg.read_bytes(), before)

    def test_a_workspace_form_is_accepted(self):
        self.assertEqual(R.add(self.vault, "demo", "dev", "{workspace}/code/demo", today=TODAY).code, 0)
        self.assertEqual(self.targets()[-1]["checkout"], "{workspace}/code/demo")

    def test_a_remote_address_is_refused_in_one_sentence(self):
        before = self.text()
        for url in ("https://github.com/acme/demo.git", "git@github.com:acme/demo.git", "ssh://git@host/acme/demo",
                    "github.com:acme/demo"):
            code, out = self.cli_json("add", "--project", "demo", "--env", "repo", "--checkout", url)
            self.assertEqual((code, out["code"], out["status"]), (2, 2, "refused"), url)
            self.assertNotIn("\n", out["reason"])
            self.assertIn("원격", out["reason"])
        self.assertEqual(self.text(), before)

    def test_a_folder_that_is_not_a_git_checkout_is_refused(self):
        plain = self.ws / "plain"
        plain.mkdir()
        before = self.text()
        for path in (plain, self.ws / "missing", self.demo / "sub"):
            o = R.add(self.vault, "demo", "repo", str(path), today=TODAY)
            self.assertEqual((o.code, o.status), (2, "refused"), path)
        self.assertEqual(self.text(), before)

    def test_the_same_project_and_env_is_refused(self):
        before = self.text()
        o = R.add(self.vault, "quilt", "repo", str(self.demo), today=TODAY)
        self.assertEqual((o.code, o.status), (2, "refused"))
        self.assertIn("quilt/repo", o.reason)
        o = R.add(self.vault, "shop-api", "repo", str(self.demo), today=TODAY)   # a block-style one too
        self.assertEqual(o.code, 2)
        self.assertEqual(self.text(), before)

    def test_a_retired_target_still_holds_its_place(self):
        self.assertEqual(R.remove(self.vault, "quilt", "repo", "옮김", today=TODAY).code, 0)
        self.assertEqual(R.add(self.vault, "quilt", "repo", str(self.demo), today=TODAY).code, 2)

    def test_bad_names_and_refs_are_refused(self):
        for project, env, ref in (("../x", "repo", None), ("demo", "a b", None), ("demo", "repo", "--upload-pack=x"),
                                  ("demo", "repo", "main branch")):
            self.assertEqual(R.add(self.vault, project, env, str(self.demo), ref=ref, today=TODAY).code, 2, (project, env, ref))

    def test_no_registry_is_refused(self):
        self.reg.unlink()
        code, out = self.cli_json("add", "--project", "demo", "--checkout", str(self.demo))
        self.assertEqual((code, out["status"]), (2, "refused"))
        self.assertFalse(self.reg.exists())

    def test_targets_without_a_list_yet(self):
        self.reg.write_text('# 비어 있다\nversion: "0.1"\n', encoding="utf-8")
        self.assertEqual(R.add(self.vault, "demo", "repo", str(self.demo), today=TODAY).code, 0)
        self.assertEqual(self.text().splitlines()[:2], ["# 비어 있다", 'version: "0.1"'])
        self.assertEqual([t["project"] for t in self.targets()], ["demo"])
        self.reg.write_text('version: "0.1"\ntargets: []   # 아직 없음\n', encoding="utf-8")
        self.assertEqual(R.add(self.vault, "demo", "repo", str(self.demo), today=TODAY).code, 0)
        self.assertEqual([t["project"] for t in self.targets()], ["demo"])

    def test_cli_without_json_says_it_in_words(self):
        code, out, err = self.cli("add", "--project", "demo", "--env", "repo", "--checkout", str(self.demo))
        self.assertEqual(code, 0)
        self.assertIn("demo/repo", out)
        code, out, err = self.cli("add", "--project", "demo", "--env", "repo", "--checkout", str(self.demo))
        self.assertEqual(code, 2)
        self.assertIn("demo/repo", err)


class Remove(RepoCase):
    def check_retired(self, project: str, env: str):
        before_text, before = self.text(), self.targets()
        code, out = self.cli_json("remove", "--project", project, "--env", env, "--reason", "저장소를 \"닫음\": 이전 완료")
        self.assertEqual((code, out["code"], out["status"]), (0, 0, "retired"), out)
        self.assertEqual(out["retired"], date.today().isoformat())
        after = self.targets()
        self.assertEqual(len(after), len(before))                      # nothing deleted
        for b, a in zip(before, after):
            if (b["project"], b["environment"]) == (project, env):
                self.assertEqual(a, {**b, "retired": out["retired"], "retired_reason": "저장소를 \"닫음\": 이전 완료"})
            else:
                self.assertEqual(a, b)
        return before_text, self.text()

    def test_one_line_flow_entry_with_a_comment(self):
        b, a = self.check_retired("quilt", "repo")
        bl, al = b.splitlines(), a.splitlines()
        self.assertEqual(len(al), len(bl))
        changed = [(x, y) for x, y in zip(bl, al) if x != y]
        self.assertEqual(len(changed), 1)
        self.assertTrue(changed[0][1].endswith("   # 전환 메모 {괄호} 포함"), changed)

    def test_two_line_flow_entry(self):
        b, a = self.check_retired("assessment", "repo")
        self.assertEqual(len(a.splitlines()), len(b.splitlines()))

    def test_block_entry_gets_two_lines_inside_it(self):
        b, a = self.check_retired("shop-api", "repo")
        added = self.assert_only_added(b, a, 2)
        self.assertTrue(added[0].startswith("    retired: "), added)
        self.assertTrue(added[1].startswith("    retired_reason: "), added)
        lines = a.splitlines()
        self.assertEqual(lines.index(added[0]), lines.index('    note: "블록 꼴 항목"') + 1)

    def test_last_block_entry_with_an_end_of_line_comment(self):
        b, a = self.check_retired("infra", "dev-server")
        self.assert_only_added(b, a, 2)
        self.assertEqual(a.splitlines()[-1], "# 끝 주석")

    def test_today_is_the_retired_date(self):
        o = R.remove(self.vault, "quilt", "repo", "닫음", today=TODAY)
        self.assertEqual((o.code, o.status), (0, "retired"))
        self.assertEqual(S.find_target(I.load_registry(self.vault), "quilt", "repo")["retired"], "2026-12-18")

    def test_unknown_retired_or_reasonless_is_refused(self):
        before = self.text()
        self.assertEqual(R.remove(self.vault, "nope", "repo", "닫음", today=TODAY).code, 2)
        self.assertEqual(R.remove(self.vault, "quilt", "repo", "  ", today=TODAY).code, 2)
        self.assertEqual(self.text(), before)
        self.assertEqual(R.remove(self.vault, "quilt", "repo", "닫음", today=TODAY).code, 0)
        after = self.text()
        o = R.remove(self.vault, "quilt", "repo", "또 닫음", today=TODAY)
        self.assertEqual((o.code, o.status), (2, "refused"))
        self.assertEqual(self.text(), after)

    def test_reason_is_required_by_the_cli(self):
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(self.cli("remove", "--project", "quilt", "--env", "repo")[0], 2)

    def test_files_of_the_target_stay(self):
        sbom = S.result_path(self.vault, "quilt", "repo")
        sbom.parent.mkdir(parents=True)
        sbom.write_text("{}", encoding="utf-8")
        inv = I.inventory_path(self.vault, "quilt", "repo")
        inv.parent.mkdir(parents=True)
        inv.write_text("items: []\n", encoding="utf-8")
        self.assertEqual(R.remove(self.vault, "quilt", "repo", "닫음", today=TODAY).code, 0)
        self.assertTrue(sbom.is_file() and inv.is_file())

    def test_there_is_no_delete_command(self):
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(self.cli("delete", "--project", "quilt")[0], 2)


class List(RepoCase):
    def test_lists_every_target_with_its_retired_state(self):
        R.remove(self.vault, "quilt", "repo", "닫음", today=TODAY)
        code, out = self.cli_json("list")
        self.assertEqual((code, out["code"], out["status"]), (0, 0, "listed"))
        rows = {(t["project"], t["environment"]): t for t in out["targets"]}
        self.assertEqual(len(rows), 5)
        self.assertEqual(rows[("quilt", "repo")]["retired"], "2026-12-18")
        self.assertEqual(rows[("quilt", "repo")]["retired_reason"], "닫음")
        self.assertEqual(rows[("quilt", "repo")]["checkout"], "{workspace}/quilt")
        self.assertIsNone(rows[("strata-kit", "repo")]["retired"])
        self.assertEqual(rows[("strata-kit", "repo")]["kind"], "lockfile")

    def test_words(self):
        R.remove(self.vault, "quilt", "repo", "닫음", today=TODAY)
        code, out, _ = self.cli("list")
        self.assertEqual(code, 0)
        line = next(l for l in out.splitlines() if "quilt/repo" in l)
        self.assertIn("2026-12-18", line)
        self.assertIn("닫음", line)

    def test_project_filter(self):
        code, out = self.cli_json("list", "--project", "infra")
        self.assertEqual([t["project"] for t in out["targets"]], ["infra"])

    def test_list_changes_nothing(self):
        before = self.text()
        self.cli("list")
        self.assertEqual(self.text(), before)

    def test_no_vault_is_refused(self):
        os.environ.pop("STRATA_VAULT")
        code, out = self.cli_json("list")
        self.assertEqual((code, out["status"]), (2, "refused"))


class Remake(RepoCase):
    """remake = sbom make --force. sbom.make is stood in for: what it does is sbom make's own tests."""

    def made(self, code=0, status="made", reason=""):
        rec = {"made_at": "2026-12-18T01:02:03Z", "commit": "a" * 40, "committed_at": "2026-12-17T00:00:00Z",
               "image": "strata-sbom:0", "network": "none", "components": 7, "sha256": "b" * 64}
        path = S.result_path(self.vault, "quilt", "repo")
        return mock.patch.object(S, "make", return_value=S.Outcome(code, status, reason, rec if code == 0 else None,
                                                                   path if code == 0 else None))

    def test_is_sbom_make_with_force(self):
        with self.made() as m:
            code, out = self.cli_json("remake", "--project", "quilt", "--env", "repo")
        self.assertEqual(m.call_count, 1)
        target = m.call_args.args[1]
        self.assertEqual((target["project"], target["environment"], target["checkout"]), ("quilt", "repo", "{workspace}/quilt"))
        self.assertIs(m.call_args.kwargs.get("force"), True)
        self.assertFalse(m.call_args.kwargs.get("fetch"))
        self.assertEqual((code, out["command"], out["code"], out["status"], out["reason"]), (0, "repo remake", 0, "made", ""))
        self.assertEqual((out["project"], out["environment"], out["commit"], out["components"]), ("quilt", "repo", "a" * 40, 7))
        self.assertEqual(out["sbom"], str(S.result_path(self.vault, "quilt", "repo")))

    def test_codes_of_sbom_make_pass_through(self):
        for code, status in ((1, "failed"), (2, "refused"), (3, "unavailable")):
            with self.made(code, status, "까닭"):
                got, out = self.cli_json("remake", "--project", "quilt", "--env", "repo")
            self.assertEqual((got, out["code"], out["status"], out["reason"]), (code, code, status, "까닭"))

    def test_a_retired_target_is_refused_without_making(self):
        R.remove(self.vault, "quilt", "repo", "닫음", today=TODAY)
        with self.made() as m:
            code, out = self.cli_json("remake", "--project", "quilt", "--env", "repo")
        self.assertEqual((code, out["status"]), (2, "refused"))
        self.assertIn("해제된 대상", out["reason"])
        self.assertEqual(m.call_count, 0)

    def test_an_unknown_target_is_refused(self):
        with self.made() as m:
            code, out = self.cli_json("remake", "--project", "nope", "--env", "repo")
        self.assertEqual((code, out["status"], m.call_count), (2, "refused", 0))

    def test_env_defaults_like_sbom_make_and_words(self):
        with self.made() as m:
            code, out, _ = self.cli("remake", "--project", "quilt")
        self.assertEqual((code, m.call_args.args[1]["environment"]), (0, "repo"))
        self.assertIn("quilt/repo: 다시 만듦", out)

    def test_remake_changes_no_registry_line(self):
        before = self.text()
        with self.made():
            self.cli("remake", "--project", "quilt", "--env", "repo")
        self.assertEqual(self.text(), before)


class Export(RepoCase):
    def test_is_handed_to_export_main(self):
        from kb.security import export as E
        argv = ["export", "--project", "quilt", "--env", "repo", "--format", "spdx", "--out", "x.json", "--json"]
        with mock.patch.object(E, "main", return_value=3) as m:
            self.assertEqual(R.main(["repo", *argv]), 3)
        m.assert_called_once_with(argv)

    def test_a_retired_target_is_still_exported(self):
        inv = I.inventory_path(self.vault, "quilt", "repo")
        inv.parent.mkdir(parents=True)
        inv.write_text("items:\n  - {name: left-pad, version: 1.3.0, ecosystem: npm, kind: library}\n", encoding="utf-8")
        R.remove(self.vault, "quilt", "repo", "닫음", today=TODAY)
        before = inv.read_bytes()
        out_file = self.ws / "out.cdx.json"
        code, out = self.cli_json("export", "--project", "quilt", "--env", "repo", "--format", "cyclonedx", "--out", str(out_file))
        self.assertEqual((code, out["command"], out["status"], out["components"]), (0, "repo export", "exported", 1))
        self.assertTrue(out_file.is_file())
        self.assertEqual(inv.read_bytes(), before)

    def test_help_names_remake_and_export(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), self.assertRaises(SystemExit):
            R.main(["repo", "--help"])
        self.assertIn("remake", out.getvalue())
        self.assertIn("export", out.getvalue())
        self.assertIn("해제된 대상도 내보낸다", out.getvalue())


class Contract(unittest.TestCase):
    """kb/security/CONTRACT.md is what the Quilt hub's runner reads. Its status values, exit codes and history keys are
    read back from the document and compared with the code, so the two cannot drift apart silently (task-05)."""

    DOC = KIT / "kb" / "security" / "CONTRACT.md"

    @classmethod
    def setUpClass(cls):
        cls.text = cls.DOC.read_text(encoding="utf-8")

    @staticmethod
    def ticks(cell: str) -> set[str]:
        import re
        return set(re.findall(r"`([^`]+)`", cell))

    def rows(self) -> dict[str, tuple[set, set]]:
        import re
        out = {}
        for line in self.text.splitlines():
            m = re.match(r"^\|\s*`((?:repo \w+))`\s*\|([^|]*)\|([^|]*)\|", line)
            if m:
                out[m.group(1)] = (self.ticks(m.group(2)), self.ticks(m.group(3)))
        return out

    @staticmethod
    def ok_literals(fn, cls_name: str) -> set[str]:
        import inspect
        import re
        return set(re.findall(cls_name + r'\(EXIT_OK, "(\w+)"', inspect.getsource(fn)))

    def test_status_values_match_the_code(self):
        from kb.security import export as E
        rows = self.rows()
        self.assertEqual(set(rows), {"repo add", "repo remove", "repo list", "repo remake", "repo export"})
        not_ok = set(R.STATUS_OF_CODE.values())
        for cmd, fn in (("repo add", R._add), ("repo remove", R._remove), ("repo list", R._list)):
            self.assertEqual(rows[cmd], (self.ok_literals(fn, "Result"), not_ok), cmd)
        made = self.ok_literals(S._make, "Outcome")                    # remake passes sbom make's status through
        self.assertEqual(rows["repo remake"][0], {"made"})
        self.assertLessEqual(rows["repo remake"][0], made)
        self.assertEqual(rows["repo remake"][1], not_ok)
        self.assertEqual(rows["repo export"], ({E.STATUS[E.EXIT_OK]}, set(E.STATUS.values()) - {E.STATUS[E.EXIT_OK]}))

    def test_exit_codes_match_the_code(self):
        import re
        codes = dict(re.findall(r"^\|\s*`(\d)`\s*\|\s*(\w[\w ]*?)\s*\|", self.text, re.M))
        self.assertEqual(codes, {str(R.EXIT_OK): "done", str(R.EXIT_FAILED): "failed",
                                 str(R.EXIT_REFUSED): "refused", str(R.EXIT_UNAVAILABLE): "cannot make"})

    def test_history_line_keys_and_changes_match_the_code(self):
        line = next(l for l in self.text.splitlines() if l.startswith("History line keys:"))
        old = [{"name": "a", "version": "1", "ecosystem": "npm"}, {"name": "b", "version": "1", "ecosystem": "npm"}]
        new = [{"name": "a", "version": "2", "ecosystem": "npm"}, {"name": "c", "version": "1", "ecosystem": "npm"}]
        got = I.history_lines(old, new, "2026-12-18T00:00:00+00:00", None)
        self.assertEqual(self.ticks(line), set(got[0]))
        changes = next(l for l in self.text.splitlines() if l.startswith("`change` values:"))
        self.assertEqual(self.ticks(changes) - {"change"}, {g["change"] for g in got})

    def test_file_locations_match_the_code(self):
        v = Path("/V")
        for p in (I.registry_path(v), I.inventory_path(v, "P", "E"), I.history_path(v, "P", "E"),
                  S.result_path(v, "P", "E"), S.log_path(v, "P", "E")):
            rel = p.relative_to(v).as_posix().replace("/P/", "/<project>/").replace("E.", "<env>.")
            self.assertIn(f"$STRATA_VAULT/{rel}", self.text)


class Wiring(unittest.TestCase):
    def test_kb_security_knows_repo(self):
        from kb import security
        self.assertEqual(security.COMMANDS["repo"], "kb.security.repo")
        self.assertIn("repo", security.__doc__)


if __name__ == "__main__":
    unittest.main()
