---
title: 첫 프로젝트에 지침 만들기
status: ready   # draft | ready — ready 만 공개된다
---

# 첫 프로젝트에 지침 만들기

## 요약

[설치](01-install.md)를 마치고 자기 프로젝트에 strata-kit 을 처음 적용하려는 사람을 위한 문서입니다. 다 따라 하면 프로젝트에 에이전트가 읽는 지침 파일이 생기고, 각 파일이 무슨 일을 하는지 알게 됩니다.

지침은 [마법사](../glossary.md)(`tools/wizard.py`)가 만듭니다. 마법사가 프로젝트를 진단하고, 이 프로젝트에 맞는 [추천 카드](../glossary.md)(일하는 규칙 한 개를 적은 파일)를 골라 제안서를 만듭니다. 사람이 제안서를 읽고 승인하면 마법사가 지침 파일(`AGENTS.md`, `CLAUDE.md`)과 설정 파일을 만들고, 마지막으로 그 결과를 점검합니다. 순서는 진단 → 제안 → 승인 → 생성 → 점검이고, 승인 없이는 아무 지침도 만들어지지 않습니다.

## 준비물

- [설치](01-install.md)를 마친 상태(플러그인이 설치되어 있고, `STRATA_VAULT` 가 vault 를 가리킴)
- 지침을 만들 프로젝트. git 저장소여야 합니다
- vault 안의 프로젝트 자리. 설치 스크립트에 `--project <이름>` 을 주면 만들어집니다. 이미 있는 파일은 건드리지 않습니다

가장 쉬운 길은 그 프로젝트에서 세션을 열고 에이전트에게 "이 프로젝트에 strata 지침을 세팅해 줘" 라고 말하는 것입니다. 플러그인의 마법사 스킬이 아래 다섯 단계를 같은 순서로 밟고, 고를 것이 생길 때마다 여러분에게 묻습니다. 지침의 언어도 이때 정합니다 — "한국어로" 라고 덧붙이면 지침과 스킬이 한국어로 만들어집니다. 이 문서는 무엇이 일어나는지 보이도록 각 단계를 명령으로 적었습니다. 명령은 `"$STRATA_PYTHON" "$STRATA_KIT/…"` 로 적었고, 두 값은 Claude Code 세션이면 플러그인이 설정하며 세션 밖에서는 `sh <plugin>/hooks/run.sh where` 가 보여 줍니다([설치](01-install.md)의 "키트 명령을 직접 돌릴 때").

## 절차

아래 명령은 프로젝트 폴더에서 실행한다고 보고 `.` 을 씁니다. 마법사는 `--apply` 를 주지 않으면 결과를 보여 주기만 하고 아무것도 쓰지 않습니다.

1. **진단.** 마법사가 파일을 보고 맞는 [프로필](../glossary.md)(스택마다 묶어 둔 카드 선택과 레이어 지도)을 찾고, 지금 항상 읽히는 지침의 크기를 재고, 카드를 고르는 데 필요한 질문을 나열합니다. 다음 단계에서 무엇을 골라야 하는지 알려고 이 출력을 봅니다.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" diagnose . --apply
   ```

   `matched_profiles` 가 비어 있으면 맞는 스택 프로필이 없다는 뜻이고, 이때는 공통 지침만 쓰는 `core.generic` 을 고릅니다. `open_questions` 의 항목은 다음 단계에서 답합니다.

2. **제안.** 프로필을 고르고 진단이 낸 질문에 답하면 제안서 `.strata/kit/proposal.yaml` 이 만들어집니다. 아래 예는 혼자서 몇 년 동안 쓸 개인 프로젝트를 가정한 답이고, 검사 등급은 처음 권하는 대로 모두 `advisory` 로 둡니다.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" recommend . \
       --profile core.generic --uses-vault yes --domain personal --harness claude --locale ko \
       --answer team_size=1 --answer lifetime=years --answer cross_domain_writes=0 \
       --answer shared_envs=none --answer runtime=uv-venv \
       --enforce layers=advisory --enforce naming=advisory --enforce rules=advisory --enforce links=advisory \
       --apply
   ```

   `--locale` 은 지침과 스킬의 언어입니다(`en` `ko` `ja` `zh` `es` `fr`). 출력은 어떤 카드가 왜 켜지고 꺼졌는지를 한 줄씩 보여 줍니다. 무엇을 승인하게 되는지 알려고 이 출력을 읽고, 각 줄 앞 기호로 판정을 구분합니다.

   - `=` 는 사실로 정해진 것입니다. 예를 들어 vault 를 쓴다고 답하면 vault 관련 조건부 카드가 켜지고, 오케스트레이터를 쓰지 않으면 그 카드는 빠집니다.
   - `?` 는 여러분이 정할 수 있는 것입니다. 채택형 must 카드, 검사 등급, 아직 답하지 않은 질문이 여기에 나옵니다.

   선택을 바꾸려면 같은 명령에 `--adopt <카드>`, `--decline <카드>=<사유>`, `--waive <should 카드>=<사유>`, `--enforce <묶음>=<등급>` 을 더해 다시 실행합니다. 끄거나 거절할 때는 사유를 함께 적습니다. 다음 사람이 왜 그렇게 정했는지 알 수 있어야 하기 때문입니다. 처음에는 검사 등급을 모두 `advisory` 로 두기를 권합니다. `--enforce` 로 적지 않은 묶음은 block 으로 취급되고(`coverage`·`stages` 만 advisory), 출력의 `? enforcement:` 줄이 지금 정해진 등급을 보여 줍니다([검사와 등급](../concepts/grades-and-checks.md)).

