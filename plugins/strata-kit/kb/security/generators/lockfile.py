"""Lockfile generator: pnpm-lock.yaml · package-lock.json (npm) · uv.lock (pypi) · go.sum (golang) · CycloneDX json (sbom).
Direct and transitive dependencies both become items; `depth` says which (unknown when the file cannot tell).
A CycloneDX file is read by its standard fields alone (see sbom_depths), so any tool's output reads the same way."""
from __future__ import annotations

import json
import tomllib
from pathlib import Path

import yaml

from kb.security.generators import ECOSYSTEM_SOURCE, item, purl


def _lib(name, version, env, eco, depth, path, namespace=None, identifier=None):
    return item(name, version, env, "library", ECOSYSTEM_SOURCE.get(eco, "none"),
                identifier or purl(eco, name, version, namespace), ecosystem=eco, depth=depth, file=path.name)


def _pnpm(path: Path, env: str) -> list[dict]:
    doc = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    direct: set[str] = set()
    for imp in (doc.get("importers") or {}).values():
        for sect in ("dependencies", "devDependencies", "optionalDependencies"):
            direct |= set((imp.get(sect) or {}).keys())
    if not doc.get("importers"):   # lockfile v5 keeps them at the top
        for sect in ("dependencies", "devDependencies"):
            direct |= set((doc.get(sect) or {}).keys())
    out = []
    for key in (doc.get("packages") or {}):
        k = key.lstrip("/")
        if "@" in k[1:]:
            name, version = k[: k.rindex("@")], k[k.rindex("@") + 1:]
        else:                        # v5: /name/version
            name, version = k[: k.rindex("/")], k[k.rindex("/") + 1:]
        version = version.split("(")[0]
        out.append(_lib(name, version, env, "npm", "direct" if name in direct else "transitive", path))
    return out


def _npm(path: Path, env: str) -> list[dict]:
    doc = json.loads(path.read_text(encoding="utf-8"))
    pk = doc.get("packages") or {}
    root = pk.get("", {})
    direct = set()
    for sect in ("dependencies", "devDependencies", "optionalDependencies"):
        direct |= set((root.get(sect) or {}).keys())
    out, seen = [], set()
    for key, meta in pk.items():
        if not key or "node_modules/" not in key:
            continue
        name = key[key.rindex("node_modules/") + len("node_modules/"):]
        version = str(meta.get("version", "unknown"))
        if (name, version) in seen:
            continue
        seen.add((name, version))
        out.append(_lib(name, version, env, "npm", "direct" if name in direct and key == f"node_modules/{name}" else "transitive", path))
    return out


def _uv(path: Path, env: str) -> list[dict]:
    doc = tomllib.loads(path.read_text(encoding="utf-8"))
    pkgs = doc.get("package") or []
    roots = [p for p in pkgs if isinstance(p.get("source"), dict) and ({"editable", "virtual"} & set(p["source"]))]
    direct = {d.get("name") for r in roots for d in (r.get("dependencies") or [])}
    for r in roots:
        for grp in (r.get("dev-dependencies") or {}).values():
            direct |= {d.get("name") for d in grp}
    out = []
    for p in pkgs:
        if p in roots:
            continue
        name, version = p.get("name"), str(p.get("version", "unknown"))
        out.append(_lib(name, version, env, "pypi", "direct" if name in direct else "transitive", path))
    return out


def _gosum(path: Path, env: str) -> list[dict]:
    seen, out = set(), []
    for line in path.read_text(encoding="utf-8").splitlines():
        parts = line.split()
        if len(parts) < 2:
            continue
        mod, ver = parts[0], parts[1]
        if ver.endswith("/go.mod"):
            ver = ver[: -len("/go.mod")]
        if (mod, ver) in seen:
            continue
        seen.add((mod, ver))
        out.append(_lib(mod, ver, env, "golang", "unknown", path))
    return out


