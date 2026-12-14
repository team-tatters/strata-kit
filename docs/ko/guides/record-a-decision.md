---
title: 결정 기록하기
status: ready   # draft | ready — ready 만 공개된다
---

# 결정 기록하기

## 요약

이 문서는 에이전트와 일하다가 "앞으로는 이렇게 하자" 는 결정을 내린 사람을 위한 것입니다. 다 읽고 나면 결정을 기록하고,
나중에 바뀐 결정을 대체하거나 거두고, 그 기록이 제대로 남았는지 확인할 수 있습니다.

앞으로의 코드를 묶는 결정(레이어 배치, 계약, 데이터 위치, 정책, 도구 선택)은 정한 그 세션에서 `kb decision add` 로
기록합니다. 결정 하나가 파일 하나가 되고, 검토했지만 고르지 않은 대안과 참고한 배경도 함께 남습니다. 한 번 기록한
결정은 고치지 않습니다. 결정이 바뀌면 새 결정이 옛 결정을 **대체**하고, 대신할 결정 없이 거둘 때는 **철회**합니다.
결정 목록과 vault 의 결정 노트는 레코드에서 자동으로 다시 만들어지므로 손으로 고치지 않습니다.

## 준비물

- 지침이 만들어진 프로젝트([프로젝트에 도입하기](set-up-a-project.md)). 명령은 프로젝트 폴더에서 실행하거나
  `--project-dir <project>` 를 붙입니다.
- 환경 변수 `STRATA_VAULT` 가 vault 를 가리키고 있어야 합니다. 사람이 읽는 결정 노트가 vault 에 함께 만들어지기 때문입니다.
- 한 문장으로 말할 수 있는 결정, 그 이유, 그리고 검토한 대안.

이 문서의 키트 명령은 `"$STRATA_PYTHON" "$STRATA_KIT/…"` 로 적었습니다. 두 값은 Claude Code 세션이면 플러그인이 설정하고, 세션 밖에서는 `sh <plugin>/hooks/run.sh where` 가 보여 줍니다([설치](../getting-started/01-install.md)).

## 절차

에이전트와 일하다가 "이렇게 하기로 하자", "앞으로는 이렇게"라는 말이 나오면 `strata.decision` 스킬이 아래 절차를
진행합니다. 직접 기록해도 같습니다.

1. **결정을 기록합니다.** 대안은 `--alternative '대안: 진 이유'` 로 하나씩, 참고한 개념이나 자료는 `--background` 로
   남깁니다. 나중에 회고할 때 무엇을 고르지 않았는지가 고른 것만큼 중요합니다.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" decision add --slug refund-partial --topic "환불 계산" \
       --decision "부분 환불은 주문 항목 단위로 계산한다" \
       --reason "결제 대행사가 항목 단위 취소만 지원한다" \
       --alternative "금액 비율로 나누기: 반올림 차이가 정산과 어긋난다" \
       --background "결제 대행사 부분 취소 문서" \
       --tier solo
   ```

   대안을 빼면 명령이 "검토한 대안이 없음" 이라고 경고합니다. 실행하면 아래 네 가지가 생기거나 다시 만들어집니다.
   정본은 첫 줄의 레코드 하나이고, 나머지 셋은 그 레코드에서 만들어지는 사본입니다.

   | 무엇 | 위치 |
   |---|---|
   | 결정 레코드(정본) | `.strata/decisions/DEC-<날짜>-<순번>-<slug>.yaml` |
   | 결정 인덱스(생성) | `.strata/decisions.yaml` |
   | 결정 노트(생성, 사람이 읽는 사본) | `$STRATA_VAULT/projects/<p>/decisions/` |
   | 노트 목록(생성) | `$STRATA_VAULT/projects/<p>/decisions/_generated-index.md` |

   코드 저장소에 아무것도 커밋하지 않는 detached 배치([용어](../glossary.md))라면 레코드와 인덱스가 저장소 대신
   vault 의 `projects/<p>/strata/` 아래에 쓰입니다. 그 밖에 `--affects` 로 영향을 받는 코드나 영역을, `--nodes` 로
   관련된 주제 노드를 적을 수 있습니다.

2. **결정이 바뀌면 대체합니다.** 새 결정을 기록하면서 `--supersedes <옛 결정 id>` 를 붙입니다. 옛 레코드 파일은
   건드리지 않고, 목록과 노트에서 옛 결정이 `superseded` 로 표시됩니다. 대체가 제대로 걸렸는지는 `decision list` 로
   봅니다. 옛 결정 옆에 새 결정을 가리키는 화살표가 붙어 있으면 된 것입니다.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" decision add --slug refund-partial-v2 --topic "환불 계산" \
       --decision "부분 환불은 주문 항목 단위로 계산하고, 배송비는 마지막 항목에 붙인다" \
       --reason "배송비 환불 규칙이 빠져 있었다" \
       --supersedes <옛 결정 id>
   "$STRATA_PYTHON" "$STRATA_KIT/kb" decision list
   ```

   ```text
   DEC-…-01  환불 계산  [superseded → DEC-…-02]
   DEC-…-02  환불 계산
   ```

   **대체하는 결정에는 옛 결정에서 여전히 유효한 내용을 다시 적습니다.** 대체된 결정은 더 이상 현행이 아니므로, 위
   예에서 "주문 항목 단위로 계산한다" 를 새 결정에 다시 쓰지 않았다면 그 규칙은 현행 기록에서 사라집니다. 이미 기록된
   두 결정 사이에 대체 관계를 뒤늦게 넣을 때는
   `"$STRATA_PYTHON" "$STRATA_KIT/kb" decision supersede --id <새 결정> --target <옛 결정>` 을 씁니다.

