---
title: "3. Layer checker"
sidebar: { order: 3 }
status: ready   # draft | ready — only ready pages are published
translated_from: a7b8ba95701c
---

# 3. Layer checker

## What you will do in this lesson

The layer direction set in lesson 2 is, for now, only a request: breaking it stops nothing. In this lesson you attach
dependency-cruiser, the checker that actually judges that rule. By the end you know where and how a layer violation is
caught, and you can set how strict the check is to suit your project.

First you create, on purpose, a violation in which a Semantic Component, which should only receive props, calls a data hook directly, and watch the checker and
the edit hook catch it. Then, leaving the violation in place, you change the checking **grade** from `advisory`
(report only) → `default` (block unless there is an override with a reason and an expiry) → `block` (always block), and
see how the result changes ([glossary](../../glossary.md)).

## Try it

### Attach the checker

Install dependency-cruiser and a YAML parser as dev dependencies, and copy the four checker templates the profile
provides into the repository.

```sh
$ npm install --save-dev dependency-cruiser yaml
$ mkdir -p scripts/strata
$ E="$STRATA_KIT/profiles/frontend.next-web/enforcement"
$ for f in depcruise-layers.cjs depcruise-layers.core.cjs check-diff-rules.cjs diff-rules.json; do
    cp "$E/$f.template" "scripts/strata/$f"; done
```

Add two lines to `scripts` in `package.json`. The template looks for the layer map next to its own folder, so if you put
it in `scripts/strata/`, tell it where the map is with `STRATA_LAYER_MAP`. The second line is used in lesson 4.

```json
"depcruise:layers": "STRATA_LAYER_MAP=.strata/layer-map.yaml depcruise --config scripts/strata/depcruise-layers.cjs src app",
"check:diff-rules": "node scripts/strata/check-diff-rules.cjs --base-ref main"
```

First check that the checker is attached and that lesson 2's code is clean.

```sh
$ npm run depcruise:layers
```

```text
✔ no dependency violations found (12 modules, 12 dependencies cruised)
```

The numbers in parentheses depend on the files in your repository. If it reports no violations, commit what you have so far. You come back to this state in the next section.

### Create a violation

You want the status badge to receive only the order id and look up the status itself, so you change `OrderStatusBadge`,
a Semantic Component, to call the data hook directly. As you saw in lesson 2, Semantic Component may not use DataState,
so this breaks the rule.

```tsx
// src/ui/semantic/OrderStatusBadge.tsx
import { Badge } from '../primitives/Badge';
import { useOrderListQuery } from '../../data-state/useOrderListQuery';

export function OrderStatusBadge({ id }: { id: number }) {
  const { data = [] } = useOrderListQuery();
  return <Badge intent="success">{data.find((o) => o.id === id)?.status}</Badge>;
}
```

```sh
$ npm run depcruise:layers
```

```text
  error layer:Semantic_Component: src/ui/semantic/OrderStatusBadge.tsx → src/data-state/useOrderListQuery.ts

x 1 dependency violations (1 errors, 0 warnings). 12 modules, 12 dependencies cruised.
```

One line shows which file used which file and got caught, and the exit code is 1. The **edit hook**, which runs right
after the agent changes a file, sees the same violation. `check-layer` runs that hook by hand.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" check-layer src/ui/semantic/OrderStatusBadge.tsx
```

```text
❌ Strata 레이어 위반 — 쓴 뒤 감지 — src/ui/semantic/OrderStatusBadge.tsx
   현재 레이어: Semantic_Component
   참조 가능: ['Foundation', 'Contract', 'Primitive_UI']

   ⚠ [dependency_direction] Semantic_Component에서 DataState 참조 불가. 허용: ['Foundation', 'Contract', 'Primitive_UI'] — src/data-state/useOrderListQuery.ts
     import: ../../data-state/useOrderListQuery
```

The edit hook (its message is in Korean: "layer violation — detected after write", current layer, layers it may
reference) also shows the list of layers the current layer may use. Its exit code is 2, and in Claude Code this message
goes straight back to the agent, so the agent fixes it itself.

### Change the grade

When you wrap the checker with `kb enforce run`, the result is recorded in the vault's violation ledger, and the grade
the project set decides whether to stop. To see the difference between grades, run it with the violation still in
place.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" enforce run --family layers -- npm run --silent depcruise:layers
```

```text
BLOCK  enforce layers — layers 위반 (exit 1) — 기록: ~/workspace/vault/projects/shop-web/measurements/violations.yaml
…
```

The `BLOCK` at the start of the line is the verdict (`위반` is "violation", `기록` is "recorded in"). No grade was ever
set, so it is treated as `block` and stops with exit code 2. A project with too many existing violations to fix right
away starts with `advisory`. A grade is part of the guidance too, so it is written into the wizard's proposal and goes
through approval.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" recommend . \
    --profile frontend.next-web --uses-vault yes --domain personal --harness claude --locale ko \
    --enforce layers=advisory --apply
