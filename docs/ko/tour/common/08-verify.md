---
title: "8. 검증"
sidebar: { order: 8 }
status: ready   # draft | ready — ready 만 공개된다
---

# 8. 검증

## 이 레슨에서 할 일

7 레슨에서 검사가 `exit=0` 으로 통과했습니다. 그렇다고 바로 "다 됐다" 고 말하지는 않습니다. 이 레슨에서는 "다 됐어?" 라는
물음에 `strata.verify` 스킬이 증거로 답하는 과정을 봅니다. 확인하는 것은 두 가지입니다.

- **증거가 아직 유효한가.** 검사 결과를 **증거 파일**로 남기고, 그 뒤로 파일이 바뀌지 않았는지 비교합니다.
- **바뀐 파일마다 맡은 명세가 있는가.** **커버리지 게이트**(바뀐 파일과 그 파일을 맡은 명세를 맞춰 보는 검사)를 돌립니다.
  맡은 명세가 없는 파일이 하나 나오고, 명세를 써서 채웁니다.

레슨을 마치면 에이전트의 "완료" 보고가 어떤 증거로 이루어지는지 읽을 수 있습니다.

## 해 보기

```text
> 다 됐어?
```

에이전트는 "다 됐다" 고 답하기 전에 `strata.verify` 로 갑니다. 먼저 7 레슨의 검사를 **기록기**(`verify_evidence.py record`)로
다시 돌립니다. 기록기는 명령을 그대로 실행하고, 종료 코드와 출력 끝부분, 그리고 손댄 파일들의 내용 해시(파일 내용에서 계산한
지문)를 `.strata/local/verify/<세션>.yaml` 에 남깁니다. 이어서 `check` 로 그 증거가 지금 파일과 맞는지 봅니다.

```sh
$ cd ~/workspace/shop-docs
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/verify_evidence.py" record \
    --files docs/refund.md tests/check_refund_doc.py -- python3 tests/check_refund_doc.py
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/verify_evidence.py" check
```

다음으로 바뀐 파일마다 맡은 명세가 있는지 봅니다. 게이트는 vault 의 검색 색인을 읽으므로 색인을 먼저 다시 만듭니다.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" build-index --project shop-docs
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" coverage-gate --project-dir .
```

## 이렇게 보이면 된 것

### 증거

`record` 의 출력입니다. 첫 줄이 증거 파일의 위치와 종료 코드이고, 그 아래는 검사의 출력 그대로입니다.

```text
evidence: ~/workspace/shop-docs/.strata/local/verify/session-2026-12-07-refund-policy.yaml (exit 0)
ok   AC1 질문 제목 다섯 개 이상
…
5/5 통과
```

`check` 의 출력은 한 줄입니다.

```text
passed · fresh · 2026-12-07T13:46:53+00:00 · python3 tests/check_refund_doc.py
```

`passed · fresh` 는 검사가 통과했고, 기록한 뒤로 그 파일들이 바뀌지 않았다는 뜻입니다. 시험 삼아 `docs/refund.md` 끝에 한 줄을
덧붙이고 다시 `check` 하면 증거가 낡았다고 나옵니다(종료 코드 1).

```text
passed · stale: docs/refund.md · 2026-12-07T13:46:53+00:00 · python3 tests/check_refund_doc.py
```

`stale` 뒤에 어느 파일이 바뀌었는지 찍힙니다. 덧붙인 줄을 지우면 내용 해시가 기록과 같아져 다시 `fresh` 가 됩니다. 파일을
정말로 바꿨다면 `record` 로 검사를 다시 돌립니다. 증거가 낡았는지는 커밋이 아니라 내용으로 판정합니다 — 커밋만 했다고
낡지 않고, 내용이 바뀌면 낡습니다.

### 커버리지 게이트 — 처음

색인 빌드의 끝부분입니다. 에러가 0 이면 됩니다.

```text
  검증: 경고 0 / 에러 0
