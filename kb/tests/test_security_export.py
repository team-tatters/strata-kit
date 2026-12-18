"""Export (order 2026.12.18-01 task-03): a project/env's list — its SBOM when one was made — as CycloneDX 1.5 JSON and
SPDX 2.3 JSON. The official schema files sit in fixtures/security/export; with jsonschema importable a document is
validated against them, and either way the required fields listed in required.json (taken from those files, checked
below) are checked by hand, so the test needs no new package."""
from __future__ import annotations

import contextlib
import copy
import io
import json
import os
import re
import shutil
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from kb.security import export as X
from kb.security import inventory as I
from kb.security import sbom

FIX = Path(__file__).parent / "fixtures" / "security"
DATA = FIX / "export"
INVENTORY = DATA / "inventory.yaml"
REPO_SBOM = FIX / "sbom" / "repo.cdx.json"
REQUIRED = json.loads((DATA / "required.json").read_text(encoding="utf-8"))
NOW = datetime(2026, 12, 18, 1, 2, 3, tzinfo=timezone.utc)
SCHEMA = {"cyclonedx": "bom-1.5.schema.json", "spdx": "spdx-2.3.schema.json"}

try:
    import jsonschema
except ImportError:   # the kit does not depend on it; the required-field check below still runs
    jsonschema = None


def _load(name: str) -> dict:
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def schema_errors(fmt: str, doc: dict) -> list[str]:
    """Errors from the official schema, or [] when jsonschema is not there."""
    if jsonschema is None:
        return []
    main = _load(SCHEMA[fmt])
    others = [_load(n) for n in ("spdx.schema.json", "jsf-0.82.schema.json")] if fmt == "cyclonedx" else []
    cls = jsonschema.validators.validator_for(main)
    try:
        from referencing import Registry, Resource
        reg = Registry().with_resources([(s["$id"], Resource.from_contents(s)) for s in [main, *others]])
        v = cls(main, registry=reg)
    except ImportError:   # jsonschema before 4.18
        v = cls(main, resolver=jsonschema.RefResolver.from_schema(main, store={s["$id"]: s for s in others}))
    return [f"{'/'.join(map(str, e.absolute_path))}: {e.message}" for e in v.iter_errors(doc)]


def _at(doc, path: str):
    """The objects a required.json path names: '' the document, 'a.b' a nested object, 'a[]' every element of a list."""
    nodes = [doc]
    for part in [p for p in path.split(".") if p]:
        many = part.endswith("[]")
        name = part[:-2] if many else part
        nxt = []
        for n in nodes:
            v = n.get(name) if isinstance(n, dict) else None
            if v is None:
                continue
            nxt.extend(v if many else [v])
        nodes = nxt
    return nodes


def missing_required(fmt: str, doc: dict) -> list[str]:
    out = []
    for path, fields in REQUIRED[fmt].items():
        for n, node in enumerate(_at(doc, path)):
            out += [f"{path or '/'}#{n}: {f}" for f in fields if not isinstance(node, dict) or f not in node]
    return out


def write_inventory(vault: Path, project: str = "demo", env: str = "prod", src: Path = INVENTORY) -> Path:
    p = I.inventory_path(vault, project, env)
    p.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy(src, p)
    return p


def write_sbom(vault: Path, project: str = "demo", env: str = "prod") -> Path:
    p = sbom.result_path(vault, project, env)
    p.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy(REPO_SBOM, p)
    return p


