---
title: "5. From planning to specification"
sidebar: { order: 5 }
status: ready   # draft | ready — only ready pages are published
translated_from: b2572cd71648
---

# 5. From planning to specification

## What you will do

In lesson 4 you pasted the meeting memo and answered "OK". In this lesson you follow that memo through two steps until it becomes a **specification** — the document that says "what must be true when this work is done". When you finish, you will know what is filtered out and what remains when you give the agent a raw memo, and where you are the one who decides.

- **Step 1, planning (`strata.planning`)** — split the memo into **one fact per row** and give every row a destination.
- **Step 2, specification (`strata.spec`)** — write the conditions that must hold when the work is done (**acceptance criteria**), the evidence that checks each one, and the difference from today.

The result is one **planning bundle** in the vault: a folder that holds an outside planning source split into the original, the evidence, and the refined documents.

```text
projects/shop-docs/planning/refund-2026-12/
├── source/2026-12-07-refund-memo.md   원문 — 손대지 않음
├── audit/facts.md                     사실 목록
├── audit/coverage.md                  대조표: 사실마다 갈 곳
├── audit/defects.md                   빈 곳과 모순
├── audit/impact.md                    영향 (생성)
├── prd.md                             정리본: 고객이 관찰하는 규칙
└── spec.md                            바라는 명세: 인수 기준과 차이
```

In order: the original (left untouched), the fact list, the crosswalk (a destination for every fact), gaps and contradictions, impact (generated), the refined document (rules the customer observes), and the desired specification (acceptance criteria and differences).

One more thing changes outside the bundle. The agent adds the first topic, `refund`, to the project's topic tree `projects/shop-docs/_meta/toc.yaml`. The refined document and the specification state in their front matter, with `nodes: [refund]`, that they belong to this topic, and the decision, specification and handoff of later lessons gather under the same topic.

```yaml
nodes:
  refund:
    label: "환불"
    order: 1
```

The PRD in `prd.md` is a Product Requirements Document; here it collects only the rules customers will experience.

## Try it

The agent does most of this lesson's work. Your part is to answer its two questions. Below are that flow and the commands that check, at the end of each step, that the bundle is sound.

### 1. Split the original into facts

The agent keeps the memo as it is under `source/` and splits it line by line into facts. Six memo lines become nine fact rows (`audit/facts.md`, shortened), because a line holding two facts becomes two rows — notice how the first line splits into a background fact ("many customers say it is short") and a rule ("extend the window").

```text
| # | 원천 위치 | 유형 | 내용 | 역할 | 축 | 하위 주제 |
|---|---|---|---|---|---|---|
| 1 | 첫째 줄 | 배경 | 환불 신청 기한이 7일이라 짧다는 문의가 많다 | 배경 | 해당 없음 | 기한 |
| 2 | 첫째 줄 | 규칙 | 환불 신청 기한을 14일 또는 30일로 늘린다(어느 쪽인지 미정) | 기획 | 시간 | 기한 |
| 3 | 둘째 줄 | 예외 | 다운로드한 디지털 상품은 환불하지 않는다 | 기획 | 소멸 | 예외 |
…
| 8 | 다섯째 줄 | 화면 | 안내 문서를 자주 묻는 질문 형식으로 다시 쓴다 | 명세 | 해당 없음 | 안내 |
| 9 | 여섯째 줄 | 데이터 | 환불 요청 기록에 사유 칸을 더하자는 의견 | 코드 | 해당 없음 | 처리 |
```

The columns are: row, source location, type, content, role, axis, subtopic. The `축` (axis) column is the angle from which a rule is examined (time, expiry and so on); all five axes are explained in the "If you get stuck" table below.

Before writing the refined document, the agent asks about the order of the subtopics and about what the memo leaves undecided.

```text
하위 주제를 다섯으로 묶었습니다: 기한 · 예외 · 돌려주는 방법 · 처리 · 안내. 이 차례로 PRD 를 써도 될까요?
메모끼리 정해지지 않은 것이 하나 있습니다 — 새 기한이 14일인지 30일인지. 결함으로 적어 두고 결정으로 정하겠습니다.
9행(사유 칸)은 테이블·컬럼 이야기라 기획에 넣지 않고 '코드' 행선지로 보냅니다.
```

