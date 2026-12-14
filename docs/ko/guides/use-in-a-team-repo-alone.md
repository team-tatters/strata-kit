---
title: 팀 저장소에서 혼자 쓰기
status: ready   # draft | ready — ready 만 공개된다
---

# 팀 저장소에서 혼자 쓰기

## 요약

이 문서는 팀이 함께 쓰는 저장소에서, 팀은 아직 strata-kit 을 쓰지 않지만 나 혼자 먼저 써 보고 싶은 사람을 위한
것입니다. 다 읽고 나면 저장소에 아무것도 커밋하지 않은 채 키트를 쓰고, 나중에 팀이 채택하면 지침을 저장소로 옮길 수
있습니다.

팀이 아직 strata-kit 을 채택하지 않은 저장소에서는 **detached** 배치로 씁니다. 프로젝트 지침(결정 레코드, 배치
매니페스트, 생성된 지침의 원본)과 작업 이력(핸드오프, 태스크)이 모두 vault 에 놓이고, 저장소에는 아무것도 커밋하지
않습니다. 작업하는 기계의 저장소 폴더에는 지침 파일이 생기지만, git 이 보지 못하게 로컬에서만 제외됩니다. 나중에 팀이
채택하면 vault 에 있던 지침을 저장소의 `.strata/` 로 옮겨 **embedded** 배치로 바꿉니다.

## 준비물

- [설치](../getting-started/01-install.md)를 마친 기계와 vault.
- 팀 저장소의 로컬 클론. **폴더 이름이 vault 의 프로젝트 이름과 같아야 합니다.** 키트는 저장소 폴더 이름으로
  `$STRATA_VAULT/projects/<이름>/strata/profile.yaml` 을 찾아 detached 프로젝트임을 알아냅니다.
- 이 저장소에 strata 파일이 하나도 커밋되어 있지 않은 상태.

이 문서의 키트 명령은 `"$STRATA_PYTHON" "$STRATA_KIT/…"` 로 적었습니다. 두 값은 Claude Code 세션이면 플러그인이 설정하고, 세션 밖에서는 `sh <plugin>/hooks/run.sh where` 가 보여 줍니다([설치](../getting-started/01-install.md)).

## 절차

