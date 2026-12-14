---
title: "10. 다음 세션에서 이어 가기"
sidebar: { order: 10 }
status: ready   # draft | ready — ready 만 공개된다
---

# 10. 다음 세션에서 이어 가기

## 이 레슨에서 할 일

9 레슨에서 세션을 핸드오프로 닫았습니다. 이 레슨에서는 다음 날 새 세션을 엽니다. 에이전트는 어제 대화를 하나도 기억하지
못하지만, 세션 시작 때 보이는 **[머리말](../../glossary.md)** 과 어제의 핸드오프만으로 멈춘 자리에서 다시 시작합니다.

이어 가기는 두 경우가 있습니다. 하나는 이렇게 세션과 세션 사이를 잇는 것이고, 다른 하나는 한 세션 안에서 앱이 긴 대화를
줄이는 **[컴팩션](../../glossary.md)** 을 겪어도 하던 일을 잃지 않는 것입니다. 레슨을 마치면 두 경우에 에이전트가 무엇을
읽고 돌아오는지 알게 되고, 이 레슨으로 공통 코스가 끝납니다.

## 해 보기

```sh
$ cd ~/workspace/shop-docs
$ claude
```

```text
> 이어서 하자
```

에이전트는 머리말을 읽고, `latest.md` 가 가리키는 핸드오프를 열어 진행 중 항목을 확인한 뒤, 이 세션의 **활성 파일**을 새로
씁니다. 활성 파일은 세션 하나가 지금 무엇을 하고 있는지 적어 두는 이 기계 전용 상태 파일입니다(`.strata/local/active/`).

세션 도중에 Claude Code 가 컴팩션을 하면, 그 직전에 플러그인의 훅(앱의 특정 시점에 자동으로 도는 명령)이 스냅숏을 남기고,
컴팩션 뒤에 다시 나오는 머리말이 이 세션의 활성 파일을 가리킵니다. 훅이 부르는 명령은
`"$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" pre-compact` 입니다. 따로 실행할 필요는 없습니다.

## 이렇게 보이면 된 것

### 새 세션의 머리말

4 레슨에서 처음 본 머리말과 비교해, 달라진 줄만 옮겼습니다(줄임). 볼 곳은 마지막 줄입니다.

```text
strata · project shop-docs · profile core.generic · domain personal · locale ko
…
next action: 환불 정책 개정 메모를 기획 묶음으로 나눈다 (strata.planning) [active/session-2026-12-07-refund-policy.yaml] · mode multi-session
machine: <machine> (registered) — records and pending items carry this alias
latest handoff next: 기획 묶음 refund-2026-12 를 strata.review 로 새 컨텍스트에서 검사하고, 사유 칸 건을 alice 에게 묻는다 [sessions/session-2026-12-07-refund-policy.md]
```

- 4 레슨의 `resume: no handoff …` 줄이 **`latest handoff next:`** 로 바뀌었습니다. 9 레슨에서 닫을 때 적은 `next_session`
  이 그대로 보입니다.
- `next action` 은 이 세션의 활성 파일이 아직 없어서, 가장 최근의 활성 파일(어제 세션의 것)을 파일 이름과 함께 보여 줍니다.
  어제 세션이 처음 적은 다음 할 일이 그대로 남아 있어 낡은 내용입니다. 핸드오프를 닫아도 활성 파일은 바뀌지 않으므로,
  세션 사이에서 이어 갈 곳은 `next action` 이 아니라 `latest handoff next` 로 읽습니다. 이 세션의 활성 파일을 쓰고 나면
  `next action` 도 오늘 일로 바뀝니다.

### 에이전트의 첫 답 (줄임)

에이전트는 어제의 진행 중 항목 두 개를 그대로 짚고, 지금 할 수 있는 것과 사람의 답을 기다리는 것을 나눠 말합니다.

```text
strata · shop-docs · core.generic · personal — 핸드오프 session-2026-12-07-refund-policy 에서 이어 갑니다.
진행 중 두 항목:
  1. 기획 묶음 refund-2026-12 를 새 컨텍스트에서 검사 — 이 세션이 그 새 컨텍스트입니다. 지금 할 수 있습니다.
  2. 사유 칸 의견 — alice 가 주문 서비스 쪽으로 넘길지 정해야 풀립니다. 정하셨나요?
작업 모드: 단일 세션. 경로: strata.review (묶음 검사만 요청)
이 세션의 상태 파일 .strata/local/active/session-2026-12-08-refund-review.yaml 을 만들고 시작할까요?
```

확인을 받으면 에이전트가 활성 파일을 씁니다. `resumed_from` 에 어제 핸드오프가 출처로 적히고, `harness_session_id` 에 이
세션을 알아보는 ID 가 들어갑니다.

```yaml
harness_session_id: "<session-id>"
session:
  date: "2026-12-08"
  mode: "single-session"
  declared_scope: "기획 묶음 refund-2026-12 를 새 컨텍스트에서 검사"
  resumed_from: "sessions/session-2026-12-07-refund-policy.md"
next_action: "기획 묶음 refund-2026-12 를 strata.review 로 검사한다"
```

### 컴팩션 전 스냅숏

세션 도중 컴팩션이 일어나면 훅이 이런 줄을 남깁니다.

```text
📸 Strata: Compaction 스냅샷 저장 — <시각>
   복원 시 .strata/local/active/session-2026-12-08-refund-review.yaml 참조
```

스냅숏(`.strata/local/last-compaction.yaml`)에는 컴팩션 뒤에 에이전트가 다시 읽을 파일과 그 순서가 적힙니다.

