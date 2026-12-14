---
title: 검사와 등급
status: ready   # draft | ready — ready 만 공개된다
---

# 검사와 등급

> 이미 돌아가는 프로젝트에 규칙 검사를 켜려는 사람을 위한 문서입니다. 다 읽으면 검사 결과가 언제 일을 멈추게 하는지, 도입 전부터 있던 위반을 어떻게 다루는지, 등급을 어떤 순서로 올리면 되는지 판단할 수 있습니다.

## 요약

strata-kit 의 검사 결과에는 모두 등급이 붙습니다. **advisory** 는 알리기만 하고 일을 멈추지 않습니다. **default** 는 기본으로 막지만, 사유와 기한을 적은 덮어쓰기가 있으면 통과시킵니다. **block** 은 덮어쓰기 없이 항상 막습니다.

등급은 프로젝트가 검사 묶음(레이어, 이름, 커버리지 같은 규칙의 묶음)마다 정합니다. 도입하기 전부터 있던 빈틈은 **기준선**에 넣어 등급에서 빼고, 새로 생긴 문제만 셉니다. 이미 쓰는 검사기는 바꾸지 않고 `kb enforce run` 으로 감싸서 등급을 입히고 실행 기록을 남깁니다. 등급은 도구가 일을 멈추게 하는지만 정하며, 에이전트가 지켜야 할 규칙은 어느 등급에서도 같습니다.

## 왜 필요한가

이미 돌아가는 프로젝트에 규칙 검사를 처음 켜면 보통 수백 건의 위반이 쏟아집니다. 이것을 모두 막는 검사로 켜면 그날부터 아무도 일을 못 하고, 결국 검사를 끄게 됩니다. 반대로 경고만 내는 검사는 아무도 읽지 않아서, 위반이 늘어나도 알아차리지 못합니다.

등급은 이 사이에 단계를 둡니다. 처음에는 advisory 로 켜서 실제로 몇 건이 나오는지 기록을 모으고, 숫자를 본 뒤 default 로, 다시 block 으로 올립니다. 올릴 때마다 결정으로 남기므로, 왜 지금 이 강도인지 나중에도 알 수 있습니다.

## 어떻게 동작하나

### 세 등급

| 등급 | 검사에 걸리면 | 덮어쓰기 |
|---|---|---|
| advisory | 결과를 보여 주고 통과합니다 | 필요 없습니다 |
| default | 실패합니다(종료 코드 2 — CI 나 훅이 멈춥니다) | 사유와 기한이 있는 덮어쓰기가 있으면 통과합니다 |
| block | 실패합니다 | 받지 않습니다 |

### 프로젝트가 등급을 정하는 곳

등급은 프로젝트의 배치 매니페스트(`profile.yaml`, [기록이 놓이는 곳](where-records-live.md)) 안 `enforcement` 칸에 묶음마다 적습니다. 마법사의 `recommend` 에 `--enforce 묶음=등급` 을 주면 이 칸이 채워집니다.

```yaml
enforcement:
  layers: advisory     # 기록만 하고 일을 멈추지 않는다
  naming: default      # 덮어쓰기가 없으면 실패
  rules: block         # 실패
```

마법사가 아는 묶음은 `layers`, `naming`, `rules`, `coverage`, `links`, `stages` 이고, 세 경계 검사를 위한 `boundaries` 도 있습니다. 적지 않은 묶음은 block 으로 취급합니다. 이미 있던 검사기라면 프로젝트가 따로 정하기 전까지 지금처럼 일을 멈추게 두자는 뜻입니다. 예외는 `coverage`, `stages`, `boundaries` 로, 적지 않으면 advisory 입니다. 커버리지 게이트(소유 문서 없이 바뀐 코드를 세는 검사, [명세와 수렴](specs-and-convergence.md))는 도입 전부터 있던 빈틈까지 모두 세기 때문에, 처음부터 막으면 일을 할 수 없습니다.

### 덮어쓰기

default 등급의 실패를 잠시 넘기려면 Tier P 의 `gate-overrides.yaml` 에 덮어쓰기를 적습니다. 사유(`reason`)와 기한(`until`)이 모두 있어야 효력이 있고, 기한이 지나면 효력을 잃고 "기한 지난 덮어쓰기" 로 표시됩니다.

```yaml
overrides:
- {check: enforce, key: naming, reason: 기준선 정리 중, until: 2026-12-31, by: alice}
```

### 기준선

기준선은 "도입한 날 이미 있던 문제" 의 목록입니다. 기준선 안의 문제는 등급을 받지 않고, 기준선 밖의 새 문제만 셉니다. 커버리지 기준선은 `kb coverage-gate --write-baseline` 이 Tier P 의 `coverage-baseline.yaml` 에, 링크 기준선은 `kb link-check --write-baseline` 이 vault 의 `.kb/link-baseline.json` 에 씁니다. 빈틈을 고칠 때마다 기준선은 줄어듭니다.

### 기존 검사기 감싸기

