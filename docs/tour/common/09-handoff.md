---
title: "9. Handoff"
sidebar: { order: 9 }
status: ready   # draft | ready — only ready pages are published
translated_from: a5244e4aacdb
---

# 9. Handoff

## What you will do in this lesson

In lesson 8 today's work was confirmed with evidence. Now you close the session. Say "handoff" and the `strata.handoff` skill writes a **[handoff](../../glossary.md)** to the vault. A handoff is the record that lets the next session carry on **without this conversation**, and it holds four things.

- What was finished, and what the evidence is
- What remains, why it is blocked, and what will unblock it
- Which decisions were made
- What the next person should watch out for

Finally it makes `sessions/latest.md` point at this record, so the next session knows straight away where to start reading. By the end you can check for yourself that a session was closed properly.

## Try it

```text
> handoff
```

The agent first makes the handoff's skeleton. The command creates a file with empty sections and, at the same time, checks again that lesson 6's decision record is committed, reruns lesson 8's coverage gate, and pre-fills the file's front matter with the topic nodes the gate found.

```sh
$ cd ~/workspace/shop-docs
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" handoff refund-policy "환불 정책 개정 — 기획·명세·결정·안내 문서"
```

The agent fills in the sections, changes the `status` of lesson 7's order to `done`, and closes the session with what the next session should do (`--next`) and why.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" ledger close "$STRATA_VAULT/projects/shop-docs/sessions/session-2026-12-07-refund-policy.md" \
    --next "기획 묶음 refund-2026-12 를 strata.review 로 새 컨텍스트에서 검사하고, 사유 칸 건을 alice 에게 묻는다" \
    --reason "진행 중 두 항목이 남음"
```

## What you should see

### The skeleton

This is the output of the skeleton command. From the top: the decision record commit check, the coverage gate, the handoff file being created ("핸드오프 생성"), the link check, and the vault commit. `✅ 핸드오프 준비 완료` (handoff ready) at the end means it worked. `새 위반 0건` (0 new violations) in the link check means this session broke no links.

```text
clean — ~/workspace/shop-docs/.strata/decisions 미커밋 레코드 없음
커버리지 게이트 — shop-docs (since 2026-12-07)
  명세 없는 변경 코드 0 · 후보 0
  변경 파일 21 · 소유 명세 1 · 미소유 소스 0 · 유도 노드 1
  소유: [[refund-guide]] refund — 갱신됨 (updated 2026-12-07)
  WARN[advisory]: nodes 누락: refund — 세션 frontmatter nodes 에 추가
📝 핸드오프 생성: ~/workspace/vault/projects/shop-docs/sessions/session-2026-12-07-refund-policy.md
핸드오프는 vault(Tier V)에 작성됩니다 — 프로젝트 repo 커밋 불필요.
Builder가 내용을 채운 뒤 vault 동기화가 실행됩니다.
링크 검사: 전체 위반 1건 (broken 1) · 참고(생성 문서·원문 불변 문서·대체 문서 참조) 1건 · 기준선 0건 · 새 위반 0건 · 고쳐짐 0건
vault commit: session shop-docs 2026-12-07: 환불 정책 개정 — 기획·명세·결정·안내 문서 ( 13 files changed, 395 insertions(+), 2 deletions(-))
vault-git 경고: push 실패 (오프라인?) — 다음 동기화 때 재시도됨
✅ 핸드오프 준비 완료
```

### The filled handoff (abridged)

This is the handoff the agent filled in. Look especially at the `## 진행 중` (in progress) section: every remaining item pairs the reason it is blocked (`blocker`) with the condition that will unblock it (`unblocked_by`). The other sections are 완료 (completed), 결정 사항 (decisions made), 판단 과정 (judgement) and 주의 사항 (warnings).

```markdown
---
title: "session 2026-12-07 refund-policy"
type: session
project: shop-docs
machine: <machine>
created: 2026-12-07
topic: "환불 정책 개정 — 기획·명세·결정·안내 문서"
nodes: ["refund"]
orders: ["[[projects/shop-docs/tasks/2026.12.07/01-refund-faq/_order]]"]
kb_updates: ["[[refund-guide]]", "constraint-registry CON-shop-docs-001"]
next_session: "기획 묶음 refund-2026-12 를 strata.review 로 새 컨텍스트에서 검사하고, 사유 칸 건을 alice 에게 묻는다"
---

> 커버리지: 명세 없는 변경 코드 0 · 후보 0

## 완료
completed:
  - description: "오더 2026.12.07-01 task-01·02 — 안내 문서 검사와 자주 묻는 질문 형식의 안내 문서"
    files_created: ["tests/check_refund_doc.py"]
    files_modified: ["docs/refund.md"]
    tests_passed: true
    evidence: ".strata/local/verify/session-2026-12-07-refund-policy.yaml — passed · fresh"
  # … planning bundle and owning-spec items

## 진행 중
in_progress:
  - description: "기획 묶음 refund-2026-12 를 새 컨텍스트에서 검사 (strata.review)"
    blocker: "묶음을 쓴 이 세션은 자기 글을 검사할 수 없다"
    unblocked_by: "새 세션이 묶음을 읽고 kb planning check 와 리뷰를 돌림"
  - description: "환불 요청에 사유 칸을 더하자는 의견 (대조표 9행, 코드 행선지)"
    blocker: "안내 문서 저장소 밖(주문 서비스)의 일이라 이 프로젝트에서 할 수 없다"
    unblocked_by: "alice 가 주문 서비스 쪽 기획으로 넘길지 정함"

## 결정 사항
decisions_made:
  - "DEC-2026-12-07-01"

## 판단 과정
judgement:
  - asked: "새 환불 기한은 14일인가 30일인가"
    answered: "alice — 14일. 문의 대부분이 8~14일에 몰렸고 30일은 다운로드 확인이 어려움"
  - reversed: "안내 문서에 '어디서 신청하나요' 질문을 넣었다가 뺌"
    why: "PRD 에 없는 내용이라 명세 밖의 추가였다"

## 주의 사항
warnings:
  - "기한을 바꾸려면 DEC-2026-12-07-01 을 먼저 대체한다 (CON-shop-docs-001). 문서와 검사를 같이 고친다"
```

