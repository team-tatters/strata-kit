---
title: 프로젝트에 도입하기
status: ready   # draft | ready — ready 만 공개된다
---

# 프로젝트에 도입하기

## 요약

이 문서는 키트를 설치한 뒤 자기 프로젝트(새 프로젝트든 코드가 이미 많은 프로젝트든)에 strata-kit 을 들이려는 사람을
위한 것입니다. 다 읽고 나면 프로젝트에 지침 파일이 생기고, 모든 검사가 기록만 하는 상태로 돌기 시작합니다. 처음이라면
연습용 폴더로 따라 하는 [첫 프로젝트에 지침 만들기](../getting-started/02-first-project.md)를 먼저 해 보세요.

프로젝트에 strata-kit 을 들이는 일은 마법사의 네 단계(진단 → 제안 → 승인 → 생성과 점검)를 한 번 도는 것입니다. 새
프로젝트든 코드가 이미 많은 프로젝트든 절차는 같고, 다른 점은 두 가지입니다. 기존 프로젝트는 마법사가 파일을 보고 맞는
프로필을 찾아 주고, 도입 전부터 있던 빈틈을 기준선([용어](../glossary.md))으로 저장해 두어야 첫날부터 검사가 일을
막지 않습니다. 어느 쪽이든
모든 검사는 `advisory`(기록만 하고 막지 않음)로 시작하고, 숫자를 본 뒤에 [등급을 올립니다](promote-a-grade.md).

## 준비물

- [설치](../getting-started/01-install.md)를 마친 기계. `STRATA_KIT`·`STRATA_VAULT` 가 잡혀 있고 vault 가 있습니다.
- vault 안에 이 프로젝트의 자리. 없으면 `"$STRATA_PYTHON" "$STRATA_KIT/kb" vault-init "$STRATA_VAULT" --project <이름>` 으로
  만듭니다. 이미 있는 파일은 덮어쓰지 않습니다.
- 이 저장소에 strata 파일을 커밋해도 되는지에 대한 답. 팀이 아직 채택하지 않은 공유 저장소라면 이 문서 대신
  [팀 저장소에서 혼자 쓰기](use-in-a-team-repo-alone.md)를 따르세요.

이 문서의 키트 명령은 `"$STRATA_PYTHON" "$STRATA_KIT/…"` 로 적었습니다. 두 값은 Claude Code 세션이면 플러그인이 설정하고, 세션 밖에서는 `sh <plugin>/hooks/run.sh where` 가 보여 줍니다([설치](../getting-started/01-install.md)).

## 절차

에이전트에게 "이 프로젝트에 strata 지침을 세팅해 줘"라고 하면 `strata.init-wizard` 스킬이 아래 단계를 대신 진행하면서
정할 것이 있을 때마다 묻습니다. 직접 실행해도 결과는 같습니다.

1. **진단합니다.** 마법사가 저장소의 파일로 프로필을 찾고, 에이전트가 세션마다 항상 읽는 지침의 크기를 재고, 규칙을
   고르는 데 필요한 질문을 냅니다.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" diagnose <project> --apply
   ```

   기존 Next.js 저장소라면 이렇게 나옵니다. `matched_profiles` 는 맞은 프로필과 그 근거입니다. 여기서는
   `package.json` 에 `next` 가 있어서 `frontend.next-web` 이 맞았습니다. 아래 두 줄은 지금 항상 읽히는 지침의 크기와,
   그것이 한도 안에 있는지입니다.

   ```text
   matched_profiles:
     frontend.next-web:
     - content:package.json~"next"
   always_loaded_total: 0
   budget_ok: true
   open_questions:
   # … 이하 줄임
   ```

2. **프로필을 고릅니다.** 새 프로젝트나 문서만 있는 저장소에서는 `matched_profiles: {}` 가 나옵니다. 이때는 공통
   지침만 쓰는 `core.generic` 을 고르거나, 앞으로 쓸 스택의 프로필을 고릅니다. 여러 프로필이 맞으면 주 스택 하나를
   고릅니다. 프로필은 카드 묶음과 레이어 규칙, 검사기
   템플릿을 함께 가져옵니다. 지금 있는 프로필과 그 상태(실제 프로젝트에서 검사기가 돌아 본 `active`, 아직 그렇지 않은
   `draft`)는 [프로필](../reference/profiles.md)에서 봅니다.

3. **제안을 만들고 질문에 답합니다.** 처음에는 쓰는 검사 묶음을 모두 `advisory` 로 적습니다. 마법사가 받는 검사 묶음
   이름은 `layers`, `naming`, `rules`, `coverage`, `links`, `stages` 입니다.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" recommend <project> \
       --profile frontend.next-web --uses-vault yes --domain personal --harness claude --locale ko \
       --answer team_size=1 --answer lifetime=years --answer shared_envs=none --answer runtime=uv-venv \
       --enforce layers=advisory --enforce naming=advisory --enforce rules=advisory \
       --apply
   ```

   선언하지 않은 묶음은 `block` 이 됩니다. `coverage`·`stages`·`boundaries` 만 선언하지 않아도 `advisory` 입니다. 기존
   프로젝트에서 이미 돌던 검사기가 도입 첫날 일을 멈추게 하지 않으려면 쓰는 묶음을 모두 적어 두세요. 나머지 옵션
   (`--uses-vault`, `--domain`, `--answer` 등)은 진단이 낸 질문에 대한 답입니다.

