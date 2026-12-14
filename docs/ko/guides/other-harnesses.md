---
title: 다른 앱에서 쓰기
status: ready   # draft | ready — ready 만 공개된다
---

# 다른 앱에서 쓰기

## 요약

이 문서는 Claude Code 가 아닌 에이전트 앱(Codex, 또는 `AGENTS.md` 를 읽는 다른 앱)에서 strata-kit 을 쓰려는 사람을 위한
것입니다. 다 읽고 나면 그 앱에서 스킬과 엔진을 연결하고, 훅이 하던 일을 손이나 git 훅·CI 로 대신할 수 있습니다.

strata-kit 은 네 부분으로 에이전트 앱에 닿습니다. **지침**(`AGENTS.md`), **스킬**(`SKILL.md`), vault 를 읽고 쓰는
**엔진**(명령줄 도구와 MCP 서버 — 앱이 바깥 도구를 부르는 표준 방식), 그리고 앱의 특정 순간에 자동으로 도는 **훅**입니다. 앞의 셋은 평범한 파일과 명령이라 그것을 읽거나
실행할 수 있는 앱이면 어디서나 동작합니다. 훅만 앱에 따라 다르며, 키트가 훅을 설치하는 곳은 지금 Claude Code 하나입니다.
훅이 없는 앱에서는 세션 시작 머리말을 손으로 띄우고, 결정적인 검사는 git 훅과 CI 로 옮깁니다.

| 부분 | Claude Code | Codex | `AGENTS.md` 를 읽는 다른 앱 |
|---|---|---|---|
| 지침 | `AGENTS.md` + `CLAUDE.md`(마법사가 생성) | `AGENTS.md` + Codex 용 한 절 | `AGENTS.md` |
| 스킬 | 플러그인이 등록 | `.codex/skills/` 에 설치, `$<스킬>` 로 부름 | `SKILL.md` 파일을 직접 읽게 함 |
| 엔진 | 플러그인이 MCP 서버 등록, 명령줄 | 명령줄, 앱이 MCP 를 지원하면 서버를 직접 등록 | 명령줄, 앱이 MCP 를 지원하면 서버를 직접 등록 |
| 훅 | 세션 시작 머리말, 컴팩션 전 스냅숏 | 없음 — git 훅과 CI | 없음 — git 훅과 CI |

## 준비물

- [설치](../getting-started/01-install.md)를 마친 기계와, 마법사로 지침을 만든 프로젝트
  ([첫 프로젝트에 지침 만들기](../getting-started/02-first-project.md)).
- 쓰려는 앱이 저장소 루트의 `AGENTS.md` 를 읽는지, MCP 서버를 등록할 수 있는지에 대한 확인. 이것은 앱의 문서에서
  확인합니다.

이 문서의 키트 명령은 `"$STRATA_PYTHON" "$STRATA_KIT/…"` 로 적었습니다. 두 값은 Claude Code 세션이면 플러그인이 설정하고, 세션 밖에서는 `sh <plugin>/hooks/run.sh where` 가 보여 줍니다([설치](../getting-started/01-install.md)).

## 절차

### Codex

