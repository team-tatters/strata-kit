---
title: "3. Make the guidance"
sidebar: { order: 3 }
status: ready   # draft | ready — only ready pages are published
translated_from: 7c980f09e6b6
---

# 3. Make the guidance

## What you will do

Lessons 1 and 2 got the kit and the vault ready. Now you create the example repository `shop-docs` and add the **guidance files** (`AGENTS.md`, `CLAUDE.md`) the agent reads in every session. A guidance file is the contract that says "these are the rules the agent keeps in this project".

The guidance is made by the **wizard** (`tools/wizard.py`). The wizard diagnoses the project and proposes the **cards** — each one states one rule — that fit it. Cards have a strength: must is always kept, and should can be turned off with a reason. The files are made **only after you have read the proposal and approved it**. The guidance never changes without approval.

When you finish this lesson you will have run the wizard's four steps (diagnose → propose → approve → generate and check) yourself and will be able to read what each line of the proposal is asking.

## Try it

First create the example repository: a small one with a README and an empty refund help page.

```sh
$ mkdir -p ~/workspace/shop-docs && cd ~/workspace/shop-docs && git init
$ printf '# shop-docs\n\n주문·결제·환불 안내 문서.\n' > README.md
$ mkdir docs && printf '# 환불 정책\n' > docs/refund.md
$ git add -A && git commit -m init
```

(The README says "order, payment and refund help pages"; `docs/refund.md` is titled "Refund policy".)

Normally you would hand this to the agent like this:

```text
> Set up strata guidance for this project
```

The agent runs the four steps below for you and asks you whenever something needs deciding. In this lesson you run them yourself to see what happens at each step.

### Step 1: diagnose

The wizard looks over the repository and returns, as questions, the facts it needs to choose rules but does not know yet. Each question comes with an English (`en:`) and a Korean (`ko:`) wording; below, only the Korean lines are copied (shortened).

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" diagnose . --apply
```

```text
matched_profiles: {}
always_loaded_total: 0
budget_ok: true
open_questions:
- key: domain
  ko: 업무(회사) 프로젝트입니까, 개인 프로젝트입니까? 핸드오프와 지식이 갈 곳이 정해집니다.
- key: team_size
  ko: 이 프로젝트에 몇 명이 함께 일합니까?
- key: lifetime
  ko: 예상 수명은 몇 달, 몇 년, 아니면 일회성입니까?
- key: cross_domain_writes
  ko: 서로의 데이터를 쓰는 도메인 경계가 몇 개입니까?
- key: shared_envs
  ko: 공유 환경(dev·stage·prod)은 무엇이 있습니까?
- key: harnesses
  ko: 어떤 하네스를 씁니까(Claude Code, Codex, Quilt)?
- key: runtime
  ko: 'kit 이 모든 실행 경로에서 같은 python 으로 돌게 무엇을 쓸까요? …'

wrote ~/workspace/shop-docs/.strata/kit/diagnosis.yaml
```

- `matched_profiles: {}` — a **profile** is a ready-made bundle of card choices and check settings for one stack (Next.js, Kotlin/Spring and so on). This repository holds only Markdown, so no stack profile matches. In that case you choose `core.generic`, which uses only the common guidance.
- `always_loaded_total: 0` — the size in bytes of the guidance read in every session. There is no guidance yet, so it is 0.
- `open_questions` — facts needed to choose rules. The questions (shown above by their Korean lines) ask: is this a work or a personal project, how many people work on it, how long will it live, how many domain boundaries write each other's data, which shared environments exist, which harnesses you use, and how the kit should run Python. A harness is the app that runs the agent (Claude Code, Codex and so on). You answer these in the next step.

### Step 2: propose

Answering the questions produces the proposal. Most answers go in as `--answer key=value`; a few common facts have their own options (`--uses-vault`, `--domain`, `--harness`). Here the answers say: a one-person personal project, using the vault, working in Claude Code, a document set that will live for years.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" recommend . \
    --profile core.generic --uses-vault yes --domain personal --harness claude --locale ko \
    --answer team_size=1 --answer lifetime=years --answer shared_envs=none --answer runtime=uv-venv \
    --apply
```

```text
proposal: 19 cards (12 must), 0 waived, 0 problems → ~/workspace/shop-docs/.strata/kit/proposal.yaml
  facts: uses_vault True, uses_quilt False, domain_work False
  = rec.decision.orchestrator-decisions-flow-to-records: not loaded (condition uses_quilt)
  = rec.kb.generated-views: loaded (condition uses_vault)
  = rec.kb.link-currency: loaded (condition uses_vault)
  ? rec.data.soft-delete-only: not adopted — “삭제는 소프트 삭제만” 카드를 이 프로젝트의 must 로 채택합니까? …
  ? rec.kb.covers-owner: adopted (default from fact:uses_vault) — “바뀐 코드에는 소유 문서가 있다” …
  ? rec.kb.session-records-in-vault: adopted (default from fact:uses_vault) — “세션 기록은 코드 저장소가 아니라 vault 에 둔다” …
  ? rec.placement.minimal-strata-in-code-repo: not adopted — “코드 저장소에는 팀이 실행하는 것만 둔다” …
  ? rec.workflow.worktree-only-with-consent: not adopted — “작업 트리는 사용자 동의가 있을 때만” …
  ? enforcement: none declared — undeclared families are block (coverage, stages: advisory) …
  = answer team_size: 1 (no reason given: --because)
  …
  ? cross_domain_writes: not answered (--answer cross_domain_writes=…)
```

