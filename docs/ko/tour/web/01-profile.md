---
title: "1. 프로필 고르기"
sidebar: { order: 1 }
status: ready   # draft | ready — ready 만 공개된다
---

# 1. 프로필 고르기

## 이 레슨에서 할 일

웹 코스는 공통 코스를 마친 사람이 프론트엔드 저장소에서 달라지는 부분만 익히는 코스입니다. 이 레슨을 마치면 Next.js
저장소에 맞는 지침을 만들 수 있고, 마법사가 왜 그 프로필을 골랐는지, 프로필이 지침에 무엇을 더했는지 설명할 수 있습니다.

절차는 공통 코스의 [3. 지침 만들기](../common/03-guidance.md)와 같습니다(진단 → 제안 → 사람의 승인 → 생성). 다른 점은
하나입니다. 문서만 있던 `shop-docs` 와 달리, 이번에는 마법사가 파일을 보고 **프로필** `frontend.next-web` 을 찾아냅니다.
프로필은 스택마다 묶어 둔 카드 선택, 레이어 순서, 검사 도구, 컨벤션입니다([용어](../../glossary.md)). 이 프로필을 고르면
공통 카드에 프론트엔드 카드 둘(레이어, 디자인 계약)이 더해지고, 지침에 레이어 순서와 검사 도구가 적힙니다.

공통 코스를 마쳤다고 가정하므로 `STRATA_KIT`·`STRATA_VAULT` 환경 변수가 잡혀 있어야 합니다.

## 해 보기

먼저 vault 에 `shop-web` 의 기록이 쌓일 자리를 만듭니다. 이미 있는 파일은 덮어쓰지 않으니 다시 돌려도 됩니다.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" vault-init "$STRATA_VAULT" --project shop-web
```

다음으로 예시 저장소를 만듭니다. 실제 프로젝트라면 `create-next-app` 이 만든 저장소를 그대로 쓰면 됩니다. 아래처럼
최소한의 파일만 두어도 되는 이유는, 마법사가 Next.js 인지 알아보려고 보는 것이 `next.config.*` 파일과 `package.json`
의 `"next"` 의존성뿐이기 때문입니다.

```sh
$ mkdir -p ~/workspace/shop-web && cd ~/workspace/shop-web && git init
$ cat > package.json <<'EOF'
{
  "name": "shop-web",
  "private": true,
  "scripts": { "dev": "next dev", "build": "next build" },
  "dependencies": {
    "next": "^15.0.0", "react": "^19.0.0", "react-dom": "^19.0.0",
    "@tanstack/react-query": "^5.0.0"
  },
  "devDependencies": { "typescript": "^5.6.0" }
}
EOF
$ printf 'const nextConfig = {};\nexport default nextConfig;\n' > next.config.ts
$ mkdir -p app/orders && printf 'export default function Page() {\n  return <main>주문</main>;\n}\n' > app/orders/page.tsx
$ git add -A && git commit -m init
```

### 진단

진단은 저장소의 파일만 읽고, 어떤 프로필이 맞는지와 무엇을 더 물어야 하는지를 적습니다.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" diagnose . --apply
```

```text
matched_profiles:
  frontend.next-web:
  - file:next.config.ts
  - content:package.json~"next"
always_loaded_total: 0
budget_ok: true
open_questions:
- key: domain
…
```

`matched_profiles` 아래에 `frontend.next-web` 과 그렇게 판단한 근거(파일 이름, 파일 내용) 두 줄이 보이면 됩니다.

### 제안

공통 코스에서 준 답을 그대로 쓰고 `--profile frontend.next-web` 만 바꿉니다. 마법사는 이 답과 진단 결과로 켤 카드를
골라 제안서를 씁니다.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" recommend . \
    --profile frontend.next-web --uses-vault yes --domain personal --harness claude --locale ko \
    --answer team_size=1 --answer lifetime=years --answer shared_envs=none --answer runtime=uv-venv \
    --apply
```

```text
proposal: 21 cards (12 must), 0 waived, 0 problems → .strata/kit/proposal.yaml
  facts: uses_vault True, uses_quilt False, domain_work False
  = rec.decision.orchestrator-decisions-flow-to-records: not loaded (condition uses_quilt)
  = rec.kb.generated-views: loaded (condition uses_vault)
  = rec.kb.link-currency: loaded (condition uses_vault)
  ? rec.data.soft-delete-only: not adopted — “삭제는 소프트 삭제만” 카드를 이 프로젝트의 must 로 채택합니까? …
  …
  ? enforcement: none declared — undeclared families are block (coverage, stages: advisory); --enforce family=advisory|default|block (layers, naming, rules, coverage, links, stages)
  …