class RequiredListIsTheSchemas(unittest.TestCase):
    """required.json is what the schema files say, so the hand check is the schemas' own list."""

    def _walk(self, schema: dict, path: str) -> list[str]:
        def deref(n):
            while isinstance(n, dict) and isinstance(n.get("$ref"), str) and n["$ref"].startswith("#/"):
                t = schema
                for part in n["$ref"][2:].split("/"):
                    t = t[part]
                n = t
            if isinstance(n, dict) and "oneOf" in n and "properties" not in n:   # CycloneDX 1.5 tools: the object form
                n = deref(next(o for o in n["oneOf"] if o.get("type") == "object"))
            return n
        node = deref(schema)
        for part in [p for p in path.split(".") if p]:
            many = part.endswith("[]")
            node = deref(node["properties"][part[:-2] if many else part])
            if many:
                node = deref(node["items"])
        return sorted(node["required"])

    def test_every_listed_path_matches_its_schema(self):
        for fmt in SCHEMA:
            paths = REQUIRED[fmt]
            schema = _load(SCHEMA[fmt])
            for path, fields in paths.items():
                self.assertEqual(sorted(fields), self._walk(schema, path), (fmt, path))

    def test_the_hand_check_catches_a_missing_field(self):
        doc = X.cyclonedx(X.read_inventory(INVENTORY), {"name": "demo/prod"}, now=NOW)
        broken = copy.deepcopy(doc)
        del broken["components"][1]["name"]
        self.assertEqual(missing_required("cyclonedx", doc), [])
        self.assertEqual(missing_required("cyclonedx", broken), ["components[]#1: name"])


class CycloneDX(unittest.TestCase):
    def setUp(self):
        self.items = X.read_inventory(INVENTORY)
        self.doc = X.cyclonedx(self.items, {"name": "demo/prod", "source": "inventory"}, now=NOW)

    def test_valid_against_the_1_5_schema_and_its_required_fields(self):
        self.assertEqual(missing_required("cyclonedx", self.doc), [])
        self.assertEqual(schema_errors("cyclonedx", self.doc), [])

    def test_head(self):
        d = self.doc
        self.assertEqual((d["bomFormat"], d["specVersion"], d["version"]), ("CycloneDX", "1.5", 1))
        self.assertRegex(d["serialNumber"], r"^urn:uuid:[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$")
        self.assertNotEqual(d["serialNumber"], X.cyclonedx(self.items, {"name": "demo/prod"}, now=NOW)["serialNumber"])
        self.assertEqual(d["metadata"]["timestamp"], "2026-12-18T01:02:03Z")
        self.assertEqual(d["metadata"]["component"]["name"], "demo/prod")

    def test_every_item_is_one_component_with_its_purl_and_type(self):
        comps = self.doc["components"]
        self.assertEqual(len(comps), len(self.items))
        self.assertEqual(len({c["bom-ref"] for c in comps}), len(comps))
        by = {c["name"]: c for c in comps}
        self.assertEqual({n: c["type"] for n, c in by.items()},
                         {"ubuntu": "operating-system", "openssl": "library", "api": "container", "@types/react": "library",
                          "containers": "container"})
        self.assertEqual(by["@types/react"]["purl"], "pkg:npm/%40types/react@19.3.0")
        self.assertNotIn("purl", by["ubuntu"])                       # identifier none is no purl
        self.assertEqual(by["openssl"]["version"], "3.0.2-0ubuntu1.18")

    def test_strata_columns_ride_as_properties(self):
        props = {c["name"]: {p["name"]: p["value"] for p in c.get("properties", [])} for c in self.doc["components"]}
        self.assertEqual(props["ubuntu"]["strata:device"], "web-1")
        self.assertEqual(props["@types/react"]["strata:depth"], "direct")
        self.assertEqual(props["containers"]["strata:blind_candidate"], "true")
        self.assertEqual(props["api"]["strata:source"], "internal-build")