```

```text
커버리지 게이트 — shop-docs (since 2026-12-07)
  명세 없는 변경 코드 1 · 후보 0 · 새 명세 필요 1
  새 명세 필요 — tests/check_refund_doc.py 1
  변경 파일 21 · 소유 명세 0 · 미소유 소스 1 · 유도 노드 0
  WARN[advisory]: 미소유 표면 1건 (소유 명세 없음): tests/check_refund_doc.py — 명세 생성 또는 covers 확장
```

게이트의 첫 결과입니다. 볼 곳은 `새 명세 필요` 줄입니다. 오늘 바뀐 소스 가운데 `tests/check_refund_doc.py` 를 맡은 명세가
없습니다. 5 레슨의 차이 목록에 적어 둔 "맡은 명세 없음" 이 여기서 드러난 것입니다. `WARN[advisory]` 는 알리기만 하고 일을
막지는 않는 등급입니다([검사와 등급](../../concepts/grades-and-checks.md)).

### 소유 명세 쓰기

에이전트는 `strata.kb-update` 스킬로 **[구현을 기록한 명세](../../glossary.md)**(지금 만들어진 모양을 적은 지식 문서)를
vault 에 씁니다. 머리말의 `covers` 칸이 이 명세가 맡는 경로입니다. 여기에 `tests/` 가 들어가야 게이트가 위 파일의 주인을
찾습니다.

```yaml
---
title: "환불 안내 문서"
type: specification
project: shop-docs
status: active
nodes: ["refund"]
created: 2026-12-07
sources:
  - "planning/refund-2026-12/spec.md (바라는 명세)"
  - "[[DEC-2026-12-07-01]]"
  - "오더 2026.12.07-01 (tasks/2026.12.07/01-refund-faq/)"
covers:
  paths: ["docs/", "tests/"]
---
```

파일 위치는 `projects/shop-docs/knowledge-base/domain/refund-guide.md` 이고, 본문에는 질문마다의 답과 근거(결정·PRD 규칙)를
표로 적습니다. 기획 쪽에서도 `prd.md`·`spec.md` 의 `implementation` 블록을 `status: implemented`,
`spec: knowledge-base/domain/refund-guide.md` 로 고쳐, 기획이 이 명세로 구현되었다고 적습니다. 그런 다음 색인을 다시 만들고
게이트를 다시 돌립니다. 이번에는 `명세 없는 변경 코드 0` 이 나와야 합니다.

```text
커버리지 게이트 — shop-docs (since 2026-12-07)
  명세 없는 변경 코드 0 · 후보 0
  변경 파일 21 · 소유 명세 1 · 미소유 소스 0 · 유도 노드 1
  소유: [[refund-guide]] refund — 갱신됨 (updated 2026-12-07)
  WARN[advisory]: nodes 누락: refund — 세션 frontmatter nodes 에 추가
```

남은 경고는 "이 세션의 핸드오프에 주제 노드 `refund` 를 적으라" 는 뜻이고, 9 레슨에서 핸드오프가 채웁니다. 파일 하나하나의
주인이 누구인지 직접 물어볼 수도 있습니다. 두 파일 모두 방금 쓴 명세가 맡고 있다고 나옵니다.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" coverage resolve docs/refund.md tests/check_refund_doc.py
docs/refund.md
  refund                               projects/shop-docs/knowledge-base/domain/refund-guide.md  [paths:docs/]  updated=2026-12-07
tests/check_refund_doc.py
  refund                               projects/shop-docs/knowledge-base/domain/refund-guide.md  [paths:tests/]  updated=2026-12-07
```

### 에이전트의 답

에이전트는 확인한 항목마다 근거가 된 명령과 결과를 표로 보이고, 진행 가능한지(go) 판정으로 답을 끝냅니다.

