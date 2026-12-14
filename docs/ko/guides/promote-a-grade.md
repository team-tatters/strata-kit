---
title: 등급 올리기
status: ready   # draft | ready — ready 만 공개된다
---

# 등급 올리기

## 요약

이 문서는 한동안 알리기만 하던 검사를 이제 실제로 일을 멈추게 하고 싶은 사람을 위한 것입니다. 다 읽고 나면 기존 빈틈을
기준선으로 빼 두고, 실행 기록을 근거로 등급을 한 단계 올리고, 당장 고칠 수 없는 위반을 기한과 함께 넘길 수 있습니다.
등급과 검사 묶음이 무엇인지는 [검사와 등급](../concepts/grades-and-checks.md)에 있습니다.

검사 묶음의 등급은 `advisory`(기록만) → `default`(이유와 기한이 있는 덮어쓰기가 없으면 실패) → `block`(항상 실패)
순서로 한 단계씩 올립니다. 올리기 전에 두 가지를 갖춥니다. 도입 전부터 있던 빈틈은 **기준선**으로 저장해 등급 밖에
두고, 올릴지는 `kb enforce run` 이 vault 에 쌓은 **실행 기록의 숫자**를 보고 정합니다. 올린 뒤에 당장 고칠 수 없는
위반은 **덮어쓰기**에 이유와 기한을 적어 넘깁니다. 기한이 지난 덮어쓰기는 효력이 없습니다.

## 준비물

- [기존 검사기 감싸기](wrap-an-existing-checker.md)대로 `kb enforce run` 으로 감싸 한동안 돌려 온 검사 묶음.
- 지침이 만들어진 프로젝트. 등급은 프로젝트의 배치 매니페스트(`profile.yaml`)에 적힙니다. 지침을 코드 저장소에 두는
  embedded 배치면 저장소의 `.strata/profile.yaml`, vault 에 두는 detached 배치면 vault 의
  `projects/<p>/strata/profile.yaml` 입니다([용어](../glossary.md)).

이 문서의 키트 명령은 `"$STRATA_PYTHON" "$STRATA_KIT/…"` 로 적었습니다. 두 값은 Claude Code 세션이면 플러그인이 설정하고, 세션 밖에서는 `sh <plugin>/hooks/run.sh where` 가 보여 줍니다([설치](../getting-started/01-install.md)).

## 절차

1. **기준선을 저장합니다.** 기준선은 "도입한 날 이미 있던 빈틈" 목록입니다. 그 안의 항목은 등급을 받지 않고 따로
   셉니다. 검사마다 자기 기준선이 있습니다.

   | 검사 | 저장하는 명령 | 저장되는 곳 |
   |---|---|---|
   | 커버리지(소유 명세 없는 소스) | `"$STRATA_PYTHON" "$STRATA_KIT/kb" coverage-gate --project-dir <project> --write-baseline` | 프로젝트 지침 폴더의 `coverage-baseline.yaml` |
   | 링크(깨진 링크, 대체된 문서를 가리키는 링크) | `"$STRATA_PYTHON" "$STRATA_KIT/kb" link-check --write-baseline` | `$STRATA_VAULT/.kb/link-baseline.json` |

   두 명령은 각각 한 줄로 어디에 몇 건을 저장했는지 알려 줍니다. 이 숫자가 "올린 뒤에도 등급을 받지 않을 옛 빈틈" 의
   크기입니다.

   ```text
   기준선 저장: <project>/.strata/coverage-baseline.yaml — 소유 명세 없는 소스 1개
   기준선 기록: 0건 → $STRATA_VAULT/.kb/link-baseline.json
   ```

   커버리지 기준선에 든 파일에 명세가 생기면 다음 저장 때 목록에서 빠집니다. 링크 기준선은 프로젝트마다가 아니라 vault
   전체에 하나이고(`--project` 와 함께 쓸 수 없습니다), 고쳐진 항목은 `link-check --shrink-baseline` 으로 줄입니다.
   레이어 검사기 같은 바깥 도구는 그 도구의 기준선 방식(예: ArchUnit 의 허용 위반 수)을 그대로 씁니다.

