---
title: 기존 검사기 감싸기
status: ready   # draft | ready — ready 만 공개된다
---

# 기존 검사기 감싸기

## 요약

이 문서는 프로젝트에 이미 검사기가 있고, 그 결과를 strata-kit 의 등급과 기록에 묶고 싶은 사람을 위한 것입니다. 다 읽고
나면 검사기를 고치지 않고 감싸서 돌리고, 위반·깨끗함·검사 실패를 구별해 기록하고, 잘못 남은 기록을 정정할 수 있습니다.

이미 쓰고 있는 검사기(레이어 테스트, dependency-cruiser, 린트, 프로젝트의 검사 스크립트)는 바꾸지 않고
`kb enforce run` 으로 감쌉니다. 감싼 검사기는 예전처럼 돌지만, 실행할 때마다 결과가 vault 의 기록 파일
(`projects/<p>/measurements/violations.yaml`)에 한 줄씩 쌓이고, 위반이 났을 때 일을 막을지는 프로젝트가 정한 등급이
결정합니다. 깨끗한 실행도 기록되므로 "돌았는데 위반이 없었다" 와 "돌지 않았다" 를 구별할 수 있고, 이 숫자가 나중에
[등급을 올리는](promote-a-grade.md) 근거가 됩니다.

## 준비물

- 지침이 만들어진 프로젝트와 `STRATA_VAULT`. 기록은 vault 에 쓰입니다.
- 감쌀 검사기 명령. 위반이 있을 때 어떤 종료 코드를 내고 무엇을 출력하는지 알아야 합니다.
- 그 검사기가 속할 검사 묶음([용어](../glossary.md)) 이름. 보통 `layers`(레이어 의존), `naming`(이름), `rules`(그 밖의 린트 규칙),
  `boundaries`(데이터 경계), `stages`(기획·디자인 같은 단계 검사) 중 하나입니다.

이 문서의 키트 명령은 `"$STRATA_PYTHON" "$STRATA_KIT/…"` 로 적었습니다. 두 값은 Claude Code 세션이면 플러그인이 설정하고, 세션 밖에서는 `sh <plugin>/hooks/run.sh where` 가 보여 줍니다([설치](../getting-started/01-install.md)).

## 절차

1. **감싸서 돌립니다.** `--` 뒤에 원래 명령을 그대로 씁니다. `--count-regex` 를 주면 출력에서 위반 수를 읽습니다. 첫
   괄호 묶음이 수이고, 괄호가 없으면 맞은 줄 수를 셉니다.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family layers --count-regex '(\d+) violations' -- ./lint.sh
   ```

   등급이 `advisory` 라면 위반이 있어도 0 으로 끝나고, 결과가 기록됩니다. 첫 줄이 감싼 쪽이 붙인 요약(묶음, 종료 코드,
   위반 수, 기록 위치)이고, 그 아래는 원래 검사기의 출력이 그대로 나옵니다.

   ```text
   note   enforce layers — layers 위반 (exit 1, 2건) — 기록: $STRATA_VAULT/projects/shop-api/measurements/violations.yaml
   src/order/RefundController.kt -> order/infra: forbidden
   src/order/OrderView.kt -> order/infra: forbidden
   2 violations
   ```

   등급이 `block` 이거나 선언되지 않은 묶음이라면 같은 결과가 `BLOCK` 줄과 종료 코드 2 가 됩니다. `default` 라면
   `FAIL` 줄과 2 가 되고, 이유와 기한이 있는 덮어쓰기가 있을 때만 통과합니다.

2. **무엇이 위반인지 알려 줍니다.** 검사기가 실패하는 이유가 위반만은 아닙니다. 시작하지 못하거나, 설정이 틀렸거나,
   도중에 죽을 수도 있습니다. 그래서 `kb enforce run` 은 종료 코드가 `--violation-exit`(기본 `1`)에 들어 있을 때만
   위반으로 셉니다. `1-255` 처럼 범위로, `1,3` 처럼 목록으로 줄 수 있습니다. `--violation-pattern` 을 주면 출력이 그
   정규식에도 맞아야 위반입니다. 그 밖의 실패는 등급과 상관없이 "검사 실패" 로 기록되고 실패로 끝납니다. `advisory`
   라고 해서 고장 난 검사기가 통과로 숨겨지지는 않습니다.

3. **경고 모드 검사기는 패턴으로 잡습니다.** 위반을 출력하고도 0 으로 끝나는 검사기(경고 모드로 돌리는 ArchUnit 같은)는
   `--violation-exit 0` 과 `--violation-pattern` 을 함께 줍니다. 0 으로 끝났더라도 출력이 패턴에 맞으면 위반이고, 맞지
   않으면 깨끗한 실행입니다. 패턴 없이 `0` 만 주면 모든 깨끗한 실행이 위반으로 셀 것이므로 명령이 거절합니다.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family layers \
       --violation-exit 0 --violation-pattern 'WARNING:' --count-regex 'WARNING:' -- ./gradlew archCheck
   ```

