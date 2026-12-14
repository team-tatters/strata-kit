---
title: Specifications and convergence
status: ready   # draft | ready — only ready pages are published
translated_from: 85df8e7be0b4
---

# Specifications and convergence

> For anyone who wants to know what "the work is done" means in strata-kit. After reading, you can explain what the plan, the desired specification and the as-built specification each take on, what the gate checks when a session closes, and who decides what when the plan and the code differ.

## Summary

strata-kit writes "what we want to build" and "what is built now" in different documents. Starting from a planning document, you write the **desired specification** (requirements, acceptance criteria, the list of differences), and once the code is built you write what came out in the **as-built specification**. The as-built specification lists the code it describes in its `covers` field and so becomes that code's owner.

Work is done when the two specifications are the same, and that is called **convergence**. When a session closes, the coverage gate looks for code that changed without an owning document, and when the plan and the build disagree, a person picks one of four judgements. If a result the gate blocks on is left unresolved, the session does not close as done; this state is called no-go.

## Why it is needed

When one specification holds both the requirements and the current behaviour, features not yet built read as if they already exist, and behaviour that changed after building never makes it back into the specification. A few months later nobody trusts that specification.

Splitting it into two documents makes each role clear. The desired specification speaks about the future and has done its own job once the build is finished; the as-built specification speaks about the present and is updated in place every time the code changes. And because the as-built specification owns the code, a tool can find the gap when the code changes and the specification does not follow.

## How it works

### The chain of three documents

Three documents are linked like a chain from plan to build. The last column says when and how each one is edited.

| Document | What it holds | Where it lives | How it changes |
|---|---|---|---|
| Planning document | Planning text brought in from outside (a PRD, a policy, a ticket) | `planning/` in the vault | The source text is never edited; only the "implementation review" section at the end is updated |
| Desired specification | Goals, scope, acceptance criteria with evidence, constraints, the list of differences between what is wanted and what is there | The planning document (the refined documents of a planning bundle) | Edited when the requirements change |
| As-built specification | What the code actually does now | `knowledge-base/` in the vault, document type `specification` | Updated in place every time the code changes, citing the session it came from as its source |

The documents point at each other. The as-built specification's `sources` points to the planning document, and the planning document's `implementation.spec` points to the as-built specification.

### Owning code with covers

The as-built specification lists in `covers` the code surfaces it is the source of truth for. There are four keys:

```yaml
covers:
  paths: ["service/order-api/src/main/kotlin/com/example/order/refund/"]   # path relative to the repository, substring match
  symbols: ["RefundCalculationService"]                                  # class and function names
  endpoints: ["POST /v1/orders/{id}/refunds"]                            # method and path prefix
  tables: ["refund_items"]                                               # table names
```

A surface here means a unit of code recognisable from outside (a path, a symbol, an endpoint, a table). Exactly one document owns a surface. A document that merely mentions it lists it under `related`, not `covers`. If this distinction blurs, one file ends up owned by several documents, the gate turns into noise and is ignored.

A session that changes owned code either updates that document or, if the shape did not change, writes `doc_change: none` and a reason in the session record. With neither, the change is left as documentation debt.

### The implementation review

The implementation review records, on the planning document's side, how much of the plan has been built into code. A session that writes or edits a specification closes by filling in the `implementation` block of the planning documents involved. `status` holds the result of the review as one of these values:

| Value | Meaning |
|---|---|
| `unreviewed` | Not reviewed yet |
| `implemented` | Built as planned |
| `partial` | Only partly built |
| `diverged` | The build differs from the plan |
| `not-implemented` | Not built |
| `superseded` | Replaced by another plan |

