---
title: 기록이 놓이는 곳
status: ready   # draft | ready — ready 만 공개된다
---

# 기록이 놓이는 곳

> 프로젝트에 키트를 들이기 전에, 키트가 만드는 파일이 어디에 쌓이고 무엇이 git 에 들어가는지 알고 싶은 사람을 위한 문서입니다. 다 읽으면 내 저장소에 무엇이 커밋되는지, 팀 저장소에서는 어떤 배치를 골라야 하는지 판단할 수 있습니다.

## 요약

strata-kit 이 남기는 파일은 성격에 따라 세 자리로 나뉘고, 각 자리를 Tier 라고 부릅니다. 기계마다 다르고 언제든 다시 만들 수 있는 것은 **Tier L**(프로젝트의 `.strata/local/`, git 에서 제외), 그 프로젝트의 결정과 규칙처럼 코드와 함께 리뷰되어야 하는 것은 **Tier P**, 세션 기록과 태스크와 지식 문서처럼 일의 이력과 협업 산출물은 **Tier V**(vault)에 둡니다.

Tier P 는 두 곳 중 하나에 놓입니다. 코드 저장소 안의 `.strata/` 에 두는 **embedded** 가 기본이고, 팀 저장소처럼 `.strata` 를 커밋하면 안 되는 곳에서는 vault 안에 두는 **detached** 를 씁니다. 어느 쪽이든 코드 저장소에는 최소한만 남깁니다.

## 왜 필요한가

키트를 만들던 초기에는 세션끼리 기록을 나누려고 핸드오프와 태스크를 코드 저장소에 커밋했습니다. 그러자 세 가지 문제가 생겼습니다. 세션마다 바뀌는 기록 때문에 커밋이 지나치게 많아졌고, 같은 내용이 저장소와 vault 두 곳에 남았으며, 도구마다 다른 위치를 원본으로 보는 일이 생겼습니다.

해법은 일의 이력을 코드 저장소 밖(vault)으로 빼고, 저장소에는 그 프로젝트에 묶인 지침만 남기는 것이었습니다. 이력은 vault 의 동기화로 나누고, 코드 저장소는 코드와 지침이 바뀔 때만 커밋됩니다.

## 어떻게 동작하나

### 세 자리

아래 표는 자리마다 파일이 놓이는 위치, git 에 들어가는지, 무엇을 담는지를 보여 줍니다. 처음 보는 말(배치 매니페스트, 레이어 지도, 덮어쓰기, 기준선)은 [용어](../glossary.md)에 한 줄씩 정의되어 있습니다.

| 자리 | 위치 | git | 담는 것 |
|---|---|---|---|
| Tier L | `<프로젝트>/.strata/local/` | 제외 | 진행 중인 태스크 상태, 컴팩션 전 스냅숏, 세션 기록 로그 — 기계에 묶이고 다시 만들 수 있는 것 |
| Tier P | embedded: `<프로젝트>/.strata/` · detached: `$STRATA_VAULT/projects/<프로젝트>/strata/` | 추적 | 배치 매니페스트(`profile.yaml`), 결정 기록과 인덱스, 제약 목록, 레이어 지도, 덮어쓰기와 기준선 |
| Tier V | `$STRATA_VAULT/projects/<프로젝트>/` | vault 의 git | 핸드오프와 세션 기록, 태스크와 오더, 지식 문서, 기획, 결정 노트와 노드 페이지(생성물), 측정 기록 |

한 줄로 줄이면, 언제든 다시 만들 수 있으면 L, 프로젝트에 묶인 지침이면 P, 일의 이력이나 협업 산출물이면 V 입니다.

### vault

vault 는 평범한 Markdown 폴더이고, git 저장소로 두기를 권합니다. Obsidian 으로 열어 볼 수도 있습니다. 여러 프로젝트가 한 vault 를 함께 쓰며, 프로젝트마다 `projects/<이름>/` 아래에 `knowledge-base/`, `sessions/`, `tasks/` 같은 폴더가 있습니다. 엔진은 `STRATA_VAULT` 환경 변수로만 vault 를 찾고, 위치를 추측하지 않습니다.

결정의 원본은 Tier P 의 레코드입니다. vault 의 `decisions/` 에 있는 결정 노트는 사람이 읽고 링크하기 위해 레코드에서 생성하는 사본이므로 손으로 고치지 않습니다.

### embedded 와 detached

Tier P 를 어디에 둘지를 **배치**라고 부릅니다. 두 배치의 차이는 코드 저장소에 무엇이 남느냐입니다.

| 배치 | Tier P 위치 | 코드 저장소에 남는 것 | 맞는 곳 |
|---|---|---|---|
| embedded (기본) | `<프로젝트>/.strata/` | `.strata/` 의 Tier P 파일, `.strata/local/` 을 제외하는 한 줄 | 개인 저장소나 팀이 키트를 채택한 저장소 — Tier P 를 코드와 같은 PR 에서 리뷰합니다 |
| detached | `$STRATA_VAULT/projects/<프로젝트>/strata/` | 커밋 0건. git 이 무시하는 `.strata/local/` 만 | 팀 저장소처럼 `.strata` 를 커밋하면 안 되는 곳 |

