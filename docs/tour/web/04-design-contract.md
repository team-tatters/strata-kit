---
title: "4. Design contract"
sidebar: { order: 4 }
status: ready   # draft | ready — only ready pages are published
translated_from: fb4ab4af49bc
---

# 4. Design contract

## What you will do in this lesson

The second card the profile added in lesson 1 is the design contract: colours, spacing and font sizes come from
**tokens** (design values named and kept in one place), and components do not use arbitrary values. By the end of this
lesson you know how that promise is kept in code, and you can leave a truly necessary exception with an expiry.

While adding a component that shows the order total, you write the colour and padding from the mock-up straight into
the code. You watch the **diff rules** check you copied in lesson 3 catch those values in the newly added lines, then
switch them to tokens and pass.

## Try it

### Tokens

`shop-web`'s tokens live in Foundation, the lowest layer. Tokens come in two tiers. A raw value that holds the actual
value (T1 in the check messages) gets a palette name, and an alias that points to it (T2) gets **the meaning of its
use**. Components use aliases only.

```css
/* src/foundation/tokens.css */
:root {
  --blue-60: #2f6fde;
  --gray-10: #f4f5f7;
  --gray-70: #4a4f57;
  --space-2: 8px;
  --space-3: 12px;

  --color-surface-default: var(--gray-10);
  --color-text-muted: var(--gray-70);
  --color-action-primary-bg: var(--blue-60);
}
```

### A component with raw values

The diff rules look only at the difference from the base branch (`main`), so work on a new branch. While creating the
total component, you copy the colour and padding from the mock-up as they are.

```sh
$ git checkout -b order-total
```

```tsx
// src/ui/semantic/OrderTotal.tsx
import { formatWon } from '../../foundation/money.util';

export function OrderTotal({ amount }: { amount: number }) {
  return (
    <p className="rounded-[6px] bg-[#f4f5f7]" style={{ color: '#4a4f57', padding: '12px' }}>
      합계 {formatWon(amount)}
    </p>
  );
}
```

```sh
$ git add -A && git commit -m "주문 합계"
$ npm run --silent check:diff-rules
```

```text
❌ diff rule violations: 3

src/ui/semantic/OrderTotal.tsx:5  [no-arbitrary-design-value] Do not use raw arbitrary values in spacing, font size, line height, radius, shadow or z-index utilities — use an alias token class or a variable reference (p-[--space-3], p-(--space-3), p-[var(--space-3)]) …
    <p className="rounded-[6px] bg-[#f4f5f7]" style={{ color: '#4a4f57', padding: '12px' }}>
src/ui/semantic/OrderTotal.tsx:5  [no-arbitrary-color-value] Do not use raw color arbitrary values (bg-[#fff], text-[rgb(…)]) in color utilities — use an alias color class or bg-[var(--…)] …
    <p className="rounded-[6px] bg-[#f4f5f7]" style={{ color: '#4a4f57', padding: '12px' }}>
src/ui/semantic/OrderTotal.tsx:5  [no-raw-style-value] Do not use raw values for design properties of a style object (color, margin/padding/gap, fontSize/lineHeight, borderRadius, boxShadow, zIndex) — use 'var(--…)' or a token constant. …
    <p className="rounded-[6px] bg-[#f4f5f7]" style={{ color: '#4a4f57', padding: '12px' }}>
```

Each violation gives the file and line, the rule name, and what to use instead. Three rules caught one line: the corner
radius `rounded-[6px]`, the background colour `bg-[#f4f5f7]`, and the style object's `color` and `padding`.

### Switch to tokens

Colour and padding already have aliases, so point to them. There is no radius token yet, so add one to Foundation and
make the component point to that variable.

```css
/* src/foundation/tokens.css — one line inside :root */
  --radius-sm: 6px;
```

```tsx
<p className="rounded-[--radius-sm] bg-[var(--color-surface-default)]" style={{ color: 'var(--color-text-muted)', padding: 'var(--space-3)' }}>
```

```sh
$ git add -A && git commit -m "주문 합계: 토큰으로"
$ npm run --silent check:diff-rules
```

## What you should see

```text
✅ diff rules passed (10 added lines, 13 rules)
```

The line that added a raw value (`6px`) to `tokens.css` is not caught. Raw values belong only in Foundation, and the
rules do not check the `foundation/` folder.