In English: "I grouped the subtopics into five: window · exceptions · how money is returned · processing · help page. May I write the PRD in this order? One thing the memo leaves undecided — whether the new window is 14 or 30 days. I will record it as a defect and settle it with a decision. Row 9 (the reason field) is about tables and columns, so it goes to the 'code' destination instead of the plan."

You answer:

```text
> Write it in that order. I'll decide the window shortly.
```

### 2. Give destinations and check

In `audit/coverage.md` the agent gives each of the nine rows one destination: a PRD rule number (`prd R1` to `R7`), `배경` (background) or `코드` (code). After writing the PRD it checks the bundle. The three commands each look at something different:

- `planning check` — whether every fact has exactly one destination, and whether implementation names have crept into the refined documents
- `planning impact` — which existing specifications, code and decisions this plan touches
- `skills next` — the skills you can choose after the current step

```sh
$ cd "$STRATA_VAULT"
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" planning check projects/shop-docs/planning/refund-2026-12
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" planning impact projects/shop-docs/planning/refund-2026-12
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" skills next strata.planning
```

### 3. Write the specification

When you choose `strata.spec` from the candidates, the agent writes `spec.md`: the goal, the scope (in and out), the acceptance criteria with the evidence for each, constraints, open questions with the person who will answer them, and the difference from today. When it is done, it runs the same `planning check` once more.

## What you should see

`planning check` says "문제 없음" (no problems) when no row lacks a destination and none is counted twice. The "답하지 않은 축" (axes not answered) line is for reference only and is not counted as a problem.

```text
refund-2026-12: 사실 9행 · 대조표 9행
  묶음 전체에서 답하지 않은 축: 동일성, 충돌 (참고)
  문제 없음
```

`planning impact` counts the specifications, code and decisions this plan touches. `주제 노드 1` (topic nodes 1) is the `refund` added to `toc.yaml`. Apart from that, this is a new topic with nothing yet, so everything is 0. Had the plan changed an existing feature, the specifications and code to touch would show up here.

```text
씀: projects/shop-docs/planning/refund-2026-12/audit/impact.md
주제 노드 1 · 명세 0 · 맡은 코드 0 · 기대는 코드 0(깊이 1) · 시험 0 · 현행 결정 0 · 같은 노드의 다른 기획 0
```

(It wrote `audit/impact.md` and reports: 1 topic node, 0 specifications, 0 owned code, 0 code depended on, 0 tests, 0 current decisions, 0 other plans on the same node.)

`skills next` only shows the candidates and the reason for each; it does not choose. You do.

```text
strata.planning 다음 후보 (고르는 것은 사용자, 안건마다 자리를 바꿔 고를 수 있다)
  1. strata.spec — 정리본 검사가 끝났다 — 인수 기준과 차이 목록을 쓴다 [planning: decides]
  2. strata.decision — 사실 목록에서 올린 질문의 답이 앞으로의 일을 묶는 제약이 됐다 [architecture: decides]
  3. strata.review — 누가 그 위에 쌓기 전에 새 컨텍스트에서 묶음을 검사한다
  4. 아무것도 안 함 — 지금은 여기서 멈춘다
```

(Candidates after strata.planning, chosen by the user: 1. strata.spec — the refined documents passed their check; write acceptance criteria and the list of differences. 2. strata.decision — an answer to a question raised from the fact list has become a constraint on future work. 3. strata.review — check the bundle in a fresh context before anyone builds on it. 4. Do nothing — stop here for now.)

The check after writing the specification caught one line at first, because the evidence column of an acceptance criterion named the check script directly. It is copied as it is because it shows how the check actually catches this.

```text
refund-2026-12: 사실 9행 · 대조표 9행
  묶음 전체에서 답하지 않은 축: 동일성, 충돌 (참고)
  코드 표현 spec.md:31 [테이블·컬럼·스키마] | AC1 | 문서에 질문 제목(`## Q.`)이 다섯 개 이상 있다 | `python3 tests/check_refund_doc.py` 통과 |
```

(`코드 표현` means "code expression": line 31 of `spec.md` names an implementation detail.)

The agent changed the evidence to "passes the help-page check (how it is built is up to the order)", ran the check again and got "no problems". The finished specification looks like this (`spec.md`, shortened). Notice that each acceptance criterion carries the PRD rule it came from (R1 and so on).

```text
## 인수 기준
| AC1 | 문서에 질문 제목(`## Q.`)이 다섯 개 이상 있다 | 안내 문서 검사(만드는 법은 오더가 정함) 통과 |
| AC2 | 기한 질문의 답에 결정된 일수가 적혀 있다(R1)   | 같은 검사 |
| AC3 | 다운로드 전후의 디지털 상품을 구분해 답한다(R2·R3) | 같은 검사 |
| AC4 | 카드는 결제 취소, 계좌이체는 계좌 입금이라고 답한다(R4·R5) | 같은 검사 |
| AC5 | 처리 기간이 영업일 3일이라고 답한다(R6)        | 같은 검사 |