In the real file the contents of each section sit inside a ```` ```yaml ```` block. Do not rename the section headings by hand.

### Closing

This is the output of `ledger close`. It reruns the gate just before closing ("통과 — 경고 없음", passed — no warnings) and repeats in the last line what the next session should do.

```text
커버리지 게이트 — shop-docs (since 2026-12-07)
  명세 없는 변경 코드 0 · 후보 0
  변경 파일 21 · 소유 명세 1 · 미소유 소스 0 · 유도 노드 1
  소유: [[refund-guide]] refund — 갱신됨 (updated 2026-12-07)
  통과 — 경고 없음
vault commit: session shop-docs 2026-12-07: 환불 정책 개정 — 기획·명세·결정·안내 문서 ( 2 files changed, 40 insertions(+), 32 deletions(-))
vault-git 경고: push 실패 (오프라인?) — 다음 동기화 때 재시도됨
closed → next=기획 묶음 refund-2026-12 를 strata.review 로 새 컨텍스트에서 검사하고, 사유 칸 건을 alice 에게 묻는다
```

After closing, the `sessions` folder shows `latest.md` pointing at today's handoff. The next session finds today's record through this link.

```sh
$ ls "$STRATA_VAULT/projects/shop-docs/sessions"
latest.md
session-2026-12-07-refund-policy.md
$ readlink "$STRATA_VAULT/projects/shop-docs/sessions/latest.md"
session-2026-12-07-refund-policy.md
```

Check: you are done when the gate shows "통과 — 경고 없음", every in-progress item has `blocker` and `unblocked_by`, and `latest.md` points at today's handoff.

## What happened

- **A handoff is for the next session.** The next session's agent does not know today's conversation. All it reads is this file and the links in it (the order, the spec, the decision). So "completed" lists the changed files and the evidence, and "decisions made" lists only the decision ids — the decision's content lives in lesson 6's record file, so it is not copied here.
- **Remaining work comes with the reason it is blocked and the condition that unblocks it.** This is set by the must card `rec.handoff.pending-has-blocker`. A single line of "waiting on the user" tells nobody what is being waited for, and such items just get carried from session to session. If an item can only be unblocked on a particular machine, put that machine's alias in `machine:`.
- **"Judgement" is material for looking back.** A few lines record what was asked of the person and the answer, and judgements that were reversed and why. When you later ask "why did it end up like this?", the judgements too small to be decision records are here.
- **Closing reruns the gate.** The "nodes 누락" (nodes missing) warning from the skeleton became "passed" at closing, because `nodes: ["refund"]` went into the handoff's front matter. If the gate gives a grade that stops work, the session is not closed as complete; you write the spec or leave a reason and a deadline, then close.
- **Only what this session wrote is committed.** Both commands commit only the vault's `projects/shop-docs/` (excluding the automatically generated node pages). They do not include files written by other sessions, and they do not touch the code repository.
- If this session had written progress into the agent's memory, the agent would suggest moving it into the handoff (`kb hygiene --memory`). This session did not use memory.

## If you get stuck

| What you see | What to do |
|---|---|
| `오류: 이미 존재 — …` (error: already exists) | A handoff with the same name exists for the same day. Use a different name (slug) |
| `vault-git 경고: push 실패 (오프라인?)` (push failed) | Always appears when the vault has no remote. The commit was made locally |
| Closing ends with exit 4 | A new link violation outside the baseline. Look at it with `kb link-check --project shop-docs`, fix the link and close again (closing again is fine) |
| You are about to close with `next_session: null` | Write the next step, or if there really is none, close with `--next none --reason "<reason>"` |
| `미커밋 레코드/인덱스` (uncommitted records/indexes) warning | As in lesson 6, commit the decision record in the code repository |

## Next lesson

[10. Resume in the next session](10-resume.md) — open a new session the next day and watch an agent that remembers nothing of today return to where you stopped, from this handoff alone.
