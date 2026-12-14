---
title: "7. 태스크와 구현"
sidebar: { order: 7 }
status: ready   # draft | ready — ready 만 공개된다
---

# 7. 태스크와 구현

## 이 레슨에서 할 일

5·6 레슨을 거쳐 명세와 결정이 갖춰졌습니다. 이제 그것을 실제 일로 바꿉니다. `strata.order` 스킬이 명세를
**[오더](../../glossary.md)**(작업 지시 한 건)와 그 안의 **태스크**(작업자 한 명이 한 번에 끝내는 일)로 나누고,
`strata.build-task` 스킬이 태스크를 하나씩 끝냅니다.

태스크는 이 대화를 모르는 작업자도 묻지 않고 실행할 수 있게 씁니다. 그래서 태스크마다 다룰 레이어 하나, 손댈 파일, 지켜야
할 제약, 완료를 증명하는 명령이 적혀 있습니다. 레슨을 마치면 `docs/refund.md` 가 자주 묻는 질문 형식으로 바뀌어 있고, 그것을
확인하는 검사 스크립트가 저장소에 생깁니다.

## 해 보기

```text
> 명세대로 일을 나눠 줘.
```

에이전트는 `strata.order` 로 갑니다. 명세를 쓴 다음에 오는 스킬로 이것이 첫 번째 후보이기 때문입니다(`kb skills next
strata.spec` 로 확인할 수 있습니다). 태스크가 둘뿐이고 다루는 대상도 안내 문서 하나라서 **인라인 모드**를 고릅니다 — 태스크
파일을 따로 두지 않고 오더 파일 하나에 모두 적는 방식입니다. 오더는 vault 의
`projects/shop-docs/tasks/2026.12.07/01-refund-faq/_order.yaml` 에 놓입니다.

일을 시작하기 전에 오더를 **선점**합니다. 선점은 "이 오더는 지금 이 기계의 이 세션이 하고 있다" 고 오더 파일에 적어 두는
것입니다. 다른 기계나 세션이 이미 잡고 있으면 이 명령에서 멈추므로, 같은 일을 두 곳에서 동시에 하는 사고를 막습니다.

```sh
$ cd ~/workspace/shop-docs
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" order claim 2026.12.07-01
```

그다음 태스크를 차례로 맡깁니다.

```text
> task-01 부터 해 줘.
```

## 이렇게 보이면 된 것

### 오더

에이전트가 쓴 오더입니다. 볼 곳은 세 군데입니다. `acceptance` 는 명세의 인수 기준을 그대로 옮긴 것이고, `constraints` 에는
6 레슨에서 뽑은 제약과 이 일에 닿는 카드만 들어갔고, 태스크마다 `verify`(완료를 확인하는 명령)와 `done_when`(끝났다고 볼
조건)이 있습니다.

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
    # … AC3~AC5 는 명세에서 그대로 복사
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

### 선점

선점 명령의 출력입니다. 마지막 `claimed:` 줄이 나오면 선점된 것입니다.

```text
vault-git 경고: pull --ff-only 실패 (충돌 또는 오프라인) — 세션은 계속 진행. 수동 확인: git -C ~/workspace/vault status
vault commit: order 2026.12.07-01 claim: <machine>/session-2026-12-07-refund-policy ( 1 file changed, 37 insertions(+))
vault-git 경고: push 실패 (오프라인?) — 다음 동기화 때 재시도됨
claimed: ~/workspace/vault/projects/shop-docs/tasks/2026.12.07/01-refund-faq/_order.yaml
```

오더 파일에 `status: "in-progress"` 와 `claimed_by: {machine: <machine>, session: session-2026-12-07-refund-policy, …}` 가
적히고, 그 파일 하나만 vault 에 커밋됩니다. 앞뒤의 두 경고는 투어의 vault 에 원격 저장소가 없어서 나온 것이고, 선점에는
영향이 없습니다(아래 "막히면").

### task-01 — 실패하는 검사부터

