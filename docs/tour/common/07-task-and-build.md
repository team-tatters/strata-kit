---
title: "7. Tasks and building"
sidebar: { order: 7 }
status: ready   # draft | ready — only ready pages are published
translated_from: 96070cb2667a
---

# 7. Tasks and building

## What you will do in this lesson

After lessons 5 and 6 the spec and its decision are in place. Now you turn them into actual work. The `strata.order` skill splits the spec into an **[order](../../glossary.md)** (one work instruction) and the **tasks** inside it (work one worker finishes in one go), and the `strata.build-task` skill finishes the tasks one by one.

A task is written so that a worker who knows nothing of this conversation can carry it out without asking. That is why every task states one layer to work in, the files to touch, the constraints to keep, and the command that proves it is done. By the end of the lesson `docs/refund.md` has become a set of frequently asked questions, and a check script that confirms it sits in the repository.

## Try it

```text
> Split the work according to the spec.
```

The agent goes to `strata.order`. It is the first candidate among the skills that come after writing a spec (you can check with `kb skills next strata.spec`). With only two tasks and a single subject, the guide, it picks **inline mode** — all tasks are written in the one order file instead of separate task files. The order goes in the vault at `projects/shop-docs/tasks/2026.12.07/01-refund-faq/_order.yaml`.

Before starting work, the agent **claims** the order. Claiming writes into the order file that "this order is being worked on by this session on this machine". If another machine or session already holds it, the command stops here, so the same work is never done in two places at once.

```sh
$ cd ~/workspace/shop-docs
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" order claim 2026.12.07-01
```

Then you hand over the tasks in turn.

```text
> Start with task-01.
```

## What you should see

### The order

This is the order the agent wrote. Look at three places: `acceptance` copies the spec's acceptance criteria as they are; `constraints` holds the constraint pulled out in lesson 6 plus only the cards that touch this work; and every task has `verify` (the command that confirms it is done) and `done_when` (the condition for calling it finished).

```yaml
order:
  id: "2026.12.07-01"
  title: "환불 안내 문서를 자주 묻는 질문 형식으로 다시 쓰기"
  mode: "inline"
  mode_reason: "태스크 둘, 관심사 하나(환불 안내 문서)라 태스크 파일을 따로 두지 않고 이 파일에 적는다"
  status: "planned"
  spec: "[[projects/shop-docs/planning/refund-2026-12/spec]]"
  decisions:
    - "DEC-2026-12-07-01 — 환불 신청 기한은 결제일부터 14일"
  acceptance:
    - "AC1 문서에 질문 제목(## Q.)이 다섯 개 이상 있다"
    - "AC2 기한 질문의 답이 14일이다"
    # … AC3–AC5 copied from the spec as they are
  constraints:
    - "CON-shop-docs-001 — 안내 문서의 기한은 결정 레코드의 일수(14일)와 같다"
    - "rec.process.confirm-before-state-change — 커밋 전에 바꿀 파일과 되돌리는 법을 보이고 확인받는다"
    - "rec.verify.evidence-not-impression — 완료는 검사 출력과 종료 코드로 보고한다"
  tasks:
    - id: "task-01"
      title: "검사 — 안내 문서가 AC1–AC5 를 답하는지 확인하는 스크립트"
      layer: "tests"
      depends_on: []
      files: ["tests/check_refund_doc.py"]
      verify: "python3 tests/check_refund_doc.py — 지금 문서에서는 실패(exit 1)해야 한다"
      done_when: "검사가 AC 다섯 개를 각각 이름을 붙여 확인하고, 지금 문서에서 실패한다"
    - id: "task-02"
      title: "문서 — docs/refund.md 를 자주 묻는 질문 형식으로 다시 쓰기"
      layer: "docs"
      depends_on: ["task-01"]
      files: ["docs/refund.md"]
      verify: "python3 tests/check_refund_doc.py — exit 0"
      done_when: "검사가 통과하고, 문서에 시스템 내부 이름이 없다"
```

### The claim

This is the output of the claim command. When the last `claimed:` line appears, the order is claimed.

```text
vault-git 경고: pull --ff-only 실패 (충돌 또는 오프라인) — 세션은 계속 진행. 수동 확인: git -C ~/workspace/vault status
vault commit: order 2026.12.07-01 claim: <machine>/session-2026-12-07-refund-policy ( 1 file changed, 37 insertions(+))
vault-git 경고: push 실패 (오프라인?) — 다음 동기화 때 재시도됨
claimed: ~/workspace/vault/projects/shop-docs/tasks/2026.12.07/01-refund-faq/_order.yaml
```

