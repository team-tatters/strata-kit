---
title: "2. A look around the vault"
sidebar: { order: 2 }
status: ready   # draft | ready — only ready pages are published
translated_from: af26042aa569
---

# 2. A look around the vault

## What you will do

The install script in lesson 1 made a vault. In this lesson you open it and learn which folder will hold which records of the `shop-docs` project. Once you know this split, you can read at a glance what the agent means in later lessons when it says "I will write this there". This lesson changes no files.

## Try it

Go into the vault, make it a git repository, and list the example project's folders two levels deep. `git init` is optional but recommended: it keeps the history of your records and lets you keep the vault in step across machines.

```sh
$ cd "$STRATA_VAULT"
$ git init
$ find projects/shop-docs -maxdepth 2 | sort
```

## What you should see

```text
Initialized empty Git repository in ~/workspace/vault/.git/
projects/shop-docs
projects/shop-docs/_meta
projects/shop-docs/_meta/taxonomy.yaml
projects/shop-docs/_meta/toc.yaml
projects/shop-docs/knowledge-base
projects/shop-docs/knowledge-base/_index.md
projects/shop-docs/knowledge-base/architecture
projects/shop-docs/knowledge-base/domain
projects/shop-docs/knowledge-base/guides
projects/shop-docs/knowledge-base/references
projects/shop-docs/overview.md
projects/shop-docs/sessions
projects/shop-docs/tasks
```

When you see the three folders `sessions`, `tasks` and `knowledge-base`, it worked. They are all empty for now and start filling from the next lesson.

## What happened

A project's place splits three kinds of record that behave differently.

| Place | Kind of record | How it is handled |
|---|---|---|
| `sessions/`, `tasks/` | **Work history** — what happened that day | Written once and never edited, only added to. Later it is the evidence for "why did we do that?" |
| The four categories of `knowledge-base/` (domain, architecture, guides, references), `overview.md` | **Current documents** — how things are now | One document per topic, edited in place. Each edit cites the work history it rests on as its source |
| Indexes such as `_index.md` and the list of decisions | **Indexes** — lists made from the two above | Never edited by hand; the tools make them again |

This split is at the centre of strata-kit. For "what did we do last time?" the agent reads the work history; for "what is the refund policy right now?" it reads the current documents. Because the two never mix, an old note is never read as a current fact.

You can leave the remaining two files alone for now. `_meta/taxonomy.yaml` sets the categories and tags this project uses, and `toc.yaml` sets the order of the knowledge documents (the table of contents people read). Start with the templates as they are. The agent adds the first topic to `toc.yaml` in lesson 5.

Why the places are split this way, and what stays in the code repository, is covered in [Where records live](../../concepts/where-records-live.md).

## If you get stuck

- If `projects/shop-docs` does not exist, you installed without `--project` in lesson 1. You can make it now; files that already exist are not overwritten.

  ```sh
  $ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" vault-init "$STRATA_VAULT" --project shop-docs
  ```

## Next lesson

[3. Make the guidance](03-guidance.md) — create the `shop-docs` repository and make the guidance files the agent reads in every session.
