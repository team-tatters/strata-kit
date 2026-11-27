#!/usr/bin/env python3
"""The deterministic half of design.system: what a script can decide about a product's styles.

  python3 lint_tokens.py <project>/.strata/design/checks.yaml [--root DIR] [--strict]

Reads the project's checks.yaml (shape: data/example-checks.yaml) and reports

  raw colour   a colour typed in a declaration instead of a token (a custom property definition is a token)
  off ramp     a value of a ramped property (border-radius, font-size, gap …) that the ramp does not list
  contrast     a token pair below its WCAG ratio in a theme; `over:` names the token a translucent bg sits on
               (the key is not `on`, which YAML reads as true)
  in code      a colour typed in a component file, and the number of inline styles there

Raw colours, colours in code and contrast failures are errors (exit 1). Off-ramp values are warnings unless
--strict. Entries under `allow:` are skipped and counted. Needs PyYAML, as the kit does.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

HEX = re.compile(r"#[0-9a-fA-F]{3,8}\b")
FUNC = re.compile(r"\b(?:rgb|rgba|hsl|hsla|oklch|oklab|lab|lch|color)\([^)]*\)")
SKIP_VALUE = re.compile(r"var\(|calc\(|inherit|initial|unset|auto|none|normal|min\(|max\(|clamp\(")


def declarations(text: str):
    """Yield (line, selector, property, value) for every declaration; selector is the innermost rule's."""
    text = re.sub(r"/\*.*?\*/", lambda m: re.sub(r"[^\n]", " ", m.group()), text, flags=re.S)
    stack, buf, line, start = [], [], 1, 1
    quote = ""

    def flush():
        s = "".join(buf).strip()
        buf.clear()
        if stack and ":" in s:
            prop, _, value = s.partition(":")
            return start, stack[-1], prop.strip(), value.strip()
        return None

    for ch in text:
        if not buf or not "".join(buf).strip():
            start = line
        if quote:
            buf.append(ch)
            if ch == quote:
                quote = ""
        elif ch in "\"'":
            quote = ch
            buf.append(ch)
        elif ch == "{":
            stack.append(" ".join("".join(buf).split()))
            buf.clear()
        elif ch == "}":
            d = flush()
            if d:
                yield d
            if stack:
                stack.pop()
        elif ch == ";":
            d = flush()
            if d:
                yield d
        else:
            buf.append(ch)
        if ch == "\n":
            line += 1


def parse_colour(v: str):
    """(r, g, b, a) in 0..1 for a hex or rgb()/rgba() colour, else None."""
    v = v.strip()
    m = HEX.fullmatch(v)
    if m:
        h = v[1:]
        if len(h) in (3, 4):
            h = "".join(c * 2 for c in h)
        if len(h) not in (6, 8):
            return None
        n = [int(h[i:i + 2], 16) / 255 for i in range(0, len(h), 2)]
        return (n[0], n[1], n[2], n[3] if len(n) == 4 else 1.0)
    m = re.fullmatch(r"rgba?\(([^)]*)\)", v)
    if m:
        parts = [p for p in re.split(r"[,\s/]+", m.group(1).strip()) if p]
        try:
            rgb = [float(p.rstrip("%")) * (2.55 if p.endswith("%") else 1) / 255 for p in parts[:3]]
            a = (float(parts[3].rstrip("%")) / (100 if parts[3].endswith("%") else 1)) if len(parts) > 3 else 1.0
        except (ValueError, IndexError):
            return None
        return (rgb[0], rgb[1], rgb[2], a) if len(rgb) == 3 else None
    return None


def over(fg, bg):
    a = fg[3]
    return tuple(fg[i] * a + bg[i] * (1 - a) for i in range(3)) + (1.0,)