어느 배치인지는 `profile.yaml` 매니페스트가 정합니다. 이 파일은 embedded 면 저장소의 `.strata/profile.yaml`, detached 면 vault 의 `projects/<프로젝트>/strata/profile.yaml` 에 있습니다. 그래서 detached 프로젝트는 새 기계에서도 vault 를 받아 오기만 하면 설정이 돌아옵니다. detached 에서 저장소 흔적을 완전히 없애려면 팀 저장소의 `.gitignore` 대신 개인 전역 gitignore(`~/.config/git/ignore`)에 `.strata/` 를 적습니다.

### 코드 저장소에는 최소한만

다른 사람이 함께 커밋하는 저장소라면, 키트가 저장소 안에 남기는 것은 많아야 두 가지입니다. CI 가 실행하는 검사 설정과 테스트, 그리고 프로젝트 id 와 배치를 적은 `.strata/profile.yaml` 입니다. 에이전트 지침(`AGENTS.md`, `CLAUDE.md`), 훅, 스킬, 결정 기록, 핸드오프는 팀 전체가 키트를 채택하고 그 결정을 기록하기 전까지 저장소 밖에 둡니다. 한 사람의 지침이 남의 PR 에 섞여 들어가지 않게 하려는 것입니다.

이 규칙은 채택형 must 카드(마법사가 채택할지 묻는 카드, [카드와 기본 규칙](cards-and-constitution.md))이고, 마법사에 업무(회사) 프로젝트라고 답하면 켜진 채 제안됩니다. 혼자 쓰는 저장소에서는 embedded 로 두고 생성된 파일을 커밋해도 됩니다.

## 예시

같은 `shop-api` 를 두 배치로 만들면 파일이 이렇게 놓입니다. 왼쪽과 오른쪽을 비교하면 detached 에서는 코드 저장소에 커밋되는 것이 하나도 없다는 점이 보입니다.

```text
embedded (개인 영역)                       detached
~/workspace/shop-api/                      ~/workspace/shop-api/
  .strata/profile.yaml        (커밋)          .strata/local/            (git 이 무시)
  .strata/decisions/…         (커밋)
  .strata/local/              (git 이 무시)  ~/workspace/vault/projects/shop-api/
~/workspace/vault/projects/shop-api/          strata/profile.yaml
  sessions/  tasks/  knowledge-base/          strata/decisions/…
  decisions/  (결정 노트, 생성물)              sessions/  tasks/  knowledge-base/
                                              decisions/  (결정 노트, 생성물)
```

왼쪽은 개인 영역(`--domain personal`)의 모습입니다. 업무 영역(기본값)에서는 마법사가 `.gitignore` 를 써서 코드 저장소에 `.strata/profile.yaml` 하나만 커밋되게 합니다. 위 「코드 저장소에는 최소한만」을 봅니다.

detached 프로젝트를 시작할 때는 vault 에 Tier P 자리를 먼저 만들어야 합니다. `kb vault-init` 에 `--detached` 를 주면 그 자리와 매니페스트가 생깁니다.

```text
$ "$STRATA_PYTHON" "$STRATA_KIT/kb" vault-init ~/workspace/vault --project shop-web --detached
…
created  projects/shop-web/strata/profile.yaml
```

이 문서의 키트 명령은 `"$STRATA_PYTHON" "$STRATA_KIT/…"` 로 적었습니다. 두 값은 Claude Code 세션이면 플러그인이 설정하고, 세션 밖에서는 `sh <plugin>/hooks/run.sh where` 가 보여 줍니다([설치](../getting-started/01-install.md)).

## 흔한 오해

- **"vault 는 결정의 원본이다."** 원본은 언제나 Tier P 의 레코드입니다. detached 프로젝트에서는 그 Tier P 가 vault 안에 있을 뿐이고, `decisions/` 의 결정 노트는 배치와 상관없이 생성된 사본입니다.
- **"embedded 프로젝트의 결정은 기록하면 바로 다른 기계에서 보인다."** 레코드는 코드 저장소에 있으므로, 저장소에 커밋하고 push 해야 다른 기계에서 읽힙니다. 그 사이를 메우려고 vault 에 결정 노트를 함께 만들고, 세션을 닫을 때 커밋하지 않은 레코드가 있으면 경고합니다.
- **"detached 면 팀과 아무것도 나눌 수 없다."** 팀과 나눠야 하는 결정은 vault 와 별개로 저장소의 문서로 옮기면 됩니다. CI 가 돌릴 검사 설정도 저장소에 둘 수 있습니다.
- **"핸드오프를 저장소에 커밋해야 다른 기계에서 이어 갈 수 있다."** 핸드오프는 vault 에 쓰고 vault 동기화로 옮겨 갑니다. 코드 저장소에 커밋할 필요가 없습니다.

## 관련 문서

먼저 [전체 그림](overview.md)을 읽었다면 이 문서의 위치가 잡힙니다. 배치를 정했다면 아래 방법 문서로 넘어가세요.

- [팀 저장소에서 혼자 쓰기](../guides/use-in-a-team-repo-alone.md) — detached 배치로 팀 저장소에 흔적 없이 도입하기
- [핸드오프와 이어 가기](../guides/handoff-and-resume.md) — vault 에 남긴 기록으로 다른 세션·다른 기계에서 이어 가기
- [프로젝트에 도입하기](../guides/set-up-a-project.md) — 배치를 골라 프로젝트를 설정하는 전체 절차
- 배치 규칙 원본: [데이터 배치 경계](../../../core/docs/ko/environment/data-placement.md)