```

출력의 `?` 줄은 이 프로젝트가 답할 수 있는 질문이고, `=` 줄은 프로젝트의 사실(vault 를 쓰는지 등)로 저절로 정해진
카드입니다. 마지막 `? enforcement` 줄은 아래 "무슨 일이 일어났나" 에서 설명합니다.

### 승인과 생성

제안서 `.strata/kit/proposal.yaml` 을 읽고, 받아들이면 맨 아래의 `approved: false` 를 `approved: true` 로 바꾼 뒤 지침
파일을 만듭니다. `verify` 는 만든 지침이 크기 예산 안에 들고 승인한 must 카드가 모두 실렸는지 확인합니다.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" generate . --apply
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" verify .
```

## 이렇게 보이면 된 것

`verify` 의 요점(줄임). `budget: ok` 와 `approved_musts: 12` 를 봅니다.

```text
always_loaded_total: 5539
budget_bytes: 12288
budget: ok
approved_musts: 12
trigger_samples: 8/8
```

그리고 생성된 `AGENTS.md` 에 프론트엔드 카드 둘(줄 끝의 `rec.frontend.…` 두 개)과 레이어 절이 들어 있으면 된 것입니다.

```text
## Should cards (on by default; full text in `$STRATA_KIT/core/cards/`)

`rec.context.entry-view-budget` · `rec.decision.extract-constraint` · `rec.kb.document-roles` · `rec.kb.update-in-place` · `rec.session.split-at-task-boundary` · `rec.spec.desired-vs-as-built` · `rec.structure.prepaid` · `rec.frontend.layered-surfaces` · `rec.frontend.design-contract`

## 레이어

- 프로필 레이어: `Foundation → Contract → DataState → Primitive UI → Semantic Component → Feature Block → Route Surface → App Shell` · 집행: dependency-cruiser
```

## 무슨 일이 일어났나

- **진단**은 파일만 봅니다. `next.config.ts` 가 있고 `package.json` 에 `"next"` 가 있으니 `frontend.next-web` 이 맞는다고
  답했습니다. 공통 코스의 `shop-docs` 에서는 `matched_profiles: {}` 였던 자리입니다.
- **프로필이 더한 카드 둘**은 둘 다 should 입니다. 기본으로 켜지지만 이유를 적으면 끌 수 있습니다(카드의 강도는
  [카드와 기본 규칙](../../concepts/cards-and-constitution.md) 참고).
  - `rec.frontend.layered-surfaces` — UI 코드를 Foundation 에서 App Shell 까지 여덟 층으로 나누고, 각 층은 표가 허용한
    층만 참조합니다(표는 한 줄이 아니라 그래프입니다). 데이터 호출은 DataState 에 두고, 라우트 화면은 기능 블록을
    배치하고 서버에서 미리 받을 수 있을 뿐 다른 것을 갖지 않습니다. 다음 두 레슨의 주제입니다.
  - `rec.frontend.design-contract` — 색·간격·글자 크기는 토큰에서 가져오고, 컴포넌트는 임의 값 대신 이름 있는 변형을
    씁니다. 4 레슨의 주제입니다.
- must 카드 수(12)는 공통 코스와 같습니다. 프로필은 "어떻게 일하나" 를 바꾸지 않고, 이 스택에서 "코드를 어떻게
  나누나" 만 더합니다.
- **레이어 절**은 레이어 순서와 검사 도구(dependency-cruiser)를 적어 둔 것입니다. 에이전트는 이 줄을 보고 새 파일을
  어느 층에 둘지 정합니다. 실제로 막는 일은 3 레슨에서 붙이는 검사기가 합니다.
- `? enforcement: none declared` — 검사 **등급**(검사 결과가 일을 얼마나 세게 멈추게 하는지)을 아직 정하지 않았다는
  뜻입니다. 정하지 않은 검사 묶음은 `block`(위반이면 멈춤)으로 다루고, `coverage`·`stages` 둘만 알리기만 합니다. 3
  레슨에서 등급을 바꿔 봅니다.

## 막히면

| 보이는 것 | 할 일 |
|---|---|
| `matched_profiles: {}` | 저장소 맨 위에 `next.config.*` 나 `package.json`(`"next"` 의존성)이 있는지 봅니다. 모노레포라면 앱 폴더를 대상으로 돌립니다 |
| 프로필 둘 이상이 맞는다는 질문 | 주 스택 하나를 `--profile` 로 고릅니다 |
| must 가 12가 아니다 | `~/.strata/config.yaml` 의 `wizard.adopt_cards` 에 적은 카드는 모든 프로젝트에서 채택된 채로 제안됩니다. 그 줄 끝에 `default from user` 가 붙어 있으면 이 경우입니다 |
| 화면이 하나뿐인 페이지 | 레이어 카드가 맞지 않는 경우입니다(카드의 "맞지 않는 경우"). `--waive rec.frontend.layered-surfaces=이유` 로 끕니다 |

## 다음 레슨

[2. 프론트엔드 레이어](02-layers.md) — 지침에 적힌 여덟 층에 주문 화면을 실제로 나눠 놓고, 어느 경로가 어느 층인지
적는 레이어 맵을 씁니다.