class SPDX(unittest.TestCase):
    def setUp(self):
        self.items = X.read_inventory(INVENTORY)
        self.doc = X.spdx(self.items, {"name": "demo/prod"}, now=NOW)

    def test_valid_against_the_2_3_schema_and_its_required_fields(self):
        self.assertEqual(missing_required("spdx", self.doc), [])
        self.assertEqual(schema_errors("spdx", self.doc), [])

    def test_head(self):
        d = self.doc
        self.assertEqual((d["spdxVersion"], d["dataLicense"], d["SPDXID"]), ("SPDX-2.3", "CC0-1.0", "SPDXRef-DOCUMENT"))
        self.assertEqual(d["creationInfo"]["created"], "2026-12-18T01:02:03Z")
        self.assertTrue(all(re.match(r"^(Tool|Organization|Person): ", c) for c in d["creationInfo"]["creators"]))
        # the spec makes documentNamespace mandatory (the JSON schema does not list it): a unique URI per document
        self.assertRegex(d["documentNamespace"], r"^https?://\S+$")
        self.assertNotIn("#", d["documentNamespace"])
        self.assertNotEqual(d["documentNamespace"], X.spdx(self.items, {"name": "demo/prod"}, now=NOW)["documentNamespace"])

    def test_packages_and_relationships(self):
        pk = self.doc["packages"]
        self.assertEqual(len(pk), len(self.items) + 1)                  # the described root and one per item
        ids = [p["SPDXID"] for p in pk]
        self.assertEqual(len(set(ids)), len(ids))
        self.assertTrue(all(re.match(r"^SPDXRef-[A-Za-z0-9.\-]+$", i) for i in ids), ids)
        root = self.doc["documentDescribes"]
        self.assertEqual(len(root), 1)
        rel = {(r["spdxElementId"], r["relationshipType"], r["relatedSpdxElement"]) for r in self.doc["relationships"]}
        self.assertIn(("SPDXRef-DOCUMENT", "DESCRIBES", root[0]), rel)
        self.assertEqual({(root[0], "CONTAINS", i) for i in ids if i != root[0]}, {r for r in rel if r[1] == "CONTAINS"})
        by = {p["name"]: p for p in pk}
        self.assertEqual(by["@types/react"]["externalRefs"],
                         [{"referenceCategory": "PACKAGE-MANAGER", "referenceType": "purl", "referenceLocator": "pkg:npm/%40types/react@19.3.0"}])
        self.assertNotIn("externalRefs", by["ubuntu"])
        self.assertEqual(by["ubuntu"]["primaryPackagePurpose"], "OPERATING_SYSTEM")
        self.assertEqual(by["api"]["primaryPackagePurpose"], "CONTAINER")
        for p in pk:
            self.assertEqual((p["downloadLocation"], p["filesAnalyzed"]), ("NOASSERTION", False))


class Source(unittest.TestCase):
    """The list, or the SBOM when one was made for this project/env."""

    def setUp(self):
        self.vault = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.vault, True)

    def test_inventory_when_there_is_no_sbom(self):
        write_inventory(self.vault)
        s = X.load_source(self.vault, "demo", "prod")
        self.assertEqual((s["source"], len(s["items"]), s["subject"]["name"]), ("inventory", 5, "demo/prod"))

    def test_sbom_wins_and_names_the_repository_and_commit(self):
        write_inventory(self.vault)
        write_sbom(self.vault)
        s = X.load_source(self.vault, "demo", "prod")
        self.assertEqual(s["source"], "sbom")
        self.assertEqual(len(s["items"]), 17)                           # what inventory reads from the same file
        self.assertEqual((s["subject"]["name"], s["subject"]["version"]), ("acme/demo", "0123456789abcdef0123456789abcdef01234567"))
        for fmt, build in (("cyclonedx", X.cyclonedx), ("spdx", X.spdx)):
            doc = build(s["items"], s["subject"], now=NOW)
            self.assertEqual(missing_required(fmt, doc), [], fmt)
            self.assertEqual(schema_errors(fmt, doc), [], fmt)
        cdx = X.cyclonedx(s["items"], s["subject"], now=NOW)
        self.assertEqual(cdx["specVersion"], "1.5")                     # the image makes 1.7; the export is 1.5
        self.assertEqual(cdx["metadata"]["component"]["version"], "0123456789abcdef0123456789abcdef01234567")

    def test_nothing_to_export(self):
        with self.assertRaises(FileNotFoundError):
            X.load_source(self.vault, "demo", "prod")


