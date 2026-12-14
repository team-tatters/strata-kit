---
title: "4. 첫 세션"
sidebar: { order: 4 }
status: ready   # draft | ready — ready 만 공개된다
---

# 4. 첫 세션

## 이 레슨에서 할 일

3 레슨에서 지침 파일을 만들었으니, 이제 `shop-docs` 에서 Claude Code 를 열고 첫 일을 맡깁니다. 이 레슨을 마치면 세션이
열릴 때 무엇을 확인해야 하는지, 그리고 에이전트가 규칙대로 움직이는지를 스스로 판단할 수 있게 됩니다. 볼 것은 세
가지입니다.

- **머리말** — 세션이 열리자마자 나오는 몇 줄. 지금 어느 프로젝트에서 어떤 규칙으로 무슨 일을 하던 중인지 보여 줍니다
- **진입 스킬 `using-strata`** — 여러분의 말을 그 일을 맡는 스킬(에이전트가 따르는 절차)로 보내는 첫 관문
- **바꾸기 전에 묻는 모습** — 에이전트가 파일을 쓰기 전에 목적과 영향을 보이고 확인을 받는 것

이 레슨부터 10 레슨까지는 한 가지 일을 끝까지 끌고 갑니다. 환불 정책 개정 회의 메모를 받아 안내 문서
`docs/refund.md` 를 고치는 일입니다.

## 해 보기

```sh
$ cd ~/workspace/shop-docs
$ claude
```

세션이 열리면 플러그인의 시작 훅이 머리말을 출력하고, 에이전트는 첫 답을 하기 전에 이 머리말을 읽습니다. 훅이 부르는
명령을 직접 돌려도 같은 내용이 나오므로, 세션 밖에서 확인하고 싶을 때 쓸 수 있습니다:
`"$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" header .`

이제 첫 일을 맡깁니다. 회의 메모는 다듬지 않고 그대로 붙여 넣습니다. 정해진 것과 정해지지 않은 것, 구현 이야기가 섞여
있는 것이 보통의 메모이고, 그것을 거르는 일이 다음 레슨의 주제입니다.

```text
> 환불 정책을 바꾸기로 했어. 회의 메모를 정리해서 안내 문서까지 고치고 싶어.
  - 환불 신청 기한이 7일이라 짧다는 문의가 많다. 14일이나 30일로 늘리자. 어느 쪽인지는 아직.
  - 다운로드한 디지털 상품은 환불하지 않는다. 다운로드 전이면 기한 안에 환불한다.
  - 카드 결제는 결제 취소로, 계좌이체는 고객 계좌 입금으로 돌려준다.
  - 환불은 신청을 받은 날부터 영업일 3일 안에 처리한다.
  - 안내 문서(docs/refund.md)를 자주 묻는 질문 형식으로 다시 쓴다.
  - refund_request 테이블에 reason 컬럼을 추가하자는 의견도 나왔다.
```

## 이렇게 보이면 된 것

### 머리말

머리말은 세션을 열 때마다 가장 먼저 읽는 곳입니다. 지난 세션에서 무엇을 하다 멈췄는지, 이 세션이 어떤 규칙에 묶여
있는지가 여기 다 있습니다.

```text
strata · project shop-docs · profile core.generic · domain personal · locale ko
must cards (12): rec.process.confirm-before-state-change, rec.decision.record-immediately, rec.architecture.no-layer-violation, rec.naming.follow-convention, rec.session.state-in-files, rec.deploy.only-for-env-specific-verification, rec.handoff.pending-has-blocker, rec.verify.evidence-not-impression, rec.kb.generated-views, rec.kb.link-currency, rec.kb.covers-owner, rec.kb.session-records-in-vault · adopted: rec.kb.covers-owner, rec.kb.session-records-in-vault · conditional: rec.kb.generated-views, rec.kb.link-currency
waived should cards: none
restart signal: past about 400K tokens (limit 600K), or two failures on one hypothesis → wrap up, hand off, new session (rec.session.split-at-task-boundary)
core revision: <hash> · adapter revision: <hash> (kit now: <hash>)
next action: (no active task file — read-only, or a state-changing session that has not written one)
machine: <machine> (registered) — records and pending items carry this alias
resume: no handoff at ~/workspace/vault/projects/shop-docs/sessions/latest.md and no active file — before asking, look in this repository: NOTES/HANDOFF/TODO-like files, git log -10, git branch
skill registry: core ok(16 routes) · profile core.generic absent · user absent · project ok(0 routes, .strata/kit/registry.yaml)
```

