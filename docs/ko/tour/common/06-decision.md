---
title: "6. 결정 기록하기"
sidebar: { order: 6 }
status: ready   # draft | ready — ready 만 공개된다
---

# 6. 결정 기록하기

## 이 레슨에서 할 일

5 레슨에서 쓴 명세에는 답이 없는 질문이 하나 남아 있었습니다 — "새 환불 기한은 14일인가 30일인가". 이 레슨에서는 그
질문에 대화 중에 답하고, 에이전트가 그 답을 `strata.decision` 스킬로 **[결정 기록](../../glossary.md)** 파일 하나에 남기는
것을 봅니다. 레슨을 마치면 세 가지를 알게 됩니다.

- 대화 중에 정한 것이 어떤 모양의 파일로 남고, 어디에 놓이는지
- 결정을 바꿀 때 옛 기록을 고치지 않고 새 기록으로 **대체**한다는 것
- 결정이 앞으로 지켜야 할 규칙을 낳으면, 그 규칙을 **제약**(모든 세션이 읽는 프로젝트 규칙 한 줄)으로 뽑아 지침에 싣는다는 것

## 해 보기

```text
> 14일로 하자. 문의 대부분이 8~14일 사이에 들어왔고, 30일이면 다운로드했는지 확인하기 어려워져.
```

에이전트는 "하자" 를 앞으로도 유지될 선택으로 알아듣고 `strata.decision` 으로 갑니다. 결정 한 문장, 이유, 검토했지만
고르지 않은 대안을 정리한 뒤 결정 기록 명령을 돌립니다. 명령의 칸이 그대로 기록의 칸이 됩니다. `--affects` 는 이 결정이
닿는 파일, `--nodes` 는 주제(여기서는 `refund`), `--session` 은 이 결정을 낸 세션입니다.

```sh
$ cd ~/workspace/shop-docs
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" decision add --slug refund-window-14-days \
    --topic "환불 신청 기한" \
    --decision "환불 신청 기한은 결제일부터 14일로 한다" \
    --reason "기한 문의의 대부분이 8~14일 사이에 들어왔고, 30일은 디지털 상품의 다운로드 여부를 확인하기 어려워진다" \
    --affects docs/refund.md --affects planning/refund-2026-12/prd.md --nodes refund \
    --alternative "30일: 문의는 거의 다 덮지만 다운로드 여부 확인 기간이 길어진다" \
    --alternative "7일 유지: 문의가 계속된다" \
    --session session-2026-12-07-refund-policy
```

그리고 명세의 미결 질문을 닫고, 두 번째 인수 기준(AC2)을 "기한 질문의 답이 14일이다" 로 고칩니다.

## 이렇게 보이면 된 것

명령은 기록 파일 하나를 쓰고, 그 기록에서 색인과 vault 의 읽기용 노트를 다시 만듭니다. 네 줄이 그 네 파일의 위치입니다.

```text
DEC-2026-12-07-01 기록: ~/workspace/shop-docs/.strata/decisions/DEC-2026-12-07-01-refund-window-14-days.yaml
인덱스 재생성: ~/workspace/shop-docs/.strata/decisions.yaml
DEC 노트: DEC 노트 1건 생성 → ~/workspace/vault/projects/shop-docs/decisions
DEC 노트: 정적 인덱스 생성 → ~/workspace/vault/projects/shop-docs/decisions/_generated-index.md
```

기록 파일을 열어 보면 결정 하나가 파일 하나입니다. 명령에 준 이유와 대안이 빠짐없이 들어갔는지 여기서 확인합니다.

```yaml
# Decision Record — 정본 (1 결정 = 1 파일)
decision:
  id: "DEC-2026-12-07-01"
  date: "2026-12-07"
  session: "session-2026-12-07-refund-policy"
  topic: "환불 신청 기한"
  decision: |
    환불 신청 기한은 결제일부터 14일로 한다
  reason: |
    기한 문의의 대부분이 8~14일 사이에 들어왔고, 30일은 디지털 상품의 다운로드 여부를 확인하기 어려워진다
  alternatives:
    - "30일: 문의는 거의 다 덮지만 다운로드 여부 확인 기간이 길어진다"
    - "7일 유지: 문의가 계속된다"
  verification_tier: "solo"
  affects:
    - "docs/refund.md"
    - "planning/refund-2026-12/prd.md"
  nodes:
    - "refund"
```

