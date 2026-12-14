---
title: "3. 레이어 검사기"
sidebar: { order: 3 }
status: ready   # draft | ready — ready 만 공개된다
---

# 3. 레이어 검사기

## 이 레슨에서 할 일

2 레슨에서 정한 레이어 방향은 지금은 지키라는 말일 뿐, 어겨도 아무것도 막지 않습니다. 이 레슨에서는 그 규칙을 실제로
판정하는 검사기 dependency-cruiser 를 붙입니다. 마치면 레이어 위반이 어디서 어떻게 잡히는지 알고, 프로젝트 사정에
맞게 검사의 강도를 정할 수 있습니다.

먼저 props 만 받아야 할 Semantic Component 가 데이터 훅을 직접 부르는 위반을 일부러 만들어 검사기와 편집 훅이 잡는 모습을 봅니다. 그다음 같은
위반을 둔 채 검사 **등급**을 `advisory`(알리기만) → `default`(사유와 기한을 적은 덮어쓰기가 없으면 막음) → `block`(항상 막음)으로 바꿔 가며
결과가 어떻게 달라지는지 봅니다([용어](../../glossary.md)).

## 해 보기

### 검사기 붙이기

dependency-cruiser 와 YAML 파서를 개발 의존성으로 넣고, 프로필이 준비해 둔 검사기 템플릿 넷을 저장소로 복사합니다.

```sh
$ npm install --save-dev dependency-cruiser yaml
$ mkdir -p scripts/strata
$ E="$STRATA_KIT/profiles/frontend.next-web/enforcement"
$ for f in depcruise-layers.cjs depcruise-layers.core.cjs check-diff-rules.cjs diff-rules.json; do
    cp "$E/$f.template" "scripts/strata/$f"; done
```

`package.json` 의 `scripts` 에 두 줄을 더합니다. 템플릿은 레이어 맵을 자기 폴더 옆에서 찾으므로, `scripts/strata/` 에
두었다면 `STRATA_LAYER_MAP` 으로 맵 위치를 알려 줍니다. 두 번째 줄은 4 레슨에서 씁니다.

```json
"depcruise:layers": "STRATA_LAYER_MAP=.strata/layer-map.yaml depcruise --config scripts/strata/depcruise-layers.cjs src app",
"check:diff-rules": "node scripts/strata/check-diff-rules.cjs --base-ref main"
```

검사기가 제대로 붙었는지, 2 레슨의 코드가 깨끗한지부터 봅니다.

```sh
$ npm run depcruise:layers
```

```text
✔ no dependency violations found (12 modules, 12 dependencies cruised)
```

괄호 안의 숫자는 저장소의 파일 구성에 따라 다릅니다. 위반이 없다고 나오면 지금까지를 커밋해 둡니다. 다음 절에서 이 상태로 되돌아옵니다.

### 위반 하나 만들기

상태 배지가 주문 id 만 받아 상태를 스스로 찾아오게 하고 싶어서, Semantic Component 인 `OrderStatusBadge` 가 데이터 훅을
직접 부르게 바꿉니다. 2 레슨에서 본 대로 Semantic Component 는 DataState 를 쓸 수 없으니 규칙 위반입니다.

```tsx
// src/ui/semantic/OrderStatusBadge.tsx
import { Badge } from '../primitives/Badge';
import { useOrderListQuery } from '../../data-state/useOrderListQuery';

export function OrderStatusBadge({ id }: { id: number }) {
  const { data = [] } = useOrderListQuery();
  return <Badge intent="success">{data.find((o) => o.id === id)?.status}</Badge>;
}
```

```sh
$ npm run depcruise:layers
```

```text
  error layer:Semantic_Component: src/ui/semantic/OrderStatusBadge.tsx → src/data-state/useOrderListQuery.ts

x 1 dependency violations (1 errors, 0 warnings). 12 modules, 12 dependencies cruised.
```

어느 파일이 어느 파일을 가져다 써서 걸렸는지 한 줄로 나오고, 종료 코드는 1 입니다. 에이전트가 파일을 고친 직후에
도는 **편집 훅**도 같은 위반을 봅니다. `check-layer` 는 그 훅을 손으로 돌리는 명령입니다.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" check-layer src/ui/semantic/OrderStatusBadge.tsx
```

```text
❌ Strata 레이어 위반 — 쓴 뒤 감지 — src/ui/semantic/OrderStatusBadge.tsx
   현재 레이어: Semantic_Component
   참조 가능: ['Foundation', 'Contract', 'Primitive_UI']

   ⚠ [dependency_direction] Semantic_Component에서 DataState 참조 불가. 허용: ['Foundation', 'Contract', 'Primitive_UI'] — src/data-state/useOrderListQuery.ts
     import: ../../data-state/useOrderListQuery