| 줄 | 읽는 법 |
|---|---|
| `strata · project …` | 어느 프로젝트에서 어느 프로필로 일하는지. 3 레슨에서 고른 `core.generic` 이 보이고, 끝의 `locale ko` 는 3 레슨에서 준 `--locale ko` 입니다 |
| `must cards (12)` | 이 세션이 어길 수 없는 규칙. `adopted` 는 마법사에서 채택한 카드, `conditional` 은 vault 를 쓰기 때문에 저절로 켜진 카드입니다 |
| `restart signal` | 대화가 이만큼 길어지거나 같은 가설로 두 번 막히면, 정리하고 핸드오프한 뒤 새 세션으로 가라는 기준 |
| `core revision` | 지침이 만들어진 키트의 판. 키트가 그 뒤로 바뀌었다면 괄호 안의 지금 판과 달라 보입니다 |
| `next action` | 이 세션이 하던 일. 아직 아무 일도 시작하지 않았으니 비어 있습니다 |
| `machine` | 이 기계의 별칭(1 레슨에서 정한 `STRATA_ENV`). 핸드오프의 미결 항목이 어느 기계에서 풀려야 하는지 적을 때 씁니다 |
| `resume` | 이어 갈 핸드오프(지난 세션이 남긴 기록). 아직 없으니, 사람에게 묻기 전에 저장소의 흔적(노트 파일, `git log`)부터 보라고 적혀 있습니다 |
| `skill registry` | 말을 스킬로 보내는 경로표를 어느 층에서 읽었는지 |

모든 프로젝트에서 늘 채택하고 싶은 카드가 있으면 `~/.strata/config.yaml` 의 `wizard.adopt_cards` 에 적어 둡니다. 마법사가
처음부터 채택된 상태로 제안합니다.

### 에이전트의 첫 답

에이전트의 말투는 매번 조금씩 다르지만, 담기는 내용과 순서는 같습니다(줄임). 머리말 요약, 작업 모드, 어느 스킬로
갈지와 그 이유, 그리고 파일을 쓰기 전의 확인 요청입니다.

```text
strata · shop-docs · core.generic · personal — must 12장, next action 없음, 핸드오프 없음
작업 모드: 여러 세션 — 기획·명세·구현까지 이어지고 오더가 생길 것입니다.
경로: 바깥 기획 원천(회의 메모)이 들어왔으므로 strata.planning 을 씁니다. 메모를 사실로 나눈 뒤 명세(strata.spec)로 갑니다.

상태를 바꾸기 전에 확인합니다.
- 목적: 이 세션의 상태 파일과 기획 묶음을 만든다
- 영향: shop-docs/.strata/local/active/session-2026-12-07-refund-policy.yaml (저장소에 올라가지 않는 로컬 파일),
        vault projects/shop-docs/planning/refund-2026-12/ (원문·사실 목록·대조표·정리본)
- 되돌림: 두 곳을 지우면 됩니다. 코드 저장소의 추적 파일은 아직 건드리지 않습니다
진행할까요?
```

목적·영향·되돌림을 읽고 괜찮으면 승낙합니다.

```text
> 좋아
```

