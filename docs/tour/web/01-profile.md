---
title: "1. Choose a profile"
sidebar: { order: 1 }
status: ready   # draft | ready — only ready pages are published
translated_from: 7a5b9dc20849
---

# 1. Choose a profile

## What you will do in this lesson

The web course is for people who have finished the common course and want to learn only what changes in a frontend
repository. By the end of this lesson you can create guidance that fits a Next.js repository, and you can explain why
the wizard chose that profile and what the profile added to the guidance.

The procedure is the same as in the common course's [3. Create guidance](../common/03-guidance.md) (diagnose → propose
→ a person approves → generate). One thing differs. Unlike `shop-docs`, which held only documents, this time the wizard
looks at the files and finds the **profile** `frontend.next-web`. A profile is the card selection, layer order, checking
tools and conventions bundled for one stack ([glossary](../../glossary.md)). Choosing this profile adds two frontend
cards (layers and the design contract) to the common cards, and writes the layer order and the checking tool into the
guidance.

Because the lesson assumes you finished the common course, the `STRATA_KIT` and `STRATA_VAULT` environment variables
must be set.

## Try it

First create the place in the vault where `shop-web`'s records will accumulate. Existing files are not overwritten, so
running it again is safe.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" vault-init "$STRATA_VAULT" --project shop-web
```

Next, create the example repository. For a real project, use the repository `create-next-app` made as it is. A handful
of files is enough here because, to recognise Next.js, the wizard looks only at a `next.config.*` file and the `"next"`
dependency in `package.json`.

```sh
$ mkdir -p ~/workspace/shop-web && cd ~/workspace/shop-web && git init
$ cat > package.json <<'EOF'
{
  "name": "shop-web",
  "private": true,
  "scripts": { "dev": "next dev", "build": "next build" },
  "dependencies": {
    "next": "^15.0.0", "react": "^19.0.0", "react-dom": "^19.0.0",
    "@tanstack/react-query": "^5.0.0"
  },
  "devDependencies": { "typescript": "^5.6.0" }
}
EOF
$ printf 'const nextConfig = {};\nexport default nextConfig;\n' > next.config.ts
$ mkdir -p app/orders && printf 'export default function Page() {\n  return <main>주문</main>;\n}\n' > app/orders/page.tsx
$ git add -A && git commit -m init
```

### Diagnose

Diagnosis reads only the repository's files and writes down which profile fits and what still needs to be asked.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" diagnose . --apply
```

```text
matched_profiles:
  frontend.next-web:
  - file:next.config.ts
  - content:package.json~"next"
always_loaded_total: 0
budget_ok: true
open_questions:
- key: domain
…
```

