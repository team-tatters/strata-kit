---
title: 기능 명세 쓰기
status: ready   # draft | ready — ready 만 공개된다
---

# 기능 명세 쓰기

## 요약

이 문서는 만들 기능이 하나 정해졌고, 그것을 에이전트가 구현할 수 있는 명세로 옮기려는 사람을 위한 것입니다. 다 읽고
나면 기획 원천을 정리하고, 증거가 붙은 인수 기준을 쓰고, 구현이 끝난 뒤 코드를 소유하는 명세까지 남길 수 있습니다.
세 문서가 왜 따로 있는지는 [명세와 수렴](../concepts/specs-and-convergence.md)에 있습니다.

기능 하나는 문서 세 개를 거칩니다. 바깥에서 온 기획 원천을 정리한 **기획 문서**, 그 기획 문서 안에 쓰는 **바라는
명세**(목표, 범위, 증거가 붙은 인수 기준, 제약, 열린 질문, 지금과의 차이 목록), 그리고 구현이 끝난 뒤 지금 동작을
설명하는 **구현을 기록한 명세**(as-built 명세)입니다. 기획 문서의 `implementation` 블록이 as-built 명세를 가리키고,
as-built 명세는 `covers` 로 자신이 설명하는 코드를 소유합니다. 이 연결 덕분에 코드가 바뀌면 검사가 어느 명세와 기획을
다시 봐야 하는지 찾아냅니다.

## 준비물

- 기획 원천: 회의 메모, 티켓, 기획 도구에서 내보낸 문서, 아이디어 노트 중 무엇이든.
- vault 안의 프로젝트 자리(`$STRATA_VAULT/projects/<p>/`)와 그 프로젝트의 주제 노드([용어](../glossary.md)) 목록
  (`_meta/toc.yaml`).
- 이 기능이 건드리는 영역의 as-built 문서가 있다면 그 위치. 없으면 마지막 단계에서 새로 씁니다.

이 문서의 키트 명령은 `"$STRATA_PYTHON" "$STRATA_KIT/…"` 로 적었습니다. 두 값은 Claude Code 세션이면 플러그인이 설정하고, 세션 밖에서는 `sh <plugin>/hooks/run.sh where` 가 보여 줍니다([설치](../getting-started/01-install.md)).

## 절차

1. **원천이 날것이면 기획 묶음으로 정리합니다.** 에이전트에게 "이걸 기획 문서로 정리해 줘"라고 하면 `strata.planning`
   스킬이 맡습니다. 결과는 `planning/<묶음>/` 폴더 하나입니다.

   | 자리 | 담는 것 |
   |---|---|
   | `source/` | 원천 원문. 고치지 않습니다 |
   | `audit/facts.md` | 원천을 사실 한 줄씩 나눈 목록 |
   | `audit/coverage.md` | 사실마다 간 곳(정리본의 몇 번째 규칙, 결함, 코드, 배경, 중복, 범위 밖 등) |
   | 묶음 바로 아래 `*.md` | 정리본(PRD, 기술 명세). 에이전트가 읽는 것은 이것뿐입니다 |

   정리본에는 테이블·클래스·API 경로 같은 코드 표현을 쓰지 않습니다. 그런 사실은 대조표에서 `코드` 로 보냅니다. 다
   쓰면 검사를 돌려, 간 곳이 없는 사실이나 두 번 센 사실이 없는지 봅니다.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" planning check "$STRATA_VAULT/projects/shop-api/planning/refund-v2"
   ```

   ```text
   refund-v2: 사실 2행 · 대조표 2행
     묶음 전체에서 답하지 않은 축: 동일성, 소멸, 충돌 (참고)
     문제 없음
   ```

   마지막 줄 "문제 없음" 이면 통과입니다. 가운데 줄의 축은 규칙이 답해야 할 다섯 질문(동일성, 시간, 파생, 소멸, 충돌)
   가운데 묶음 전체에서 아무 사실도 답하지 않은 것으로, 참고로만 알려 주고 검사를 실패시키지는 않습니다.

   `"$STRATA_PYTHON" "$STRATA_KIT/kb" planning impact <묶음>` 은 같은 주제 노드에 걸린 명세·코드·결정·다른 기획을
   `audit/impact.md` 에 적어, 이 기획이 이미 있는 일과 부딪치는지 보여 줍니다. 원천이 이미 정리된 기획 문서 한 장이면
   이 단계를 건너뜁니다.

2. **바라는 명세를 씁니다.** "인수 기준을 써 줘"라고 하면 `strata.spec` 스킬이 기획 문서와 관련 as-built 문서를 읽고
   기획 문서에 다음을 적습니다.

   - 목표와 범위(포함하는 것과 빼는 것)
   - 인수 기준. 기준마다 무엇이 그것을 증명하는지(테스트 이름, 명령 출력, 화면)를 함께 적습니다. 증거를 말할 수 없는
     기준은 아직 기준이 아닙니다.
   - 카드와 제약 레지스트리에서 온 제약
   - 열린 질문과 각각에 답할 사람

3. **지금과의 차이를 적습니다.** 바라는 것과 지금 동작이 다른 점을 한 줄씩 씁니다. 차이가 없어도 "없음" 이라고 목록을
   둡니다. 새 아키텍처 결정이 있어야 정할 수 있는 기준은 여기서 정하지 않고 표시해 두었다가
   [결정 기록하기](record-a-decision.md)로 넘깁니다.

4. **구현 검토 블록을 채웁니다.** 이번 세션에 쓰거나 고친 기획 문서마다 머리말의 `implementation` 을 채웁니다.

   ```yaml
   implementation:
     status: partial              # implemented · partial · diverged · not-implemented · superseded
     reviewed: 2026-12-07         # 검토한 날
     spec: "[[kb-shop-api-refund]]"   # 이 기능의 코드를 소유하는 as-built 명세
   ```

   `status` 를 `unreviewed` 로 남기지 않습니다. 코드를 소유하는 명세가 아직 없으면 `spec` 을 조용히 비워 두지 말고 차이
   목록에 "이 코드를 소유하는 명세가 없다" 고 한 줄 적습니다. 커버리지 검사는 바뀐 코드에서 `spec` 을 거꾸로 따라가
   기획을 찾으므로, `spec` 이 없는 기획은 검사에 보이지 않습니다. 본문 끝의 `## 구현 검토` 표에는 항목마다 기획이 말한
   것, 구현이 하는 것, 차이(없음·다름·미구현), 근거를 적습니다.