1. **vault 에 detached 프로젝트를 만듭니다.**

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" vault-init "$STRATA_VAULT" --project shop-web --detached
   ```

   보통의 프로젝트 자리(세션 기록, 태스크, 지식 문서 폴더)와 함께 `projects/shop-web/strata/profile.yaml` 이 생깁니다. 이 파일이 "이 프로젝트의 지침은 vault
   에 있다" 는 선언입니다.

   ```yaml
   profile: detached
   project: shop-web
   ```

2. **마법사를 업무 프로젝트로 돌립니다.** `--domain work` 로 답하면 "코드 저장소에는 팀이 실행하는 것만 둔다"
   (`rec.placement.minimal-strata-in-code-repo`) 카드가 채택된 채 제안됩니다.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" recommend ~/workspace/shop-web \
       --profile core.generic --uses-vault yes --domain work --harness claude --locale ko --apply
   ```

   제안서(`.strata/kit/proposal.yaml`)를 읽고 `approved: true` 로 바꾼 뒤 생성합니다. 출력에서 볼 것은 무엇이 vault 에
   쓰였고 무엇이 저장소 폴더에만 남는지입니다.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" generate ~/workspace/shop-web --apply
   ```

   ```text
   updated detached manifest $STRATA_VAULT/projects/shop-web/strata/profile.yaml: kit_profile: core.generic, domain: work
   updated .git/info/exclude (local only): AGENTS.md, CLAUDE.md, .strata/* except profile.yaml
   wrote AGENTS.md (4216 B)
   wrote canonical $STRATA_VAULT/projects/shop-web/strata/AGENTS.md
   wrote CLAUDE.md (1769 B)
   wrote canonical $STRATA_VAULT/projects/shop-web/strata/CLAUDE.md
   …
   ```

   마법사가 한 일은 세 가지입니다. 배치 매니페스트에 프로필과 영역을 더했고, `AGENTS.md`·`CLAUDE.md` 의 원본을 vault
   에 썼으며, 저장소 폴더의 사본과 `.strata/` 를 `.git/info/exclude` 에 적었습니다. 이 파일은 커밋되지 않는 로컬
   제외 목록이라 팀원에게는 아무 흔적도 보이지 않습니다.

3. **(선택) 전역 제외에도 적어 둡니다.** 여러 저장소에서 같은 방식으로 쓴다면 git 의 전역 제외 파일
   `~/.config/git/ignore` 에 `.strata/` 를 한 줄 더해 두면 저장소마다 신경 쓸 일이 줄어듭니다. 팀 저장소의
   `.gitignore` 는 고치지 않습니다. 그것도 커밋이기 때문입니다.

4. **평소처럼 일합니다.** 결정을 기록하면 레코드가 vault 의 `projects/shop-web/strata/decisions/` 에, 핸드오프와
   태스크는 `projects/shop-web/sessions/`·`tasks/` 에 쓰입니다. 저장소의 git 에는 아무것도 잡히지 않습니다. 다른 기계에서는
   vault 를 받아 오고 같은 이름으로 클론하면 결정과 기록이 그대로 이어집니다. 저장소 폴더의 지침 사본은 vault 의
   원본에서 복사하거나 그 기계에서 마법사를 다시 돌려 만듭니다.

어디에 무엇이 놓이는지는 이렇게 정리됩니다.

| 무엇 | 놓이는 곳 | 커밋되는 곳 |
|---|---|---|
| 배치 매니페스트 `profile.yaml` | vault `projects/<p>/strata/` | vault |
| 결정 레코드와 인덱스 | vault `projects/<p>/strata/decisions/` | vault |
| `AGENTS.md`·`CLAUDE.md` 원본 | vault `projects/<p>/strata/` | vault |
| `AGENTS.md`·`CLAUDE.md` 사본, `.strata/kit/` | 저장소 폴더 | 없음(로컬 제외) |
| 핸드오프·태스크·지식 문서 | vault `projects/<p>/` | vault |

### 팀이 채택하면 embedded 로 옮기기

팀이 키트를 쓰기로 정했다면 지침을 저장소로 옮겨 코드와 함께 리뷰되게 합니다. 이 옮김에는 전용 명령이 없으므로 아래
순서로 손으로 합니다.

1. 팀이 채택했다는 사실을 결정으로 기록합니다. 마법사도 저장소에 추적되는 strata 파일을 보면 "팀 채택은 결정으로
   기록해야 한다" 고 경고합니다.
2. vault 의 `projects/<p>/strata/` 에 있는 `decisions/`(안의 `.lock` 파일은 빼고)와 `decisions.yaml`, 그리고 있다면
   `layer-map.yaml`·`constraint-registry.yaml`·`gate-overrides.yaml` 을 저장소의 `.strata/` 로 옮깁니다.
3. vault 의 `projects/<p>/strata/profile.yaml` 을 치웁니다. 이 파일이 남아 있으면 키트가 계속 detached 로 읽습니다.
4. 마법사를 다시 돌리며 배치 카드를 이유와 함께 거절합니다.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" recommend ~/workspace/shop-web \
       --profile core.generic --uses-vault yes --domain work --locale ko \
       --decline "rec.placement.minimal-strata-in-code-repo=팀이 키트를 채택했다" \
       --enforce layers=advisory --enforce naming=advisory --enforce rules=advisory --apply
   ```

   `--enforce` 를 빼면 새 `.strata/profile.yaml` 에 `enforcement:` 가 없어 `layers`·`naming`·`rules` 가 모두 `block` 이
   됩니다. 팀이 쓰는 검사 묶음을 모두 적어 두는 이유는 [프로젝트에 도입하기](set-up-a-project.md)의 3단계와 같습니다.

   이미 승인한 제안서는 그대로 두고 `proposal.next.yaml` 이 옆에 생깁니다. 읽어 본 뒤 `proposal.yaml` 로 바꾸고 다시
   승인한 다음 `generate --apply` 를 돌립니다. 이번에는 `.strata/profile.yaml` 이 저장소에 쓰입니다.
5. `.git/info/exclude` 에서 마법사가 적은 다섯 줄(`# strata-kit adapters stay local …`, `AGENTS.md`, `CLAUDE.md`,
   `.strata/*`, `!.strata/profile.yaml`)을 지우고, 전역 제외에 `.strata/` 를 적었다면 그것도 지웁니다. 업무
   프로젝트에서는 `generate` 가 아직 추적되지 않은 지침 파일을 다시 로컬 제외에 적으므로, 이 단계는 커밋 직전에 합니다.
6. 저장소 `.gitignore` 에 `.strata/local/` 과 `.strata/cowork/` 를 더합니다. 기계마다 달라지는 런타임 상태입니다.
   `.strata/kit/runtime/` 도 기계의 절대 경로가 들어 있으므로 커밋하지 않는 편이 낫습니다.
7. `AGENTS.md`, `CLAUDE.md`, `.strata/` 를 커밋해 팀의 리뷰를 받습니다. 그다음부터 `generate` 는 추적되는 파일을
   건드리지 않고 경고만 남깁니다.

## 끝났는지 확인

- detached 로 쓰는 동안 저장소에서 `git status --short` 가 아무것도 보이지 않습니다. 이 줄이 팀원에게 흔적이 남지
  않았다는 확인입니다.
- `"$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" header <저장소>` 의 첫 줄에 프로젝트 이름과 프로필이 보입니다. 세션을 열면 같은
  줄이 머리말로 뜹니다.
- 결정을 하나 기록했을 때 레코드 경로가 vault 의 `projects/<p>/strata/decisions/` 로 나옵니다.
- embedded 로 옮긴 뒤에는 생성된 `AGENTS.md` 의 "파일 자리" 절이 배치 `embedded` 를 말합니다.

## 다음에 읽을 것

- [기록이 놓이는 곳](../concepts/where-records-live.md) — 세 Tier 와 embedded·detached 의 차이
- [프로젝트에 도입하기](set-up-a-project.md) — 마법사 단계와 채택형 카드
- [핸드오프와 이어 가기](handoff-and-resume.md) — vault 만으로 기계를 옮겨 이어 가기