You are looking for `frontend.next-web` under `matched_profiles`, with two lines of evidence for that judgement (a file
name and a file's content).

### Propose

Reuse the answers you gave in the common course and change only `--profile frontend.next-web`. From these answers and
the diagnosis, the wizard picks the cards to turn on and writes a proposal.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" recommend . \
    --profile frontend.next-web --uses-vault yes --domain personal --harness claude --locale ko \
    --answer team_size=1 --answer lifetime=years --answer shared_envs=none --answer runtime=uv-venv \
    --apply
```

```text
proposal: 21 cards (12 must), 0 waived, 0 problems → .strata/kit/proposal.yaml
  facts: uses_vault True, uses_quilt False, domain_work False
  = rec.decision.orchestrator-decisions-flow-to-records: not loaded (condition uses_quilt)
  = rec.kb.generated-views: loaded (condition uses_vault)
  = rec.kb.link-currency: loaded (condition uses_vault)
  ? rec.data.soft-delete-only: not adopted — “삭제는 소프트 삭제만” 카드를 이 프로젝트의 must 로 채택합니까? …
  …
  ? enforcement: none declared — undeclared families are block (coverage, stages: advisory); --enforce family=advisory|default|block (layers, naming, rules, coverage, links, stages)
  …
```

A `?` line is a question this project can answer; an `=` line is a card settled automatically by a fact about the
project (whether it uses a vault, and so on). The run used `--locale ko`, so the question texts are in Korean — the
soft-delete line asks whether to adopt the "soft delete only" card as a must for this project. The last line,
`? enforcement`, is explained under "What happened" below.

### Approve and generate

Read the proposal `.strata/kit/proposal.yaml`; if you accept it, change `approved: false` at the bottom to
`approved: true` and generate the guidance files. `verify` checks that the generated guidance fits within its size budget
and that every approved must card made it in.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" generate . --apply
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" verify .
```

## What you should see

The gist of `verify` (trimmed). Look at `budget: ok` and `approved_musts: 12`.

```text
always_loaded_total: 5539
budget_bytes: 12288
budget: ok
approved_musts: 12
trigger_samples: 8/8
```

And the generated `AGENTS.md` should contain the two frontend cards (the two `rec.frontend.…` at the end of the line)
and a layers section (headed `레이어`, "Layers", because of `--locale ko`).

```text
## Should cards (on by default; full text in `$STRATA_KIT/core/cards/`)

`rec.context.entry-view-budget` · `rec.decision.extract-constraint` · `rec.kb.document-roles` · `rec.kb.update-in-place` · `rec.session.split-at-task-boundary` · `rec.spec.desired-vs-as-built` · `rec.structure.prepaid` · `rec.frontend.layered-surfaces` · `rec.frontend.design-contract`

## 레이어

- 프로필 레이어: `Foundation → Contract → DataState → Primitive UI → Semantic Component → Feature Block → Route Surface → App Shell` · 집행: dependency-cruiser
```

## What happened

- **Diagnosis** looks only at files. `next.config.ts` exists and `package.json` has `"next"`, so it answered that
  `frontend.next-web` fits. In the common course's `shop-docs` this same place read `matched_profiles: {}`.
- **The two cards the profile added** are both should. They are on by default, but you can turn them off by writing a
  reason (for card strengths see [Cards and base rules](../../concepts/cards-and-constitution.md)).
  - `rec.frontend.layered-surfaces` — UI code is split into eight layers from Foundation up to App Shell, and each layer
    refers only to the layers the table allows (the table is a graph, not a single line). Data calls live in DataState,
    and a route screen arranges feature blocks and may prefetch on the server, and holds nothing else. This is the
    subject of the next two lessons.
  - `rec.frontend.design-contract` — colours, spacing and font sizes come from tokens, and components use named variants
    instead of arbitrary values. This is the subject of lesson 4.
- The number of must cards (12) is the same as in the common course. A profile does not change "how you work"; it only
  adds "how code is divided" for this stack.
- **The layers section** records the layer order and the checking tool (dependency-cruiser) — `프로필 레이어` is "profile
  layers" and `집행` is "enforced by". The agent reads this line to decide which layer a new file belongs in. The actual
  blocking is done by the checker you attach in lesson 3.
- `? enforcement: none declared` — no checking **grade** (how hard a check result stops work) has been set yet. A check
  family with no grade is treated as `block` (a violation stops work); only `coverage` and `stages` merely report. You
  change the grade in lesson 3.

## If you get stuck

| What you see | What to do |
|---|---|
| `matched_profiles: {}` | Check that `next.config.*` or `package.json` (with the `"next"` dependency) is at the top of the repository. In a monorepo, run it against the app folder |
| A question saying two or more profiles fit | Pick your main stack with `--profile` |
| must is not 12 | Cards listed in `wizard.adopt_cards` in `~/.strata/config.yaml` are proposed as adopted in every project. If `default from user` appears at the end of that line, this is the case |
| A single-screen page | This is a case where the layer card does not fit (the card's "when it does not fit"). Turn it off with `--waive rec.frontend.layered-surfaces=<reason>` |

## Next lesson

[2. Frontend layers](02-layers.md) — divide the order screen into the eight layers the guidance lists, and write the
layer map that says which path belongs to which layer.