1. **스킬 묶음을 만들고 설치합니다.** 설치 스크립트는 `codex` 가 PATH 에 있으면 이 단계를 대신 합니다.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/gen_codex_bundle.py" --locale ko --out ~/.strata/codex/strata-kit
   mkdir -p ~/.codex/skills
   cp -R ~/.strata/codex/strata-kit/.codex/skills/. ~/.codex/skills/
   ```

   스킬을 프로젝트 하나에만 두려면 프로젝트의 `.codex/skills/` 에 복사합니다.

2. **지침에 Codex 절을 더합니다.** `~/.strata/codex/strata-kit/AGENTS.snippet.md` 의 내용을 프로젝트 루트
   `AGENTS.md` 끝에 붙입니다. 이 절은 스킬을 `$using-strata`, `$strata.spec` 처럼 이름으로 부르고, 모든 스레드를
   `$using-strata` 로 시작하며, 훅에 기대지 않고 검사기는 CI 와 git pre-commit 에서 돈다는 것을 알려 줍니다.
   마법사가 `AGENTS.md` 를 다시 만들면 이 절도 다시 붙입니다.

3. **스레드를 `$using-strata` 로 시작합니다.** 머리말 훅이 없으므로 진입 스킬이 프로젝트 매니페스트와 레지스트리,
   마지막 핸드오프를 직접 읽어 머리말을 만듭니다.

### `AGENTS.md` 를 읽는 다른 앱

1. **지침은 그대로 씁니다.** 마법사가 만든 `AGENTS.md` 가 계약이고, must 카드 요약과 파일 자리, 진입 스킬 이름이 모두
   들어 있습니다.
2. **스킬은 파일로 가리킵니다.** 스킬 기능이 없는 앱이라면, 세션을 시작할 때
   `$STRATA_KIT/skills/using-strata/SKILL.md` 를 읽고 따르라고 말합니다. 진입 스킬이 일에 맞는 다음 스킬
   (`$STRATA_KIT/skills/<스킬>/SKILL.md`)을 알려 줍니다. 한국어 본문은 각 스킬의 `i18n/ko.md` 에 있습니다.
3. **엔진을 연결합니다.** MCP 를 지원하는 앱이면 마법사가 만든 `.strata/kit/runtime/mcp.json` 의 서버 정의를 앱의 MCP
   설정에 옮깁니다. 서버는 표준 입출력으로 도는 `knowledge-base` 이고, `STRATA_KIT` 과 `STRATA_VAULT` 를 환경으로
   받습니다.

   ```json
   {"mcpServers": {"knowledge-base": {"type": "stdio", "command": "uv",
     "args": ["run", "--directory", "~/workspace/strata-kit", "strata-kb-mcp"],
     "env": {"STRATA_KIT": "~/workspace/strata-kit", "STRATA_VAULT": "~/workspace/vault"}}}}
   ```

   실제 `mcp.json` 에는 이 기계의 절대 경로가 들어 있습니다. MCP 가 없어도 명령줄(`"$STRATA_PYTHON" "$STRATA_KIT/kb" search …`,
   `decision add`, `handoff` 등)은 셸을 실행할 수 있는 어느 앱에서나 같습니다.

### 훅이 없을 때 대신하기

Claude Code 플러그인이 설치하는 훅은 둘입니다. 세션 시작 때 머리말을 띄우는 훅과, 앱이 긴 대화를 줄이는 컴팩션 직전에
진행 상태를 `.strata/local/` 에 남기는 훅입니다([핸드오프와 이어 가기](handoff-and-resume.md)). 다른 앱에서는 이렇게 대신합니다.

- **머리말**: 세션을 시작할 때 직접 띄우거나 에이전트에게 실행하게 합니다. 머리말은 에이전트가 이 프로젝트에서 무엇을
  지켜야 하고 어디서 이어 가야 하는지를 처음에 알게 하는 몇 줄입니다. 아래는 아직 핸드오프가 없는 새 프로젝트의
  모습으로, 프로젝트와 프로필, 켜진 must 카드, 다음 행동, 이어 갈 핸드오프 위치가 한 줄씩 나옵니다.

  ```sh
  "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" header <project>
  ```

  ```text
  strata · project shop-api · profile core.generic · domain personal · locale ko
  must cards (12): rec.process.confirm-before-state-change, …
  …
  next action: (no active task file — read-only, or a state-changing session that has not written one)
  …
  resume: no handoff at …/projects/shop-api/sessions/latest.md and no active file — …
  …
  ```

- **컴팩션 전 스냅숏**: 대신할 훅이 없습니다. 진행 상태를 늘 파일(활성 파일과 핸드오프)에 두는 규칙이 이 빈자리를
  메웁니다. 대화가 길어지면 작업 경계에서 [핸드오프](handoff-and-resume.md)하고 새 세션을 엽니다.
- **레이어·이름 검사**: Claude Code 플러그인도 이 검사의 훅은 설치하지 않습니다(`kb check-layer`·`kb validate-naming`
  은 원하면 직접 등록하는 훅입니다). 검사의 정본은 CI 에서 도는 언어별 검사기입니다. 다른 앱에서는 같은 검사기를 git pre-commit 훅과 CI 단계에서 `kb enforce run` 으로 감싸 돌립니다. 예를 들어 Next.js 프로필의
  dependency-cruiser 검사를 커밋 전에 돌리려면 `.git/hooks/pre-commit` 에 이렇게 씁니다.

  ```sh
  #!/bin/sh
  exec "$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family layers -- pnpm run depcruise:layers
  ```

  CI 에서 `STRATA_VAULT` 가 없으면 `kb enforce run` 은 등급대로 종료 코드를 내지만 기록은 남기지 않습니다("STRATA_VAULT
  없음, 기록 안 함"). 기록이 필요하면 로컬 훅 쪽에서 돌린 결과가 vault 에 쌓입니다. 감싸는 방법은
  [기존 검사기 감싸기](wrap-an-existing-checker.md)에 있습니다.
- **세션 종료**: 훅이 없어도 "핸드오프"라고 말하면 `strata.handoff` 스킬이 같은 검사를 돌리고 핸드오프를 씁니다.

## 끝났는지 확인

- 새 세션에서 에이전트의 첫 응답이 머리말(프로젝트, 프로필, must 카드, 다음 행동)로 시작합니다.
- "핸드오프"라고 하면 vault 의 `sessions/` 에 핸드오프가 생깁니다.
- MCP 를 연결했다면 앱에서 `knowledge-base` 서버의 `search_docs` 같은 도구가 보입니다.
- git 훅을 넣었다면 커밋 뒤 vault 의 `measurements/violations.yaml` 에 실행 기록이 한 줄 늘어납니다.

## 다음에 읽을 것

- [전체 그림](../concepts/overview.md) — 코어·어댑터·도구의 세 층
- [스킬과 작업 흐름](../concepts/skills-and-flow.md) — 진입 스킬이 일을 다른 스킬로 보내는 방식
- [검사와 등급](../concepts/grades-and-checks.md) — git 훅·CI 로 옮긴 검사가 받는 등급