기록은 코드 저장소에 있으므로 커밋해야 다른 기계에서도 읽힙니다. 세션을 닫을 때 자동으로 커밋되는 것은 vault 뿐이라서,
커밋하지 않은 기록이 남아 있으면 이 검사가 알려 줍니다.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" decision check-uncommitted --project-dir .
경고: shop-docs — repo .strata/decisions* 에 미커밋 레코드/인덱스 2건. 세션 종료 채널은 vault만 커밋하므로 프로젝트 repo 커밋 전까지 다른 머신에서 정본을 읽을 수 없다 (DEC 노트 미러는 vault로 전달되지만 정본은 아님):
  ?? .strata/decisions.yaml
  ?? .strata/decisions/DEC-2026-12-07-01-refund-window-14-days.yaml
(경고 2건 — 차단 아님. 커밋: git add ~/workspace/shop-docs/.strata/decisions ~/workspace/shop-docs/.strata/decisions.yaml)
```

마지막 줄이 커밋할 경로입니다. 경고일 뿐 일을 막지는 않습니다(종료 코드 0).

에이전트는 커밋할 파일과 되돌리는 법을 보이고 확인을 받은 뒤 커밋합니다.

확인: 에이전트의 답에 결정 id 가 있고, `.strata/decisions/` 에 기록 파일이, vault 의 `decisions/` 에 같은 id 의 노트가
생겼으면 된 것입니다.

## 무슨 일이 일어났나

- **원본은 저장소의 기록 파일이고, vault 의 노트는 사본입니다.** 내용이 엇갈리면 `.strata/decisions/DEC-…yaml` 이
  기준(정본)입니다. `.strata/decisions.yaml`(색인)과 vault 의 `decisions/DEC-2026-12-07-01.md`(읽기용 노트)는 명령이 그
  원본에서 다시 만든 [생성 뷰](../../glossary.md)라서 손으로 고치지 않습니다 — 고쳐도 다음 생성 때 덮어써집니다.
- **대안과 이유를 남기는 까닭.** 몇 달 뒤 "왜 30일이 아니었지?" 를 물을 때 대화는 남아 있지 않습니다. 고르지 않은 것과
  진 이유가 레코드에 있어야 그때 다시 따질 수 있습니다.
- **결정은 대체만 됩니다.** 기한을 다시 바꾸게 되면 기록을 고치지 않고, 옛 기록을 `--supersedes` 로 가리키는 새 기록을
  씁니다. 아래는 같은 프로젝트의 복사본에서 실제로 돌려 본 결과입니다(투어의 다음 레슨은 14일 그대로 갑니다). 눈여겨볼
  곳은 `decision list` 의 첫 줄입니다 — 옛 결정 옆에 무엇으로 대체됐는지가 붙습니다.

  따라 해 본다면 주의할 것이 있습니다. 복사본도 프로젝트 이름이 `shop-docs` 라서, 새 결정의 노트가 여러분의 vault
  `projects/shop-docs/decisions/` 에 그대로 생깁니다. 다 본 뒤에는 원래 저장소로 돌아가 `decision regen-index` 로 vault 의
  노트를 원래 기록에 맞게 다시 만듭니다(복사본에서 생긴 노트는 지워집니다).

  ```sh
  $ cp -R ~/workspace/shop-docs /tmp/shop-docs-copy && cd /tmp/shop-docs-copy
  $ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" decision add --slug refund-window-30-days --topic "환불 신청 기한" \
      --decision "환불 신청 기한은 결제일부터 30일로 한다" --reason "14일 뒤에도 기한 문의가 줄지 않았다" \
      --affects docs/refund.md --nodes refund --supersedes DEC-2026-12-07-01 \
      --date 2027-01-15   # 한 달 뒤를 흉내 내려고 날짜를 줬습니다. 보통은 빼면 오늘입니다
  ⚠ 검토한 대안이 없음 — 있었다면 --alternative '대안: 진 이유' 로 남기세요 (<DEC-id>)
  DEC-2027-01-15-01 기록: …
  $ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" decision list --project-dir .
  DEC-2026-12-07-01  환불 신청 기한  [superseded → DEC-2027-01-15-01]
  DEC-2027-01-15-01  환불 신청 기한
  $ cd ~/workspace/shop-docs   # 원래 저장소로 돌아와 vault 의 노트를 되돌립니다
  $ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" decision regen-index
  인덱스 재생성 완료: 1건 → ~/workspace/shop-docs/.strata/decisions.yaml
  DEC 노트: DEC 노트 1건 생성 → ~/workspace/vault/projects/shop-docs/decisions
  DEC 노트: 정적 인덱스 생성 → ~/workspace/vault/projects/shop-docs/decisions/_generated-index.md
  ```

  옛 기록 파일은 한 글자도 바뀌지 않습니다. "대체됨" 표시는 색인과 노트가 새 기록을 보고 거꾸로 붙인 것입니다. 그래서
  이력이 사라지지 않고, 이미 대체된 규칙을 현행처럼 인용하는 실수도 색인에서 드러납니다. 새 결정 없이 거두기만 하려면
  `decision withdraw` 를 씁니다.
- **결정이 규칙을 낳으면 제약으로 뽑습니다.** "기한은 14일" 은 앞으로 안내 문서가 지켜야 할 규칙이기도 합니다. 결정 기록
  안에만 있으면 다음 작업자는 그 규칙을 보지 못합니다. 그래서 에이전트는 같은 세션에서 프로젝트 제약 목록
  (`.strata/constraint-registry.yaml`)에 규칙 한 줄을 더하고, 출처로 결정 id 를, 지켰는지 확인하는 방법으로 검사 명령을
  적습니다(그 검사는 7 레슨에서 만듭니다).

  ```yaml
  constraints:
    - id: "CON-shop-docs-001"
      source_adr: "DEC-2026-12-07-01"
      severity: "blocking"
      scope: "docs"
      rule: "안내 문서의 환불 기한은 결정 레코드가 정한 일수(지금 14일)와 같다. 일수를 바꾸려면 결정을 먼저 대체한다"
      verification: "python3 tests/check_refund_doc.py 가 exit 0"
      status: "active"
  ```

  지침을 다시 만들면(`wizard.py generate . --apply`, 3 레슨의 마법사) `AGENTS.md` 에 이 제약이 실립니다. 이제 이
  프로젝트에서 여는 모든 세션이 시작할 때 이 규칙을 읽습니다.

  ```text
  ## 프로젝트 제약

  `.strata/constraint-registry.yaml` 요약 (1건 active). 범위·근거는 파일에서 읽는다.
  - **CON-shop-docs-001** (blocking) 안내 문서의 환불 기한은 결정 레코드가 정한 일수(지금 14일)와 같다. 일수를 바꾸려면 결정을 먼저 대체한다
  ```

## 막히면

| 보이는 것 | 할 일 |
|---|---|
| `⚠ 검토한 대안이 없음` | 경고입니다. 검토한 대안이 있었다면 `--alternative '대안: 진 이유'` 로 남깁니다 |
| `미커밋 레코드/인덱스 N건` | 기록과 색인을 코드 저장소에 커밋합니다. vault 동기화는 코드 저장소를 커밋하지 않습니다 |
| 에이전트가 결정을 대화에만 두고 넘어간다 | "방금 정한 거 결정으로 남겨" 라고 말합니다. 세션은 갑자기 끝나기 때문에 결정은 그 자리에서 기록합니다 |
| 이게 결정인지 모르겠다 | 나중에 되돌리기 어렵거나 다른 일을 묶는 선택이면 결정입니다. 함수 이름 같은 지역적 구현 선택은 기록하지 않습니다 |

## 다음 레슨

[7. 태스크와 구현](07-task-and-build.md) — 결정까지 반영된 명세를 실제 일로 나누고, 하나씩 증거와 함께 끝냅니다. 방금
만든 제약이 그 일에 어떻게 따라 들어가는지도 봅니다.
