"""CycloneDX reader (order 2026.11.11-01 task-03): item columns, direct · transitive · unknown and via, read from the
standard fields alone. Fixtures under fixtures/security/sbom are real SBOMs cut down: repo.cdx.json is what the SBOM
image makes (a repository with five own packages), svc-a/svc-b are what the CycloneDX Gradle plugin makes."""
from __future__ import annotations

import contextlib
import hashlib
import io
import json
import os
import shutil
import tempfile
import unittest
from collections import Counter
from datetime import date
from pathlib import Path

import yaml

from kb.security import inventory as I
from kb.security import sbom
from kb.security.generators import lockfile as L

FIX = Path(__file__).parent / "fixtures" / "security" / "sbom"
REPO, SVC_A, SVC_B = FIX / "repo.cdx.json", FIX / "svc-a.cdx.json", FIX / "svc-b.cdx.json"
TOOLS = "pkg:npm/demo-tools@0.1.0"


def by_name(items):
    return {i["name"]: i for i in items}


def variant(tmp: str, src: Path, change, name: str = "variant.cdx.json") -> Path:
    doc = json.loads(src.read_text(encoding="utf-8"))
    change(doc)
    p = Path(tmp) / name
    p.write_text(json.dumps(doc), encoding="utf-8")
    return p


class ImageFile(unittest.TestCase):
    """A file the SBOM image made: metadata.component is the repository, its own packages are nested in it."""

    def setUp(self):
        self.items = L.generate([REPO], None, "repo")
        self.n = by_name(self.items)

    def test_own_packages_are_not_items(self):
        self.assertEqual(len(self.items), 17)
        self.assertFalse({"acme/demo", "demo", "demo/tailnet", "demo-console", "demo-tools"} & set(self.n))

    def test_every_item_has_the_columns(self):
        for i in self.items:
            for k in ("name", "version", "environment", "kind", "source", "identifier", "ecosystem", "package_manager", "manifest", "depth"):
                self.assertTrue(i.get(k), (i["name"], k))
            self.assertIn(i["depth"], ("direct", "transitive", "unknown"))
            self.assertEqual("via" in i, i["depth"] == "transitive", i["name"])

    def test_ecosystem_is_the_purl_type_and_manager_comes_from_the_location(self):
        self.assertEqual(Counter((i["ecosystem"], i["package_manager"]) for i in self.items),
                         Counter({("cargo", "cargo"): 5, ("golang", "go"): 4, ("npm", "npm"): 8}))
        self.assertEqual(self.n["serde"]["manifest"], ["console/src-tauri/Cargo.lock"])
        self.assertEqual(self.n["golang.org/x/sys"]["manifest"], ["go.mod", "tailnet/go.mod"])     # every location
        self.assertEqual({i["source"] for i in self.items}, {"osv"})
        self.assertEqual(self.n["serde"]["identifier"], "pkg:cargo/serde@1.0.229")
        self.assertEqual(self.n["golang.org/x/sys"]["version"], "v0.36.0")

    def test_a_scoped_name_keeps_its_scope(self):
        self.assertEqual(self.n["@types/react"]["identifier"], "pkg:npm/%40types/react@19.3.0")
        self.assertEqual(self.n["react"]["identifier"], "pkg:npm/react@19.3.1")

    def test_direct_is_what_the_own_packages_point_at(self):
        """Per ecosystem, the direct items are exactly the dependsOn of the own packages (what the manifests list)."""
        doc = json.loads(REPO.read_text(encoding="utf-8"))
        own = {c["bom-ref"] for c in doc["metadata"]["component"]["components"]}
        written = {r for d in doc["dependencies"] if d["ref"] in own for r in d["dependsOn"] if r not in own}
        direct = [i for i in self.items if i["depth"] == "direct"]
        self.assertEqual(len(direct), len(written))
        self.assertEqual(Counter(i["ecosystem"] for i in direct), Counter({"cargo": 2, "golang": 3, "npm": 5}))
        self.assertEqual({i["name"] for i in direct}, {"serde", "serde_json", "github.com/expr-lang/expr", "golang.org/x/sys",
                                                       "tailscale.com", "react", "react-dom", "@types/react", "yaml", "@cyclonedx/cdxgen"})
        self.assertEqual(Counter(i["depth"] for i in self.items), Counter({"direct": 10, "transitive": 7}))

    def test_an_own_package_another_one_depends_on_is_not_a_dependency(self):
        """demo/tailnet depends on demo (same repository): demo is no item, and tailnet's outside one is direct."""
        self.assertEqual(self.n["tailscale.com"]["depth"], "direct")
        self.assertNotIn("demo", {v for i in self.items for v in i.get("via", [])})

    def test_transitive_items_name_the_direct_ones_that_pull_them_in(self):
        self.assertEqual(self.n["filippo.io/edwards25519"]["via"], ["tailscale.com"])
        self.assertEqual(self.n["csstype"]["via"], ["@types/react"])
        self.assertEqual(self.n["scheduler"]["via"], ["react-dom"])
        self.assertEqual(self.n["@babel/parser"]["via"], ["@cyclonedx/cdxgen"])
        self.assertEqual(self.n["itoa"]["via"], ["serde_json"])
        self.assertEqual(self.n["serde_derive"]["via"], ["serde", "serde_json"])     # through serde and through serde_core; sorted
        for i in self.items:
            if i["depth"] == "transitive":
                self.assertTrue(i["via"], i["name"])

    def test_direct_wins_when_also_reached_through_another(self):
        for name in ("react", "yaml", "serde"):                                     # react-dom → react, cdxgen → yaml, serde_json → serde
            self.assertEqual(self.n[name]["depth"], "direct")
            self.assertNotIn("via", self.n[name])