키트는 레이어 검사기를 새로 만들지 않고, 언어마다 이미 있는 도구(ArchUnit, dependency-cruiser, depguard 같은 것)를 씁니다. `kb enforce run` 은 그 검사기를 바꾸지 않고 감싸서 실행하고, 등급에 따라 종료 코드를 정하며, 실행할 때마다 결과를 vault 의 `projects/<프로젝트>/measurements/violations.yaml` 에 한 줄씩 덧붙입니다. 위반이 없던 실행도 기록하므로, "돌았는데 깨끗했다" 와 "돌지 않았다" 를 구분할 수 있습니다.

감싸는 쪽은 검사기가 위반을 찾은 것과 검사기가 고장 난 것을 구분합니다. 정해진 종료 코드(기본 1)로 끝났을 때만 위반으로 셉니다. 시작하지 못했거나 설정이 깨져서 실패한 것은 어느 등급에서도 실패로 처리하므로, advisory 가 고장 난 검사기를 가려 주지는 않습니다. 아무것도 검사하지 못한 실행도 깨끗한 것으로 치지 않고 위반처럼 등급에 따라 처리합니다. 자세한 사용법은 [기존 검사기 감싸기](../guides/wrap-an-existing-checker.md)에 있습니다.

### 등급은 도구만 묶습니다

등급이 정하는 것은 검사 도구가 일을 멈추게 하는지 여부입니다. 에이전트가 따르는 카드는 등급과 상관없이 같습니다. 예를 들어 레이어 검사가 advisory 여도 에이전트는 새 위반을 쓰지 않아야 하고, 쓰게 되면 보고해야 합니다. advisory 는 "지켜도 되고 안 지켜도 된다" 가 아니라 "아직 기계가 막지 않는다" 입니다.

## 예시

같은 위반이라도 등급에 따라 결과가 어떻게 갈리는지 보겠습니다. `shop-docs` 프로젝트가 `layers` 를 advisory 로 정하고 `naming` 은 적지 않았다고 해 봅시다. 위반을 내고 종료 코드 1로 끝나는 가짜 검사기를 두 묶음으로 감싸 돌립니다. `echo $?` 는 감싼 명령이 돌려준 종료 코드, 곧 CI 가 멈출지를 확인하려고 봅니다.

```text
$ "$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family layers --count-regex '(\d+) violations' -- sh -c 'echo "2 violations: order -> payment"; exit 1'
note   enforce layers — layers 위반 (exit 1, 2건) — 기록: ~/workspace/vault/projects/shop-docs/measurements/violations.yaml
2 violations: order -> payment
$ echo $?
0

$ "$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family naming -- sh -c 'echo "1 violations"; exit 1'
BLOCK  enforce naming — naming 위반 (exit 1) — 기록: ~/workspace/vault/projects/shop-docs/measurements/violations.yaml
1 violations
$ echo $?
2
```

`layers` 는 advisory 라 위반 두 건을 기록하고 통과했고, `naming` 은 적지 않았으니 block 으로 막혔습니다. 두 실행 모두 기록에 남았으므로, 몇 주 뒤 `kb enforce show` 와 `tools/doctor.py` 로 숫자를 보고 등급을 올릴지 정할 수 있습니다([등급 올리기](../guides/promote-a-grade.md)).

이 문서의 키트 명령은 `"$STRATA_PYTHON" "$STRATA_KIT/…"` 로 적었습니다. 두 값은 Claude Code 세션이면 플러그인이 설정하고, 세션 밖에서는 `sh <plugin>/hooks/run.sh where` 가 보여 줍니다([설치](../getting-started/01-install.md)).

## 흔한 오해

- **"덮어쓰기는 위반을 영구히 허용하는 방법이다."** 덮어쓰기에는 기한이 있어야 하고, 기한이 지나면 다시 실패합니다. 오래 허용해야 하는 것이라면 덮어쓰기가 아니라 결정으로 규칙을 바꿔야 합니다.
- **"검사기가 실패하면 위반이 있다는 뜻이다."** 위반으로 세는 것은 정해진 종료 코드와 출력 패턴에 맞을 때뿐입니다. 그 밖의 실패는 검사기 오류로 따로 기록됩니다.
- **"처음부터 block 으로 켜야 규칙이 지켜진다."** 숫자를 모르고 막으면 검사를 끄게 되기 쉽습니다. 새 팀은 모든 검사를 advisory 로 시작하고, 숫자를 본 뒤 한 단계씩 올리는 것을 권합니다.

## 관련 문서

카드가 무엇을 요구하는지는 [카드와 기본 규칙](cards-and-constitution.md)에, 등급을 받는 레이어 규칙 자체는 [레이어와 이름](layers-and-naming.md)에 있습니다. 직접 해 볼 때는 아래 방법 문서를 차례로 따라가면 됩니다.

- [기존 검사기 감싸기](../guides/wrap-an-existing-checker.md) — 쓰던 검사기에 등급과 기록을 붙이기
- [등급 올리기](../guides/promote-a-grade.md) — 쌓인 기록을 보고 advisory 에서 default, block 으로 올리기