```

편집 훅은 지금 층이 쓸 수 있는 층의 목록까지 보여 줍니다. 종료 코드는 2 이고, Claude Code 에서는 이 메시지가
에이전트에게 바로 돌아가 에이전트가 스스로 고치게 됩니다.

### 등급 바꿔 보기

검사기를 `kb enforce run` 으로 감싸 돌리면, 결과를 vault 의 위반 기록에 남기고 프로젝트가 정한 등급에 따라 멈출지
정합니다. 등급의 차이를 보려고 위반은 그대로 둔 채 실행합니다.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" enforce run --family layers -- npm run --silent depcruise:layers
```

```text
BLOCK  enforce layers — layers 위반 (exit 1) — 기록: ~/workspace/vault/projects/shop-web/measurements/violations.yaml
…
```

줄 맨 앞의 `BLOCK` 이 판정입니다. 등급을 정한 적이 없으니 `block` 으로 다뤄져 종료 코드 2 로 멈췄습니다. 기존 코드에
위반이 많아 당장 고칠 수 없는 프로젝트라면 `advisory` 로 시작합니다. 등급도 지침의 일부라서 마법사의 제안서에 적고
승인을 거칩니다.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" recommend . \
    --profile frontend.next-web --uses-vault yes --domain personal --harness claude --locale ko \
    --enforce layers=advisory --apply
```

```text
proposal: … → .strata/kit/proposal.next.yaml — .strata/kit/proposal.yaml is approved and kept; review proposal.next.yaml, then replace it and set approved: true
…
  ? enforcement: layers advisory — undeclared families are block (coverage, stages: advisory); …
```

마법사는 이미 승인한 제안서를 건드리지 않고 옆에 `proposal.next.yaml` 을 만듭니다. 무엇이 바뀌는지 차이로 확인합니다.

```sh
$ diff .strata/kit/proposal.yaml .strata/kit/proposal.next.yaml
```

```text
…
< enforcement: {}
---
> enforcement:
>   layers: advisory
…
< approved: true
---
> approved: false
```

바뀌는 것은 등급 한 줄과 승인 표시뿐입니다. 받아들이면 새 제안서로 바꿔 놓고 승인한 뒤 다시 생성하고, 같은 검사를
다시 돌립니다.

```sh
$ mv .strata/kit/proposal.next.yaml .strata/kit/proposal.yaml   # 그리고 approved: true
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" generate . --apply
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" enforce run --family layers -- npm run --silent depcruise:layers
```

```text
note   enforce layers — layers 위반 (exit 1) — 기록: ~/workspace/vault/projects/shop-web/measurements/violations.yaml
…
```

같은 위반인데 이번에는 `note` 로 기록만 하고 종료 코드 0 으로 지나갑니다. 같은 방법으로 `--enforce layers=default`
를 적용하고 다시 돌리면:

```text
FAIL   enforce layers — layers 위반 (exit 1) — 기록: ~/workspace/vault/projects/shop-web/measurements/violations.yaml (default: 사유·기한으로 덮어쓸 수 있음)
…
```

`FAIL` 은 실패지만, 줄 끝의 안내처럼 사유와 기한을 적은 **덮어쓰기**가 있으면 통과합니다. 이제 위반을 고칩니다.
데이터는 Feature Block 인 `OrderListSection` 이 가져와 배지에 상태 값을 props 로 넘기면 됩니다. 여기서는 배지 파일을
되돌립니다.

```sh
$ git checkout src/ui/semantic/OrderStatusBadge.tsx
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" enforce run --family layers -- npm run --silent depcruise:layers
```

## 이렇게 보이면 된 것

```text
enforce layers: clean (default)

✔ no dependency violations found (12 modules, 12 dependencies cruised)
```

괄호 안은 지금 적용된 등급입니다. `--enforce layers=block` 까지 올리고 한 번 더 돌려 `clean (block)` 이 나오면
끝입니다. 지금 등급이 무엇이고 기록이 어디에 쌓이는지는 `enforce show` 로 확인합니다.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" enforce show
```

