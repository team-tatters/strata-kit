"""Public projection (DEC-2026-11-02-07): only included, non-excluded tracked files at a revision are projected, map
places public-only files, a deny pattern anywhere (text or path) fails the build, allow lists exempt named files,
the output keeps its .git and nothing else, and the working tree can be scanned but never built."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

KIT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KIT / "tools"))

import project_public as pp  # noqa: E402

MANIFEST = """include: ["core/**", "LOCALES.md"]
exclude: ["core/private/**"]
map: {public/README.md: README.md}
deny:
  - {pattern: 'acme[-_]internal', why: "client"}
  - {pattern: '\\bbob\\b', why: "author", allow: ["README.md"]}
"""


def git(cwd, *a):
    subprocess.run(["git", "-C", str(cwd), "-c", "user.name=t", "-c", "user.email=t@t", *a], check=True, capture_output=True)


class ProjectPublicTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        r = Path(self.tmp.name).resolve()
        self.repo, self.out = r / "dev", r / "pub"
        files = {"public/projection.yaml": MANIFEST, "public/README.md": "by bob\n", "LOCALES.md": "en\n",
                 "core/a.md": "clean\n", "core/private/secret.md": "acme-internal plan\n", "notes.md": "acme_internal\n"}
        for rel, text in files.items():
            (self.repo / rel).parent.mkdir(parents=True, exist_ok=True); (self.repo / rel).write_text(text)
        git(self.repo, "init", "-q"); git(self.repo, "add", "-A"); git(self.repo, "commit", "-q", "-m", "base")

    def tearDown(self):
        self.tmp.cleanup()

    def run_main(self, *args):
        return pp.main(["--repo", str(self.repo), *args])

    def test_plan_includes_maps_and_excludes(self):
        _, pairs = pp.plan(self.repo)
        self.assertEqual(sorted(d for _, d in pairs), ["LOCALES.md", "README.md", "core/a.md"])   # private, notes.md, public/ out

    def test_clean_build_writes_only_the_projection_and_keeps_git(self):
        (self.out / ".git").mkdir(parents=True); (self.out / ".git" / "HEAD").write_text("x")
        (self.out / "stale.md").write_text("old")
        self.assertEqual(self.run_main("build", "--out", str(self.out)), 0)
        got = sorted(str(p.relative_to(self.out)) for p in self.out.rglob("*") if p.is_file())
        self.assertEqual(got, [".git/HEAD", ".strata-projection.yaml", "LOCALES.md", "README.md", "core/a.md"])
        self.assertIn("source_revision:", (self.out / ".strata-projection.yaml").read_text())

    def test_a_deny_hit_refuses_the_build(self):
        (self.repo / "core" / "b.md").write_text("ask acme-internal\n")
        git(self.repo, "add", "-A"); git(self.repo, "commit", "-q", "-m", "leak")
        self.assertEqual(self.run_main("build", "--out", str(self.out)), 1)
        self.assertFalse(self.out.exists())
        m, pairs = pp.plan(self.repo)
        hits = pp.scan(self.repo, "HEAD", m, pairs)
        self.assertEqual([(h["file"], h["line"]) for h in hits], [("core/b.md", 1)])   # README's "bob" is allowed
        self.assertEqual(pp.load_manifest(self.repo, "HEAD")["deny"][1]["pattern"], r"\bbob\b")   # a word boundary, not a backslash

    def test_a_denied_word_in_a_path_is_a_hit(self):
        (self.repo / "core" / "acme_internal.md").write_text("ok\n")
        git(self.repo, "add", "-A"); git(self.repo, "commit", "-q", "-m", "path")
        m, pairs = pp.plan(self.repo)
        self.assertEqual([(h["file"], h["line"]) for h in pp.scan(self.repo, "HEAD", m, pairs)], [("core/acme_internal.md", 0)])

    def test_worktree_is_scanned_but_not_built(self):
        (self.repo / "core" / "draft.md").write_text("bob wrote this\n")       # untracked, in the working tree only
        self.assertEqual(self.run_main("scan", "--rev", "WORKTREE"), 1)
        self.assertEqual(self.run_main("scan"), 0)                              # HEAD does not have it
        with self.assertRaises(SystemExit):
            self.run_main("build", "--rev", "WORKTREE", "--out", str(self.out))

    def page(self, rel, status, extra=""):
        (self.repo / rel).parent.mkdir(parents=True, exist_ok=True)
        (self.repo / rel).write_text(f"---\ntitle: T\nstatus: {status}\n{extra}---\n\n# T\n")

    def commit(self):
        git(self.repo, "add", "-A"); git(self.repo, "commit", "-q", "-m", "docs")

    def test_docs_ready_pages_project_and_drafts_stay_out(self):
        # DEC-2026-11-02-09: ko is the source, en the default; draft pages are not published
        self.page("public/docs/ko/draft.md", "draft")
        self.page("public/docs/ko/guide.md", "ready")
        fp = pp.fingerprint((self.repo / "public/docs/ko/guide.md").read_bytes())
        self.page("public/docs/en/guide.md", "ready", f"translated_from: {fp}\n")
        self.commit()
        m, pairs = pp.plan(self.repo)
        self.assertEqual(m["_docs_problems"], [])
        dst = {d for _, d in pairs}
        self.assertIn("docs/guide.md", dst); self.assertIn("docs/ko/guide.md", dst)
        self.assertFalse(any("draft" in d for d in dst))

    def test_a_ready_ko_page_without_a_current_translation_blocks_the_build(self):
        self.page("public/docs/ko/guide.md", "ready")
        self.commit()
        self.assertEqual(self.run_main("build", "--out", str(self.out)), 1)          # no en page
        self.page("public/docs/en/guide.md", "ready", "translated_from: 000000000000\n")
        self.commit()
        m, _ = pp.plan(self.repo)
        self.assertIn("re-translate", m["_docs_problems"][0])                        # stale fingerprint
        fp = pp.fingerprint((self.repo / "public/docs/ko/guide.md").read_bytes())
        self.page("public/docs/en/guide.md", "ready", f"translated_from: {fp}\n")
        self.commit()
        self.assertEqual(self.run_main("build", "--out", str(self.out)), 0)
        self.assertTrue((self.out / "docs/guide.md").is_file())

    def test_docs_images_project_with_their_locale(self):
        # DEC-2026-11-02-10: files beside the pages (images/) go where their locale's pages go, drafts or not
        for rel in ("public/docs/ko/images/loop-ko.svg", "public/docs/en/images/loop.svg"):
            (self.repo / rel).parent.mkdir(parents=True, exist_ok=True); (self.repo / rel).write_text("<svg/>")
        self.commit()
        _, pairs = pp.plan(self.repo)
        dst = {d for _, d in pairs}
        self.assertIn("docs/ko/images/loop-ko.svg", dst); self.assertIn("docs/images/loop.svg", dst)

    def test_a_map_entry_can_place_a_whole_folder(self):
        (self.repo / "public/projection.yaml").write_text(MANIFEST.replace(
            "map: {public/README.md: README.md}", "map: {public/README.md: README.md, 'public/site/**': site/}"))
        for rel in ("public/site/package.json", "public/site/src/a.ts"):
            (self.repo / rel).parent.mkdir(parents=True, exist_ok=True); (self.repo / rel).write_text("{}")
        self.commit()
        _, pairs = pp.plan(self.repo)
        dst = {d for _, d in pairs}
        self.assertTrue({"site/package.json", "site/src/a.ts"} <= dst)

    def test_preview_writes_drafts_from_the_worktree_but_still_refuses_deny_hits(self):
        self.page("public/docs/ko/draft.md", "draft")                          # untracked, draft, no translation
        self.assertEqual(self.run_main("preview", "--out", str(self.out)), 0)
        self.assertTrue((self.out / "docs/ko/draft.md").is_file())
        self.assertTrue((self.out / "docs/draft.md").is_file())                # no en page yet: the ko draft stands in
        self.assertIn("preview: true", (self.out / ".strata-projection.yaml").read_text())
        (self.repo / "core" / "b.md").write_text("ask acme-internal\n")
        self.assertEqual(self.run_main("preview", "--out", str(self.out)), 1)

    def ready_pair(self, rel):
        """A ready ko page and its current en translation; returns the ko fingerprint."""
        self.page(f"public/docs/ko/{rel}", "ready", f"body: {rel}\n")
        fp = pp.fingerprint((self.repo / f"public/docs/ko/{rel}").read_bytes())
        self.page(f"public/docs/en/{rel}", "ready", f"translated_from: {fp}\n")
        return fp

    def test_ja_translations_fresh_stale_and_missing(self):
        # DEC-2026-12-08-04: ja · zh · es · fr are published only when current; otherwise reported, never blocking
        fresh = self.ready_pair("fresh.md")
        self.ready_pair("stale.md")
        self.ready_pair("missing.md")
        self.page("public/docs/ko/draft.md", "draft")                            # a draft is not counted anywhere
        self.page("public/docs/ja/fresh.md", "ready", f"translated_from: {fresh}\n")
        self.page("public/docs/ja/stale.md", "ready", "translated_from: 000000000000\n")
        (self.repo / "public/docs/ja/images").mkdir(parents=True)
        (self.repo / "public/docs/ja/images/a.svg").write_text("<svg/>")
        self.commit()
        m, pairs = pp.plan(self.repo)
        self.assertEqual(m["_docs_problems"], [])
        dst = {d for _, d in pairs}
        self.assertIn("docs/ja/fresh.md", dst)
        self.assertNotIn("docs/ja/stale.md", dst)
        self.assertNotIn("docs/ja/missing.md", dst)
        self.assertIn("docs/ja/images/a.svg", dst)
        self.assertIn("docs/stale.md", dst)                                         # the English page the site falls back to
        t = m["_docs_translations"]
        self.assertEqual(t["ja"], {"current": ["fresh.md"], "missing": ["missing.md"], "stale": ["stale.md"]})
        self.assertEqual(t["zh"]["missing"], ["fresh.md", "missing.md", "stale.md"])
        report = "\n".join(pp.translation_report(t))
        self.assertIn("ja: 1 of 3 pages translated, 1 missing, 1 stale", report)
        self.assertIn("stale    public/docs/ja/stale.md", report)
        self.assertEqual(self.run_main("build", "--out", str(self.out)), 0)        # stale and missing do not block
        self.assertTrue((self.out / "docs/ja/fresh.md").is_file())
        self.assertFalse((self.out / "docs/ja/stale.md").exists())

    def test_a_translation_not_marked_ready_is_stale(self):
        fp = self.ready_pair("guide.md")
        self.page("public/docs/fr/guide.md", "draft", f"translated_from: {fp}\n")
        self.commit()
        m, pairs = pp.plan(self.repo)
        self.assertEqual(m["_docs_translations"]["fr"]["stale"], ["guide.md"])
        self.assertNotIn("docs/fr/guide.md", {d for _, d in pairs})

    def test_preview_shows_every_translation_written(self):
        self.ready_pair("guide.md")
        self.page("public/docs/ja/guide.md", "ready", "translated_from: 000000000000\n")   # stale
        self.page("public/docs/es/extra.md", "draft")                                      # no source page
        self.assertEqual(self.run_main("preview", "--out", str(self.out)), 0)
        self.assertTrue((self.out / "docs/ja/guide.md").is_file())
        self.assertTrue((self.out / "docs/es/extra.md").is_file())

    def test_output_inside_the_repository_is_refused(self):
        with self.assertRaises(SystemExit):
            self.run_main("build", "--out", str(self.repo / "dist" / "pub"))


PLUGIN_MANIFEST = """include: ["core/**", "kb/**", "tools/**", "skills/**", "pyproject.toml", "uv.lock"]
exclude: []
deny:
  - {pattern: '\\bbob\\b', why: "author", allow: ["pyproject.toml", ".claude-plugin/plugin.json", ".claude-plugin/marketplace.json"]}
