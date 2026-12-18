"""Export a project/env's list as CycloneDX 1.5 JSON or SPDX 2.3 JSON (order 2026.12.18-01 task-03; quilt prd-sbom R3~R7).

  python3 -m kb security repo export --project P --env E --format cyclonedx|spdx [--out FILE] [--json]

What is exported: the SBOM when one is there for this project/env — the files a registry target of kind sbom names in
`sources`, else the one `sbom make` placed ($STRATA_VAULT/.kb/security/sbom/<p>/<env>.cdx.json) — read the way
`inventory` reads it; otherwise the list projects/<p>/security/inventory/<env>.yaml. Every item becomes one component
(CycloneDX) or one package (SPDX); the identifier becomes its purl when it is one, and the kit's own columns (kind,
source, device, depth …) ride along as CycloneDX properties named strata:<column>. Nothing is looked up elsewhere and
no licence or hash is made up: SPDX fields the list does not know are NOASSERTION.

Without --out the document goes to stdout; with --out it is written there (temporary name, then moved into place).
--json prints one line instead: {command, code, status, reason, project, env, format, source, source_paths,
components, out} and, without --out, the document itself under `document`.

Exit code, as sbom: 0 exported · 1 failed (a source that cannot be read, a file that cannot be written) · 2 refused
(arguments, no STRATA_VAULT) · 3 cannot make (no SBOM and no list for this project/env). Nothing in the vault changes.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

import yaml

from kb.security import inventory as I
from kb.security import sbom
from kb.security.generators import lockfile

EXIT_OK, EXIT_FAILED, EXIT_REFUSED, EXIT_UNAVAILABLE = sbom.EXIT_OK, sbom.EXIT_FAILED, sbom.EXIT_REFUSED, sbom.EXIT_UNAVAILABLE
FORMATS = ("cyclonedx", "spdx")
SOURCE_SBOM, SOURCE_INVENTORY = "sbom", "inventory"
TOOL = "strata-kit kb security export"

_NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")
_PURL = re.compile(r"^pkg:[A-Za-z][A-Za-z0-9.+-]*/\S+$")

# kind (inventory column) → CycloneDX component type · SPDX primaryPackagePurpose
CDX_TYPE = {"os": "operating-system", "image": "container", "app": "application", "library": "library", "package": "library"}
SPDX_PURPOSE = {"os": "OPERATING_SYSTEM", "image": "CONTAINER", "app": "APPLICATION", "library": "LIBRARY", "package": "LIBRARY"}
# columns carried as CycloneDX properties, in this order; anything else of an item stays out
PROPERTY_COLUMNS = ("environment", "kind", "source", "ecosystem", "package_manager", "depth", "device", "image",
                    "blind_candidate", "internal")


# ── the source ────────────────────────────────────────────────────────────────────────────────────────────────────

def read_inventory(path: Path) -> list[dict]:
    """The items of one inventory file. A file that is not YAML, or has no `items` list, is a ValueError."""
    try:
        doc = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    except yaml.YAMLError as e:
        raise ValueError(f"목록을 읽을 수 없다 — {path}: {str(e).splitlines()[0]}") from None
    items = doc.get("items") if isinstance(doc, dict) else None
    if not isinstance(items, list) or not all(isinstance(i, dict) for i in items):
        raise ValueError(f"목록에 items 가 없다 — {path}")
    return items


def _sbom_paths(vault: Path, project: str, env: str) -> tuple[list[Path], dict]:
    """The SBOM files for this project/env (and its registry target, or {}). A registry that cannot be read is
    passed over: the made SBOM's place does not depend on it."""
    target: dict = {}
    try:
        target = sbom.find_target(I.load_registry(vault), project, env) or {}
    except (FileNotFoundError, yaml.YAMLError, AttributeError):
        target = {}
    if target.get("kind") == "sbom" and target.get("sources"):
        return I.source_paths(target, vault), target
    return [sbom.result_path(vault, project, env)], target


def _subject(project: str, env: str, head: dict | None) -> dict:
    head = head or {}
    return {"name": head.get("repo") or f"{project}/{env}", "version": head.get("commit")}