The first line is the summary: 19 cards proposed, 12 of them must, and the proposal saved to `.strata/kit/proposal.yaml`. Read the lines below it by their leading symbol. (The quoted Korean phrases are the cards' claims: "deletes are soft deletes only", "changed code has an owning document", "session records go in the vault, not the code repository", "the code repository holds only what the team runs", "work trees only with the user's consent".)

| Symbol | Meaning | In this example |
|---|---|---|
| `=` | Already settled by your answers or by facts | You said you use the vault, so two vault cards are on; you do not use Quilt, so the orchestrator card is left out |
| `?` | Something you can change | Five must cards you choose whether to adopt, the check-grade declaration, and a question not yet answered |

To change an adoption, add `--adopt rec.data.soft-delete-only` or `--decline rec.kb.covers-owner=reason` to the same command and run it again. A decline always carries its reason, so the next person can see why it was decided that way. Answers can carry a reason too, with `--because team_size=reason`; without one you see `no reason given`, as above.

### Step 3: approve

Open `.strata/kit/proposal.yaml`, read it, and change `approved: false` at the bottom to `approved: true`. That one line is the mark that "a person read this and accepted it". If you try to make the files before approving, the wizard refuses.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" generate . --apply
proposal.yaml is not approved (set approved: true after the user reviews it); use --out <dir> for a review copy
```

### Step 4: generate and check

Once approved, make the guidance files (`generate`) and check that the result meets the standard (`verify`).

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" generate . --apply
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" verify .
```

## What you should see

`generate` lists each file it wrote: `AGENTS.md` and `CLAUDE.md` at the top of the repository, and settings files under `.strata/`. The first line means the session's local state folder (`.strata/local/`) was added to `.gitignore`. The sizes of the files under `runtime/` vary a little from machine to machine, because they contain paths.

```text
updated .gitignore: .strata/local/ (session state stays untracked)
wrote AGENTS.md (3718 B)
wrote CLAUDE.md (1664 B)
wrote .strata/profile.yaml (136 B)
wrote .strata/kit/registry.yaml (1139 B)
wrote .strata/kit/quilt-charter.ko.md (1279 B)
wrote .strata/kit/quilt-piece.ko.md (863 B)
wrote .strata/kit/runtime/env.sh (608 B)
wrote .strata/kit/runtime/claude-settings.json (768 B)
wrote .strata/kit/runtime/mcp.json (686 B)
wrote .strata/kit/runtime/launchd-environment.plist.xml (950 B)
wrote .strata/kit/runtime/README.ko.md (964 B)
```

`verify` checks that the guidance is actually usable. The key lines (shortened):

```text
always_loaded_total: 5382
budget_bytes: 12288
budget: ok
…
approved_musts: 12
sample:set up guidance for this project: strata.init-wizard (expected strata.init-wizard)
sample:write the acceptance criteria: strata.spec (expected strata.spec)
sample:handoff: strata.handoff (expected strata.handoff)
sample:is it done? verify: strata.verify (expected strata.verify)
```

It worked when you see `budget: ok` and `approved_musts: 12`, and every `sample:` line shows the same skill before and inside the parentheses.

## What happened

- **`AGENTS.md` is the contract.** It holds the 12 approved must cards, the should cards and the project's facts, and every agent — Claude Code, Codex or another — reads it. **`CLAUDE.md`** is a short index for Claude Code: "read `AGENTS.md` first", where the knowledge base is, and the list of hooks.
- **There is a size budget.** Both files are read in every session, so together they are kept under 12 KB (`budget_bytes: 12288`). Long rule texts stay behind links and are read only when needed. This example is 5382 bytes.
- **The `sample:` lines test that words reach the right skill.** They check that phrases like "handoff" or "is it done?" are routed to the skill that owns that work. In the next lesson you hand real work over through this route.
- **`.strata/kit/runtime/`** holds the Python and environment-variable settings the kit uses in this project. They were made from `--answer runtime=uv-venv` in step 2.
- **An approved proposal is never overwritten.** If the kit's cards change later and you run `recommend` again, the approved `proposal.yaml` stays as it is and the new proposal is written beside it as `proposal.next.yaml`. Compare the two, carry over what you want, and approve again.

Cards and their strengths are explained in [Cards and base rules](../../concepts/cards-and-constitution.md).

## If you get stuck

| What you see | What to do |
|---|---|
| `proposal.yaml is not approved` | Go back to step 3, read the proposal and set `approved: true` |
| `budget: FAIL` (`AGENTS.md+CLAUDE.md … B > 12,288 B`) | The guidance is over 12 KB. Turn off should cards this project does not need with `--waive card=reason` and propose again |
| A question saying several profiles match | Choose your main stack with `--profile` |
| You want to review without writing into the repository yet | Use `--out /tmp/review` instead of `--apply` to make the files in another folder |

## Next lesson

[4. First session](04-first-session.md) — open Claude Code in `shop-docs`, read the header, and hand over the first piece of work.