# Lock or manifest file name → the package manager that owns it. A location with another name says nothing, and the
# purl type is used instead (so a Gradle SBOM without locations stays "maven").
MANAGER_OF_FILE = {"package-lock.json": "npm", "pnpm-lock.yaml": "pnpm", "yarn.lock": "yarn", "Cargo.lock": "cargo",
                   "go.mod": "go", "uv.lock": "uv", "poetry.lock": "poetry", "build.gradle": "gradle",
                   "build.gradle.kts": "gradle", "gradle.lockfile": "gradle"}
DEPTH_RANK = {"direct": 0, "transitive": 1, "unknown": 2}


def purl_type(p) -> str | None:
    """pkg:<type>/… → type, lower case. None when the text is not a purl."""
    s = str(p or "")
    if not s.startswith("pkg:") or "/" not in s:
        return None
    return s[4:].split("/", 1)[0].lower() or None


def package_manager(locations: list[str], ecosystem: str | None) -> str | None:
    """From the file names of the locations; several managers are joined with a comma. Without a telling location,
    the ecosystem (purl type) as it is."""
    found = sorted({MANAGER_OF_FILE[n] for n in (str(l).replace("\\", "/").rsplit("/", 1)[-1] for l in locations) if n in MANAGER_OF_FILE})
    return ",".join(found) if found else ecosystem


def _own_packages(root) -> list[dict]:
    """metadata.component and every component nested in it: the repository and its own packages."""
    out, todo = [], [root] if isinstance(root, dict) else []
    while todo:
        c = todo.pop()
        out.append(c)
        todo.extend(x for x in (c.get("components") or []) if isinstance(x, dict))
    return out


def sbom_depths(doc: dict) -> dict[str, tuple[str, list[str]]]:
    """bom-ref of each outside component → (depth, the refs of the direct dependencies that pull it in).

    Read from the standard fields only. Direct: what metadata.component or one of its own packages points at in
    `dependencies`. Transitive: reached from a direct one through the graph. Unknown: everything else — no
    `dependencies`, reached only from a package that `compositions` calls "unknown", or not reached at all. A package
    called unknown gives no direct dependency, whatever its dependsOn says. Direct wins over transitive."""
    refs = [c.get("bom-ref") for c in doc.get("components") or [] if isinstance(c, dict) and c.get("bom-ref")]
    graph = {d.get("ref"): [r for r in (d.get("dependsOn") or []) if isinstance(r, str)]
             for d in doc.get("dependencies") or [] if isinstance(d, dict) and d.get("ref")}
    own = {c.get("bom-ref") for c in _own_packages((doc.get("metadata") or {}).get("component")) if c.get("bom-ref")}
    unsettled = {r for comp in doc.get("compositions") or [] if isinstance(comp, dict) and comp.get("aggregate") == "unknown"
                 for r in (comp.get("dependencies") or []) if isinstance(r, str)}
    outside = set(refs) - own
    direct = {r for o in own - unsettled for r in graph.get(o, []) if r in outside}
    via: dict[str, set[str]] = {}
    for d in direct:
        seen, todo = {d}, [d]
        while todo:
            for r in graph.get(todo.pop(), []):
                if r in seen or r in own:
                    continue
                seen.add(r)
                todo.append(r)
                if r in outside and r not in direct:
                    via.setdefault(r, set()).add(d)
    return {r: ("direct", []) if r in direct else ("transitive", sorted(via[r])) if r in via else ("unknown", []) for r in outside}