```text
| 항목 | 증거 | 상태 |
| AC1–AC5 | verify_evidence check: passed · fresh · python3 tests/check_refund_doc.py | 검증됨 |
| 바뀐 파일의 소유 명세 | coverage-gate: 명세 없는 변경 코드 0 | 검증됨 |
| 결정 레코드 커밋 | decision check-uncommitted: 미커밋 없음 | 검증됨 |
진행 가능(go). 남은 것: 기획 묶음의 새 컨텍스트 검사 — 핸드오프에 진행 중으로 남깁니다.
```

확인: `check` 가 `passed · fresh` 이고, 게이트가 "명세 없는 변경 코드 0" 이고, 에이전트의 답이 근거 표와 진행 가능 여부로
끝나면 된 것입니다.

## 무슨 일이 일어났나

- **증거는 돌리는 순간에 남기고, 주장하는 순간에 비교합니다.** "아까 통과했다" 는 그 뒤에 파일이 바뀌었으면 거짓이 됩니다.
  `check` 가 그 사이의 변화를 내용 해시로 잡아냅니다. 증거 파일은 [컴팩션](../../glossary.md)(앱이 긴 대화를 줄이는 것)
  뒤의 같은 세션도, 다음 세션도 읽습니다.
- **증거는 커밋된 시험이어야 합니다.** 한 번 돌리고 버리는 명령은 수동 확인일 뿐입니다. 그래서 7 레슨에서 검사 스크립트를
  태스크로 만들어 저장소에 넣었습니다. 일회성 확인밖에 없는 항목은 "검증 안 됨" 이고, 판정은 진행 불가입니다.
- **바뀐 코드에는 그것을 맡은 문서가 하나 있어야 합니다.** 이것은 must 카드(이 프로젝트가 반드시 지키는 규칙)
  `rec.kb.covers-owner` 가 정한 것입니다. 명세가 `covers` 로 경로를 맡아야, 나중에 그 경로가 바뀔 때 게이트가 "이 명세를
  고쳐야 한다" 고 알려 줄 수 있습니다. 맡은 명세가 없으면 바뀐 코드는 아무도 모르게 문서와 멀어집니다.
- **기획, 명세, 코드가 하나로 이어졌습니다.** PRD 의 `implementation.spec` 이 명세를, 명세의 `covers` 가 파일을
  가리킵니다. 그래서 바뀐 파일에서 출발해 이 고리를 거슬러 기획까지 찾아갈 수 있습니다.
- 묻고 싶은 것이 태스크 하나가 아니라 "이 프로젝트에서 strata 가 제대로 돌고 있나" 라면
  `"$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/doctor.py" .` 을 씁니다. 막는 것, 사유가 필요한 것, 참고로 나눠 보여 주는 읽기 전용 점검입니다.

## 막히면

| 보이는 것 | 할 일 |
|---|---|
| `stale: <파일>` | 그 파일이 기록 뒤에 바뀌었습니다. `record` 로 검사를 다시 돌립니다 |
| `failed` 또는 증거 없음 (exit 2) | 실패한 항목이 있으면 진행할 수 없습니다. 고치고 `record` 로 다시 돌립니다 |
| `covers.paths 파일 단위 금지: '…'` | `covers.paths` 에는 파일이 아니라 폴더를 적습니다(`tests/`). 파일 하나만 맡기려면 그 파일이 든 폴더를 적거나 `symbols` 를 씁니다 |
| 색인 빌드의 `W …: type 'planning' 에 '…' 필드 필수` 나 `E …: status '…' 는 허용 집합 밖` | 기획 문서 머리말에 필요한 칸이 빠졌거나 상태 값이 틀렸습니다. 기획 문서의 상태는 `requested`·`planned`·`in-progress`·`on-hold`·`realized`·`archived` 중 하나입니다 |
| `명세 없는 변경 코드 N` 이 0 이 안 된다 | 그 경로를 맡을 명세를 쓰거나(`strata.kb-update`), 기존 명세의 `covers` 를 넓힙니다 |

## 다음 레슨

[9. 핸드오프](09-handoff.md) — 검증까지 끝났으니, 오늘 한 일과 남은 일을 다음 세션이 읽을 기록으로 남기고 세션을 닫습니다.