5. **구현합니다.** 바라는 명세가 승인되면 `strata.order` 가 태스크로 나누고, `strata.build-task` 가 태스크 하나씩
   구현합니다. 인수 기준에 적은 증거가 그대로 완료의 증거가 됩니다.

6. **as-built 명세를 씁니다.** 구현이 끝나면 지금 동작을 지식 문서에 적습니다. 미래의 요구를 구현된 것처럼 쓰지
   않습니다. 이 문서는 `knowledge-base/` 아래의 `type: specification` 문서이고, `covers` 로 자신이 정본인 코드 표면을
   선언합니다.

   ```yaml
   ---
   title: "부분 환불"
   id: kb-shop-api-refund
   type: specification
   project: shop-api
   status: active
   nodes: ["orders.refund"]
   sources: ["[[session-2026-12-07-refund-partial]]"]
   covers:
     paths: ["src/main/kotlin/com/example/order/refund/"]
     symbols: ["RefundCalculationService"]
     endpoints: ["POST /v1/orders/{id}/refunds"]
     tables: ["refund_items"]
   created: 2026-12-07
   ---
   ```

   `covers` 의 네 키는 경로 접두, 클래스·함수 이름, `METHOD 경로` 접두, 테이블 이름입니다. 파일 하나하나가 아니라
   패키지·모듈처럼 옮겨도 안정적인 단위를 적고, 한 표면은 문서 하나만 소유합니다. 단순히 언급만 하는 문서는 `covers`
   대신 `related` 를 씁니다. 나중에 이 코드가 바뀌면 `strata.kb-update` 가 이 문서를 제자리에서 고치거나, 형상이 바뀌지
   않았다면 세션 기록에 `doc_change: none` 과 이유를 남깁니다.

## 끝났는지 확인

- 바라는 명세의 인수 기준마다 증거가 적혀 있고, 차이 목록과 열린 질문(답할 사람 포함)이 있습니다.
- 기획 문서의 `implementation.status` 가 `unreviewed` 가 아니고, `spec` 이 as-built 명세를 가리키거나 차이 목록에 소유
  명세가 없다는 줄이 있습니다.
- 기획 묶음을 썼다면 `kb planning check` 가 "문제 없음" 을 냅니다.
- 세션을 닫을 때 커버리지 검사(`kb coverage-gate`, 핸드오프가 함께 돌립니다)의 요약 줄이 "명세 없는 변경 코드 0" 입니다.

## 다음에 읽을 것

- [명세와 수렴](../concepts/specs-and-convergence.md) — 세 문서가 왜 따로 있고 어떻게 같아지는지
- [기획과 구현의 어긋남 판정](judge-a-divergence.md) — 구현 검토에서 차이가 나왔을 때
- [문서 형식](../reference/document-format.md) — 머리말 필드 전체