"""
SKILL = "---\nname: demo\ndescription: d\n---\n\n# demo\n\n```yaml\nskill:\n  id: demo\n```\n\nbody\n"


class PluginProjectionTest(unittest.TestCase):
    """build generates plugins/strata-kit (engine included) and the root .claude-plugin/marketplace.json from the
    projected tree, so the public repository is the marketplace for strata-kit@strata-kit (DEC-2026-12-09-08)."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        r = Path(self.tmp.name).resolve()
        self.repo, self.out = r / "dev", r / "pub"
        files = {"public/projection.yaml": PLUGIN_MANIFEST, "pyproject.toml": "[project]\nname = 'x'\nauthors = ['bob']\n",
                 "uv.lock": "version = 1\n", "core/roles/agent-roles.yaml": "roles:\n- {id: worker, quilt_role: developer, label: {en: Worker}, duty: {en: Does one task.}}\n",
                 "kb/__main__.py": "", "kb/tests/test_x.py": "", "skills/demo/SKILL.md": SKILL, "skills/demo/i18n/ko.md": "# demo\n\n본문\n",
                 "skills/registry.yaml": "routes: []\n"}
        for rel, text in files.items():
            (self.repo / rel).parent.mkdir(parents=True, exist_ok=True); (self.repo / rel).write_text(text)
        (self.repo / "tools").mkdir(exist_ok=True)
        for name in ("gen_claude_plugin.py", "plugin_run.sh", "wizard.py"):
            (self.repo / "tools" / name).write_bytes((KIT / "tools" / name).read_bytes())
        git(self.repo, "init", "-q"); git(self.repo, "add", "-A"); git(self.repo, "commit", "-q", "-m", "base")

    def tearDown(self):
        self.tmp.cleanup()

    def test_build_emits_the_plugin_and_the_marketplace(self):
        self.assertEqual(pp.main(["--repo", str(self.repo), "build", "--out", str(self.out)]), 0)
        market = json.loads((self.out / ".claude-plugin" / "marketplace.json").read_text())
        self.assertEqual(market["name"], "strata-kit")
        self.assertEqual([(e["name"], e["source"]) for e in market["plugins"]], [("strata-kit", "./plugins/strata-kit")])
        plugin = self.out / "plugins" / "strata-kit"
        self.assertEqual(json.loads((plugin / ".claude-plugin" / "plugin.json").read_text())["name"], "strata-kit")
        self.assertEqual(market["plugins"][0]["version"], "0.1.1")
        for rel in ("hooks/run.sh", "hooks/hooks.json", ".mcp.json", "kb/__main__.py", "tools/wizard.py", "pyproject.toml", "uv.lock",
                    "skills/demo/SKILL.md", "skills/demo/i18n/ko.md", "agents/strata-worker.md"):
            self.assertTrue((plugin / rel).is_file(), rel)
        self.assertFalse((plugin / "kb" / "tests").exists())
        self.assertIn("plugin: plugins/strata-kit", (self.out / ".strata-projection.yaml").read_text())

    def test_scan_covers_the_generated_plugin(self):
        m, pairs = pp.plan(self.repo)
        hits, counts = pp.plugin_scan(self.repo, "HEAD", m, pairs)
        self.assertEqual(hits, [])            # bob in the bundled pyproject.toml takes pyproject.toml's allow
        self.assertEqual(counts["skills"], 1)
        # a word only the generator writes is found in the generated files
        (self.repo / "public" / "projection.yaml").write_text(PLUGIN_MANIFEST + "  - {pattern: 'strata-kit adapter', why: stamp}\n")
        git(self.repo, "commit", "-qam", "stamp")
        m, pairs = pp.plan(self.repo)
        hits, _ = pp.plugin_scan(self.repo, "HEAD", m, pairs)
        self.assertIn("plugins/strata-kit/README.md", {h["file"] for h in hits})
        self.assertEqual(pp.main(["--repo", str(self.repo), "build", "--out", str(self.out)]), 1)


