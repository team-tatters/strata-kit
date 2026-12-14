---
title: "3. 지침 만들기"
sidebar: { order: 3 }
status: ready   # draft | ready — ready 만 공개된다
---

# 3. 지침 만들기

## 이 레슨에서 할 일

1·2 레슨에서 키트와 vault 를 준비했습니다. 이제 예시 저장소 `shop-docs` 를 만들고, 에이전트가 세션마다 읽을 **지침
파일**(`AGENTS.md`, `CLAUDE.md`)을 넣습니다. 지침 파일은 "이 프로젝트에서 에이전트가 지킬 규칙" 을 적은 계약서입니다.

지침은 **마법사**(`tools/wizard.py`)가 만듭니다. 마법사는 프로젝트를 진단하고, 규칙을 한 장씩 적은 **카드** 가운데
이 프로젝트에 맞는 것을 골라 제안합니다. 카드에는 강도가 있어서, must 는 반드시 지키고 should 는 이유를 적고 끌 수
있습니다. 파일은 **여러분이 제안을 읽고 승인한 뒤에만** 만들어집니다. 승인 없이 지침이 바뀌는 일은 없습니다.

이 레슨을 마치면 마법사의 네 단계(진단 → 제안 → 승인 → 생성과 점검)를 직접 돌려 보고, 제안서의 각 줄이 무엇을 묻는지
읽을 수 있게 됩니다.

## 해 보기

먼저 예시 저장소를 만듭니다. README 하나와 내용이 비어 있는 환불 안내 문서 하나뿐인 작은 저장소입니다.

```sh
$ mkdir -p ~/workspace/shop-docs && cd ~/workspace/shop-docs && git init
$ printf '# shop-docs\n\n주문·결제·환불 안내 문서.\n' > README.md
$ mkdir docs && printf '# 환불 정책\n' > docs/refund.md
$ git add -A && git commit -m init
```

평소에는 에이전트에게 이렇게 맡기면 됩니다.

```text
> 이 프로젝트에 strata 지침을 세팅해 줘
```

에이전트는 아래 네 단계를 대신 진행하면서 정할 것이 생길 때마다 여러분에게 묻습니다. 이 레슨에서는 각 단계에서 무슨
일이 일어나는지 보기 위해 직접 실행합니다.

### 1단계: 진단

마법사가 저장소를 훑어보고, 규칙을 고르는 데 필요한데 아직 모르는 사실을 질문으로 돌려줍니다. 질문마다 영어(`en:`)와
한국어(`ko:`) 문구가 함께 나오는데, 아래에는 한국어 줄만 옮겼습니다(줄임).

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" diagnose . --apply
```

```text
matched_profiles: {}
always_loaded_total: 0
budget_ok: true
open_questions:
- key: domain
  ko: 업무(회사) 프로젝트입니까, 개인 프로젝트입니까? 핸드오프와 지식이 갈 곳이 정해집니다.
- key: team_size
  ko: 이 프로젝트에 몇 명이 함께 일합니까?
- key: lifetime
  ko: 예상 수명은 몇 달, 몇 년, 아니면 일회성입니까?
- key: cross_domain_writes
  ko: 서로의 데이터를 쓰는 도메인 경계가 몇 개입니까?
- key: shared_envs
  ko: 공유 환경(dev·stage·prod)은 무엇이 있습니까?
- key: harnesses
  ko: 어떤 하네스를 씁니까(Claude Code, Codex, Quilt)?
- key: runtime
  ko: 'kit 이 모든 실행 경로에서 같은 python 으로 돌게 무엇을 쓸까요? …'

wrote ~/workspace/shop-docs/.strata/kit/diagnosis.yaml
```

- `matched_profiles: {}` — **프로필**은 스택(Next.js, Kotlin·Spring 등)마다 미리 묶어 둔 카드 선택과 검사 설정입니다.
  Markdown 만 있는 저장소라 맞는 스택 프로필이 없습니다. 이럴 때는 공통 지침만 쓰는 `core.generic` 을 고릅니다.
- `always_loaded_total: 0` — 세션마다 항상 읽히는 지침의 크기(바이트)입니다. 아직 지침이 없으니 0 입니다.
- `open_questions` — 규칙을 고르는 데 필요한 사실입니다. 질문의 하네스는 에이전트를 돌리는 앱(Claude Code, Codex 등)을
  말합니다. 다음 단계에서 이 질문들에 답합니다.

### 2단계: 제안

질문에 답하면서 제안서를 만듭니다. 대부분은 `--answer 키=값` 으로 답하고, 자주 쓰는 사실 몇 가지는 전용 옵션이
있습니다(`--uses-vault`, `--domain`, `--harness`). 여기서는 1인 개인 프로젝트로, vault 를 쓰고, Claude Code 로 일하며,
몇 년 쓸 문서라고 답합니다.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" recommend . \
    --profile core.generic --uses-vault yes --domain personal --harness claude --locale ko \
    --answer team_size=1 --answer lifetime=years --answer shared_envs=none --answer runtime=uv-venv \
    --apply
```