동작을 더하는 일은 실패하는 시험부터 씁니다. 에이전트가 인수 기준 다섯 개를 하나씩 확인하는 `tests/check_refund_doc.py`
를 쓰고, 아직 고치지 않은 지금 문서에 돌립니다.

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

다섯 기준이 모두 실패합니다. 여기서 실패해야 맞습니다 — 고치기 전 문서에서도 통과하는 검사라면 아무것도 시험하지 않는
것이기 때문입니다.

### task-02 — 문서를 고치고 같은 검사로 확인

에이전트가 안내 문서를 다시 쓴 뒤, task-01 에서 만든 검사를 바꾸지 않고 그대로 다시 돌립니다.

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

에이전트의 완료 보고입니다(줄임). 바꾼 파일, 제약마다 지켰는지와 그 근거, 진행 중에 내린 판단, 검증하지 못한 것이 들어가고,
커밋은 확인을 받은 뒤에 합니다.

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

확인: 오더 파일에 `claimed_by` 가 있고, task-01 의 검사가 처음에는 실패하다가 task-02 뒤에 `exit=0` 이 되면 된 것입니다.

## 무슨 일이 일어났나

- **오더는 명세를 일로 바꿉니다.** 인수 기준은 명세에서 그대로 옮기고, 제약은 프로젝트 제약 목록과 must 카드 가운데 이
  일에 닿는 것만 골라 넣습니다. 작업자는 제약 목록 전체가 아니라 자기 태스크만 읽기 때문입니다.
- **태스크 하나에 레이어 하나.** 이 투어의 프로필 `core.generic` 은 레이어를 정해 두지 않으므로 여기서는 폴더(`tests`,
  `docs`)로 나눴습니다. 두 레이어에 걸치는 태스크는 둘로 쪼개거나, 그 자리에서 멈춥니다. 웹·API 코스에서는
  프로필이 레이어를 정하고 검사기가 그 경계를 지킵니다.
- **검증 명령이 완료의 정의입니다.** `verify` 와 `done_when` 이 없으면 "다 됐다" 를 판정할 방법이 없습니다. 그런 태스크를
  받으면 `strata.build-task` 는 추측하지 않고 빠진 것을 적어 반려합니다.
- **선점은 기계 사이의 잠금입니다.** 같은 vault 를 쓰는 다른 기계가 이 오더를 잡으려 하면 이미 잡혀 있는 것을 보고
  멈춥니다. 오더를 마치면 `status` 를 `done` 으로 바꿔 잠금을 풉니다(9 레슨).
- **명세 밖의 추가는 판단으로 남깁니다.** 에이전트가 넣었다가 뺀 "어디서 신청하나요" 질문은 9 레슨 핸드오프의 "판단 과정"
  에 기록됩니다.

## 막히면

| 보이는 것 | 할 일 |
|---|---|
| `vault-git 경고: pull --ff-only 실패`, `push 실패 (오프라인?)` | vault 에 원격이 없으면 늘 나옵니다. 선점과 커밋은 로컬에서 됐습니다. 여러 기계에서 쓰려면 vault 에 원격을 붙입니다. 동기화 없이 하려면 `--no-sync` |
| `held` (exit 3) | 다른 기계나 세션이 오더를 잡고 있습니다. 멈추고 사람에게 묻습니다. 넘겨받기로 했으면 `--force` (이전 보유자는 `claimed_by.previous` 에 남습니다) |
| exit 4 | 이미 닫힌 오더입니다 |
| `claimed_by` 에 `machine: unknown` | 기계 별칭이 없습니다. 1 레슨의 `STRATA_ENV` 단계를 하고 새 터미널에서 `--force` 로 다시 선점합니다 |
| 에이전트가 태스크를 반려한다 | 파일·제약·검증 명령 중 무엇이 빠졌는지 적혀 있습니다. 오더를 채우고 다시 맡깁니다 |

## 다음 레슨

[8. 검증](08-verify.md) — 방금 본 "통과" 를 다시 확인할 수 있는 증거 파일로 남기고, 이번에 바뀐 파일마다 그것을 맡은
명세가 있는지 확인합니다.
