---
title: Document format
status: ready   # draft | ready — only ready pages are published
translated_from: 288878ad74a2
---

# Document format

## Summary

This is the page to look things up in when you write documents in the vault yourself, or check that the frontmatter of a document an agent wrote is right. Every Markdown document in the vault starts with a YAML block called frontmatter. It is not the [header](../glossary.md) you see when a session opens; it is where a document states its kind and status. Every document needs three fields, `title`, `type` and `created`; the other required fields depend on `type`. This page sets out the frontmatter of the three kinds you use most.

- **Knowledge documents** (specifications `specification`, concepts `concept` and others) describe how things are now and are updated in place. Specifications and concepts name the code they are the source of truth for with `covers`.
- **Planning documents** (`planning`) are planning text brought in from outside. The original is never edited; only the closing `## 구현 검토` (implementation review) section and the frontmatter's `implementation` block are updated.
- **Decision notes** (`decision`) are human-readable copies generated from decision records. Nobody writes them by hand. The source of truth for a decision is the YAML record that `decision add` writes.

Required fields are set by `_meta/taxonomy.yaml`, and the format of their values by the kit's [document format source](../../core/docs/en/knowledge-base/document-format.md).

## Table

**Fields common to all documents**

| Field | Required | Meaning |
|---|---|---|
| `title` | every document | The document's title |
| `type` | every document | The kind of document. It decides the required fields and the body structure |
| `created` | every document | The day it was made, `YYYY-MM-DD` |
| `id` | recommended | A document id that survives moves and renames |
| `project` | project documents | The project's name |
| `status` | depends on the kind | The document's state. The default flow is `draft → active → review-needed → superseded → archived` |
| `nodes` | specifications, concepts, decisions, sessions and others | The topic [node](../glossary.md) ids this document belongs to |
| `sources` | when a knowledge document is updated | Links to the sessions and tasks that are its evidence |
| `updated` | optional | The day it was last changed. If you installed the `kb stamp` hook, that hook stamps it (the plugin does not install this hook) |
| `superseded_by` | when `status: superseded` | The document that replaced this one |
| `related` | optional | Links for mentions. Ownership goes in `covers` |
| `tags` | optional | `namespace/value` form recommended (`project/shop-api`, `domain/refund`) |

**Extra required fields by kind**

| `type` | Extra required fields |
|---|---|
| `specification` | `status`, `nodes` |
| `concept` | `nodes` |
| `planning` | `project`, `status`, `nodes`, `source`, `implementation` |
| `decision` | `project`, `status`, `nodes` |
| `session` | `project`, `machine`, `nodes` |

**The four keys of `covers`** — used only by specifications and concepts.

| Key | Holds | Example |
|---|---|---|
| `paths` | Paths relative to the repository, matched as substrings | `service/order-api/src/main/kotlin/com/example/order/refund/` |
| `symbols` | Class and function names | `RefundCalculationService` |
| `endpoints` | HTTP method and path prefix | `POST /v1/orders/{id}/refunds` |
| `tables` | Table names | `refund_items` |

**The `implementation` block of a planning document**

| Key | Meaning |
|---|---|
| `status` | The result of the implementation review: one of `unreviewed`, `implemented`, `partial`, `diverged`, `not-implemented`, `superseded` |
| `reviewed` | The day it was last reviewed. Left out when `unreviewed` |
| `spec` | A link to the knowledge document (the as-built specification) that reflects this plan. Only when there is one |

**Fields of a decision record** — the fields under `decision:` in the YAML that `decision add` writes.

| Field | Filled by | Meaning |
|---|---|---|
| `id`, `date` | automatic | `DEC-<date>-<number>` and the day it was recorded |
| `topic` | `--topic` | The topic |
| `decision` | `--decision` | What was decided |
| `reason` | `--reason` | Why |
| `alternatives` | `--alternative` (repeatable) | Alternatives considered but not chosen, and why they lost |
| `background` | `--background` (repeatable) | Concepts and material consulted |
| `affects` | `--affects` (repeatable) | What the decision touches |
| `session`, `summary` | `--session`, `--summary` | The session that made the decision, and a one-line summary |
| `nodes` | `--nodes` | Topic node ids |
| `supersedes` | `--supersedes` | Earlier decisions this one replaces |
| `verification_tier` | `--tier` | Verification level: `solo`, `self_verified`, `cross_verified` |
| `status`, `withdrawn_reason` | `decision withdraw` | Only when withdrawn: `withdrawn` and the reason |

## Notes

**`covers` means ownership, not mention.** One code surface is owned by exactly one document; overlaps raise a validation warning. Write stable units such as modules, packages and route prefixes, not individual files. A mere mention goes in `related`. If the distinction blurs, several documents end up owning one file, and the check that finds the owner of changed code turns into noise. You record code paths, not code: nothing of the code moves into the vault.

**When code changed but the document did not.** Write `doc_change: none` together with `doc_change_reason` in the session or task document. `none` without a reason is not allowed. With neither, and with the owning document not updated, the check at session close records it as debt on that node.

**The two states of a planning document.** The frontmatter's `status` is the state of the plan itself (`requested`, `planned`, `in-progress`, `realized`, `on-hold`, `archived`), and `implementation.status` is the result of comparing it with the code. They are separate axes. A plan that has shipped (`realized`) can still differ from the code, and that is `diverged`. When it is `diverged` or `partial`, the `## 구현 검토` table must have rows with the differences. The table's columns are item, plan, implementation, difference and evidence. How differences are judged is in [Judge a divergence between plan and build](../guides/judge-a-divergence.md).

**Decision notes are generated.** `decision add`, `supersede` and `withdraw` rebuild the notes in the vault's `projects/<project>/decisions/` in the same run that writes the record. A note's frontmatter carries `title`, `id`, `type: decision`, `project`, `status`, `created`, `aliases` and `source_record`. A superseded decision's `status: superseded` is not stored in its record; it is derived from another record's `supersedes`. Hand edits to a note vanish at the next generation. If a note differs from its record, rebuild it with `decision regen-index`; if the decision itself is wrong, supersede it with a new decision or withdraw it. How to record a decision is in [Record a decision](../guides/record-a-decision.md).

**Body rules.** Headings in the body start at `##`, because `#` would repeat the frontmatter's `title`. The section names of each kind's body are set by the taxonomy's `body_sections`, and generators such as the handoff skeleton take their headings from there.