class Unknown(unittest.TestCase):
    """What the file does not settle is unknown, never guessed."""

    def test_no_dependency_graph(self):
        with tempfile.TemporaryDirectory() as d:
            for change in (lambda doc: doc.pop("dependencies"), lambda doc: doc.update(dependencies=[])):
                items = L.generate([variant(d, REPO, change)], None, "repo")
                self.assertEqual(Counter(i["depth"] for i in items), Counter({"unknown": 17}))
                self.assertFalse([i for i in items if "via" in i])
        items = L.generate([FIX.parent / "sbom.cdx.json"], "maven", "repo")          # components only, another tool
        self.assertEqual({i["depth"] for i in items}, {"unknown"})

    def test_package_that_compositions_call_unknown(self):
        """demo-tools is unknown: what only it reaches is unknown although its dependsOn is there."""
        def change(doc):
            doc["compositions"] = [{"aggregate": "complete", "dependencies": [r for r in doc["compositions"][0]["dependencies"] if r != TOOLS]},
                                   {"aggregate": "unknown", "dependencies": [TOOLS]}]
        with tempfile.TemporaryDirectory() as d:
            n = by_name(L.generate([variant(d, REPO, change)], None, "repo"))
        for name in ("yaml", "@cyclonedx/cdxgen", "@babel/parser"):
            self.assertEqual(n[name]["depth"], "unknown", name)
            self.assertNotIn("via", n[name])
        self.assertEqual(n["react"]["depth"], "direct")                              # the settled packages are untouched
        self.assertEqual(n["scheduler"]["via"], ["react-dom"])
        self.assertEqual(Counter(i["depth"] for i in n.values()), Counter({"direct": 8, "transitive": 6, "unknown": 3}))

    def test_unknown_package_does_not_hide_what_a_settled_one_settles(self):
        """yaml is also written in demo-console's manifest: direct there, whatever the unknown package says."""
        def change(doc):
            doc["compositions"] = [{"aggregate": "unknown", "dependencies": [TOOLS]}]
            next(x for x in doc["dependencies"] if x["ref"] == "pkg:npm/demo-console@0.1.0")["dependsOn"].append("pkg:npm/yaml@2.9.1")
        with tempfile.TemporaryDirectory() as d:
            n = by_name(L.generate([variant(d, REPO, change)], None, "repo"))
        self.assertEqual(n["yaml"]["depth"], "direct")
        self.assertEqual(n["@cyclonedx/cdxgen"]["depth"], "unknown")

    def test_component_nothing_reaches(self):
        def change(doc):
            doc["components"].append({"type": "library", "bom-ref": "pkg:npm/left-pad@1.3.0", "name": "left-pad", "version": "1.3.0", "purl": "pkg:npm/left-pad@1.3.0"})
        with tempfile.TemporaryDirectory() as d:
            n = by_name(L.generate([variant(d, REPO, change)], None, "repo"))
        self.assertEqual(n["left-pad"]["depth"], "unknown")
        self.assertEqual(n["left-pad"]["package_manager"], "npm")                    # no location: the purl type
        self.assertNotIn("manifest", n["left-pad"])

    def test_tool_properties_are_not_read(self):
        """A property that claims otherwise changes nothing: only the graph decides."""
        def change(doc):
            for c in doc["components"]:
                c["properties"] = [{"name": "tool:indirect", "value": "true"}, {"name": "tool:direct", "value": "false"}]
        with tempfile.TemporaryDirectory() as d:
            changed = L.generate([variant(d, REPO, change, REPO.name)], None, "repo")
        self.assertEqual(changed, L.generate([REPO], None, "repo"))


