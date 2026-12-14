# Design pack — sources and licenses

Nothing in this pack is copied from another project. The pack names the sources below because its procedure or its
guidance follows them.

## design.taste — procedure reference

The shape of the taste procedure follows **skeltonmedia/design-taste-skills** (https://github.com/skeltonmedia/design-taste-skills),
MIT, read at commit e0c84740c3f8388160f8dfcca366035e83243adb (2026-10-20): taste as recorded judgement, an interview over
references, a rejection log with reasons, promotion only of signals that recur (there: three times across different
sessions), and inferences marked as such. No text, file or code was copied. The strata version is written anew: one note
per project or brand instead of per person, three different briefs as the promotion threshold, an expression note with
computed relations, `"$STRATA_PYTHON" "$STRATA_KIT/kb" taste` checks, six locales (DEC-2026-11-01-10 · 11).

## design.brief — external design skills it may point to

design.brief may suggest, at its make step, a design skill the person already has installed (DEC-2026-11-01-12). The pack
does not ship, install or depend on them:

- **Taste Skill** — Leonxlnx/taste-skill (https://github.com/Leonxlnx/taste-skill), MIT, skill `design-taste-frontend`;
  checked at commit 12af471f627f866411b4bd785b19646d3672784c (2026-10-24).
- **Impeccable** — pbakaus/impeccable (https://github.com/pbakaus/impeccable), Apache-2.0; checked 2026-11-01.

## design.brief — category adapters

`design.brief/data/adapters.md` condenses the person's own document "디자인 스킬: 공통 코어와 카테고리 어댑터"
(claude.ai, 2026-11-01). The rules in it are common craft references (pyramid principle, action titles, WCAG 2.2 AA
contrast, platform touch-target sizes); no third-party text is copied (DEC-2026-11-01-13).

## design.system — principles, platform checks and structure

`design.system/data/` condenses the person's own document "데스크톱 앱 · ADE 디자인 검수 스킬 설계 가이드" (2026-11-18).
No third-party text is copied; the files restate, in the pack's own words, ideas from the sources that document names:

- **Apple Human Interface Guidelines** — Design principles, Designing for macOS, and the WWDC25 sessions on the new
  design system (https://developer.apple.com/design/human-interface-guidelines). The eight principles and the three
  system principles are named after Apple's; the questions under them are the pack's.
- **microsoft/vscode — design-philosophy skill** — the three layers (values, principles, moves) and the order of a
  finding (feeling, surface, principle, move, number). Structure only; no VS Code token or text.
- **VS Code UX Guidelines, IntelliJ Platform UI Guidelines, Fluent 2, Evil Martians' articles on developer tools** —
  the conventions summarised in `data/platform.md`.

The external skills that document lists for comparison (ehmo/platform-design-skills, raintree-technology/apple-hig-skills,
CharlesWiltgen/axiom, sanky369/vibe-building-skills, phazurlabs/ux-ui-mastery, pbakaus/impeccable) were not read or
copied for this pack. `scripts/lint_tokens.py` is the pack's own.