class Main(unittest.TestCase):
    """export … --json prints one line; exit 0 done · 1 failed · 2 refused · 3 cannot make, as sbom."""

    def setUp(self):
        self.vault = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.vault, True)

    def run_main(self, *args, vault=True):
        out, err, old = io.StringIO(), io.StringIO(), os.environ.get("STRATA_VAULT")
        if vault:
            os.environ["STRATA_VAULT"] = str(self.vault)
        else:
            os.environ.pop("STRATA_VAULT", None)
        try:
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                rc = X.main(["export", *args])
        finally:
            os.environ.pop("STRATA_VAULT", None)
            if old is not None:
                os.environ["STRATA_VAULT"] = old
        return rc, out.getvalue(), err.getvalue()

    def one_line(self, out: str) -> dict:
        lines = out.splitlines()
        self.assertEqual(len(lines), 1, out)
        return json.loads(lines[0])

    def test_out_writes_the_file_and_json_says_so(self):
        write_inventory(self.vault)
        dest = self.vault / "out" / "demo.spdx.json"
        rc, out, _ = self.run_main("--project", "demo", "--env", "prod", "--format", "spdx", "--out", str(dest), "--json")
        self.assertEqual(rc, X.EXIT_OK)
        r = self.one_line(out)
        self.assertNotIn("env", r)                                       # DEC-2026-12-18-02: the same shape as the other repo commands
        self.assertEqual({k: r[k] for k in ("command", "code", "status", "project", "environment", "format", "source", "components", "out")},
                         {"command": "repo export", "code": 0, "status": "exported", "project": "demo", "environment": "prod", "format": "spdx",
                          "source": "inventory", "components": 5, "out": str(dest)})
        doc = json.loads(dest.read_text(encoding="utf-8"))
        self.assertEqual(missing_required("spdx", doc), [])
        self.assertEqual(list(dest.parent.iterdir()), [dest])           # no temporary file left behind

    def test_without_out_the_document_goes_to_stdout(self):
        write_inventory(self.vault)
        rc, out, _ = self.run_main("--project", "demo", "--env", "prod", "--format", "cyclonedx")
        self.assertEqual(rc, 0)
        self.assertEqual(missing_required("cyclonedx", json.loads(out)), [])
        rc, out, _ = self.run_main("--project", "demo", "--env", "prod", "--format", "cyclonedx", "--json")
        r = self.one_line(out)
        self.assertEqual((rc, r["status"], r["out"]), (0, "exported", None))
        self.assertEqual(r["document"]["bomFormat"], "CycloneDX")

    def test_human_line_with_out(self):
        write_inventory(self.vault)
        write_sbom(self.vault)
        dest = self.vault / "demo.cdx.json"
        rc, out, _ = self.run_main("--project", "demo", "--env", "prod", "--format", "cyclonedx", "--out", str(dest))
        self.assertEqual(rc, 0)
        self.assertIn("demo/prod", out)
        self.assertIn("sbom", out)
        self.assertEqual(json.loads(dest.read_text(encoding="utf-8"))["specVersion"], "1.5")

    def test_nothing_to_export_cannot_make(self):
        rc, out, err = self.run_main("--project", "demo", "--env", "prod", "--format", "spdx", "--json")
        self.assertEqual(rc, X.EXIT_UNAVAILABLE)
        r = self.one_line(out)
        self.assertEqual((r["code"], r["status"]), (3, "unavailable"))
        self.assertTrue(r["reason"])

    def test_refused(self):
        write_inventory(self.vault)
        cases = [(("--project", "../x", "--env", "prod", "--format", "spdx"), True),
                 (("--project", "demo", "--env", "prod", "--format", "xml"), True),
                 (("--project", "demo", "--format", "spdx"), True),        # --env is required
                 (("--project", "demo", "--env", "prod", "--format", "spdx"), False)]   # no STRATA_VAULT
        for args, vault in cases:
            rc, out, _ = self.run_main(*args, "--json", vault=vault)
            self.assertEqual(rc, X.EXIT_REFUSED, args)
            r = self.one_line(out)
            self.assertEqual((r["code"], r["status"]), (2, "refused"), args)
            rc, out, err = self.run_main(*args, vault=vault)
            self.assertEqual((rc, out), (X.EXIT_REFUSED, ""), args)
            self.assertTrue(err, args)

    def test_unreadable_list_fails(self):
        p = write_inventory(self.vault)
        p.write_text("items: [unclosed\n", encoding="utf-8")
        rc, out, _ = self.run_main("--project", "demo", "--env", "prod", "--format", "cyclonedx", "--json")
        self.assertEqual(rc, X.EXIT_FAILED)
        self.assertEqual(self.one_line(out)["status"], "failed")


if __name__ == "__main__":
    unittest.main()