```text
proposal: 19 cards (12 must), 0 waived, 0 problems → ~/workspace/shop-docs/.strata/kit/proposal.yaml
  facts: uses_vault True, uses_quilt False, domain_work False
  = rec.decision.orchestrator-decisions-flow-to-records: not loaded (condition uses_quilt)
  = rec.kb.generated-views: loaded (condition uses_vault)
  = rec.kb.link-currency: loaded (condition uses_vault)
  ? rec.data.soft-delete-only: not adopted — “삭제는 소프트 삭제만” 카드를 이 프로젝트의 must 로 채택합니까? …
  ? rec.kb.covers-owner: adopted (default from fact:uses_vault) — “바뀐 코드에는 소유 문서가 있다” …
  ? rec.kb.session-records-in-vault: adopted (default from fact:uses_vault) — “세션 기록은 코드 저장소가 아니라 vault 에 둔다” …
  ? rec.placement.minimal-strata-in-code-repo: not adopted — “코드 저장소에는 팀이 실행하는 것만 둔다” …
  ? rec.workflow.worktree-only-with-consent: not adopted — “작업 트리는 사용자 동의가 있을 때만” …
  ? enforcement: none declared — undeclared families are block (coverage, stages: advisory) …
  = answer team_size: 1 (no reason given: --because)
  …
  ? cross_domain_writes: not answered (--answer cross_domain_writes=…)
```

첫 줄이 요약입니다. 카드 19장을 제안했고 그중 12장이 must 이며, 제안서는 `.strata/kit/proposal.yaml` 에 저장됐습니다.
그 아래 줄은 머리의 기호로 읽습니다.

| 기호 | 뜻 | 이 예시에서 |
|---|---|---|
| `=` | 여러분의 답이나 사실로 이미 정해진 것 | vault 를 쓴다고 답했으니 vault 관련 카드 둘이 켜졌고, Quilt 를 쓰지 않으니 오케스트레이터 카드는 빠졌습니다 |
| `?` | 여러분이 바꿀 수 있는 것 | 채택할지 고르는 must 카드 다섯, 검사 등급 선언, 아직 답하지 않은 질문 |

채택 여부를 바꾸려면 같은 명령에 `--adopt rec.data.soft-delete-only` 나 `--decline rec.kb.covers-owner=이유` 를 더해
다시 실행합니다. 거절할 때는 이유를 꼭 적습니다 — 다음 사람이 왜 그렇게 정했는지 알 수 있도록. 답에도
`--because team_size=이유` 로 이유를 붙일 수 있고, 붙이지 않으면 위처럼 `no reason given` 이 표시됩니다.

### 3단계: 승인

`.strata/kit/proposal.yaml` 을 열어 읽고, 맨 아래의 `approved: false` 를 `approved: true` 로 바꿉니다. 이 한 줄이
"사람이 읽고 받아들였다" 는 표시입니다. 승인하기 전에 파일을 만들려고 하면 마법사가 거절합니다.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" generate . --apply
proposal.yaml is not approved (set approved: true after the user reviews it); use --out <dir> for a review copy
```

### 4단계: 생성과 점검

승인했으면 지침 파일을 만들고(`generate`), 만들어진 지침이 기준에 맞는지 점검합니다(`verify`).

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" generate . --apply
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" verify .
```

## 이렇게 보이면 된 것

`generate` 는 쓴 파일을 한 줄씩 보여 줍니다. 저장소 맨 위의 `AGENTS.md`·`CLAUDE.md` 와 `.strata/` 아래 설정 파일들입니다.
첫 줄은 이 세션의 로컬 상태 폴더(`.strata/local/`)를 `.gitignore` 에 넣었다는 뜻입니다. `runtime/` 아래 파일의 크기는
경로가 들어 있어 기계마다 조금씩 다릅니다.

