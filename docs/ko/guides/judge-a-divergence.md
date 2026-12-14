---
title: 기획과 구현의 어긋남 판정
status: ready   # draft | ready — ready 만 공개된다
---

# 기획과 구현의 어긋남 판정

## 요약

이 문서는 기획 문서와 코드가 서로 다른 말을 할 때 어느 쪽을 믿을지 정해야 하는 사람을 위한 것입니다. 다 읽고 나면 판정
요청을 쌓고, 넷 중 하나로 판정하고, 판정에 따라 다음 일을 열 수 있습니다.

기획 문서와 코드가 다를 때, 어느 쪽이 틀렸는지는 사람이 정합니다. 에이전트는 증거를 모아 판정 요청을 쌓아 두기만
합니다. 요청은 프로젝트마다 파일 하나(`$STRATA_VAULT/projects/<p>/_meta/divergence-inbox.yaml`)에 모이고, 사람은 네
가지 판정 중 하나를 고릅니다. 판정을 기록하면 그 기획의 검토 날짜가 오늘로 바뀌므로, 이미 판정한 변경 때문에 다시
대조하라는 요청이 또 나오지는 않습니다.

## 준비물

- 어긋난 기획 문서(`type: planning`)의 vault 안 경로. 예: `projects/shop-api/planning/refund/partial-refund.md`.
- 어긋남을 보여 주는 증거: 코드 위치, 테스트 결과, 화면.
- 판정할 사람. 기획 누락이라면 기획 문서 머리말의 `owner`, 없으면 여러분입니다.

이 문서의 키트 명령은 `"$STRATA_PYTHON" "$STRATA_KIT/…"` 로 적었습니다. 두 값은 Claude Code 세션이면 플러그인이 설정하고, 세션 밖에서는 `sh <plugin>/hooks/run.sh where` 가 보여 줍니다([설치](../getting-started/01-install.md)).

## 절차

1. **요청을 쌓습니다.** 명세를 쓰다가([기능 명세 쓰기](write-a-spec.md)의 구현 검토) 차이를 찾으면 에이전트가 요청을
   남깁니다. 직접 남길 수도 있습니다.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" divergence add --project shop-api \
       --planning projects/shop-api/planning/refund/partial-refund.md \
       --diff "배송비를 환불하지 않는다" \
       --evidence "RefundCalculationService 에 배송비 처리가 없다"
   ```

   ```text
   추가: DV-1
   ```

   출력의 `DV-1` 이 이 요청의 번호이고, 판정할 때 이 번호를 씁니다. 그 코드가 지금 하는 일을 적은 명세(as-built 명세,
   [용어](../glossary.md)의 "구현을 기록한 명세")가 있으면 `--spec <경로>` 를 더합니다.

   요청은 세션 종료의 커버리지 검사에서도 생깁니다. 이미 구현된 기획이 맡은 코드가 바뀌면 검사가 "다시 대조할 것"
   행을 내고, `kb coverage-gate --divergence-inbox` 로 돌리면 그 행이 같은 파일에 판정 요청으로 쌓입니다.

2. **대기 중인 요청을 봅니다.**

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" divergence list --project shop-api
   ```

   ```text
   DV-1 [pending] projects/shop-api/planning/refund/partial-refund.md ↔ -: 배송비를 환불하지 않는다
   대기 1 · 전체 1 — $STRATA_VAULT/projects/shop-api/_meta/divergence-inbox.yaml
   ```

   한 줄이 요청 하나입니다. `↔` 왼쪽은 기획 문서, 오른쪽은 연결된 명세이며 `-` 는 명세를 붙이지 않았다는 뜻입니다.
   마지막 줄의 대기 수가 아직 판정하지 않은 요청의 수입니다. `--all` 은 판정이 끝난 요청까지 보여 주고, `"$STRATA_PYTHON" "$STRATA_KIT/kb" divergence count --project shop-api` 는 대기
   수만 냅니다.