class PackageManager(unittest.TestCase):
    def test_file_name_table(self):
        table = {"package-lock.json": "npm", "pnpm-lock.yaml": "pnpm", "yarn.lock": "yarn", "Cargo.lock": "cargo", "go.mod": "go", "uv.lock": "uv",
                 "poetry.lock": "poetry", "build.gradle": "gradle", "build.gradle.kts": "gradle", "gradle.lockfile": "gradle"}
        for name, manager in table.items():
            self.assertEqual(L.package_manager([f"apps/web/{name}"], "x"), manager)
            self.assertEqual(L.package_manager([name], "x"), manager)

    def test_falls_back_to_the_purl_type(self):
        self.assertEqual(L.package_manager([], "maven"), "maven")                    # not "gradle": nothing says so
        self.assertEqual(L.package_manager(["docs/readme.md"], "npm"), "npm")
        self.assertEqual(L.package_manager(["a/package-lock.json", "b/pnpm-lock.yaml", "c/package-lock.json"], "npm"), "npm,pnpm")

    def test_purl_type(self):
        self.assertEqual(L.purl_type("pkg:cargo/serde@1.0.229"), "cargo")
        self.assertEqual(L.purl_type("pkg:Maven/org.x/y@1?type=jar"), "maven")
        self.assertIsNone(L.purl_type(None))
        self.assertIsNone(L.purl_type("serde"))


class OtherTool(unittest.TestCase):
    """The Gradle plugin's files: no nested own packages, so the root alone is the own package; no locations."""

    def test_one_file(self):
        items = L.generate([SVC_A], "maven", "repo", internal_groups=["io.example.internal"])
        n = by_name(items)
        self.assertEqual(set(n), {"kotlin-stdlib", "annotations", "reactor-kotlin-extensions", "reactor-core", "commons"})   # the root is no item
        self.assertEqual({k: v["depth"] for k, v in n.items()}, {"kotlin-stdlib": "direct", "reactor-kotlin-extensions": "direct", "commons": "direct",
                                                                 "annotations": "transitive", "reactor-core": "transitive"})
        self.assertEqual(n["annotations"]["via"], ["commons", "kotlin-stdlib"])
        self.assertEqual(n["reactor-core"]["via"], ["reactor-kotlin-extensions"])
        self.assertEqual({(i["ecosystem"], i["package_manager"]) for i in items}, {("maven", "maven")})
        self.assertFalse([i for i in items if "manifest" in i])
        self.assertEqual(n["kotlin-stdlib"]["identifier"], "pkg:maven/org.jetbrains.kotlin/kotlin-stdlib@2.4.0?type=jar")   # the purl as it is
        self.assertEqual((n["kotlin-stdlib"]["source"], n["kotlin-stdlib"]["file"]), ("osv", "svc-a.cdx.json"))
        self.assertEqual((n["commons"]["identifier"], n["commons"]["source"], n["commons"]["internal"], n["commons"]["group"]),
                         ("none", "internal-build", True, "io.example.internal"))    # internal_group_prefixes as before

    def test_merged_files_direct_in_any_file_is_direct_and_via_is_the_union(self):
        items = L.generate([SVC_A, SVC_B], "maven", "repo", internal_groups=["io.example.internal"])
        n = by_name(items)
        self.assertEqual(len(items), 7)                                              # each component once
        both = ["svc-a.cdx.json", "svc-b.cdx.json"]
        self.assertEqual((n["kotlin-stdlib"]["depth"], n["kotlin-stdlib"]["files"]), ("direct", both))     # direct in a, transitive in b
        self.assertEqual((n["reactor-core"]["depth"], n["reactor-core"]["files"]), ("direct", both))       # transitive in a, direct in b
        self.assertNotIn("via", n["kotlin-stdlib"])
        self.assertNotIn("via", n["reactor-core"])
        self.assertEqual(n["annotations"]["depth"], "transitive")
        self.assertEqual(n["annotations"]["via"], ["commons", "jackson-module-kotlin", "kotlin-stdlib"])   # a: commons, kotlin-stdlib · b: jackson-module-kotlin
        self.assertEqual(n["kotlin-reflect"]["via"], ["jackson-module-kotlin"])
        self.assertEqual(n["kotlin-reflect"]["file"], "svc-b.cdx.json")
        self.assertNotIn("files", n["kotlin-reflect"])
        swapped = by_name(L.generate([SVC_B, SVC_A], "maven", "repo", internal_groups=["io.example.internal"]))
        for name in n:
            self.assertEqual((swapped[name]["depth"], swapped[name].get("via")), (n[name]["depth"], n[name].get("via")), name)

    def test_merge_with_a_file_that_has_no_graph_keeps_what_the_other_settles(self):
        with tempfile.TemporaryDirectory() as d:
            bare = variant(d, SVC_B, lambda doc: doc.pop("dependencies"), "svc-b.cdx.json")
            n = by_name(L.generate([bare, SVC_A], "maven", "repo"))
        self.assertEqual(n["kotlin-stdlib"]["depth"], "direct")
        self.assertEqual(n["annotations"]["via"], ["commons", "kotlin-stdlib"])
        self.assertEqual(n["kotlin-reflect"]["depth"], "unknown")