4. **채택형 카드에 답합니다.** 제안 출력에서 `?` 로 시작하는 줄은 여러분이 정할 것입니다. 그중 "이 프로젝트의 must 로
   채택합니까?" 라고 묻는 카드가 채택형 카드(채택하면 이 프로젝트에서 must 가 되는 카드)이고, 지금은 다섯 장입니다.

   | 카드 | 묻는 것 | 처음 제안되는 값 |
   |---|---|---|
   | `rec.data.soft-delete-only` | 도메인 데이터를 물리 삭제하지 않고 삭제 표시만 하는가 | 백엔드 프로필(Kotlin·Spring, Go 서비스, NestJS)이면 채택 |
   | `rec.kb.covers-owner` | 바뀐 코드마다 그것을 소유하는 문서가 있는가 | vault 를 쓰면 채택 |
   | `rec.kb.session-records-in-vault` | 세션 기록을 코드 저장소가 아니라 vault 에 두는가 | vault 를 쓰면 채택 |
   | `rec.placement.minimal-strata-in-code-repo` | 코드 저장소에는 CI 가 돌리는 것만 두는가 | 업무 프로젝트(`--domain work`)면 채택 |
   | `rec.workflow.worktree-only-with-consent` | 작업 트리는 동의를 받은 뒤에만 만드는가 | 채택하지 않음 |

   바꾸려면 같은 명령에 `--adopt <카드>` 나 `--decline <카드>=<이유>` 를 더해 다시 실행합니다. 거절할 때는 이유를
   적습니다. 다음 사람이 왜 그렇게 정했는지 알 수 있게 하려는 것입니다. 모든 프로젝트에서 채택하고 싶은 카드는
   `~/.strata/config.yaml` 의 `wizard.adopt_cards` 에 적어 두면 처음부터 채택된 채 제안됩니다. 기본 규칙 여덟 장은
   묻지 않고 항상 켜지며, 켜져 있는 should 카드를 끄려면 `--waive <카드>=<이유>` 를 씁니다.

5. **승인합니다.** `.strata/kit/proposal.yaml` 을 열어 읽고 맨 아래 `approved: false` 를 `approved: true` 로 바꿉니다.
   승인하기 전에는 `generate` 가 거절합니다.

6. **생성하고 점검합니다.**

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" generate <project> --apply
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" verify <project>
   ```

   `generate` 는 `AGENTS.md`, `CLAUDE.md`, `.strata/profile.yaml`, 그리고 `.strata/kit/` 아래의 레지스트리와 실행 환경
   조각을 씁니다. 개인 프로젝트(`--domain personal`)라면 세션 상태가 커밋되지 않도록 저장소 `.gitignore` 에 `.strata/local/` 한 줄도
   더합니다(`updated .gitignore: .strata/local/`). `verify` 는 만든 지침을 다시 읽어 크기가 한도 안인지, 예시 요청이 맞는 스킬로 가는지를 점검합니다. 손으로 쓴 `AGENTS.md`·`CLAUDE.md` 가 이미 있으면 덮어쓰지 않고 남겨 둡니다. 각 파일이 하는 일은
   [첫 프로젝트에 지침 만들기](../getting-started/02-first-project.md)에서 설명합니다.

7. **기존 프로젝트라면 기준선을 저장합니다.** 지금 소유 명세가 없는 소스 파일을 기준선으로 남기면, 그 파일들은 명세가
   생길 때까지 등급을 받지 않고 "기준선" 으로만 셉니다.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" coverage-gate --project-dir <project> --write-baseline
   ```

   ```text
   기준선 저장: <project>/.strata/coverage-baseline.yaml — 소유 명세 없는 소스 1개
   ```

   출력의 숫자가 기준선에 든 파일 수입니다. vault 의 링크 위반에도 기준선이 필요하면 `"$STRATA_PYTHON" "$STRATA_KIT/kb" link-check --write-baseline` 을 함께 돌립니다.
   기준선은 [등급 올리기](promote-a-grade.md)에서 더 다룹니다.

8. **프로필에 검사기가 있으면 설치합니다.** 프로필의 `enforcement/` 폴더에 검사기 템플릿과 설치 안내가 있습니다.
   Next.js 는 dependency-cruiser, Kotlin·Spring 은 ArchUnit 입니다. 검사기를
   [기존 검사기 감싸기](wrap-an-existing-checker.md)대로 `kb enforce run` 으로 감싸 돌리면 실행마다 기록이 남습니다.

## 끝났는지 확인

- `verify` 출력에 `budget: ok` 와 승인한 must 카드 수(`approved_musts`)가 보이고, `sample:` 줄이 모두 기대한 스킬로
  갑니다.
- `.strata/profile.yaml` 의 `enforcement:` 에 쓰는 검사 묶음이 모두 `advisory` 로 적혀 있습니다.
- 프로젝트에서 새 세션을 열면 머리말 첫 줄에 프로젝트 이름과 프로필이 보입니다.
- 설치와 검사 기록은 언제든 `"$STRATA_PYTHON" "$STRATA_KIT/tools/doctor.py" <project>` 로 한 번에 볼 수 있습니다. 이 명령은 읽기만
  합니다.

## 다음에 읽을 것

- [검사와 등급](../concepts/grades-and-checks.md) — 왜 `advisory` 로 시작하는지
- [카드와 기본 규칙](../concepts/cards-and-constitution.md) — must·should 와 채택형 카드
- [등급 올리기](promote-a-grade.md) — 숫자를 보고 한 단계씩 올리는 절차
