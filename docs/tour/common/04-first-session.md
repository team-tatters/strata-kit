---
title: "4. First session"
sidebar: { order: 4 }
status: ready   # draft | ready — only ready pages are published
translated_from: 0c4cab754660
---

# 4. First session

## What you will do

You made the guidance files in lesson 3, so now you open Claude Code in `shop-docs` and hand over the first piece of work. When you finish this lesson you will know what to check when a session opens, and you will be able to judge for yourself whether the agent is working by the rules. There are three things to watch:

- **The header** — the few lines shown as soon as a session opens. They say which project you are in, under which rules, and what work was in progress
- **The entry skill `using-strata`** — the first gate, which sends what you say to the skill (a procedure the agent follows) that owns that work
- **Asking before changing** — the agent shows the purpose and impact and gets your confirmation before writing a file

From this lesson through lesson 10 you carry one piece of work to the end: take a meeting memo about revising the refund policy and rewrite the help page `docs/refund.md`.

## Try it

```sh
$ cd ~/workspace/shop-docs
$ claude
```

When the session opens, the plugin's start hook prints the header, and the agent reads it before giving its first answer. Running the command the hook calls gives the same content, so you can use it to check from outside a session: `"$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" header .`

Now hand over the first piece of work. Paste the meeting memo as it is, without tidying it. A typical memo mixes what was settled, what was not, and implementation talk; filtering that is the subject of the next lesson.

```text
> 환불 정책을 바꾸기로 했어. 회의 메모를 정리해서 안내 문서까지 고치고 싶어.
  - 환불 신청 기한이 7일이라 짧다는 문의가 많다. 14일이나 30일로 늘리자. 어느 쪽인지는 아직.
  - 다운로드한 디지털 상품은 환불하지 않는다. 다운로드 전이면 기한 안에 환불한다.
  - 카드 결제는 결제 취소로, 계좌이체는 고객 계좌 입금으로 돌려준다.
  - 환불은 신청을 받은 날부터 영업일 3일 안에 처리한다.
  - 안내 문서(docs/refund.md)를 자주 묻는 질문 형식으로 다시 쓴다.
  - refund_request 테이블에 reason 컬럼을 추가하자는 의견도 나왔다.
```

In English: "We decided to change the refund policy. I want to tidy up the meeting memo and go as far as fixing the help page."

- Many customers say the 7-day refund window is too short. Extend it to 14 or 30 days; which one is not decided yet.
- Downloaded digital goods are not refunded. Before download, they are refunded within the window.
- Card payments are returned by cancelling the payment; bank transfers by paying back into the customer's account.
- Refunds are processed within 3 business days of receiving the request.
- Rewrite the help page (docs/refund.md) as frequently asked questions.
- Someone also suggested adding a reason column to the refund_request table.

## What you should see

### The header

The header is the first thing to read every time you open a session. Where the last session stopped and which rules bind this one are all here.

```text
strata · project shop-docs · profile core.generic · domain personal · locale ko
must cards (12): rec.process.confirm-before-state-change, rec.decision.record-immediately, rec.architecture.no-layer-violation, rec.naming.follow-convention, rec.session.state-in-files, rec.deploy.only-for-env-specific-verification, rec.handoff.pending-has-blocker, rec.verify.evidence-not-impression, rec.kb.generated-views, rec.kb.link-currency, rec.kb.covers-owner, rec.kb.session-records-in-vault · adopted: rec.kb.covers-owner, rec.kb.session-records-in-vault · conditional: rec.kb.generated-views, rec.kb.link-currency
waived should cards: none
restart signal: past about 400K tokens (limit 600K), or two failures on one hypothesis → wrap up, hand off, new session (rec.session.split-at-task-boundary)
core revision: <hash> · adapter revision: <hash> (kit now: <hash>)
next action: (no active task file — read-only, or a state-changing session that has not written one)
machine: <machine> (registered) — records and pending items carry this alias
resume: no handoff at ~/workspace/vault/projects/shop-docs/sessions/latest.md and no active file — before asking, look in this repository: NOTES/HANDOFF/TODO-like files, git log -10, git branch
skill registry: core ok(16 routes) · profile core.generic absent · user absent · project ok(0 routes, .strata/kit/registry.yaml)
```

| Line | How to read it |
|---|---|
| `strata · project …` | Which project and which profile you are working in. You can see `core.generic`, chosen in lesson 3, and the `locale ko` at the end is the `--locale ko` you gave in lesson 3 |
| `must cards (12)` | Rules this session cannot break. `adopted` are cards adopted in the wizard; `conditional` are cards that turned on by themselves because you use the vault |
| `restart signal` | When the conversation grows this long, or one hypothesis fails twice, wrap up, hand off and move to a new session |
| `core revision` | The kit version the guidance was made from. If the kit has changed since, it differs from the current version in the parentheses |
| `next action` | The work this session was doing. Nothing has started yet, so it is empty |
| `machine` | This machine's alias (the `STRATA_ENV` you set in lesson 1). Used to record on which machine a pending handoff item has to be resolved |
| `resume` | The handoff to continue from (the record the last session left). There is none yet, so it says to look at traces in the repository (note files, `git log`) before asking a person |
| `skill registry` | Which layers the routing table from words to skills was read from |