class ReleaseNotesTest(unittest.TestCase):
    """DEC-2026-12-18-01: every sync gets a release v<plugin version>; notes are drafted from the commits since the
    previous sync with internal references removed, and refused while they carry a deny pattern, an internal id, a
    TODO or only one language."""
    M = {"deny": [{"pattern": "acme[-_]internal", "why": "client"}]}
    GOOD = "Changes since the previous sync.\n\n- Worktrees are proposed when tasks can run in parallel.\n\n---\n\n- 병렬이 가능하면 작업 트리를 제안합니다.\n"

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        r = Path(self.tmp.name).resolve()
        self.dev, self.pub = r / "dev", r / "pub"
        self.dev.mkdir(); self.pub.mkdir()
        git(self.dev, "init", "-q")
        self.revs = []
        for i, subject in enumerate(["base", "kb worktree plan (오더 2026.12.17-01 task-02)", "fix (#79)"]):
            (self.dev / f"f{i}").write_text(str(i)); git(self.dev, "add", "-A"); git(self.dev, "commit", "-q", "-m", subject)
            self.revs.append(subprocess.run(["git", "-C", str(self.dev), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip())
        git(self.pub, "init", "-q")
        self.sync(self.revs[0], "0.1.1"); git(self.pub, "add", "-A"); git(self.pub, "commit", "-q", "-m", "sync 1")
        self.sync(self.revs[2], "0.1.3")   # the next sync, built but not committed

    def tearDown(self):
        self.tmp.cleanup()

    def sync(self, rev, version):
        (self.pub / pp.RECORD).write_text(f"source_revision: {rev}\n")
        d = self.pub / pp.PLUGIN_DIR / ".claude-plugin"; d.mkdir(parents=True, exist_ok=True)
        (d / "plugin.json").write_text(json.dumps({"version": version}))

    def test_clean_subject_drops_the_trailing_internal_references(self):
        self.assertEqual(pp.clean_subject("kb worktree plan (오더 2026.12.17-01 task-02)"), "kb worktree plan")
        self.assertEqual(pp.clean_subject("fix (#79)"), "fix")
        self.assertEqual(pp.clean_subject("skip hook entries (source: hook)"), "skip hook entries (source: hook)")

    def test_range_before_and_after_the_commit(self):
        self.assertEqual(pp.sync_range(self.pub), (self.revs[0], self.revs[2]))
        git(self.pub, "add", "-A"); git(self.pub, "commit", "-q", "-m", "sync 2")
        self.assertEqual(pp.sync_range(self.pub), (self.revs[0], self.revs[2]))
        self.assertEqual(pp.sync_range(self.pub, since=self.revs[1]), (self.revs[1], self.revs[2]))

    def test_draft_lists_cleaned_commits_and_is_refused_until_rewritten(self):
        draft = pp.notes_draft(self.dev, self.pub)
        self.assertIn("strata-kit 0.1.3", draft)
        self.assertIn("  - kb worktree plan\n", draft)
        self.assertNotIn("base", draft.split("commits (cleaned):")[1].split("-->")[0])   # only after the previous sync
        self.assertIn("draft marker left in: 'TODO'", pp.check_notes(draft, self.M))

    def test_check_notes(self):
        self.assertEqual(pp.check_notes(self.GOOD, self.M), [])
        self.assertEqual(pp.check_notes("<!-- DEC-2026-12-18-01 -->\n" + self.GOOD, self.M), [])   # comments are not published
        for bad, why in [(" See #78.", "pull request number"), (" Order 2026.12.17-01.", "order id"),
                         (" DEC-2026-12-18-01", "decision id"), (" acme-internal", "deny pattern")]:
            self.assertTrue(any(p.startswith(why) for p in pp.check_notes(self.GOOD + bad, self.M)), bad)
        self.assertIn("no Korean part", pp.check_notes("Changes since the previous sync.", self.M))

    def test_release_refuses_an_uncommitted_sync_and_prints_without_publish(self):
        notes = Path(self.tmp.name) / "notes.md"; notes.write_text(self.GOOD)
        self.assertEqual(pp.release(self.dev, self.pub, notes, self.M, publish=False), 1)
        git(self.pub, "add", "-A"); git(self.pub, "commit", "-q", "-m", "sync 2")
        git(self.pub, "remote", "add", "origin", "git@example:team/kit.git")
        self.assertEqual(pp.release(self.dev, self.pub, notes, self.M, publish=False), 0)
        self.assertEqual(pp.released_version(self.pub, "HEAD"), "0.1.3")
        self.assertEqual(pp.remote_slug(self.pub), "team/kit")


if __name__ == "__main__":
    unittest.main()