```text
updated .gitignore: .strata/local/ (session state stays untracked)
wrote AGENTS.md (3718 B)
wrote CLAUDE.md (1664 B)
wrote .strata/profile.yaml (136 B)
wrote .strata/kit/registry.yaml (1139 B)
wrote .strata/kit/quilt-charter.ko.md (1279 B)
wrote .strata/kit/quilt-piece.ko.md (863 B)
wrote .strata/kit/runtime/env.sh (608 B)
wrote .strata/kit/runtime/claude-settings.json (768 B)
wrote .strata/kit/runtime/mcp.json (686 B)
wrote .strata/kit/runtime/launchd-environment.plist.xml (950 B)
wrote .strata/kit/runtime/README.ko.md (964 B)
```

`verify` 는 지침이 실제로 쓸 만한지 확인합니다. 요점만 옮기면 이렇습니다(줄임).

```text
always_loaded_total: 5382
budget_bytes: 12288
budget: ok
…
approved_musts: 12
sample:set up guidance for this project: strata.init-wizard (expected strata.init-wizard)
sample:write the acceptance criteria: strata.spec (expected strata.spec)
sample:handoff: strata.handoff (expected strata.handoff)
sample:is it done? verify: strata.verify (expected strata.verify)
```

`budget: ok`, `approved_musts: 12`, 그리고 모든 `sample:` 줄에서 앞의 스킬과 괄호 안의 기대한 스킬이 같으면 된 것입니다.

## 무슨 일이 일어났나

- **`AGENTS.md` 가 계약입니다.** 승인한 must 카드 12장과 should 카드, 프로젝트 사실이 들어 있고, Claude Code·Codex 등
  어떤 에이전트든 이 파일을 읽습니다. **`CLAUDE.md`** 는 Claude Code 를 위한 짧은 색인으로, "`AGENTS.md` 를 먼저
  읽어라" 와 지식 기반 위치, 훅 목록만 담습니다.
- **크기 예산이 있습니다.** 두 파일은 세션마다 항상 읽히므로 합쳐서 12KB(`budget_bytes: 12288`)를 넘지 않게 만들어집니다.
  긴 규칙 본문은 링크로 두고 필요할 때만 읽습니다. 이 예시는 5382 바이트입니다.
- **`sample:` 줄은 말이 알맞은 스킬로 가는지의 시험입니다.** "핸드오프", "다 됐어?" 같은 말이 그 일을 맡는 스킬로
  연결되는지 확인한 결과입니다. 다음 레슨에서 이 경로로 실제 일을 맡깁니다.
- **`.strata/kit/runtime/`** 에는 이 프로젝트에서 키트가 쓸 Python 과 환경 변수 설정이 있습니다. 2단계의
  `--answer runtime=uv-venv` 에 따라 만들어졌습니다.
- **승인한 제안서는 덮어쓰지 않습니다.** 나중에 키트의 카드가 바뀌어 다시 `recommend` 하면, 승인한 `proposal.yaml` 은
  그대로 두고 새 제안을 `proposal.next.yaml` 로 옆에 만듭니다. 둘을 비교해 옮긴 뒤 다시 승인합니다.

카드와 강도에 대한 자세한 설명은 [카드와 기본 규칙](../../concepts/cards-and-constitution.md)에 있습니다.

## 막히면

| 보이는 것 | 할 일 |
|---|---|
| `proposal.yaml is not approved` | 3단계로 돌아가 제안서를 읽고 `approved: true` 로 바꿉니다 |
| `budget: FAIL` (`AGENTS.md+CLAUDE.md … B > 12,288 B`) | 지침이 12KB 를 넘었습니다. 이 프로젝트에 필요 없는 should 카드를 `--waive 카드=이유` 로 끄고 다시 제안합니다 |
| 여러 프로필이 맞는다는 질문 | 주로 쓰는 스택 하나를 `--profile` 로 고릅니다 |
| 검토만 하고 아직 저장소에 쓰고 싶지 않다 | `--apply` 대신 `--out /tmp/review` 로 다른 폴더에 만들어 봅니다 |

## 다음 레슨

[4. 첫 세션](04-first-session.md) — `shop-docs` 에서 Claude Code 를 열고, 머리말을 읽고, 첫 일을 맡깁니다.