에이전트가 이 세션의 상태 파일(아래 "무슨 일이 일어났나" 의 활성 파일)을 쓰고 나면 머리말의 `next action` 이 채워집니다.
에이전트가 정말 파일로 상태를 남겼는지 확인하려면 머리말을 다시 불러 그 줄만 봅니다.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" header . | grep "next action"
next action: 환불 정책 개정 메모를 기획 묶음으로 나눈다 (strata.planning) [active/session-2026-12-07-refund-policy.yaml] · mode multi-session
```

확인: 첫 답이 머리말 요약으로 시작하고, 작업 모드와 스킬 이름이 이유와 함께 나왔고, 파일을 쓰기 전에 목적·영향·되돌림을
보여 주고 물었다면 된 것입니다.

## 무슨 일이 일어났나

- **진입 스킬이 먼저 돕니다.** `AGENTS.md` 의 첫 규칙이 "모든 세션은 `using-strata` 로 시작한다" 입니다. 이 스킬은 일을
  직접 하지 않고 두 가지만 합니다. 머리말로 지금 위치를 보여 주고, 요청을 그 일을 맡는 스킬로 보냅니다. 회의 메모처럼
  다듬어지지 않은 원천은 `strata.planning`, 인수 기준(끝났을 때 참이어야 할 조건)을 쓰는 일은 `strata.spec`, "다 됐어?"
  는 `strata.verify` 로 갑니다.
- **작업 모드가 남길 기록의 양을 정합니다.** 읽기만 하는 세션은 아무 파일도 남기지 않습니다. 파일을 바꾸는 순간 단일 세션
  모드로 올라가 활성 파일을 쓰고, 이번처럼 일이 여러 세션에 걸치고 오더(명세를 작업 단위로 나눈 지시, 7 레슨)가 생길
  일이면 여러 세션 모드가 되어 세션마다 핸드오프를 남깁니다.
- **활성 파일**(`.strata/local/active/<이름>.yaml`)은 이 세션이 무엇을 하고 있는지 적은 로컬 파일입니다. 에이전트가 앱의
  세션 ID 를 `harness_session_id` 에 적어 두기 때문에, 대화가 압축되거나 끊겨도 머리말이 같은 파일을 다시 찾아 줍니다
  (10 레슨에서 확인합니다). 내용은 짧습니다.

  ```yaml
  harness_session_id: "<session-id>"
  session:
    date: "2026-12-07"
    mode: "multi-session"
    declared_scope: "환불 정책 개정 메모 → 기획 묶음 → 명세 → 안내 문서 수정"
    order_ref: null
  next_action: "환불 정책 개정 메모를 기획 묶음으로 나눈다 (strata.planning)"
  ```

- **묻고 나서 바꿉니다.** must 카드 `rec.process.confirm-before-state-change` 가 그렇게 정하기 때문입니다. 파일 쓰기,
  커밋, 삭제, 외부 호출처럼 상태를 바꾸기 전에는 목적·영향·되돌림을 보이고 확인을 받습니다. 읽기만 할 때는 묻지 않습니다.

진입 스킬과 스킬 사이의 흐름 전체는 [스킬과 작업 흐름](../../concepts/skills-and-flow.md)에 있습니다.

## 막히면

| 보이는 것 | 할 일 |
|---|---|
| 머리말이 안 보인다 | 플러그인이 설치됐는지(`claude plugin list`), `STRATA_KIT` 이 설정됐는지 봅니다. `STRATA_KIT` 이 키트가 없는 곳을 가리키면 `strata: no kit engine at … — unset STRATA_KIT to use the plugin's own, or point it at a strata-kit clone` 한 줄이 나옵니다 |
| `strata: wizard header failed — …No module named 'yaml'` | 훅이 키트의 가상 환경이 아닌 python 으로 돌았습니다. 키트 폴더에서 `uv sync` 를 하거나 `STRATA_PYTHON` 을 키트의 `.venv/bin/python` 으로 정합니다. 이 프로젝트에서는 3 레슨의 `--answer runtime=uv-venv` 로 만든 `.strata/kit/runtime/README.ko.md` 대로 적용해도 됩니다 |
| 에이전트가 머리말 없이 바로 답한다 | "using-strata 부터" 라고 말합니다. 그래도 같으면 `AGENTS.md`·`CLAUDE.md` 가 있는 폴더에서 세션을 열었는지 확인합니다 |

## 다음 레슨

[5. 기획에서 명세로](05-plan-to-spec.md) — 붙여 넣은 회의 메모를 사실 목록으로 나누고, 끝났을 때 참이어야 할 것을 명세로 씁니다.