The order file gets `status: "in-progress"` and `claimed_by: {machine: <machine>, session: session-2026-12-07-refund-policy, …}`, and only that one file is committed to the vault. The two warnings around it (pull failed, push failed) appear because the tour's vault has no remote repository; they do not affect the claim (see "If you get stuck" below).

### task-01 — a failing check first

Work that adds behaviour starts with a failing test. The agent writes `tests/check_refund_doc.py`, which checks each of the five acceptance criteria, and runs it on the guide as it is now, before any change.

```sh
$ python3 tests/check_refund_doc.py; echo "exit=$?"
FAIL AC1 질문 제목 다섯 개 이상
FAIL AC2 기한 14일
FAIL AC3 다운로드 전후 구분
FAIL AC4 카드 취소·계좌 입금
FAIL AC5 영업일 3일
0/5 통과
exit=1
```

All five criteria fail. That is what should happen here — a check that passes on the guide before it is fixed tests nothing.

### task-02 — fix the guide and confirm with the same check

The agent rewrites the guide, then runs the check from task-01 again, unchanged.

```sh
$ python3 tests/check_refund_doc.py; echo "exit=$?"
ok   AC1 질문 제목 다섯 개 이상
ok   AC2 기한 14일
ok   AC3 다운로드 전후 구분
ok   AC4 카드 취소·계좌 입금
ok   AC5 영업일 3일
5/5 통과
exit=0
```

This is the agent's completion report (abridged). It lists the files changed, whether each constraint was kept and on what grounds, the judgements made along the way (a "where do I apply?" question was added and then removed because it was not in the PRD), and what could not be verified. It commits only after asking.

```text
task-02 완료 — docs/refund.md (질문 다섯: 기한 · 디지털 상품 · 카드 · 계좌이체 · 처리 기간)
| 제약 | 지킴 | 근거 |
| CON-shop-docs-001 | 예 | 기한 답이 "결제일부터 14일", 검사 AC2 ok |
| 상태 변경 전 확인 | 예 | 커밋 전에 물음 |
| 증거로 보고 | 예 | 위 검사 출력, exit 0 |
판단: 처음 쓴 판에 "환불은 어디서 신청하나요" 를 넣었다가 뺐습니다 — PRD 에 없는 내용이라 명세 밖의 추가였습니다.
검증하지 못한 것: 없음
커밋할까요? task-01 → tests/check_refund_doc.py, task-02 → docs/refund.md (되돌림: git revert)
```

Check: you are done when the order file has `claimed_by`, and task-01's check first fails and then shows `exit=0` after task-02.

## What happened

- **The order turns the spec into work.** The acceptance criteria are copied from the spec as they are; from the project's constraint list and the must cards, only those that touch this work are picked. A worker reads its own task, not the whole constraint list.
- **One layer per task.** This tour's profile, `core.generic`, does not define layers, so here the work was split by folder (`tests`, `docs`). A task that spans two layers is split in two, or stops right there. In the web and API courses the profile defines the layers and a checker guards their boundaries.
- **The verify command is the definition of done.** Without `verify` and `done_when` there is no way to judge "it's done". Given such a task, `strata.build-task` does not guess; it sends the task back with what is missing written down.
- **A claim is a lock between machines.** When another machine using the same vault tries to take this order, it sees the claim and stops. When the order is finished, its `status` becomes `done`, which releases the lock (lesson 9).
- **Additions outside the spec are kept as judgements.** The "where do I apply?" question the agent added and removed is recorded under "judgement" in the lesson 9 handoff.

## If you get stuck

| What you see | What to do |
|---|---|
| `vault-git 경고: pull --ff-only 실패`, `push 실패 (오프라인?)` (pull/push failed) | Always appears when the vault has no remote. The claim and the commit were made locally. To use several machines, give the vault a remote. To skip syncing, use `--no-sync` |
| `held` (exit 3) | Another machine or session holds the order. Stop and ask the person. If you agreed to take it over, use `--force` (the previous holder stays in `claimed_by.previous`) |
| exit 4 | The order is already closed |
| `claimed_by` shows `machine: unknown` | There is no machine alias. Do the `STRATA_ENV` step from lesson 1, then claim again with `--force` in a new terminal |
| The agent sends a task back | It says which of files, constraints or verify command is missing. Fill in the order and hand it over again |

## Next lesson

[8. Verify](08-verify.md) — keep the "pass" you just saw as an evidence file you can check again, and confirm that every file changed this time has a spec that owns it.