If there is a card you always want adopted in every project, put it in `wizard.adopt_cards` in `~/.strata/config.yaml`. The wizard then proposes it already adopted from the start.

### The agent's first answer

The agent's wording differs a little each time, but what it says and in which order stays the same (shortened): a summary of the header, the work mode, which skill it will use and why, and a request for confirmation before writing files.

```text
strata · shop-docs · core.generic · personal — must 12장, next action 없음, 핸드오프 없음
작업 모드: 여러 세션 — 기획·명세·구현까지 이어지고 오더가 생길 것입니다.
경로: 바깥 기획 원천(회의 메모)이 들어왔으므로 strata.planning 을 씁니다. 메모를 사실로 나눈 뒤 명세(strata.spec)로 갑니다.

상태를 바꾸기 전에 확인합니다.
- 목적: 이 세션의 상태 파일과 기획 묶음을 만든다
- 영향: shop-docs/.strata/local/active/session-2026-12-07-refund-policy.yaml (저장소에 올라가지 않는 로컬 파일),
        vault projects/shop-docs/planning/refund-2026-12/ (원문·사실 목록·대조표·정리본)
- 되돌림: 두 곳을 지우면 됩니다. 코드 저장소의 추적 파일은 아직 건드리지 않습니다
진행할까요?
```

In English: "13 must cards, no next action, no handoff. Work mode: multi-session — this runs through planning, specification and implementation and will produce an order. Route: an outside planning source (a meeting memo) came in, so I use strata.planning; after splitting the memo into facts I go on to the specification (strata.spec). Confirming before changing state — purpose: create this session's state file and the planning bundle; impact: a local file not committed to the repository, and a folder in the vault (source, fact list, crosswalk, refined documents); rollback: delete those two; no tracked file in the code repository is touched yet. Shall I go ahead?"

Read the purpose, impact and rollback, and agree if they are fine:

```text
> OK
```

Once the agent has written this session's state file (the active file, see "What happened" below), the header's `next action` is filled in. To check that the agent really left its state in a file, call the header again and look at that line only.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" header . | grep "next action"
next action: 환불 정책 개정 메모를 기획 묶음으로 나눈다 (strata.planning) [active/session-2026-12-07-refund-policy.yaml] · mode multi-session
```

(The next action reads "split the refund policy memo into a planning bundle".)

Check: it worked if the first answer starts with a summary of the header, names the work mode and the skill with a reason, and showed the purpose, impact and rollback and asked before writing any file.

## What happened

- **The entry skill runs first.** The first rule in `AGENTS.md` is "every session starts with `using-strata`". This skill does no work itself; it does only two things: it shows where you are with the header, and it sends the request to the skill that owns that work. An unrefined source like a meeting memo goes to `strata.planning`, writing acceptance criteria (the conditions that must hold when the work is done) goes to `strata.spec`, and "is it done?" goes to `strata.verify`.
- **The work mode decides how much is recorded.** A read-only session leaves no files. The moment it changes a file it moves up to single-session mode and writes an active file; work like this, which spans sessions and will produce an order (instructions that split the specification into work units, lesson 7), becomes multi-session mode and leaves a handoff each session.
- **The active file** (`.strata/local/active/<name>.yaml`) is a local file saying what this session is doing. The agent writes the app's session ID into `harness_session_id`, so even if the conversation is compacted or cut off, the header finds the same file again (you will see this in lesson 10). It is short:

  ```yaml
  harness_session_id: "<session-id>"
  session:
    date: "2026-12-07"
    mode: "multi-session"
    declared_scope: "환불 정책 개정 메모 → 기획 묶음 → 명세 → 안내 문서 수정"
    order_ref: null
  next_action: "환불 정책 개정 메모를 기획 묶음으로 나눈다 (strata.planning)"
  ```

  (The declared scope reads "refund policy memo → planning bundle → specification → fix the help page".)

- **It asks, then changes.** The must card `rec.process.confirm-before-state-change` says so. Before changing state — writing a file, committing, deleting, calling outside — it shows the purpose, impact and rollback and gets confirmation. It does not ask when only reading.

The whole flow from the entry skill to the other skills is in [Skills and the flow of work](../../concepts/skills-and-flow.md).

## If you get stuck

| What you see | What to do |
|---|---|
| No header | Check that the plugin is installed (`claude plugin list`) and `STRATA_KIT` is set. If `STRATA_KIT` points somewhere with no kit, you see one line: `strata: no kit engine at … — unset STRATA_KIT to use the plugin's own, or point it at a strata-kit clone` |
| `strata: wizard header failed — …No module named 'yaml'` | The hook ran with a Python other than the kit's virtual environment. Run `uv sync` in the kit folder, or set `STRATA_PYTHON` to the kit's `.venv/bin/python`. For this project you can also apply `.strata/kit/runtime/README.ko.md`, made from `--answer runtime=uv-venv` in lesson 3 |
| The agent answers straight away without the header | Say "using-strata first". If nothing changes, check that you opened the session in the folder that holds `AGENTS.md` and `CLAUDE.md` |

## Next lesson

[5. From planning to specification](05-plan-to-spec.md) — split the pasted meeting memo into a fact list and write, as a specification, what must be true when the work is done.
