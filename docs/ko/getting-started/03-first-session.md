---
title: 첫 세션
status: ready   # draft | ready — ready 만 공개된다
---

# 첫 세션

## 요약

[첫 프로젝트에 지침 만들기](02-first-project.md)를 마치고 처음으로 에이전트와 일해 보는 사람을 위한 문서입니다. 다 따라 하면 세션 하나를 열고 닫는 한 바퀴를 직접 경험하게 됩니다.

지침을 만든 프로젝트에서 세션을 열면, 첫머리에 프로젝트와 지켜야 할 must 카드, 다음 할 일을 담은 [머리말](../glossary.md)이 나옵니다. 하고 싶은 일을 평소 말로 하면 [진입 스킬](../glossary.md)이 그 일을 맡는 스킬로 보냅니다. 이 문서는 머리말을 읽고, 일을 하나 맡기고, 결정 하나를 기록하고, 핸드오프로 세션을 닫은 뒤, 다음 세션이 그 자리에서 이어 가는 것까지 따라갑니다.

## 준비물

- [첫 프로젝트에 지침 만들기](02-first-project.md)를 마친 프로젝트
- Claude Code 와 strata-kit 플러그인

예시는 주문·결제·환불 안내 문서를 쓰는 `shop-docs` 프로젝트입니다.

이 문서의 키트 명령은 `"$STRATA_PYTHON" "$STRATA_KIT/…"` 로 적었습니다. 두 값은 Claude Code 세션이면 플러그인이 설정하고, 세션 밖에서는 `sh <plugin>/hooks/run.sh where` 가 보여 줍니다([설치](01-install.md)).

## 절차

### 1. 머리말 읽기

프로젝트 폴더에서 Claude Code 를 엽니다. 세션 시작 훅이 이런 머리말을 보여 줍니다(카드 목록과 일부 줄은 줄임). 이 세션이 무엇을 지켜야 하고 어디서부터 이어 가야 하는지가 여기에 다 있으므로, 일을 맡기기 전에 한 번 읽습니다.

```text
strata · project shop-docs · profile core.generic · domain personal · locale ko
must cards (12): rec.process.confirm-before-state-change, rec.decision.record-immediately, … · adopted: rec.kb.covers-owner, rec.kb.session-records-in-vault · conditional: rec.kb.generated-views, rec.kb.link-currency
waived should cards: none
restart signal: past about 400K tokens (limit 600K), or two failures on one hypothesis → wrap up, hand off, new session (rec.session.split-at-task-boundary)
core revision: <hash> · adapter revision: <hash> (kit now: <hash>)
next action: (no active task file — read-only, or a state-changing session that has not written one)
resume: no handoff at ~/workspace/vault/projects/shop-docs/sessions/latest.md and no active file — before asking, look in this repository: NOTES/HANDOFF/TODO-like files, git log -10, git branch
```

| 줄 | 읽는 법 |
|---|---|
| 첫 줄 | 프로젝트 id, 프로필, 업무·개인 구분, 세션의 언어 |
| `must cards` | 이 세션이 어기면 안 되는 카드. 뒤에 채택형(`adopted`)과 조건부(`conditional`)가 따로 표시됩니다 |
| `waived should cards` | 사유와 함께 끈 should 카드 |
| `restart signal` | 이 신호가 오면 정리하고 핸드오프한 뒤 새 세션을 엽니다 |
| `core revision` | 지침을 만든 키트 리비전과 지금 키트의 리비전. 다르면 지침을 다시 만들 때입니다 |
| `next action` | 진행 중이던 태스크 파일에서 읽은 다음 할 일 |
| `resume` 또는 `latest handoff` | 마지막 핸드오프. 첫 세션이라 아직 없습니다 |

머리말은 에이전트와 여러분이 같은 사실에서 출발하게 하려고 있습니다. 에이전트가 첫 응답에서 머리말을 되풀이하고 이번 세션의 작업 방식(읽기만 하는지, 이 세션에서 끝나는 변경인지, 여러 세션에 걸치는 일인지)을 밝히는 것도 같은 이유입니다.

### 2. 일을 말로 맡기기

스킬 이름을 외울 필요는 없습니다. 하고 싶은 일을 말합니다.

```text
> 환불 안내 문서에 부분 환불 절을 추가하자
```

진입 스킬 `using-strata` 가 라우팅 표에서 맞는 스킬을 찾아 "using <스킬> because <이유>" 라고 알리고 그 스킬의 절차를 따릅니다. 파일을 고치거나 커밋하기 전에는 무엇을 왜 바꾸는지, 되돌리는 방법은 무엇인지 보여 주고 여러분의 확인을 받습니다. 기본 규칙 가운데 하나입니다.

### 3. 결정 하나 기록하기

일하다 보면 앞으로의 일을 묶는 선택이 생깁니다. 이런 선택을 대화에만 두면 다음 세션의 에이전트는 모르고 지나가므로, 정한 자리에서 바로 기록합니다.