## 미결 질문
| 새 환불 기한은 14일인가 30일인가 | alice |

## 바라는 형상과 지금의 차이
- docs/refund.md 는 제목 한 줄뿐이다 — 질문과 답이 하나도 없다.
- 문서 내용을 확인하는 검사가 없다.
- docs/refund.md 를 맡은 명세 없음.
```

In English — acceptance criteria: AC1, the page has at least five question headings (`## Q.`), evidence "passes the help-page check"; AC2, the answer to the window question states the decided number of days (R1); AC3, it answers digital goods before and after download separately (R2, R3); AC4, it says cards are returned by cancelling the payment and bank transfers by paying into the account (R4, R5); AC5, it says processing takes 3 business days (R6); AC2 to AC5 use the same check. Open question: is the new refund window 14 or 30 days — alice. Differences from today: `docs/refund.md` has only a title line, with no questions or answers; there is no check of the page's content; no specification owns `docs/refund.md`.

Check: it worked if `planning check` says "no problems", every acceptance criterion in the specification has its evidence filled in, and every open question names the person who will answer it.

## What happened

- **Planning is a filtering step.** A meeting memo mixes what was settled, what was not, and implementation talk. Summarise it as it is and you cannot see what was dropped. The fact list keeps even what was dropped, one row at a time, with a destination. The reason-field remark is not deleted but goes to a `코드` (code) row, and the undecided window goes to `audit/defects.md` as a defect.
- **Refined documents do not use implementation names.** The PRD and the specification hold only rules a person can observe. Table, column or script file names are caught by the check as "code expressions". How to implement is decided in the next step, the order (lesson 7).
- **The person decides the order and how defects are handled.** That is why the agent asked about the order of the subtopics before writing the refined document.
- **The specification records the desired shape together with the difference from today.** With a list of differences you can later check "is it done?" against the list. Its last line, "no specification owns `docs/refund.md`", matters. In strata-kit every changed piece of code or document must have exactly one **owning specification**, and a specification declares the paths it owns in the `covers` field of its front matter. For now the fact that no such specification exists is recorded as a difference; in lesson 8 the coverage gate (the check that every changed file has an owning specification) finds this gap and fills it.
- The `implementation` block (`status`, `reviewed`, `spec`) in the specification's front matter records how far the plan has been implemented. It is `not-implemented` for now; once the work is done it is changed to point to the owning specification.

How the desired specification and the as-built specification meet is in [Specifications and convergence](../../concepts/specs-and-convergence.md), and the procedure for doing the same outside the tour is in [Write a feature specification](../../guides/write-a-spec.md).

## If you get stuck

| What you see | What to do |
|---|---|
| `코드 표현 … [테이블·컬럼·스키마]` | An implementation name got into a refined document (PRD or specification). Rewrite it in words a person can observe, and send the implementation material to a `코드` row in the crosswalk. The original and `audit/` may contain anything |
| A row with no destination, or a row counted twice | Give that crosswalk row exactly one destination |
| `답하지 않은 축` (axes not answered) | For reference. A signal to think through, for each rule, how you recognise the same thing (identity), when it applies (time), what it derives from (derivation), when it ends (expiry), and what happens when it collides with another rule (conflict) |
| `planning impact` shows `주제 노드 0` (topic nodes 0) and `impact.md` says `refund — toc.yaml 에 없는 노드` (node not in toc.yaml) | The topic was not added to `_meta/toc.yaml`. Add the `refund` entry above and run it again |
| The agent writes the refined document without asking about the order | Say "show me the tree first". The refined document is written after a person has confirmed the order of the subtopics |

The skill asks for one more check of the bundle (`strata.review`) in a fresh context, separate from the session that wrote it. In this tour that check is left as an in-progress item in the lesson 9 handoff, and the new session in lesson 10 picks it up.

## Next lesson

[6. Record a decision](06-decision.md) — answer the open question "14 or 30 days?" and keep the answer as a decision record.