def luminance(c):
    lin = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c[:3]]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def contrast(fg, bg):
    hi, lo = sorted((luminance(fg), luminance(bg)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def norm(v) -> str:
    s = str(v).strip().lower()
    return "0" if re.fullmatch(r"0(px|rem|em|%)?", s) else s


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("checks")
    ap.add_argument("--root", help="project root (default: two levels above a .strata/design/checks.yaml, else cwd)")
    ap.add_argument("--strict", action="store_true", help="off-ramp values fail too")
    a = ap.parse_args(argv)
    try:
        import yaml
    except ImportError:
        print("PyYAML 이 없다 — python3 -m pip install pyyaml", file=sys.stderr)
        return 2
    path = Path(a.checks).resolve()
    cfg = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    root = Path(a.root).resolve() if a.root else (path.parents[2] if path.parent.name == "design" and path.parents[1].name == ".strata" else Path.cwd())
    ramps = {p: {norm(x) for x in vals} for p, vals in (cfg.get("ramps") or {}).items()}
    allow = cfg.get("allow") or []
    errors, warnings, allowed = [], [], 0
    tokens: dict[str, dict[str, str]] = {}   # selector -> {--name: value}

    def is_allowed(file, selector, prop):
        return any(x.get("file") == file and x.get("selector") == selector and x.get("property") == prop for x in allow)

    for rel in cfg.get("styles") or []:
        f = root / rel
        if not f.is_file():
            errors.append(f"{rel}: 파일 없음")
            continue
        for line, selector, prop, value in declarations(f.read_text(encoding="utf-8")):
            if prop.startswith("--"):
                tokens.setdefault(selector, {})[prop] = value
                continue
            raw = HEX.findall(value) + FUNC.findall(value)
            if raw:
                if is_allowed(rel, selector, prop):
                    allowed += 1
                else:
                    errors.append(f"{rel}:{line}: raw colour {', '.join(raw)} — {selector} {{ {prop} }}")
            if prop in ramps and not SKIP_VALUE.search(value):
                off = [t for t in value.replace("!important", "").split() if norm(t) not in ramps[prop]]
                if off:
                    if is_allowed(rel, selector, prop):
                        allowed += 1
                    else:
                        warnings.append(f"{rel}:{line}: {prop} {' '.join(off)} off the ramp — {selector}")

    inline = 0
    for rel in cfg.get("components") or []:
        p = root / rel
        files = [p] if p.is_file() else sorted(x for x in p.rglob("*") if x.suffix in (".tsx", ".jsx", ".ts", ".js", ".vue", ".svelte", ".swift"))
        for f in files:
            for n, text in enumerate(f.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
                inline += text.count("style={{")
                for m in re.finditer(r"""["'`](#[0-9a-fA-F]{3,8})["'`]""", text):
                    errors.append(f"{f.relative_to(root).as_posix()}:{n}: colour in code {m.group(1)}")

    themes = cfg.get("themes") or {}
    base = tokens.get(themes.get(cfg.get("base", ""), ""), {})
    for name, selector in themes.items():
        if selector not in tokens:
            errors.append(f"theme {name}: selector {selector} defines no tokens")
            continue
        vals = {**base, **tokens[selector]}
        for pair in cfg.get("contrast") or []:
            fg, bg = parse_colour(vals.get(pair["fg"], "")), parse_colour(vals.get(pair["bg"], ""))
            if not fg or not bg:
                warnings.append(f"contrast {name}: {pair['fg']} on {pair['bg']} — not a plain colour, not computed")
                continue
            under = parse_colour(vals.get(pair.get("over", ""), "")) if pair.get("over") else None
            if bg[3] < 1 and under:
                bg = over(bg, under)
            ratio = contrast(over(fg, bg) if fg[3] < 1 else fg, bg)
            if ratio + 1e-9 < float(pair["min"]):
                errors.append(f"contrast {name}: {pair['fg']} on {pair['bg']} = {ratio:.2f}, needs {pair['min']}")

    for x in errors:
        print("error  ", x)
    for x in warnings:
        print("warning", x)
    print(f"— {len(errors)} errors · {len(warnings)} warnings · {allowed} allowed · {inline} inline styles in code · "
          f"{sum(len(t) for t in tokens.values())} token definitions")
    return 1 if errors or (a.strict and warnings) else 0


if __name__ == "__main__":
    sys.exit(main())