To record the result and stop according to the grade, as in lesson 3, wrap it with `kb enforce run`. The diff rules
belong to the `rules` check family. No grade has been set for this family, so it is judged as `block`.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" enforce run --family rules -- npm run --silent check:diff-rules
```

```text
enforce rules: clean (block)
✅ diff rules passed (10 added lines, 13 rules)
```

## What happened

- **Only new lines are checked.** `check-diff-rules.cjs` applies the rules only to lines added in the difference from
  `main`. It leaves existing code with hard-coded values alone and makes code written from now on keep the contract.
- **Why two tiers**: a raw value such as `--gray-70` is a palette name, and `--color-text-muted` is an intent. When
  components point only to intents, dark mode or a rebrand ends by changing the aliases' values. The bigger gain is that
  designers, agents and code speak the same vocabulary (alias names).
- **Palette classes are raw values too.** Using a Tailwind class such as `text-gray-700` in a component is caught by
  another rule.

  ```text
  src/ui/semantic/RefundNotice.tsx:2  [no-primitive-token-class] T1 (palette scale) classes are not allowed in components — use alias classes (bg-surface-*, text-*-muted …) (frontend-tokens.md). Adjust the pattern to the project's palette names
      return <p className="text-gray-700">환불은 3영업일 안에 처리됩니다.</p>;
  ```

- **Outside the rules**: layout values such as width, height and position (`w-[320px]`), the value `0`, and arbitrary
  values that point to an alias variable are not caught. Appearance (colour, type, inner padding, borders) is the
  tokens' job; placement is the layout's job.
- This lesson used only the default rules in `diff-rules.json`. The rules live in the JSON and the script knows nothing
  about them — if your palette names differ, adjust that file's patterns to the project.

## If you get stuck

A truly necessary exception is left as a comment **marker** in the code (a comment starting with `@strata:…`).

| What you see | What to do |
|---|---|
| The value really is used only once | Add `@strata:token-exception <reason> until YYYY-MM-DD` on the same line or the line just above. With an empty reason or a past date it has no effect |
| The value is measured at run time (virtual scroll position, measured width) | Add `@strata:computed <reason>`. It has no expiry. It has no effect on palette classes |
| `[token-exception-expiry] token-exception expired` | The exception's expiry has passed. Promote the value to an alias (record the new alias as a decision) or remove it. This rule looks at every tracked file, unchanged lines included |
| The same value is needed in several places | Do not add more exceptions; create an alias |
| The base branch is not `main` | Change `--base-ref <branch>`. To check a single uncommitted file, use `--file <path>` |

Here is an exception in place (the comment reads "year-end sale banner colour — until design settles an alias"). While
it is within its expiry, the check passes.

```text
// @strata:token-exception 연말 행사 배너 색 — 디자인이 alias 를 정하기 전까지 until 2030-12-31
return <p className="bg-[#ff5a00]">환불은 3영업일 안에 처리됩니다.</p>;
```

```text
✅ diff rules passed (4 added lines, 13 rules)
```

Once the same exception's expiry passes (change the date to one already past and you can see it at once), the exception loses its effect, and the original violation and the expiry are
caught together. This keeps a temporary value from quietly becoming permanent.

```text
❌ diff rule violations: 2

src/ui/semantic/RefundNotice.tsx:3  [no-arbitrary-color-value] Do not use raw color arbitrary values (bg-[#fff], text-[rgb(…)]) in color utilities …
src/ui/semantic/RefundNotice.tsx:2  [token-exception-expiry] token-exception expired — promote it to an alias (DEC) or remove the value (core/docs/en/conventions/strata-markers.md)
```

## Next lesson

This is the end of the web course. You have gone once through choosing a profile, dividing layers, attaching a checker
and setting its grade, and tying design values to tokens.

- If you also work on a backend, go to the [API course](../api/01-profile.md). It runs the same flow in a Kotlin and
  Spring repository.
- The procedure for raising a check grade in a real project is in [Promote a grade](../../guides/promote-a-grade.md), and
  how to connect a checker you already use to the kit is in [Wrap an existing checker](../../guides/wrap-an-existing-checker.md).
- The full design contract (variant axes, which combinations are legal, keeping mock-ups and code consistent) is in the
  kit repository's frontend design contract document (`core/docs/en/architecture/frontend-design-contract.md`).
