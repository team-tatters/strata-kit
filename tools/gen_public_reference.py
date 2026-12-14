#!/usr/bin/env python3
"""Generate the reference pages of the public docs from their sources (DEC-2026-11-02-09).

  python3 tools/gen_public_reference.py --out DIR [--locale ko|en|ja|zh|es|fr|all]

Writes DIR/<locale>/reference/{cards,skills,cli,profiles}.md for the six site locales. Nothing here is written by
hand: cards from core/cards/*.yaml (their own six-locale fields), skills from skills/*/SKILL.md and
skills/*/i18n/<locale>.md (overview paragraph), commands from the `kb` and wizard help text, profiles from
profiles/*/profile.yaml (with their localized titles). A source without the locale falls back to English. Decision and backlog
ids are dropped from the text — public docs explain without pointing into private records. tools/project_public.py
calls this while building the projection, so a published table always matches the revision it came from.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

import yaml

KIT = Path(__file__).resolve().parents[1]
LOCALES = ("ko", "en", "ja", "zh", "es", "fr")
IDS = re.compile(r"\s*\((?:[^()]*?\b(?:DEC|MB)-[\w-]+[^()]*)\)|\b(?:DEC|MB)-[A-Za-z0-9-]*\d{2,}[A-Za-z0-9-]*")
T = {
    "ko": {"cards": "카드", "skills": "스킬", "cli": "명령", "profiles": "프로필", "gen": "이 문서는 원천에서 생성된다 — 손으로 고치지 않는다.",
           "id": "카드", "strength": "강도", "claim": "주장", "applies": "적용", "skill": "스킬", "what": "무엇을 하나",
           "profile": "프로필", "title": "이름", "status": "상태", "layers": "레이어", "checkers": "검사기",
           "cards_lede": "권고 카드 전체. must 는 협상하지 않고, should 는 사유를 남기면 끌 수 있으며, may 는 조언이다.",
           "skills_lede": "에이전트가 따르는 절차. 각 스킬은 증거 요구로 끝난다.",
           "cli_lede": "kit 의 명령줄 도구. 자세한 옵션은 각 명령의 --help.",
           "profiles_lede": "스택별 묶음. active 는 실제 프로젝트에서 검사기가 돈 기록이 있는 프로필이다."},
    "en": {"cards": "Cards", "skills": "Skills", "cli": "Commands", "profiles": "Profiles", "gen": "This page is generated from the sources — do not edit it by hand.",
           "id": "Card", "strength": "Strength", "claim": "Claim", "applies": "Applies when", "skill": "Skill", "what": "What it does",
           "profile": "Profile", "title": "Title", "status": "Status", "layers": "Layers", "checkers": "Checkers",
           "cards_lede": "Every recommendation card. `must` is not negotiated, `should` can be switched off with a recorded reason, `may` is advice.",
           "skills_lede": "Procedures the agent follows. Every skill ends with evidence requirements.",
           "cli_lede": "The kit's command-line tools. Each command's --help lists its options.",
           "profiles_lede": "Per-stack bundles. Active means a checker for the profile's rules has run on a real project and left a record."},
    "ja": {"cards": "カード", "skills": "スキル", "cli": "コマンド", "profiles": "プロファイル", "gen": "このページはソースから生成される — 手で編集しない。",
           "id": "カード", "strength": "強度", "claim": "主張", "applies": "適用される場面", "skill": "スキル", "what": "何をするか",
           "profile": "プロファイル", "title": "名前", "status": "状態", "layers": "レイヤー", "checkers": "検査器",
           "cards_lede": "推奨カードの一覧。must は交渉しない。should は理由を記録すれば外せる。may は助言。",
           "skills_lede": "エージェントが従う手順。どのスキルも証拠の要求で終わる。",
           "cli_lede": "kit のコマンドラインツール。詳しいオプションは各コマンドの --help にある。",
           "profiles_lede": "スタックごとのまとまり。active は、そのプロファイルのルールの検査器が実際のプロジェクトで実行され記録を残したことを指す。"},
    "zh": {"cards": "卡片", "skills": "技能", "cli": "命令", "profiles": "配置文件", "gen": "本页由源文件生成 — 不要手工编辑。",
           "id": "卡片", "strength": "强度", "claim": "主张", "applies": "适用场景", "skill": "技能", "what": "做什么",
           "profile": "配置文件", "title": "名称", "status": "状态", "layers": "层", "checkers": "检查器",
           "cards_lede": "全部推荐卡片。must 不可协商，should 记录理由后可以关闭，may 是建议。",
           "skills_lede": "智能体遵循的流程。每个技能都以证据要求结尾。",
           "cli_lede": "kit 的命令行工具。详细选项见各命令的 --help。",
           "profiles_lede": "按技术栈划分的组合。active 表示该配置文件规则的检查器已在真实项目上运行并留下记录。"},
    "es": {"cards": "Tarjetas", "skills": "Skills", "cli": "Comandos", "profiles": "Perfiles", "gen": "Esta página se genera a partir de las fuentes — no la edites a mano.",
           "id": "Tarjeta", "strength": "Fuerza", "claim": "Afirmación", "applies": "Cuándo aplica", "skill": "Skill", "what": "Qué hace",
           "profile": "Perfil", "title": "Nombre", "status": "Estado", "layers": "Capas", "checkers": "Verificadores",
           "cards_lede": "Todas las tarjetas de recomendación. `must` no se negocia, `should` se puede desactivar dejando un motivo registrado, `may` es un consejo.",
           "skills_lede": "Procedimientos que sigue el agente. Cada skill termina con requisitos de evidencia.",
           "cli_lede": "Las herramientas de línea de comandos del kit. El --help de cada comando lista sus opciones.",
           "profiles_lede": "Paquetes por stack. Active significa que un verificador de las reglas del perfil se ha ejecutado en un proyecto real y ha dejado registro."},
    "fr": {"cards": "Cartes", "skills": "Skills", "cli": "Commandes", "profiles": "Profils", "gen": "Cette page est générée à partir des sources — ne la modifiez pas à la main.",
           "id": "Carte", "strength": "Force", "claim": "Affirmation", "applies": "S'applique quand", "skill": "Skill", "what": "Ce qu'il fait",
           "profile": "Profil", "title": "Nom", "status": "Statut", "layers": "Couches", "checkers": "Vérificateurs",
           "cards_lede": "Toutes les cartes de recommandation. `must` ne se négocie pas, `should` peut être désactivée avec une raison consignée, `may` est un conseil.",
           "skills_lede": "Les procédures que suit l'agent. Chaque skill se termine par des exigences de preuve.",
           "cli_lede": "Les outils en ligne de commande du kit. Le --help de chaque commande liste ses options.",
           "profiles_lede": "Des ensembles par stack. Active signifie qu'un vérificateur des règles du profil a tourné sur un projet réel et laissé une trace."},
}
OVERVIEW = r"Overview|개요|概要|概述|Resumen|Visión general|Aperçu|Vue d'ensemble"


def clean(text: str) -> str:
    return re.sub(r"\s+", " ", IDS.sub("", str(text or ""))).strip().replace("|", "\\|")


def loc(v, locale: str) -> str:
    if isinstance(v, dict):
        return v.get(locale) or v.get("en") or ""
    return v or ""


def cards(kit: Path, locale: str) -> str:
    rows = []
    for p in sorted((kit / "core" / "cards").glob("*.yaml")):
        c = (yaml.safe_load(p.read_text(encoding="utf-8")) or {}).get("card") or {}
        if c.get("status") != "active":
            continue
        applies = "; ".join(loc(a, locale) for a in (c.get("applies_when") or [])[:2])
        rows.append((["must", "should", "may"].index(c.get("strength", "may")), c["id"],
                     f"| `{c['id']}` | {c.get('strength')} | {clean(loc(c.get('short_claim') or c.get('claim'), locale))} | {clean(applies)} |"))
    t = T[locale]
    head = [f"| {t['id']} | {t['strength']} | {t['claim']} | {t['applies']} |", "|---|---|---|---|"]
    return "\n".join([t["cards_lede"], "", *head, *[r[2] for r in sorted(rows)]])


def _overview(path: Path) -> str:
    """The first paragraph under the overview heading of a skill body ('## Overview' in English, its translation in
    the i18n bodies)."""
    if not path.is_file():
        return ""
    text = path.read_text(encoding="utf-8")
    m = re.search(rf"^## (?:{OVERVIEW})\s*\n+(.+?)(?:\n\s*\n|\Z)", text, re.M | re.S)
    return m.group(1) if m else ""


def skills(kit: Path, locale: str) -> str:
    t = T[locale]
    rows = []
    for d in sorted([*(kit / "skills").glob("*/"), *(kit / "skills" / "packs").glob("*/*/")]):
        sk = d / "SKILL.md"
        if not sk.is_file():
            continue
        name = re.search(r"^name:\s*(\S+)", sk.read_text(encoding="utf-8"), re.M)
        if not name:
            continue
        text = _overview(d / "i18n" / f"{locale}.md") if locale != "en" else ""
        text = text or _overview(sk)
        pack = " (pack)" if "/packs/" in str(d) else ""
        rows.append(f"| `{name.group(1)}`{pack} | {clean(text)} |")
    return "\n".join([t["skills_lede"], "", f"| {t['skill']} | {t['what']} |", "|---|---|", *rows])


def cli(kit: Path, locale: str) -> str:
    t = T[locale]
    kb_help = subprocess.run([sys.executable, str(kit / "kb")], capture_output=True, text=True, cwd=kit)
    kb_text = IDS.sub("", (kb_help.stdout or kb_help.stderr).strip())
    tools = []
    for name in ("wizard.py", "doctor.py", "project_public.py", "gen_claude_plugin.py", "gen_codex_bundle.py"):
        p = kit / "tools" / name
        if p.is_file():
            doc = re.search(r'^"""(.+?)(?:\n\n|""")', p.read_text(encoding="utf-8"), re.S)
            tools.append(f"| `tools/{name}` | {clean(doc.group(1) if doc else '')} |")
    return "\n".join([t["cli_lede"], "", "## python3 -m kb", "", "```text", kb_text, "```", "", "## tools/", "",
                      "| | |", "|---|---|", *tools])


def profiles(kit: Path, locale: str) -> str:
    t = T[locale]
    rows = []
    for p in sorted((kit / "profiles").glob("*/profile.yaml")):
        d = (yaml.safe_load(p.read_text(encoding="utf-8")) or {}).get("profile") or {}
        rows.append(f"| `{d.get('id')}` | {clean(loc(d.get('title'), locale)) or '-'} | {d.get('status')} | {clean(d.get('layers') or '-')} "
                    f"| {clean(', '.join(d.get('enforcement') or []) or '-')} |")
    return "\n".join([t["profiles_lede"], "", f"| {t['profile']} | {t['title']} | {t['status']} | {t['layers']} | {t['checkers']} |",
                      "|---|---|---|---|---|", *rows])


def generate(kit: Path = KIT, locales=LOCALES) -> dict[str, str]:
    out = {}
    for locale in locales:
        t = T[locale]
        for key, fn in (("cards", cards), ("skills", skills), ("cli", cli), ("profiles", profiles)):
            out[f"{locale}/reference/{key}.md"] = (f"---\ntitle: {t[key]}\nstatus: ready\ngenerated: true\n---\n\n# {t[key]}\n\n"
                                                   f"> {t['gen']}\n\n{fn(kit, locale)}\n")
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", required=True)
    ap.add_argument("--locale", default="all", choices=["all", *LOCALES])
    a = ap.parse_args(argv)
    locales = LOCALES if a.locale == "all" else (a.locale,)
    out = Path(a.out)
    for rel, text in generate(KIT, locales).items():
        (out / rel).parent.mkdir(parents=True, exist_ok=True)
        (out / rel).write_text(text, encoding="utf-8")
        print(f"wrote {rel}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