4. **아무것도 검사하지 않은 실행을 걸러냅니다.** `-q` 같은 옵션으로 출력이 숨겨지면 검사기가 0 으로 끝나도 실제로는
   아무것도 평가하지 않았을 수 있습니다. 검사기가 끝날 때마다 찍는 요약 줄을 `--expect-pattern` 으로 주면, 그 줄이 없는
   실행은 깨끗함이 아니라 "판정 불가" 로 기록됩니다.

   ```text
   note   enforce layers — layers 판정 불가 — 선언이 코드와 맞지 않음 (깨끗함이 아님): 출력에 기대한 표식 'archCheck:' 이 없음 …
   ```

   판정 불가는 위반처럼 등급을 따릅니다. `advisory` 는 경고와 함께 통과하고, `default`·`block` 은 실패합니다.

5. **훅·CI·스크립트에 그대로 넣습니다.** 지금 검사기를 부르는 자리(git 훅, CI 단계, 프로젝트의 실행 스크립트)에서
   원래 명령 앞에 `"$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family <묶음> … --` 만 붙이면 됩니다. 프로필의
   `enforcement/README.md` 에 그 프로필 검사기를 감싸는 명령 예가 있습니다.

6. **잘못 남은 기록은 정정합니다.** 기록 파일은 덧붙이기만 합니다. 시험 삼아 돌린 실행처럼 잘못 남은 기록은 고치거나
   지우지 않고, 그 기록의 시각과 묶음을 가리키는 정정을 덧붙입니다. 시각은 기록 파일의 `at` 값을 그대로 씁니다.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" enforce correct --family layers --at 2026-12-07T13:49:24+00:00 \
       --as void --reason "가짜 검사기로 시험한 기록"
   ```

   `--as` 는 `violation`(이때는 `--count` 로 수를 함께), `clean`, `void` 중 하나이고 `--reason` 은 반드시 적습니다.
   기록을 읽는 쪽은 정정을 반영한 값을 봅니다.

7. **결과를 봅니다.** 감싼 검사기가 의도한 등급으로 돌고 있는지는 `"$STRATA_PYTHON" "$STRATA_KIT/kb" enforce show` 로 봅니다.
   이 프로젝트의 등급 선언과 기록 파일 위치를 보여 줍니다.

   ```text
   enforcement: layers advisory · undeclared families: block (coverage: advisory)
   ledger: $STRATA_VAULT/projects/shop-api/measurements/violations.yaml
   ```

   검사기가 실제로 돌고 있는지는 `"$STRATA_PYTHON" "$STRATA_KIT/tools/doctor.py" <project>` 로 봅니다. 마지막 검사기 실행과 그
   결과, 기록 수, 검사기가 설치되었는지를 다른 점검 항목과 함께 보여 줍니다.

   ```text
   - [enforcement] 마지막 검사기 실행 2026-12-07 — violation (layers)
       근거: projects/shop-api/measurements/violations.yaml 기록 7건, kit <hash>
   ```

## 끝났는지 확인

- 검사기를 한 번 돌린 뒤 `violations.yaml` 에 그 실행의 줄이 있습니다. 깨끗한 실행이면 `kind` 가 `clean` 입니다.
- 일부러 고장 낸 명령(없는 경로 등)을 감싸면 등급과 상관없이 "검사 실패" 로 끝납니다.
- doctor 의 enforcement 항목이 마지막 실행 날짜를 보여 줍니다.

## 다음에 읽을 것

- [검사와 등급](../concepts/grades-and-checks.md) — 왜 검사기를 바꾸지 않고 감싸는지
- [등급 올리기](promote-a-grade.md) — 다음 단계: 쌓인 숫자로 등급을 올리기
- [명령](../reference/cli.md) — `kb enforce` 의 전체 옵션