```

```text
proposal: … → .strata/kit/proposal.next.yaml — .strata/kit/proposal.yaml is approved and kept; review proposal.next.yaml, then replace it and set approved: true
…
  ? enforcement: layers advisory — undeclared families are block (coverage, stages: advisory); …
```

The wizard leaves the already approved proposal alone and writes `proposal.next.yaml` next to it. Check what changes
with a diff.

```sh
$ diff .strata/kit/proposal.yaml .strata/kit/proposal.next.yaml
```

```text
…
< enforcement: {}
---
> enforcement:
>   layers: advisory
…
< approved: true
---
> approved: false
```

Only the grade line and the approval mark change. If you accept, swap in the new proposal, approve it, generate again,
and run the same check again.

```sh
$ mv .strata/kit/proposal.next.yaml .strata/kit/proposal.yaml   # then approved: true
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" generate . --apply
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" enforce run --family layers -- npm run --silent depcruise:layers
```

```text
note   enforce layers — layers 위반 (exit 1) — 기록: ~/workspace/vault/projects/shop-web/measurements/violations.yaml
…
```

The same violation is now only recorded as a `note` and passes with exit code 0. Apply `--enforce layers=default` the
same way and run again:

```text
FAIL   enforce layers — layers 위반 (exit 1) — 기록: ~/workspace/vault/projects/shop-web/measurements/violations.yaml (default: 사유·기한으로 덮어쓸 수 있음)
…
```

`FAIL` is a failure, but as the note at the end of the line says ("can be overridden with a reason and an expiry"), it
passes if there is an **override** that records a reason and an expiry. Now fix the violation. Let `OrderListSection`,
which is a Feature Block, fetch the data and pass the status value to the badge as props. Here, just restore the badge
file.

```sh
$ git checkout src/ui/semantic/OrderStatusBadge.tsx
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" enforce run --family layers -- npm run --silent depcruise:layers
```

## What you should see

```text
enforce layers: clean (default)

✔ no dependency violations found (12 modules, 12 dependencies cruised)
```

The value in parentheses is the grade in force. Raise it to `--enforce layers=block`, run once more, and when you see
`clean (block)` you are done. `enforce show` tells you the current grade and where the records accumulate.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" enforce show
```

```text
enforcement: layers block · undeclared families: block (coverage: advisory)
ledger: ~/workspace/vault/projects/shop-web/measurements/violations.yaml
```

## What happened

- **The checker does not hold the rules.** At run time, `depcruise-layers.cjs` reads the kit's `layer-rules.yaml` and
  your layer map and builds the forbidden rules from them. When a rule changes, you do not need to copy the template
  again.
- **Two layers of checking**: the edit hook (`kb check-layer`) is the fast path that tells the agent right after it
  writes, and dependency-cruiser running in CI gives the authoritative verdict. The edit hook blocks only violations
  **this edit created**; violations already in the file are only reported.
- **Rules that import direction cannot fully catch** are handled by diff rules. A route file may import DataState to
  prefetch on the server, so a route file calling a client query hook (`use…Query`) is not a violation by import
  direction alone. dependency-cruiser and the edit hook therefore let it through, and the diff rule you copied with them
  (`no-client-datastate-in-route`) catches it in new lines. You run the diff rules in lesson 4.
- **The grade** decides how the same violation is handled.

  | Grade | When there is a violation |
  |---|---|
  | `advisory` | Record it and pass |
  | `default` | Fail — unless there is an override (`.strata/gate-overrides.yaml`) with a reason and an expiry |
  | `block` | Fail |

  A family with no grade set is `block` (only `coverage` and `stages` merely report). This is so the kit does not
  quietly release what an existing checker used to stop.
- **Every run is recorded**, clean runs included. From the numbers accumulated in `violations.yaml` you judge "violations
  now stay at 0, so we can raise it". Raising is a decision too, so it goes through a proposal and approval.
- At every grade the agent's rule is the same: do not write new violations, and report it if you end up writing one. The
  grade is only how hard the harness blocks.

## If you get stuck

| What you see | What to do |
|---|---|
| The checker fails looking for `scripts/strata/.strata/layer-map.yaml` | The template looks for the map next to its own folder. Put `STRATA_LAYER_MAP=.strata/layer-map.yaml` in front of the command |
| The checker cannot find a YAML module | `npm install --save-dev yaml` (or `js-yaml`) |
| `warn layer:unmapped-target` | You used a file that no line of the map catches. Widen the map or send it to a `_` layer |
| The wrapped run fails although there is no violation | The checker failed to start or its configuration is broken. That is a checker error, not a violation, so it fails even under `advisory` — a grade does not hide a broken check |
| Too many existing violations | Start with `advisory`, watch the numbers, then raise it. Record intended exceptions in the map's `exceptions:` together with the id of the decision that allowed them |

The procedure for raising a grade is in [Promote a grade](../../guides/promote-a-grade.md).

## Next lesson

[4. Design contract](04-design-contract.md) — with the diff-rules check you copied in this lesson, see how colours and
spacing written straight into code get caught.