3. **대체할 것 없이 거둘 때는 철회합니다.**

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" decision withdraw --id <결정 id> --reason "배송비 규칙은 다음 분기로 미룬다"
   ```

   목록에서 그 결정에 `[withdrawn]` 이 붙습니다. 다른 결정을 대체했던 결정을 철회하면 대체 관계도 함께 풀려, 대체되었던
   옛 결정이 다시 현행으로 보입니다. 결정 본문에 "대체" 나 "철회" 라고 적기만 해서는 상태가 바뀌지 않으니 반드시 명령으로
   합니다.

4. **검증 등급을 정합니다.** `--tier` 는 이 결정을 누가 확인했는지입니다.

   | 값 | 뜻 |
   |---|---|
   | `solo` | 결정한 쪽이 스스로 확인했습니다 |
   | `self_verified` | 같은 도구 안의 독립된 리뷰어가 확인했습니다 |
   | `cross_verified` | 다른 도구나 다른 계열의 모델이 리뷰어로 확인했습니다 |

   되돌리기 어렵거나 여러 곳에 영향을 주는 결정은 교차 검토를 받습니다. "교차 검토해 줘"라고 하면 `strata.review`
   스킬이 결정과 증거, 묻고 싶은 것만 담은 리뷰 패킷을 만들어 이 대화를 모르는 새 세션의 리뷰어에게 보내고, 받은 답을
   어떻게 처리했는지 남깁니다.

5. **세션 기록에 남깁니다.** 기록한 결정의 id 를 핸드오프의 결정 사항(`decisions_made`)에 적습니다. embedded
   배치(레코드를 코드 저장소의 `.strata/` 에 두는 기본값)라면 레코드는 저장소 파일이므로 커밋해야 다른 기계에서도
   정본을 읽을 수 있습니다. 커밋하지 않은 레코드가 있으면 핸드오프가 경고합니다.

## 끝났는지 확인

- `"$STRATA_PYTHON" "$STRATA_KIT/kb" decision list` 에 결정이 보이고, 대체·철회 표시가 기대한 대로입니다.
- vault 의 `projects/<p>/decisions/` 에 같은 결정의 노트가 있습니다.
- 인덱스(`.strata/decisions.yaml`)와 노트를 손으로 고친 흔적이 없습니다. 사본이 레코드와 다르면
  `"$STRATA_PYTHON" "$STRATA_KIT/kb" decision regen-index` 로 다시 만들고, 결정 내용 자체가 틀렸다면 대체나 철회로 바꿉니다.

## 다음에 읽을 것

- [카드와 기본 규칙](../concepts/cards-and-constitution.md) — "아키텍처 결정은 즉시 기록한다" 가 기본 규칙인 이유
- [기록이 놓이는 곳](../concepts/where-records-live.md) — 레코드는 저장소에, 노트는 vault 에 있는 이유
- [핸드오프와 이어 가기](handoff-and-resume.md) — 기록한 결정을 세션 기록에 잇고 세션을 닫기