def _sbom(path: Path, env: str, internal_groups: tuple[str, ...] = (), declared: str | None = None) -> list[dict]:
    """CycloneDX json, whatever tool made it. The repository and its own packages (metadata.component and what is
    nested in it) are not items. Per item: ecosystem (purl type), package_manager and manifest (from
    evidence.occurrences[].location), depth and — for a transitive one — via, the names of the direct dependencies
    that pull it in. A component without a purl takes `declared` (the registry's ecosystem) when that is one name.

    A component whose group starts with one of `internal_groups` is our own module: it keeps its name and version but
    gets no identifier and the source "internal-build", so collection never asks an outside source about it and
    matching does not count it as a blind target (same rule as internally built images)."""
    doc = json.loads(path.read_text(encoding="utf-8"))
    comps = [c for c in doc.get("components") or [] if isinstance(c, dict)]
    depths = sbom_depths(doc)
    own = {c.get("bom-ref") for c in _own_packages((doc.get("metadata") or {}).get("component")) if c.get("bom-ref")}

    def shown(c: dict, eco: str | None) -> str:
        # Maven keeps group and artifact apart (as before); elsewhere the group is part of the name (@scope/name).
        return c.get("name") if eco == "maven" or not c.get("group") else f"{c['group']}/{c.get('name')}"
    eco_of = {id(c): purl_type(c.get("purl")) or declared for c in comps}
    name_of = {c["bom-ref"]: shown(c, eco_of[id(c)]) for c in comps if c.get("bom-ref")}
    out = []
    for c in comps:
        ref = c.get("bom-ref")
        if ref in own:
            continue
        eco, version, group = eco_of[id(c)], str(c.get("version", "unknown")), c.get("group")
        depth, pulled = depths.get(ref, ("unknown", []))
        locations = sorted({str(o["location"]) for o in ((c.get("evidence") or {}).get("occurrences") or [])
                            if isinstance(o, dict) and o.get("location")})
        extra = {"ecosystem": eco or "unknown", "package_manager": package_manager(locations, eco) or "unknown"}
        if locations:
            extra["manifest"] = locations
        extra["depth"] = depth
        if depth == "transitive":
            extra["via"] = sorted({name_of[r] for r in pulled})
        extra["file"] = path.name
        if internal_groups and str(group or "").startswith(internal_groups):
            out.append(item(c.get("name"), version, env, "library", "internal-build", "none", **extra, group=group, internal=True))
            continue
        name = shown(c, eco)
        ident = c.get("purl") or (purl(eco, name, version, group if eco == "maven" else None) if eco else "none")
        out.append(item(name, version, env, "library", ECOSYSTEM_SOURCE.get(eco, "none"), ident, **extra))
    return out


def _merge(kept: dict, other: dict) -> None:
    """The same component from another file: direct in any file is direct, via and manifest are unions."""
    kept.setdefault("files", [kept["file"]]).append(other["file"])
    if DEPTH_RANK[other["depth"]] < DEPTH_RANK[kept["depth"]]:
        kept["depth"] = other["depth"]
    via = sorted(set(kept.pop("via", [])) | set(other.get("via", [])))
    if kept["depth"] == "transitive":
        kept["via"] = via
    manifest = sorted(set(kept.get("manifest", [])) | set(other.get("manifest", [])))
    if manifest:
        kept["manifest"] = manifest
        kept["package_manager"] = package_manager(manifest, kept["ecosystem"]) or kept["package_manager"]
    order = ("name", "version", "environment", "kind", "source", "identifier", "ecosystem", "package_manager", "manifest",
             "depth", "via", "file", "files")
    for k in [k for k in order if k in kept] + [k for k in list(kept) if k not in order]:
        kept[k] = kept.pop(k)


READERS = {"pnpm-lock.yaml": _pnpm, "package-lock.json": _npm, "uv.lock": _uv, "go.sum": _gosum}


def generate(paths: list[Path], ecosystem, environment: str, internal_groups: list[str] | None = None) -> list[dict]:
    """ecosystem is informational (the file name picks the reader); a list is accepted for mixed targets.
    Several CycloneDX files (one per service module) are merged: the same component at the same version is kept once
    and `files` lists every file it came from; it is direct when any file says so, and via is the union."""
    out: list[dict] = []
    groups = tuple(internal_groups or ())
    declared = ecosystem if isinstance(ecosystem, str) else None
    seen: dict[tuple, dict] = {}
    for p in paths:
        p = Path(p)
        if p.name in READERS:
            out.extend(READERS[p.name](p, environment))
        elif p.suffix == ".json":
            for it in _sbom(p, environment, groups, declared):
                k = (it.get("group"), it["name"], it["version"], it["identifier"])
                if k in seen:
                    _merge(seen[k], it)
                    continue
                seen[k] = it
                out.append(it)
        else:
            raise ValueError(f"읽을 수 없는 잠금 파일: {p}")
    return out