def load_source(vault: Path, project: str, env: str) -> dict:
    """{source: sbom|inventory, paths, items, subject: {name, version}}. FileNotFoundError when there is neither an
    SBOM nor a list; ValueError when the one there cannot be read."""
    paths, target = _sbom_paths(vault, project, env)
    if paths and all(p.is_file() for p in paths):
        try:
            items = lockfile.generate(paths, target.get("ecosystem"), env, internal_groups=target.get("internal_group_prefixes"))
        except (ValueError, KeyError, TypeError, AttributeError) as e:
            raise ValueError(f"SBOM 을 읽을 수 없다 — {', '.join(map(str, paths))}: {e}") from None
        return {"source": SOURCE_SBOM, "paths": paths, "items": items,
                "subject": _subject(project, env, sbom.head(vault, {"project": project, "environment": env, **target}, paths))}
    path = I.inventory_path(vault, project, env)
    if not path.is_file():
        raise FileNotFoundError(f"{project}/{env}: 내보낼 것이 없다 — SBOM 도 목록({path.relative_to(vault)})도 없다")
    items = read_inventory(path)
    doc = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    return {"source": SOURCE_INVENTORY, "paths": [path], "items": items,
            "subject": _subject(project, env, doc.get("sbom") if isinstance(doc.get("sbom"), dict) else None)}


# ── the documents ─────────────────────────────────────────────────────────────────────────────────────────────────

def _stamp(now: datetime | None) -> str:
    return (now or datetime.now(timezone.utc)).astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _text(v) -> str | None:
    if v is None or isinstance(v, (dict, list)):
        return None
    s = ("true" if v else "false") if isinstance(v, bool) else str(v).strip()
    return s or None


def _purl(item: dict) -> str | None:
    ident = _text(item.get("identifier"))
    return ident if ident and _PURL.match(ident) else None


def cyclonedx(items: list[dict], subject: dict, *, now: datetime | None = None) -> dict:
    """A CycloneDX 1.5 document: the subject is metadata.component, every item one component."""
    root = {"type": "application", "bom-ref": "root", "name": str(subject.get("name") or "unknown")}
    if _text(subject.get("version")):
        root["version"] = _text(subject["version"])
    meta = {"timestamp": _stamp(now), "tools": {"components": [{"type": "application", "name": TOOL}]}, "component": root}
    if subject.get("source"):
        meta["properties"] = [{"name": "strata:export_source", "value": str(subject["source"])}]
    comps = []
    for n, i in enumerate(items, 1):
        c = {"type": CDX_TYPE.get(str(i.get("kind")), "library"), "bom-ref": f"item-{n}", "name": str(i.get("name") or "unknown")}
        if _text(i.get("version")):
            c["version"] = _text(i["version"])
        if _purl(i):
            c["purl"] = _purl(i)
        props = [{"name": f"strata:{k}", "value": _text(i[k])} for k in PROPERTY_COLUMNS if k in i and _text(i[k])]
        if props:
            c["properties"] = props
        comps.append(c)
    return {"bomFormat": "CycloneDX", "specVersion": "1.5", "serialNumber": uuid.uuid4().urn, "version": 1,
            "metadata": meta, "components": comps}


def _spdx_package(spdxid: str, name: str, version: str | None) -> dict:
    p = {"SPDXID": spdxid, "name": name}
    if version:
        p["versionInfo"] = version
    p.update(downloadLocation="NOASSERTION", filesAnalyzed=False, licenseConcluded="NOASSERTION",
             licenseDeclared="NOASSERTION", copyrightText="NOASSERTION")
    return p


def spdx(items: list[dict], subject: dict, *, now: datetime | None = None) -> dict:
    """An SPDX 2.3 document: it DESCRIBES one root package for the subject, which CONTAINS one package per item."""
    name = str(subject.get("name") or "unknown")
    slug = re.sub(r"[^A-Za-z0-9.-]+", "-", name).strip("-") or "unknown"
    root_id = "SPDXRef-Root"
    packages = [_spdx_package(root_id, name, _text(subject.get("version")))]
    rels = [{"spdxElementId": "SPDXRef-DOCUMENT", "relationshipType": "DESCRIBES", "relatedSpdxElement": root_id}]
    for n, i in enumerate(items, 1):
        p = _spdx_package(f"SPDXRef-Package-{n}", str(i.get("name") or "unknown"), _text(i.get("version")))
        if str(i.get("kind")) in SPDX_PURPOSE:
            p["primaryPackagePurpose"] = SPDX_PURPOSE[str(i.get("kind"))]
        if _purl(i):
            p["externalRefs"] = [{"referenceCategory": "PACKAGE-MANAGER", "referenceType": "purl", "referenceLocator": _purl(i)}]
        packages.append(p)
        rels.append({"spdxElementId": root_id, "relationshipType": "CONTAINS", "relatedSpdxElement": p["SPDXID"]})
    return {"spdxVersion": "SPDX-2.3", "dataLicense": "CC0-1.0", "SPDXID": "SPDXRef-DOCUMENT", "name": name,
            "documentNamespace": f"https://spdx.org/spdxdocs/strata-{slug}-{uuid.uuid4()}",
            "creationInfo": {"created": _stamp(now), "creators": [f"Tool: {TOOL.replace(' ', '-')}"]},
            "documentDescribes": [root_id], "packages": packages, "relationships": rels}


