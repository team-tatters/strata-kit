"""Snapshot generator (order 2026.11.10-02, quilt DEC-2026-11-10-03): the file a Quilt hub writes for a read-only
piece — projects/<project>/security/inventory/<environment>.snapshot.json, the latest reading, replaced in place —
becomes the same items the hand-entered input gives (compose.os_items · deb_items · image_item are reused, not copied).

  {version: 1, source: "quilt", piece, occurred_at, received_at, os: {id, version_id, codename, pretty_name, kernel, arch},
   package_manager: "dpkg" | "rpm" | "", packages_reason, packages: [{name, version, arch}],
   containers_readable, containers_reason, images: [{ref, id}], containers: [{name, image, image_id, state}], omitted}

What the piece could not read is one blind item with the reason it gave (`packages`, `containers`), never an empty
list. rpm packages are listed with the version string rpm prints and a purl kept beside the item (`purl`), but with no
identifier: no rpm source is attached yet and the collector sends every pkg: identifier out, so they are asked of
nobody and stand behind one blind line (`rollup`). received_at is not read: the hub does not rewrite an unchanged
file, so it is the time of the first write, not of the last word — the hub knows which server went quiet."""
from __future__ import annotations

import json
import re
from pathlib import Path

from kb.security.generators import item
from kb.security.generators.compose import deb_items, image_item, os_items, split_image

VERSION = 1
IMAGE_ID = re.compile(r"^(sha256:)?[0-9a-f]{12,64}$")


def load(path: Path) -> dict:
    doc = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(doc, dict):
        raise ValueError(f"{Path(path).name}: 스냅샷 모양이 아님")
    return doc


def os_spec(doc: dict) -> dict:
    o = doc.get("os") or {}
    spec = {"name": o.get("id"), "version": o.get("version_id"), "codename": o.get("codename"), "kernel": o.get("kernel")}
    return {k: str(v) for k, v in spec.items() if v}


def rpm_purl(vendor: str, name: str, version: str, arch: str, distro: str) -> str:
    epoch, _, rest = version.partition(":") if ":" in version else ("", "", version)
    q = [f"arch={arch}"] if arch else []
    q += [f"distro={distro}"] if distro else []
    q += [f"epoch={epoch}"] if epoch else []
    return f"pkg:rpm/{vendor}/{name}@{rest}" + ("?" + "&".join(q) if q else "")


def package_items(doc: dict, environment: str, spec: dict, file: str) -> list[dict]:
    manager, pkgs = doc.get("package_manager") or "", [p for p in (doc.get("packages") or []) if p.get("name")]
    if manager == "dpkg":
        return deb_items([(str(p["name"]), str(p.get("version", ""))) for p in pkgs], environment, spec, file)
    if manager == "rpm":
        vendor = str(spec.get("name", "unknown")).lower()
        distro = f"{vendor}-{spec['version']}" if spec.get("version") else ""
        out = [item(str(p["name"]), str(p.get("version", "")), environment, "package", "none", "none", rollup="packages", file=file,
                    purl=rpm_purl(vendor, str(p["name"]), str(p.get("version", "")), str(p.get("arch") or ""), distro)) for p in pkgs]
        return out + [item("packages", "rpm", environment, "package", "none", "none", blind_candidate=True, file=file,
                           blind_reason=f"rpm 계열 패키지 {len(pkgs)}개 — 대조할 원천이 없다")]
    reason = doc.get("packages_reason") or (f"모르는 패키지 관리자 {manager!r}" if manager else "패키지 관리자를 찾지 못했다")
    return [item("packages", "unknown", environment, "package", "none", "none", blind_candidate=True, file=file,
                 blind_reason=f"패키지를 읽지 못했다 — {reason}")]


def known_ref(image_id: str, images: list[dict]) -> str:
    """The name the image list has for an id. One id often carries several tags (dev, dev-latest, dev-<commit>): the
    pinned tag says more than a floating one, so it is taken first; among equals the first by name, so two runs agree."""
    short = image_id.removeprefix("sha256:")
    refs = sorted(str(i.get("ref")) for i in images if i.get("ref") and str(i.get("id") or "").removeprefix("sha256:").startswith(short))
    pinned = [r for r in refs if not split_image(r)[2]]
    return (pinned or refs or [""])[0]


def container_items(doc: dict, environment: str, project: str, links: dict, prefixes: tuple, file: str) -> list[dict]:
    """One item per container (running or not), named by the container. An image nobody runs is not an item."""
    if not doc.get("containers_readable"):
        return [item("containers", "unknown", environment, "image", "none", "none", blind_candidate=True, file=file,
                     blind_reason=f"컨테이너를 읽지 못했다 — {doc.get('containers_reason') or '이유 없음'}")]
    out = []
    for c in doc.get("containers") or []:
        if not c.get("name"):
            continue
        ref, extra = str(c.get("image") or ""), {k: c[k] for k in ("state", "image_id") if c.get(k)}
        if IMAGE_ID.match(ref):       # docker shows the id when the tag was taken away: use the name the image list has
            ref = known_ref(ref, doc.get("images") or []) or f"untagged@{ref}"
        out.append(image_item(str(c["name"]), ref or "unknown", environment, project, links, prefixes, file, **extra))
    return out


def items(doc: dict, environment: str, project: str, file: str = "", manual_links: dict | None = None,
          internal_prefixes: list[str] | None = None) -> list[dict]:
    if doc.get("version") != VERSION:
        raise ValueError(f"{project}/{environment}: 모르는 스냅샷 판 {doc.get('version')!r} (읽는 판 {VERSION})")
    spec = os_spec(doc)
    out = os_items(spec, environment) or [item("os", "unknown", environment, "os", "none", "none", blind_candidate=True,
                                               blind_reason="운영체제를 읽지 못했다")]
    out += package_items(doc, environment, spec, file)
    out += container_items(doc, environment, project, manual_links or {}, tuple(internal_prefixes or ()), file)
    return out


def generate(path: Path, environment: str, project: str, manual_links: dict | None = None, internal_prefixes: list[str] | None = None) -> list[dict]:
    return items(load(path), environment, project, file=Path(path).name, manual_links=manual_links, internal_prefixes=internal_prefixes)