2. **숫자를 봅니다.** `kb enforce run` 은 실행마다 vault 의 `projects/<p>/measurements/violations.yaml` 에 한 줄을
   남깁니다. 줄마다 시각, 묶음, 결과의 종류(`violation`·`clean`·`checker_error`), 그때의 등급, 종료 코드, 위반 수, 키트
   리비전이 있습니다. 아래 두 줄은 같은 묶음을 두 번 돌린 기록으로, 첫 줄은 위반 2건, 둘째 줄은 깨끗한 실행입니다.

   ```text
   - {"at": "2026-12-07T13:49:24+00:00", "family": "layers", "kind": "violation", "grade": "advisory", "kit_revision": "<hash>", "command": "./lint.sh", "exit_code": 1, "count": 2, …}
   - {"at": "2026-12-07T13:49:24+00:00", "family": "layers", "kind": "clean", "grade": "advisory", "kit_revision": "<hash>", "command": "true", "exit_code": 0}
   ```

   올릴지 판단할 때 볼 것은 셋입니다. 최근 실행이 꾸준히 있는지(돌지 않는 검사는 올려도 막지 못합니다), 위반 수가
   0 이거나 줄고 있는지, 검사 실패나 판정 불가가 없는지. `"$STRATA_PYTHON" "$STRATA_KIT/kb" enforce show` 는 지금 등급과 기록
   위치를, `"$STRATA_PYTHON" "$STRATA_KIT/tools/doctor.py" <project>` 는 마지막 실행과 기록 수를 보여 줍니다.

3. **한 단계 올립니다.** 마법사의 `--enforce 묶음=등급` 으로 제안을 다시 만듭니다.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" recommend <project> --profile <id> --uses-vault yes \
       --enforce layers=default --apply
   ```

   이미 승인한 제안서는 그대로 두고, 새 제안이 `.strata/kit/proposal.next.yaml` 로 옆에 생깁니다. 읽어 본 뒤 이름을
   `proposal.yaml` 로 바꾸고 `approved: true` 로 승인한 다음 `generate --apply` 를 돌리면 매니페스트의 `enforcement:` 가
   바뀝니다. 마법사의 제안·승인·생성 흐름은 [프로젝트에 도입하기](set-up-a-project.md)와 같습니다.

   ```yaml
   enforcement:   # per rule family: advisory | default | block; undeclared = block
     layers: default
     naming: advisory
   ```

   등급을 올리는 것은 팀의 일하는 방식을 바꾸는 일이므로 [결정으로 기록](record-a-decision.md)합니다. `block` 은
   `default` 에서 한동안 덮어쓰기 없이 지낸 뒤에 올립니다.

4. **덮어쓰기를 씁니다.** `default` 에서 당장 고칠 수 없는 위반은 프로젝트 지침 폴더의 `gate-overrides.yaml`(embedded 면
   `.strata/gate-overrides.yaml`)에 남깁니다. `check` 와 `key` 로 대상을 가리키고, `reason` 과 `until` 은 반드시
   적습니다. 감싼 검사기의 덮어쓰기는 `check: enforce`, `key: <묶음>` 입니다.

   ```yaml
   overrides:
   - {check: enforce, key: naming, reason: "옛 패키지 이름 정리 중", until: 2026-12-31, by: alice}
   ```

   덮어쓰기가 먹으면 검사 출력에서 그 묶음이 실패 대신 아래처럼 `pass` 와 사유·기한으로 보입니다.

   ```text
   pass   enforce naming — 덮어씀: 옛 패키지 이름 정리 중 (~2026-12-31)
   ```

   기한이 지나면 덮어쓰기는 효력을 잃고 실패가 다시 나타나며, 출력에 "기한 지난 덮어쓰기" 로 표시됩니다. 이유나 기한이
   빠진 덮어쓰기는 처음부터 효력이 없고 "무효 덮어쓰기(사유·기한 필수)" 로 표시됩니다. `key` 에는 `*` 같은 패턴도 쓸 수
   있습니다. `block` 등급에는 덮어쓰기가 통하지 않습니다.

## 끝났는지 확인

- 매니페스트의 `enforcement:` 에 올린 등급이 적혀 있고, `kb enforce show` 가 같은 등급을 보여 줍니다.
- 올린 뒤의 다음 실행 기록에 새 등급(`"grade": "default"` 등)이 찍혀 있습니다.
- 살아 있는 덮어쓰기마다 이유와 기한이 있고, 기한이 지난 것은 지웠거나 새 기한과 이유로 다시 적었습니다.
- doctor 의 "사유와 기한이 필요한 것(default)" 절에 덮어쓰기 없는 항목이 남아 있지 않습니다.

## 다음에 읽을 것

- [검사와 등급](../concepts/grades-and-checks.md) — 세 등급과 기준선이 필요한 이유
- [기존 검사기 감싸기](wrap-an-existing-checker.md) — 등급을 올리기 전 단계: 검사기를 감싸 기록 쌓기
- [결정 기록하기](record-a-decision.md) — 등급을 올린 결정 남기기
- [핸드오프와 이어 가기](handoff-and-resume.md) — 커버리지 등급이 세션 종료를 막을 때