3. **판정합니다.** 넷 중 하나를 고르고 판정한 사람을 적습니다.

   | 판정 | 뜻 | 다음에 할 일 |
   |---|---|---|
   | `consistent` 정합 | 파일은 바뀌었지만 기획이 말하는 동작은 그대로다 | 없음. 검토 날짜만 바뀝니다 |
   | `doc_stale` 문서가 낡음 | 코드가 맞다 | 기획 문서나 as-built 명세를 코드에 맞춥니다(`strata.kb-update`, `strata.spec`) |
   | `plan_gap` 기획 누락 | 기획이 이 경우를 빠뜨렸다 | 기획 소유자에게 보완을 요청하고, 답을 받으면 `strata.spec` 으로 기획을 고칩니다 |
   | `impl_defect` 구현 결함 | 코드가 틀렸다 | 구현을 기획에 맞추는 버그 태스크를 엽니다(`strata.order`) |

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" divergence judge --project shop-api DV-1 \
       --as impl_defect --by alice --note "배송비 환불 버그 태스크로"
   ```

   ```text
   DV-1 판정: 구현 결함 (alice, 2026-12-07) — 다음: 구현을 기획에 맞추는 버그 태스크를 연다 — strata.order
   ```

   출력 끝의 "다음" 이 위 표의 마지막 칸과 같습니다. 판정만으로 일이 끝나지 않으니 여기 적힌 일을 이어서 엽니다.

4. **기획 문서의 구현 상태를 고칩니다.** 판정은 기획 문서의 `implementation.reviewed` 만 오늘 날짜로 바꿉니다.
   `implementation.status`(구현됨·일부 구현·기획과 다름 등)는 판정에 맞춰 에이전트가 `strata.spec` 의 구현 검토
   단계에서 고칩니다. 위 예라면 구현 결함이 고쳐질 때까지 `diverged` 가 맞습니다.

### 판정이 재대조 요청을 푸는 방식

판정 하나로 같은 질문이 반복되지 않는 까닭은 검토 날짜에 있습니다.

- 커버리지 검사는 구현됨(`implementation.status: implemented`)으로 적힌 기획에 대해, 그 명세가 맡은 코드가 검사
  기간(기본은 세션을 시작한 날부터) 안에 바뀌면 "구현됨인데 코드가 바뀜 — 재대조" 행을 냅니다.
- 다만 검토 날짜(`implementation.reviewed`)가 그 기간의 시작일과 같거나 뒤인 기획은 이미 이 변경들과 대조한 것으로
  보고 뺍니다. 판정이 이 날짜를 오늘로 옮기므로, 다음 세션에서는 그 뒤에 생긴 새 변경만 다시 묻습니다.
- 재대조 행은 프로젝트의 `coverage` 등급을 따릅니다. 그 등급이 `default` 나 `block` 이면 판정하지 않은 재대조가 세션
  종료를 막습니다.
- 판정은 요청 파일에 그대로 남습니다. 검사가 같은 파일에 새 요청을 더할 때도 사람이 적은 판정은 지우지 않습니다.

## 끝났는지 확인

- `kb divergence count --project <p>` 가 0 이거나, 남은 요청마다 판정할 사람이 정해져 있습니다.
- 판정한 기획 문서의 `implementation.reviewed` 가 판정한 날이고, `implementation.status` 가 판정과 맞습니다.
- 구현 결함이면 버그 태스크가, 기획 누락이면 소유자에게 보낸 요청이, 문서가 낡음이면 고친 문서가 있습니다.

## 다음에 읽을 것

- [명세와 수렴](../concepts/specs-and-convergence.md) — 기획·바라는 명세·as-built 명세가 같아지는 과정
- [기능 명세 쓰기](write-a-spec.md) — 어긋남을 처음 찾게 되는 구현 검토 단계
- [등급 올리기](promote-a-grade.md) — 판정하지 못한 요청이 세션 종료를 막게 할지 정하기