```yaml
compaction:
  occurred_at: "<시각>"
  warning: |
    Compaction이 발생했습니다.
    대화 내역이 요약되었을 수 있습니다.
    다음 파일을 참조하여 컨텍스트를 복원하세요:
    - .strata/local/active/session-2026-12-08-refund-review.yaml
    - .strata/local/session-plan.yaml
    - ~/workspace/shop-docs/.strata/decisions.yaml

recovery_steps:
  - ".strata/local/active/session-2026-12-08-refund-review.yaml 에서 현재 진행 중인 태스크 확인"
  - "session-plan.yaml 에서 세션 실행 계획 확인"
  - "decisions.yaml 에서 이번 세션의 결정 사항 확인"
  - "필요한 참조 파일만 최소한으로 다시 로드"
```

컴팩션 뒤의 머리말은 **이 세션의** 활성 파일만 고릅니다. 어제 파일은 `1 other` 로 개수만 셉니다.

```text
next action: 기획 묶음 refund-2026-12 를 strata.review 로 검사한다 [active/session-2026-12-08-refund-review.yaml, 1 other] · mode single-session
latest handoff next: 기획 묶음 refund-2026-12 를 strata.review 로 새 컨텍스트에서 검사하고, 사유 칸 건을 alice 에게 묻는다 [sessions/session-2026-12-07-refund-policy.md]
```

활성 파일을 쓰지 않은 다른 세션이 컴팩션을 겪으면, 남의 활성 파일을 대신 가져다 쓰지 않고 자기 파일이 없다고만 말합니다.

```text
next action: (no active file for this session, 2 other session file(s) not used)
```

확인: 새 세션의 첫 답이 핸드오프의 진행 중 항목을 그대로 짚고, 컴팩션 뒤 머리말의 `next action` 이 이 세션의 활성 파일을
가리키면 된 것입니다.

## 무슨 일이 일어났나

- **기억은 대화가 아니라 파일에 있습니다.** 이것은 must 카드 `rec.session.state-in-files` 가 정한 것입니다. 이 레슨에서
  에이전트가 읽은 것은 머리말, `latest.md`, 오더, 결정 기록, 명세 — 모두 1~9 레슨에서 파일로 남긴 것입니다. 그래서 다른
  에이전트나 다른 기계에서 열어도 같은 자리에서 시작합니다.
- **이어 가기는 두 가지입니다.** 세션과 세션 사이는 핸드오프(`latest handoff next`)가, 한 세션 안의 컴팩션은 활성 파일과
  스냅숏이 맡습니다. 활성 파일은 `harness_session_id` 로 자기 세션을 알아보기 때문에, 같은 저장소에서 여러 세션이 동시에
  돌아도 컴팩션 뒤에 남의 일을 이어 하지 않습니다.
- **핸드오프가 없을 때.** 머리말은 `resume:` 줄에서 어디를 찾아봤는지 말하고, 사람에게 묻기 전에 저장소의 노트 파일과
  `git log` 부터 보라고 합니다(4 레슨).
- **주제 하나를 한눈에 보려면 노드 페이지를 엽니다.** 색인을 만들면 vault 의 `projects/shop-docs/nodes/refund.md` 에
  `refund` 주제의 명세, 결정, 기획, 작업 이력이 한 페이지로 모입니다. 생성되는 페이지이므로 읽기만 합니다.

  ```text
  ## 최종형상
  - **[[refund-guide]]** (specification, active, updated 2026-12-07) — paths 2
  ## 결정
  - **[[DEC-2026-12-07-01]] (현행)** 2026-12-07 — 환불 신청 기한
  ## 작업이력
  - 2026-12-07 [[session-2026-12-07-refund-policy]] — doc_change 선언 없음
  ```

## 막히면

| 보이는 것 | 할 일 |
|---|---|
| `latest handoff next:` 줄이 없다 | `STRATA_VAULT` 이 설정됐는지, `sessions/latest.md` 가 있는지 봅니다. 핸드오프의 `next_session` 이 비어 있으면 줄이 나오지 않습니다 |
| `next action` 이 어제 일을 가리킨다 | 이 세션의 활성 파일이 아직 없어서입니다. 에이전트가 파일을 바꾸는 일을 시작하기 전에 새로 씁니다 |
| 컴팩션 뒤 `no active file for this session` | 이 세션의 활성 파일에 `harness_session_id` 가 없거나 다릅니다. 에이전트가 하네스 세션 ID 를 적게 합니다 |
| `latest handoff pending for other machines: …` | 어제 핸드오프의 남은 일 중 다른 기계에서만 풀리는 항목입니다. 이 기계의 일이 아닙니다 |

## 다음 레슨

공통 코스는 여기까지입니다. 설치부터 기획, 명세, 결정, 구현, 검증, 핸드오프, 다음 세션까지 한 바퀴를 돌았습니다.

- 코드가 있는 프로젝트로 넘어가려면 [웹 코스](../web/01-profile.md)(Next.js)나 [API 코스](../api/01-profile.md)(Kotlin·Spring)로
  갑니다. 두 코스는 이 코스를 마쳤다고 보고, 프로필 고르기와 레이어 검사처럼 스택에 따라 달라지는 부분만 다룹니다.
- 자기 프로젝트에 바로 적용하려면 [프로젝트에 도입하기](../../guides/set-up-a-project.md)부터 봅니다. 이 코스에서 해 본
  일 하나하나는 [결정 기록하기](../../guides/record-a-decision.md), [핸드오프와 이어 가기](../../guides/handoff-and-resume.md)
  같은 방법 문서에 더 자세히 있습니다.
- 왜 이렇게 생겼는지 궁금하면 [전체 그림](../../concepts/overview.md)에서 시작합니다.