class MadeResult(unittest.TestCase):
    """A registry target of kind sbom without sources reads the result `sbom make` placed under .kb."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.vault = Path(self.tmp) / "vault"
        (self.vault / "security").mkdir(parents=True)
        self.target = {"project": "demo", "environment": "repo", "kind": "sbom", "checkout": "{workspace}/demo", "ref": "origin/main"}
        (self.vault / "security" / "registry.yaml").write_text(yaml.safe_dump({"targets": [self.target]}), encoding="utf-8")
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)

    def place(self):
        p = sbom.result_path(self.vault, "demo", "repo")
        p.parent.mkdir(parents=True)
        shutil.copy(REPO, p)
        return p

    def cli(self, *args):
        out, old = io.StringIO(), os.environ.get("STRATA_VAULT")
        os.environ["STRATA_VAULT"] = str(self.vault)
        try:
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
                rc = I.main(["inventory", *args])
        finally:
            if old is None:
                os.environ.pop("STRATA_VAULT", None)
            else:
                os.environ["STRATA_VAULT"] = old
        return rc, out.getvalue()

    def test_reads_the_made_result(self):
        p = self.place()
        self.assertEqual(I.source_paths(self.target, self.vault), [p])
        items = I.generate(self.target, self.vault, {})
        self.assertEqual(Counter(i["depth"] for i in items), Counter({"direct": 10, "transitive": 7}))
        self.assertEqual({i["file"] for i in items}, {"repo.cdx.json"})

    def test_no_result_yet_is_shown_not_an_empty_list(self):
        with self.assertRaises(FileNotFoundError) as e:
            I.generate(self.target, self.vault, {})
        self.assertIn("원본 파일 없음", str(e.exception))
        self.assertIn(str(sbom.result_path(self.vault, "demo", "repo")), str(e.exception))
        rc, out = self.cli("--project", "demo", "--env", "repo", "--write")
        self.assertEqual(rc, 1)
        self.assertIn("! demo/repo: 원본 파일 없음", out)
        self.assertFalse(I.inventory_path(self.vault, "demo", "repo").exists())      # nothing written, no empty list

    def test_write_keeps_the_columns(self):
        self.place()
        rc, out = self.cli("--project", "demo", "--env", "repo", "--write", "--today", "2026-11-11")
        self.assertEqual(rc, 1, out)                                                 # all new against no file
        doc = yaml.safe_load(I.inventory_path(self.vault, "demo", "repo").read_text(encoding="utf-8"))
        self.assertEqual(doc["counts"]["items"], 17)
        self.assertEqual(doc["source_ref"], ["vault/.kb/security/sbom/demo/repo.cdx.json"])
        n = by_name(doc["items"])
        self.assertEqual(n["csstype"], {"name": "csstype", "version": "3.2.3", "environment": "repo", "kind": "library", "source": "osv",
                                        "identifier": "pkg:npm/csstype@3.2.3", "ecosystem": "npm", "package_manager": "npm",
                                        "manifest": ["console/package-lock.json"], "depth": "transitive", "via": ["@types/react"], "file": "repo.cdx.json",
                                        "updated_at": "2026-11-10T12:00:00+09:00", "updated_basis": "first-seen"})
        rc, out = self.cli("--project", "demo", "--env", "repo")
        self.assertEqual((rc, out.strip()), (0, "demo/repo: 차이 없음"))

    def test_target_with_sources_still_reads_its_sources(self):
        self.place()
        target = {**self.target, "sources": [str(SVC_A)]}
        self.assertEqual(I.source_paths(target, self.vault), [SVC_A])
        self.assertEqual({i["file"] for i in I.generate(target, self.vault, {})}, {"svc-a.cdx.json"})


COMMITTED = "2026-11-10T12:00:00+09:00"      # the fixture's pedigree.commits[0].committer.timestamp
LATER = "2026-11-12T09:30:00+09:00"
COMMIT_A, COMMIT_B = "0123456789abcdef0123456789abcdef01234567", "89abcdef0123456789abcdef0123456789abcdef"


def next_commit(bump: dict[str, str] | None = None, add: list[tuple[str, str]] = (), drop: tuple[str, ...] = ()):
    """The repository one commit later: some npm components at another version, some new, some gone."""
    def change(doc):
        root = doc["metadata"]["component"]
        root["version"] = COMMIT_B
        root["pedigree"]["commits"][0].update(uid=COMMIT_B, committer={"timestamp": LATER})
        doc["metadata"]["timestamp"] = "2026-11-12T01:00:00Z"
        renamed = {}

        def shown(c):
            return f"{c['group']}/{c['name']}" if c.get("group") else c["name"]
        for c in doc["components"]:
            if shown(c) in (bump or {}):
                new = c["purl"].rsplit("@", 1)[0] + "@" + bump[shown(c)]
                renamed[c["bom-ref"]] = new
                c.update({"version": bump[shown(c)], "purl": new, "bom-ref": new})
        doc["components"] = [c for c in doc["components"] if shown(c) not in drop]
        for name, version in add:
            ref = f"pkg:npm/{name}@{version}"
            doc["components"].append({"type": "library", "bom-ref": ref, "name": name, "version": version, "purl": ref})
        for d in doc["dependencies"]:
            d["ref"] = renamed.get(d["ref"], d["ref"])
            d["dependsOn"] = [renamed.get(r, r) for r in d.get("dependsOn", [])]
    return change


class Listed(unittest.TestCase):
    """A temporary vault; the inventory command run through its main."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.vault = Path(self.tmp) / "vault"
        (self.vault / "security").mkdir(parents=True)
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.made = {"project": "demo", "environment": "repo", "kind": "sbom", "checkout": "{workspace}/demo", "ref": "origin/main"}
        self.register(self.made)

    def register(self, *targets):
        (self.vault / "security" / "registry.yaml").write_text(yaml.safe_dump({"targets": list(targets)}), encoding="utf-8")

    def place(self, src: Path = REPO, change=None, log: bool = True, made_at: str = "2026-11-11T00:10:00Z") -> Path:
        """Put a result where `sbom make` puts it, with its log line."""
        p = sbom.result_path(self.vault, "demo", "repo")
        p.parent.mkdir(parents=True, exist_ok=True)
        doc = json.loads(src.read_text(encoding="utf-8"))
        if change:
            change(doc)
        p.write_text(json.dumps(doc), encoding="utf-8")
        if log:
            root = doc["metadata"]["component"]
            rec = {"made_at": made_at, "commit": root["version"], "committed_at": root["pedigree"]["commits"][0]["committer"]["timestamp"],
                   "image": "strata-sbom:0123456789ab", "network": "on", "components": len(doc["components"]),
                   "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
            with open(sbom.log_path(self.vault, "demo", "repo"), "a", encoding="utf-8") as f:
                f.write(json.dumps(rec) + "\n")
        return p

    def cli(self, *args):
        out, old = io.StringIO(), os.environ.get("STRATA_VAULT")
        os.environ["STRATA_VAULT"] = str(self.vault)
        try:
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
                rc = I.main(["inventory", *args])
        finally:
            if old is None:
                os.environ.pop("STRATA_VAULT", None)
            else:
                os.environ["STRATA_VAULT"] = old
        return rc, out.getvalue()

    def write(self, project="demo", env="repo", today="2026-11-11"):
        rc, out = self.cli("--project", project, "--env", env, "--write", "--today", today)
        return yaml.safe_load(I.inventory_path(self.vault, project, env).read_text(encoding="utf-8")), out

    def stamps(self, doc):
        return {(i["name"], i["version"]): (i.get("updated_at"), i.get("updated_basis")) for i in doc["items"]}


class UpdatedAt(Listed):
    """When each item came to its version: kept from the list before, else the commit time of the SBOM now."""

    def test_first_sbom_is_first_seen_at_the_commit_time(self):
        self.place()
        doc, _ = self.write()
        self.assertEqual(len(doc["items"]), 17)
        self.assertEqual(set(self.stamps(doc).values()), {(COMMITTED, "first-seen")})
        self.assertEqual(list(doc["items"][0])[-2:], ["updated_at", "updated_basis"])          # after the columns that were there

    def test_only_the_changed_version_and_the_new_item_get_the_new_time(self):
        self.place()
        first, _ = self.write()
        self.place(change=next_commit(bump={"react": "19.3.2"}, add=[("left-pad", "1.3.0")], drop=("itoa",)))
        second, out = self.write(today="2026-11-12")
        self.assertIn("~ react 19.3.1 → 19.3.2", out)
        was, now = self.stamps(first), self.stamps(second)
        self.assertEqual(now[("react", "19.3.2")], (LATER, "changed"))
        self.assertEqual(now[("left-pad", "1.3.0")], (LATER, "changed"))
        rest = {k: v for k, v in now.items() if k[0] not in ("react", "left-pad")}
        self.assertEqual(len(rest), 15)
        self.assertEqual(rest, {k: v for k, v in was.items() if k[0] not in ("react", "itoa")})  # every other item: untouched
        self.assertEqual(set(rest.values()), {(COMMITTED, "first-seen")})

    def test_a_changed_time_is_kept_by_the_next_list(self):
        self.place()
        self.write()
        self.place(change=next_commit(bump={"react": "19.3.2"}))
        second, _ = self.write(today="2026-11-12")

        def third(doc):
            next_commit(bump={"react": "19.3.2"})(doc)
            doc["metadata"]["component"]["pedigree"]["commits"][0]["committer"]["timestamp"] = "2026-11-13T08:00:00+09:00"
        self.place(change=third)
        doc, out = self.write(today="2026-11-13")
        self.assertIn("차이 없음", out)
        self.assertEqual(self.stamps(doc), self.stamps(second))
        self.assertEqual(self.stamps(doc)[("react", "19.3.2")], (LATER, "changed"))
        self.assertEqual(doc["sbom"]["committed_at"], "2026-11-13T08:00:00+09:00")               # the head moves, the items do not

    def test_list_that_came_from_lockfiles_has_no_times_so_all_are_first_seen(self):
        self.place()
        items = [{k: v for k, v in i.items()} for i in I.generate(self.made, self.vault, {})]
        items[0]["version"] = "0.0.1"                                                           # even one at another version
        I.write_inventory(I.inventory_path(self.vault, "demo", "repo"), "demo", "repo", items, ["demo/go.sum"], date(2026, 11, 9))
        doc, _ = self.write()
        self.assertEqual(set(self.stamps(doc).values()), {(COMMITTED, "first-seen")})

    def test_same_key_at_two_versions_is_looked_at_with_its_version(self):
        self.place()
        self.write()
        self.place(change=next_commit(add=[("csstype", "2.6.21")]))                               # a second csstype beside 3.2.3
        doc, _ = self.write(today="2026-11-12")
        now = self.stamps(doc)
        self.assertEqual(now[("csstype", "3.2.3")], (COMMITTED, "first-seen"))
        self.assertEqual(now[("csstype", "2.6.21")], (LATER, "changed"))
        self.place(change=next_commit(drop=("csstype",), add=[("csstype", "2.6.21")]))            # then only the second stays
        doc, _ = self.write(today="2026-11-13")
        self.assertEqual(self.stamps(doc)[("csstype", "2.6.21")], (LATER, "changed"))             # kept, not stamped again
        self.assertEqual(len(doc["items"]), 17)

    def test_item_that_was_there_without_a_time_is_first_seen_not_changed(self):
        old = [{"name": "a", "version": "1", "identifier": "pkg:npm/a@1", "updated_at": COMMITTED, "updated_basis": "first-seen"},
               {"name": "b", "version": "1", "identifier": "pkg:npm/b@1", "updated_basis": "unknown"}]
        new = [{"name": n, "version": v, "identifier": f"pkg:npm/{n}@{v}"} for n, v in (("a", "1"), ("b", "1"), ("b", "2"), ("c", "1"))]
        got = {(i["name"], i["version"]): (i.get("updated_at"), i["updated_basis"]) for i in I.stamp(old, new, LATER)}
        self.assertEqual(got, {("a", "1"): (COMMITTED, "first-seen"), ("b", "1"): (LATER, "first-seen"),
                               ("b", "2"): (LATER, "changed"), ("c", "1"): (LATER, "changed")})

    def test_file_without_a_commit_time_gets_no_time_made_up(self):
        """Another tool's files (no pedigree): no updated_at at all, and the basis says so."""
        self.register({"project": "api", "environment": "repo", "kind": "sbom", "ecosystem": "maven", "sources": [str(SVC_A), str(SVC_B)],
                       "internal_group_prefixes": ["io.example.internal"]})
        doc, _ = self.write(project="api")
        self.assertEqual(len(doc["items"]), 7)
        for i in doc["items"]:
            self.assertNotIn("updated_at", i)
            self.assertEqual(i["updated_basis"], "unknown")
        text = I.inventory_path(self.vault, "api", "repo").read_text(encoding="utf-8")
        self.assertNotIn("2026-11-11T", text)                                                    # the day it was listed is not passed off as a time
        again, out = self.write(project="api", today="2026-11-12")
        self.assertIn("차이 없음", out)
        self.assertEqual(again["items"], doc["items"])

    def test_times_kept_when_a_later_file_has_no_commit_time(self):
        old = [{"name": "a", "version": "1", "identifier": "pkg:npm/a@1", "updated_at": COMMITTED, "updated_basis": "changed"}]
        new = [{"name": "a", "version": "1", "identifier": "pkg:npm/a@1"}, {"name": "b", "version": "1", "identifier": "pkg:npm/b@1"}]
        got = I.stamp(old, new, None)
        self.assertEqual((got[0]["updated_at"], got[0]["updated_basis"]), (COMMITTED, "changed"))
        self.assertEqual((got[1].get("updated_at"), got[1]["updated_basis"]), (None, "unknown"))
        self.assertNotIn("updated_at", got[1])

    def test_without_write_the_output_looks_at_key_and_version_only(self):
        self.place()
        self.write()
        self.assertEqual(self.cli("--project", "demo", "--env", "repo"), (0, "demo/repo: 차이 없음\n"))
        before = I.inventory_path(self.vault, "demo", "repo").read_bytes()
        self.place(change=next_commit(bump={"react": "19.3.2"}))
        rc, out = self.cli("--project", "demo", "--env", "repo")
        self.assertEqual((rc, out), (1, "demo/repo: +0 -0 ~1\n  ~ react 19.3.1 → 19.3.2\n"))
        self.assertEqual(I.inventory_path(self.vault, "demo", "repo").read_bytes(), before)       # and nothing is written


class Head(Listed):
    """The list says which commit its SBOM is of, when that was made, and how."""

    def test_made_target_head_comes_from_the_file_and_the_made_log(self):
        self.place()
        doc, _ = self.write()
        root = json.loads(REPO.read_text(encoding="utf-8"))["metadata"]
        self.assertEqual(doc["sbom"], {"repo": "acme/demo", "commit": root["component"]["version"], "committed_at": COMMITTED,
                                       "generated_at": root["timestamp"], "made_by": "image", "image": "strata-sbom:0123456789ab",
                                       "network": "on", "last_made_at": "2026-11-11T00:10:00Z"})
        self.assertEqual(doc["sbom"]["commit"], COMMIT_A)
        self.assertEqual(list(doc), ["project", "environment", "origin", "generated_at", "source_ref", "sbom", "counts", "items"])
        self.assertEqual(doc["generated_at"], "2026-11-11")                                      # the list's own day stays where it was

    def test_head_follows_the_next_commit(self):
        self.place()
        self.write()
        self.place(change=next_commit(bump={"react": "19.3.2"}), made_at="2026-11-12T00:10:00Z")
        doc, _ = self.write(today="2026-11-12")
        self.assertEqual((doc["sbom"]["commit"], doc["sbom"]["committed_at"], doc["sbom"]["last_made_at"]), (COMMIT_B, LATER, "2026-11-12T00:10:00Z"))

    def test_result_without_its_log_line_says_nothing_of_image_and_network(self):
        self.place(log=False)
        doc, _ = self.write()
        self.assertEqual((doc["sbom"]["made_by"], doc["sbom"]["image"], doc["sbom"]["network"], doc["sbom"]["last_made_at"]), ("image", None, None, None))
        self.assertEqual(doc["sbom"]["commit"], COMMIT_A)

    def test_sources_target_is_made_by_file_and_what_the_files_lack_is_empty(self):
        self.register({"project": "api", "environment": "repo", "kind": "sbom", "ecosystem": "maven", "sources": [str(SVC_A), str(SVC_B)]})
        self.place()                                                                             # another target's made log is not borrowed
        doc, _ = self.write(project="api")
        head = doc["sbom"]
        self.assertEqual({k: head[k] for k in sbom.HEAD_FIELDS},
                         {"repo": None, "commit": None, "committed_at": None, "generated_at": "2026-11-10T03:51:43Z", "made_by": "file",
                          "image": None, "network": None, "last_made_at": None})
        self.assertEqual(head["files"], [{"file": "svc-a.cdx.json", "repo": None, "commit": None, "committed_at": None, "generated_at": "2026-11-10T03:51:43Z"},
                                         {"file": "svc-b.cdx.json", "repo": None, "commit": None, "committed_at": None, "generated_at": "2026-11-10T03:51:43Z"}])

    def test_files_that_do_not_agree_leave_the_value_empty_and_are_listed(self):
        with tempfile.TemporaryDirectory() as d:
            b = variant(d, SVC_B, lambda doc: doc["metadata"].update(timestamp="2026-11-10T04:00:00Z"), "svc-b.cdx.json")
            head = sbom.head(self.vault, {"project": "api", "environment": "repo", "kind": "sbom", "sources": ["x"]}, [SVC_A, b])
        self.assertIsNone(head["generated_at"])
        self.assertEqual([f["generated_at"] for f in head["files"]], ["2026-11-10T03:51:43Z", "2026-11-10T04:00:00Z"])

    def test_read_head_takes_only_what_the_standard_fields_say(self):
        self.assertEqual(sbom.read_head(REPO), {"repo": "acme/demo", "commit": COMMIT_A, "committed_at": COMMITTED, "generated_at": "2026-11-11T00:00:00Z"})
        self.assertEqual(sbom.read_head(SVC_A), {"repo": None, "commit": None, "committed_at": None, "generated_at": "2026-11-10T03:51:43Z"})   # "0.5.0" is no commit
        self.assertEqual(sbom.read_head(FIX / "nowhere.json"), dict.fromkeys(sbom.HEAD_FILE_FIELDS))


class OtherKindsUntouched(Listed):
    """Lists that are not of kind sbom: not one byte differs — no `sbom:` head, no times on the items."""

    def test_lockfile_list_is_byte_for_byte_what_it_was(self):
        lock = FIX.parent / "uv.lock"
        self.register({"project": "py", "environment": "repo", "kind": "lockfile", "sources": [str(lock)], "ecosystem": "pypi"})
        self.write(project="py")
        got = I.inventory_path(self.vault, "py", "repo").read_text(encoding="utf-8")
        items = L.generate([lock], "pypi", "repo")
        doc = {"project": "py", "environment": "repo", "origin": "generated", "generated_at": "2026-11-11", "source_ref": [str(lock)],
               "counts": {"items": len(items), "blind_candidates": 0}, "items": items}
        self.assertEqual(got, "# 대상 목록 — 생성본. 손으로 고치지 않는다: python3 -m kb security inventory --write (DEC-2026-11-03-05)\n"
                         + yaml.safe_dump(doc, allow_unicode=True, sort_keys=False, width=200))
        self.assertNotIn("updated_", got)
        self.assertNotIn("sbom:", got)

    def test_lockfile_list_does_not_take_times_from_a_list_that_had_them(self):
        lock = FIX.parent / "uv.lock"
        self.register({"project": "py", "environment": "repo", "kind": "lockfile", "sources": [str(lock)], "ecosystem": "pypi"})
        stamped = I.stamp([], L.generate([lock], "pypi", "repo"), COMMITTED)
        I.write_inventory(I.inventory_path(self.vault, "py", "repo"), "py", "repo", stamped, ["x"], date(2026, 11, 9), sbom_head={"commit": COMMIT_A})
        doc, _ = self.write(project="py")
        self.assertNotIn("sbom", doc)
        self.assertFalse([i for i in doc["items"] if "updated_at" in i or "updated_basis" in i])


class NotMadeToday(Listed):
    """A day the SBOM could not be made: the result of before is read again, the list stays, the head says since when."""

    def test_old_result_keeps_the_list_and_shows_the_last_made_time(self):
        self.place(made_at="2026-11-09T00:10:00Z")
        first, _ = self.write(today="2026-11-09")
        doc, out = self.write(today="2026-11-11")                                                # two days later, nothing new was made
        self.assertIn("차이 없음", out)
        self.assertEqual(doc["items"], first["items"])
        self.assertEqual(doc["sbom"]["last_made_at"], "2026-11-09T00:10:00Z")
        self.assertEqual(doc["generated_at"], "2026-11-11")

    def test_no_result_at_all_is_shown_and_the_old_list_is_not_touched(self):
        self.place()
        self.write()
        path = I.inventory_path(self.vault, "demo", "repo")
        before = path.read_bytes()
        sbom.result_path(self.vault, "demo", "repo").unlink()
        rc, out = self.cli("--project", "demo", "--env", "repo", "--write", "--today", "2026-11-12")
        self.assertEqual(rc, 1)
        self.assertIn("! demo/repo: 원본 파일 없음", out)
        self.assertEqual(path.read_bytes(), before)


class NoToolSpecificNames(unittest.TestCase):
    def test_the_reader_names_no_tool_property(self):
        root = Path(I.__file__).parent
        text = (root / "generators" / "lockfile.py").read_text(encoding="utf-8") + (root / "inventory.py").read_text(encoding="utf-8")
        for word in ("quilt" + ":", "Src" + "File", "cdx" + ":", "properties"):   # split so a search of the code finds none
            self.assertNotIn(word, text)


if __name__ == "__main__":
    unittest.main()