```text
enforcement: layers block · undeclared families: block (coverage: advisory)
ledger: ~/workspace/vault/projects/shop-web/measurements/violations.yaml
```

## 무슨 일이 일어났나

- **검사기는 규칙을 들고 있지 않습니다.** `depcruise-layers.cjs` 는 실행할 때 키트의 `layer-rules.yaml` 과 여러분의
  레이어 맵을 읽어 금지 규칙을 만듭니다. 규칙이 바뀌어도 템플릿을 다시 복사할 필요가 없습니다.
- **두 겹의 확인**: 편집 훅(`kb check-layer`)은 에이전트가 쓴 직후에 알려 주는 빠른 경로이고, CI 에서 도는
  dependency-cruiser 가 정본 판정입니다. 편집 훅은 이번 편집이 **새로 만든** 위반만 막고, 파일에 원래 있던 위반은
  알리기만 합니다.
- **import 방향으로 다 가릴 수 없는 규칙**은 diff 규칙이 맡습니다. 라우트 파일은 서버에서 미리 받으려고 DataState 를
  가져다 쓸 수 있어서, 라우트 파일이 클라이언트 조회 훅(`use…Query`)을 부르는 것은 import 방향만으로는 위반이
  아닙니다. 그래서 dependency-cruiser 와 편집 훅은 통과시키고, 함께 복사한 diff 규칙(`no-client-datastate-in-route`)이
  새 줄에서 잡습니다. diff 규칙은 4 레슨에서 돌려 봅니다.
- **등급**은 같은 위반을 어떻게 다룰지 정합니다.

  | 등급 | 위반이 나오면 |
  |---|---|
  | `advisory` | 기록만 하고 통과 |
  | `default` | 실패. 단, 사유와 기한을 적은 덮어쓰기(`.strata/gate-overrides.yaml`)가 있으면 통과 |
  | `block` | 실패 |

  등급을 정하지 않은 묶음은 `block` 입니다(`coverage`·`stages` 만 예외로 알리기만 합니다). 기존 검사기가 멈추던 것을
  키트가 조용히 풀어 주지 않기 위해서입니다.
- **모든 실행이 기록됩니다**, 깨끗한 실행까지. `violations.yaml` 에 쌓인 숫자를 보고 "이제 위반이 0 으로 유지되니
  올려도 된다" 를 판단합니다. 올리는 것도 결정이라 제안서를 거쳐 승인합니다.
- 어떤 등급에서도 에이전트의 규칙은 같습니다 — 새 위반을 쓰지 않고, 쓰게 되면 보고합니다. 등급은 하네스가 얼마나
  세게 막느냐일 뿐입니다.

## 막히면

| 보이는 것 | 할 일 |
|---|---|
| 검사기가 `scripts/strata/.strata/layer-map.yaml` 을 찾다 실패한다 | 템플릿은 맵을 자기 폴더 옆에서 찾습니다. `STRATA_LAYER_MAP=.strata/layer-map.yaml` 을 명령 앞에 붙입니다 |
| 검사기가 YAML 모듈을 못 찾는다 | `npm install --save-dev yaml`(또는 `js-yaml`) |
| `warn layer:unmapped-target` | 맵의 어느 줄에도 걸리지 않는 파일을 가져다 썼습니다. 맵을 넓히거나 `_` 층으로 보냅니다 |
| 감싼 실행이 위반이 아닌데 실패한다 | 검사기가 시작하지 못했거나 설정이 깨진 것입니다. 이것은 위반이 아니라 검사기 오류라 `advisory` 에서도 실패합니다 — 고장 난 검사를 등급이 숨기지 않습니다 |
| 기존 위반이 너무 많다 | `advisory` 로 시작해 숫자를 본 뒤 올립니다. 의도한 예외는 맵의 `exceptions:` 에 그 예외를 정한 결정의 id 와 함께 적습니다 |

등급을 올리는 절차는 [등급 올리기](../../guides/promote-a-grade.md)에 따로 있습니다.

## 다음 레슨

[4. 디자인 계약](04-design-contract.md) — 이 레슨에서 함께 복사한 diff 규칙 검사로, 색과 간격을 코드에 바로 적으면
어떻게 잡히는지 봅니다.