BUILDERS = {"cyclonedx": cyclonedx, "spdx": spdx}


def build(fmt: str, source: dict, *, now: datetime | None = None) -> dict:
    return BUILDERS[fmt](source["items"], {**source["subject"], "source": source["source"]}, now=now)


def write(path: Path, doc: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    try:
        tmp.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


# ── command ───────────────────────────────────────────────────────────────────────────────────────────────────────

class _Refused(Exception):
    pass


class _Parser(argparse.ArgumentParser):
    def error(self, message):   # an argument error is a refusal the caller reads, not a usage dump and SystemExit
        raise _Refused(message)


STATUS = {EXIT_OK: "exported", EXIT_FAILED: "failed", EXIT_REFUSED: "refused", EXIT_UNAVAILABLE: "unavailable"}
WORD = {EXIT_FAILED: "실패", EXIT_REFUSED: "거부", EXIT_UNAVAILABLE: "만들 수 없음"}


def main(argv: list[str]) -> int:
    """argv: ["export", "--project", P, "--env", E, "--format", F, ("--out", FILE), ("--json")]."""
    ap = _Parser(prog="python3 -m kb security repo", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="action", required=True)
    ex = sub.add_parser("export", help="목록(SBOM 이 있으면 SBOM)을 CycloneDX 1.5 · SPDX 2.3 JSON 으로 낸다")
    ex.add_argument("--project", required=True)
    ex.add_argument("--env", required=True)
    ex.add_argument("--format", required=True, choices=FORMATS)
    ex.add_argument("--out", help="쓸 파일 (없으면 표준 출력)")
    ex.add_argument("--json", action="store_true", help="한 줄 결과")
    as_json = "--json" in argv
    # the same shape as the other repo commands — `repo export`, `environment` (DEC-2026-12-18-02)
    result = {"command": "repo export", "code": EXIT_OK, "status": "", "reason": "", "project": None, "environment": None,
              "format": None, "source": None, "source_paths": [], "components": 0, "out": None}

    def done(code: int, reason: str = "", document: dict | None = None, line: str = "") -> int:
        result.update(code=code, status=STATUS[code], reason=reason)
        if as_json:
            print(json.dumps({**result, **({"document": document} if document is not None else {})}, ensure_ascii=False))
        elif code != EXIT_OK:
            label = f"{result['project']}/{result['environment']}" if result["project"] else "repo export"
            print(f"{label}: {WORD[code]} — {reason}", file=sys.stderr)
        elif document is not None:
            print(json.dumps(document, ensure_ascii=False, indent=2))
        else:
            print(line)
        return code

    try:
        a = ap.parse_args(argv)
    except _Refused as e:
        return done(EXIT_REFUSED, f"인자 — {e}")
    result.update(project=a.project, environment=a.env, format=a.format)
    if not _NAME.match(a.project) or not _NAME.match(a.env):
        return done(EXIT_REFUSED, f"프로젝트·환경 이름을 경로로 쓸 수 없다 — {a.project!r}/{a.env!r}")
    from kb import vault_root
    vault = vault_root()
    if not vault:
        return done(EXIT_REFUSED, "STRATA_VAULT 없음")
    try:
        src = load_source(vault, a.project, a.env)
    except FileNotFoundError as e:
        return done(EXIT_UNAVAILABLE, str(e))
    except (ValueError, OSError) as e:
        return done(EXIT_FAILED, str(e))
    result.update(source=src["source"], components=len(src["items"]),
                  source_paths=[str(p.relative_to(vault)) if p.is_relative_to(vault) else str(p) for p in src["paths"]])
    doc = build(a.format, src)
    if not a.out:
        return done(EXIT_OK, document=doc)
    out = Path(a.out).expanduser().absolute()
    try:
        write(out, doc)
    except OSError as e:
        return done(EXIT_FAILED, f"쓸 수 없다 — {out}: {e.strerror or e}")
    result["out"] = str(out)
    return done(EXIT_OK, line=f"{a.project}/{a.env}: 내보냄 — {a.format}, {src['source']}에서 구성요소 {len(src['items'])}\n  → {out}")