```text
> 부분 환불은 주문 항목 단위로 계산하기로 하자. 결제 대행사가 항목 단위 취소만 지원하고, 금액 비율로 나누면 반올림 차이가 정산과 어긋나
```

"하기로 하자" 같은 말은 `strata.decision` 으로 갑니다. 에이전트는 결정과 이유, 검토했다가 버린 대안을 정리해 보여 주고, 확인을 받은 뒤 결정 기록 명령을 실행합니다.

```sh
"$STRATA_PYTHON" "$STRATA_KIT/kb" decision add --slug refund-partial --topic "환불 계산" \
    --decision "부분 환불은 주문 항목 단위로 계산한다" \
    --reason "결제 대행사가 항목 단위 취소만 지원한다" \
    --alternative "금액 비율로 나누기: 반올림 차이가 정산과 어긋난다"
```

대화에서 말한 이유는 `--reason` 으로, 버린 대안과 그 이유는 `--alternative` 로 들어갑니다. 결정은 한 건에 파일 하나로 `.strata/decisions/` 에 남고, 결정 목록과 vault 의 결정 노트는 그 기록에서 자동으로 다시 만들어집니다. 자세한 것은 [결정 기록하기](../guides/record-a-decision.md)에 있습니다.

### 4. 핸드오프로 닫기

일을 멈출 때가 되면 이렇게 말합니다. 다음 세션의 에이전트는 이 대화를 기억하지 못하므로, 이어 가는 데 필요한 것을 지금 파일로 남겨 둡니다.

```text
> 핸드오프
```

`strata.handoff` 가 vault 의 `projects/shop-docs/sessions/` 에 핸드오프 파일을 만들고 채웁니다. 끝낸 일과 증거, 진행 중인 일, 이번 세션의 결정, 판단 과정, 다음 세션이 알아야 할 주의 사항이 들어갑니다. 끝나지 않은 일에는 무엇에 막혀 있는지와 무엇이 풀어 주는지를 함께 적습니다.

```yaml
in_progress:
  - description: "환불 안내 문서의 부분 환불 절 작성"
    blocker: "배송비 환불 규칙이 아직 정해지지 않음"
    unblocked_by: "결제 담당 alice 가 규칙을 확인해 주면"
```

닫기 전에 스킬이 커버리지 게이트(바뀐 코드에 그 코드를 맡은 명세가 있는지 보는 검사)와 링크 검사를 돌리고, 결과를 핸드오프에 적습니다. `sessions/latest.md` 는 방금 쓴 핸드오프를 가리키게 됩니다. 마지막으로 스킬은 핸드오프 머리의 `next_session` 에 다음 세션 파일 이름이나 `none` 을 채웁니다 — 비워 두고 닫지 않습니다.

결정 기록은 프로젝트 저장소의 `.strata/decisions/` 에 있으므로, 핸드오프는 아직 커밋하지 않은 결정 기록이 있으면 경고합니다. vault 는 세션을 닫을 때 동기화되지만 프로젝트 저장소는 그렇지 않으니, 다른 기계에서도 결정을 읽을 수 있도록 결정 기록을 커밋합니다.

### 5. 다음 세션에서 이어 가기

새 세션을 열면 머리말의 `resume:` 줄이 `latest handoff next:` 줄로 바뀝니다. 이 줄은 핸드오프의 `next_session` 이 채워져 있을 때 나오고, 방금 쓴 핸드오프를 가리키는지 보면 기록이 다음 세션까지 이어졌는지 알 수 있습니다.

```text
latest handoff next: none [sessions/session-2026-12-09-refund-guide.md]
```

에이전트는 이 핸드오프를 읽고, 진행 중이던 일과 그 일이 무엇에 막혀 있는지를 머리말과 함께 보여 준 뒤 이어 갑니다. 이전 대화를 기억하지 못해도 같은 기록에서 출발하므로 같은 자리로 돌아옵니다.

## 끝났는지 확인

- 프로젝트의 `.strata/decisions/` 에 결정 파일이 하나 있고, `"$STRATA_PYTHON" "$STRATA_KIT/kb" decision list` 에 그 결정이 보입니다.
- vault 의 `projects/shop-docs/sessions/latest.md` 가 이번 세션의 핸드오프를 가리킵니다.
- 새 세션의 머리말에 그 핸드오프가 나옵니다.

## 다음에 읽을 것

- [전체 그림](../concepts/overview.md) — 방금 본 것들이 왜 이렇게 동작하는지 설명합니다.
- [핸드오프와 이어 가기](../guides/handoff-and-resume.md) — 핸드오프의 각 절과 컨텍스트 압축 때의 동작.
- 같은 흐름을 기획과 명세, 구현과 검증까지 이어서 따라가려면 [투어](../tour/index.md)를 보세요.