3. **승인.** `.strata/kit/proposal.yaml` 을 열어 읽고, 맨 아래의 `approved: false` 를 `approved: true` 로 바꿉니다. 이 한 줄이 지침에 무엇이 들어갈지를 사람이 정했다는 기록이 됩니다. 승인하기 전에 생성하려고 하면 마법사가 거절합니다.

4. **생성.** 승인한 제안서대로 지침 파일과 설정 파일을 씁니다. 만들어지는 파일은 아래 표에 정리했습니다.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" generate . --apply
   ```

5. **점검.** 만든 지침이 예산 안에 있고 스킬로 제대로 이어지는지 확인합니다. 읽기만 하는 명령입니다.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" verify .
   ```

출력 전체와 각 줄의 뜻은 [투어의 지침 만들기 레슨](../tour/common/03-guidance.md)에서 실제 예로 볼 수 있습니다.

### 새로 생긴 파일

| 파일 | 하는 일 |
|---|---|
| `AGENTS.md` | 계약입니다. 승인한 must 카드의 한 줄 요약, should 카드 목록, 레이어와 검사 등급, 기록이 놓이는 자리가 들어 있고, Claude Code·Codex 와 다른 에이전트가 모두 이 파일을 읽습니다 |
| `CLAUDE.md` | Claude Code 를 위한 색인입니다. "`AGENTS.md` 를 먼저 읽어라", 지식 기반과 최신 핸드오프의 위치, 설치된 훅의 표만 담습니다 |
| `.strata/profile.yaml` | 배치 매니페스트. 프로젝트 id, 배치(embedded·detached), 프로필, 업무·개인 구분, `--enforce` 로 정한 검사 등급이 적힙니다 |
| `.strata/kit/diagnosis.yaml` | 진단 결과. `diagnose --apply` 가 씁니다 |
| `.strata/kit/proposal.yaml` | 여러분이 승인한 제안서. 다음에 `recommend` 를 다시 돌리면 이것은 그대로 두고 `proposal.next.yaml` 을 옆에 만듭니다 |
| `.strata/kit/registry.yaml` | 이 프로젝트의 스킬 라우팅 층. 키트와 프로필의 경로 위에 프로젝트의 경로를 더하거나 덮어씁니다 |
| `.strata/kit/runtime/` | 키트가 이 프로젝트에서 쓸 Python 과 환경 변수를 셸·Claude Code·MCP 서버에 붙여 넣을 조각. 마법사는 홈 디렉터리의 파일을 직접 고치지 않습니다. 지금은 `runtime=uv-venv` 를 고르면 조각의 `STRATA_PYTHON` 이 키트 폴더 안의 `.venv` 를 가리키는데, 플러그인으로 설치했다면 그 폴더가 없고 키트 환경은 `~/.strata/runtime/<id>` 에 있습니다. 플러그인을 쓰는 동안에는 세션이 두 값을 넘겨 주므로 이 조각을 붙여 넣지 않아도 됩니다 |
| `.gitignore` | 기계마다 다른 세션 상태(`.strata/local/`)가 커밋되지 않도록 한 줄이 더해집니다 |

`quilt-` 로 시작하는 파일은 선택 어댑터인 오케스트레이터 Quilt 용입니다. 쓰지 않으면 무시해도 됩니다.

`AGENTS.md` 와 `CLAUDE.md` 는 생성물입니다. 손으로 고치지 말고, 바꾸고 싶으면 `recommend` 를 다시 돌려 승인하고 `generate` 합니다.

## 끝났는지 확인

`verify` 의 출력에서 세 가지를 봅니다.

```text
budget: ok
approved_musts: 12
trigger_samples: 8/8
```

- `budget: ok` — 항상 읽히는 두 파일의 합이 예산(12KB) 안에 있습니다.
- `approved_musts` — 승인한 must 카드 수입니다. 고른 답에 따라 달라집니다.
- `trigger_samples` — "핸드오프", "다 됐어?" 같은 표본 문장이 모두 알맞은 스킬로 갔습니다.

그리고 이 프로젝트에서 Claude Code 를 열면, 설치 때 보였던 '마법사부터 돌리라' 는 안내 대신 프로젝트 이름과 must 카드가 담긴 머리말이 나옵니다.

## 다음에 읽을 것

- [첫 세션](03-first-session.md) — 머리말을 읽고, 일을 맡기고, 핸드오프로 닫습니다.
- 팀 저장소라면 먼저 [팀 저장소에서 혼자 쓰기](../guides/use-in-a-team-repo-alone.md)를 읽으세요.
- 프로필 고르기와 채택형 카드는 [프로젝트에 도입하기](../guides/set-up-a-project.md)에서 더 자세히 다룹니다.