With `partial` or `diverged`, the planning document's "implementation review" table must have a difference line per item. The planning document's `status` (the plan's own state, such as requested, in progress or released) and `implementation.status` are different axes. A plan that has been released can still differ from the code, and that is `diverged`.

### The four divergence judgements

When the plan and the code differ, a person decides which side is wrong. The agent only gathers the evidence and leaves a judgement request with `kb divergence add`. The person picks one of four judgements, and each has a defined next step:

| Judgement | Meaning | What to do next |
|---|---|---|
| Consistent | The file changed, but the behaviour the plan describes did not | Nothing |
| Document is stale | The code is right | Bring the plan or the as-built specification up to the code |
| Plan gap | The plan missed something | Ask the planning document's owner (or the user, if none) to complete it |
| Implementation defect | The code is wrong | Open a bug task |

Recording the judgement sets the planning document's `implementation.reviewed` to that day, so the code changed before then no longer raises requests to recheck the same plan. The procedure is in [Judge a divergence between plan and build](../guides/judge-a-divergence.md).

### Checking convergence, and no-go

When a session closes, the handoff runs the coverage gate (`kb coverage-gate`). The gate links the code changed in this session to its owning specifications and counts changes that have neither an owner nor a `doc_change` declaration. Its one-line result ("명세 없는 변경 코드 N · 후보 M", that is, changed code without a specification N · candidates M) goes into the handoff as it is.

If the coverage family's grade is default or block and there are unresolved lines (FAIL, BLOCK), a no-go line goes at the top of the handoff and the session does not close as done. You either write the specification or leave an override with a reason and an expiry date, and say in the handoff which you did. In a project that has not set grades, coverage is advisory and only reports.

## Example

Let us see how code with no owning document gets caught, and how writing a specification clears it. In a project with the coverage grade at default, putting new refund-calculation code into a `refund` folder and running the gate gives this (abridged; the tool's messages are in Korean today). The `등급 FAIL` line is the one that makes this session no-go:

```text
$ "$STRATA_PYTHON" "$STRATA_KIT/kb" coverage-gate --project-dir . --enforce
커버리지 게이트 — shop-api (since 2026-12-07)
  명세 없는 변경 코드 1 · 후보 0 · 새 명세 필요 1
  …
  새 명세 필요 — src/refund 1
  등급 FAIL   coverage new_spec:src/refund — 소유 명세 없는 변경 1개 — 명세를 쓰거나 사유·기한을 남긴다 (default: 사유·기한으로 덮어쓸 수 있음)
  …
```

The `FAIL` line says that `src/refund` has one change with no owning specification, and that you write a specification or leave a reason and expiry date. In a vault that has a topic node `refund`, after writing an as-built specification "환불 계산" (refund calculation) with `covers: {paths: ["src/refund/"]}` and rebuilding the index, the same command finds an owner and the failure line disappears:

```text
  명세 없는 변경 코드 0 · 후보 0
  변경 파일 3 · 소유 명세 1 · 미소유 소스 0 · 유도 노드 1
  소유: [[refund]] refund — 갱신됨 (updated 2026-12-07)
```

Kit commands on this page are written `"$STRATA_PYTHON" "$STRATA_KIT/…"`. A Claude Code session with the plugin sets both; outside a session, `sh <plugin>/hooks/run.sh where` shows them ([Install](../getting-started/01-install.md)).

## Common misunderstandings

- **"Writing the specification generates the code from it."** Some tools regenerate code from a specification, but strata-kit updates the as-built specification in place over an existing codebase. That is why it does not assume convergence and checks it with the gate.
- **"Future work goes into the as-built specification too."** Future requirements go into the desired specification. Writing the future into the as-built specification makes features that do not exist yet read as if they did.
- **"Every related document goes into covers."** covers is ownership, and a surface has one owner. Mentions go into `related`.
- **"The agent can judge a divergence and fix it."** A person judges which side is wrong. If the agent picks, the intent of the plan can quietly bend to match the code.
- **"Refactoring needs the specification updated too."** If the behaviour did not change, `doc_change: none` with a reason is enough.

## Related pages

This page expands the fourth principle of [The big picture](overview.md). How the coverage gate's grade is set is in [Checks and grades](grades-and-checks.md). To try it yourself, go on to the pages below.

- [Write a feature specification](../guides/write-a-spec.md) — the procedure for writing a desired specification from a plan
- [Judge a divergence between plan and build](../guides/judge-a-divergence.md) — what to do when a judgement request reaches you
- [Document format](../reference/document-format.md) — the format of document metadata fields such as `covers` and `implementation`
