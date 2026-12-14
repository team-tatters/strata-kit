---
title: 설치
status: ready   # draft | ready — ready 만 공개된다
---

# 설치

## 요약

strata-kit 은 Claude Code 플러그인으로 설치합니다. 명령 두 줄이면 끝나고, 새 세션을 열어 첫머리에 `strata` 로 시작하는 머리말이 보이면 설치가 된 것입니다. 플러그인은 여러분의 Python 이나 셸 설정을 바꾸지 않습니다. 키트가 쓰는 환경은 홈 폴더의 `~/.strata/runtime/` 한 곳에만 만들어지고, 지울 때도 그 폴더와 플러그인만 지우면 됩니다. 기록이 쌓일 [vault](../glossary.md)와 Codex 용 스킬은 설치 스크립트로 더합니다. 다음 장부터는 vault 가 필요하므로, 그 장을 따라 할 사람은 설치 스크립트로 vault 도 만들어 둡니다. 설치를 마쳤으면 다음은 [첫 프로젝트에 지침 만들기](02-first-project.md)입니다.

## 준비물

- Claude Code. 다른 앱에서 쓰는 방법은 [다른 앱에서 쓰기](../guides/other-harnesses.md)에 있습니다
- [uv](https://docs.astral.sh/uv/) — 키트가 자기 Python 환경을 만들 때 빌려 씁니다. 없어도 플러그인은 설치되고, 머리말이 무엇을 하면 되는지 알려 줍니다(아래 "컴퓨터에 무엇이 바뀌나")

## 절차

1. Claude Code 에 strata-kit 마켓을 더합니다. 마켓은 플러그인을 내려받는 곳이고, strata-kit 의 공개 저장소가 그 마켓입니다.

   ```sh
   claude plugin marketplace add team-tatters/strata-kit
   ```

2. 플러그인을 설치합니다.

   ```sh
   claude plugin install strata-kit@strata-kit
   ```

   플러그인은 세션 시작 때 머리말을 보여 주는 훅, 컨텍스트 압축 직전에 진행 상태를 남기는 훅, 스킬 16개, 역할 에이전트 여섯, 지식 기반 MCP 서버를 등록합니다. 키트의 도구와 엔진도 플러그인 안에 들어 있어서 따로 받을 것이 없습니다.

3. 새 세션을 열고 머리말을 읽습니다. 아무 폴더에서 Claude Code 를 새로 시작하면 세션 첫머리에 `strata` 로 시작하는 줄이 나옵니다. 처음 연 세션에서 키트는 자기 Python 환경을 만듭니다. 15초 안에 준비되면(대개 몇 초면 됩니다) 그 세션에 바로 머리말이 나옵니다. 아직 지침을 만들지 않은 폴더라면 머리말은 이렇습니다.

   ```text
   strata: no .strata/profile.yaml here → run strata.init-wizard first · locale en
   ```

   이 폴더에는 strata 설정이 없으니 마법사(`strata.init-wizard`)부터 돌리라는 뜻이고, 끝의 `locale en` 은 지침과 스킬을 읽을 언어입니다(아래 "언어 고르기"). 환경 준비가 15초보다 오래 걸리면 머리말 대신 아래 한 줄이 나오고 준비는 뒤에서 계속됩니다. 다음 세션부터 머리말이 보입니다.

   ```text
   strata: preparing the kit's Python environment (first run) in ~/.strata/runtime/<id> with uv — the header appears in the next session (log: ~/.strata/runtime/<id>.log)
   ```

   uv 가 없으면 아무것도 설치하지 않고, uv 를 설치하거나 `STRATA_PYTHON` 으로 쓸 Python 을 지정하라는 한 줄이 나옵니다.

   ```text
   strata: the kit needs Python 3.11+ and uv is not installed — install uv (https://docs.astral.sh/uv/getting-started/installation/) and open a new session; or set STRATA_PYTHON to a Python 3.11+ that has PyYAML, numpy and mcp
   ```

키트를 업데이트할 때는 `claude plugin marketplace update strata-kit` 과 `claude plugin update strata-kit@strata-kit` 을 실행합니다.

### 컴퓨터에 무엇이 바뀌나

이미 쓰고 있는 Python 과 uv 를 그대로 두는 것이 이 설치의 원칙입니다.

- 시스템 Python, 전역 pip, `PATH`, 셸 설정 파일(`~/.zshrc` 같은 것), 기본 Python 버전은 건드리지 않습니다.
- 플러그인 자체는 Claude Code 의 플러그인 캐시(`~/.claude/plugins/cache/strata-kit/`)에 있고, Claude Code 가 설치·업데이트·제거를 맡습니다. 키트의 엔진도 이 안에 들어 있습니다.
- 키트는 이미 설치된 `uv` 를 빌려 자기 전용 환경을 `~/.strata/runtime/<id>/` 에 만들고, 만든 과정을 `~/.strata/runtime/<id>.log` 에 남깁니다. `<id>` 는 키트의 의존성 목록에서 나온 값이라, 업데이트로 의존성이 바뀌면 새 폴더가 생깁니다. 키트의 도구와 훅은 이 환경에서만 돕니다.
- 맞는 버전의 Python 이 없으면 uv 가 자기 보관소(`~/.local/share/uv/python`)에 하나 받아 옵니다. 그 Python 은 여러분의 기본 `python` 으로 등록되지 않습니다.
- 세션을 열 때 플러그인은 `STRATA_KIT`(키트 엔진의 위치)와 `STRATA_PYTHON`(키트 환경의 Python)을 그 세션에서 Claude Code 가 돌리는 Bash 명령에만 넘깁니다. 그래서 에이전트는 스킬에 적힌 키트 명령을 그대로 돌릴 수 있고, 여러분의 터미널과 셸 설정에는 아무것도 생기지 않습니다. 두 값을 이미 설정해 두었다면 그 값을 그대로 씁니다.
- uv 가 없으면 아무것도 설치하지 않습니다. 머리말이 uv 를 설치하는 방법이나, 직접 고른 Python 을 `STRATA_PYTHON` 환경 변수로 가리키는 방법을 알려 줍니다. 그 Python 은 3.11 이상이고 PyYAML, numpy, mcp 를 갖추어야 합니다.

키트가 어느 엔진과 어느 Python 을 쓰는지는 플러그인 폴더의 실행 스크립트가 알려 줍니다. 아래에서 `<plugin>` 은 플러그인 캐시 안의 플러그인 폴더(`~/.claude/plugins/cache/strata-kit/strata-kit/<판>/`)이고, Claude Code 세션 안에서는 `"$STRATA_KIT"` 가 같은 곳을 가리킵니다(개발용 클론을 쓰지 않을 때).

```sh
sh <plugin>/hooks/run.sh where   # 엔진 위치, Python, 그 Python 을 어디서 얻었는지
sh <plugin>/hooks/run.sh sync    # 키트 환경을 지금 만듭니다(다음 세션까지 기다리지 않고)
```

모두 지우려면 플러그인을 제거하고 키트의 환경 폴더를 지웁니다.

```sh
claude plugin uninstall strata-kit@strata-kit
rm -rf ~/.strata/runtime
```

설치 스크립트로 Codex 스킬을 설치했다면 `rm -rf ~/.strata/codex` 도 함께 실행하고, `~/.codex/skills` 에 복사된 키트 스킬 폴더(이름이 `strata.` 로 시작하는 것과 `using-strata`)도 지웁니다. 마켓까지 지우려면 `claude plugin marketplace remove strata-kit` 를 더합니다. uv 가 받아 온 Python 은 uv 의 것이므로 `uv python uninstall` 로 따로 관리합니다. 여러분의 vault 와 프로젝트에 생긴 지침 파일은 여러분의 기록이므로 이 명령들이 지우지 않습니다.

### 키트 명령을 직접 돌릴 때

문서에 나오는 키트 명령은 `"$STRATA_PYTHON" "$STRATA_KIT/kb" …` 처럼 적혀 있습니다. Claude Code 세션 안에서는 플러그인이 두 값을 모두 설정하므로, 에이전트에게 맡기면 그대로 돕니다. 세션 밖의 터미널에서 직접 돌리려면 `sh <plugin>/hooks/run.sh where` 가 보여 주는 엔진 위치와 Python 을 `STRATA_KIT` 과 `STRATA_PYTHON` 으로 지정합니다. 개발용 클론을 쓰는 사람은 `STRATA_PYTHON` 대신 클론의 `"$STRATA_KIT/.venv/bin/python"` 을 써도 됩니다.

### 언어 고르기

플러그인은 하나이고 여섯 언어(`en` `ko` `ja` `zh` `es` `fr`)를 모두 담고 있습니다. 지침과 스킬을 어느 언어로 쓸지는 설치할 때가 아니라 설정으로 고릅니다(설치 스크립트로 넣는 Codex 스킬만은 스크립트의 `--locale` 로 설치할 때 언어가 정해집니다). 프로젝트에 지침을 만들 때 마법사에 `--locale ko` 처럼 언어를 주거나, 에이전트에게 맡길 때 "한국어로" 라고 말하면 됩니다. 기계 전체의 기본값은 사용자 설정 파일 `~/.strata/config.yaml` 에 `locale: ko` 처럼 둡니다.

세션이 쓰는 언어는 머리말 첫 줄 끝의 `· locale ko` 같은 표시로 보입니다. 정하는 순서는 이렇습니다. 환경 변수 `STRATA_LOCALE` 이 있으면 그것을, 없으면 그 프로젝트에 지침을 만들 때 마법사에 준 `--locale` 을, 그것도 없으면 `~/.strata/config.yaml` 의 `locale:` 을 쓰고, 아무것도 없으면 `en` 입니다.

### 선택 설정: 설치 스크립트

플러그인 밖에서 필요한 것은 설치 스크립트 `install.sh` 가 맡습니다. 처음에는 없어도 되고, 필요해졌을 때 더하면 됩니다. 스크립트는 위의 두 명령으로 하는 플러그인 설치(이미 있으면 업데이트)와 키트 환경 만들기도 함께 하므로, 두 명령 대신 스크립트 하나로 시작해도 됩니다.

- **vault 만들기.** vault 는 핸드오프, 태스크, 지식 문서, 측정 기록이 쌓이는 평범한 Markdown 폴더입니다. 다음 세션과 다른 기계가 이 폴더를 읽고 일을 이어 가므로 git 저장소로 두기를 권합니다. 엔진은 vault 위치를 짐작하지 않으므로 `STRATA_VAULT` 환경 변수가 vault 를 가리켜야 합니다. 플러그인의 지식 기반 MCP 서버도 이 값이 있어야 vault 를 읽습니다. 플러그인은 `STRATA_VAULT` 를 대신 설정하지 않으므로, 셸 설정에 직접 적거나 스크립트에 `--write-rc` 를 줍니다.
- **Codex 스킬.** `codex` 가 있으면 같은 스킬을 Codex 에도 설치합니다([다른 앱에서 쓰기](../guides/other-harnesses.md)).
- **개발용 클론.** 키트를 고치거나 문서의 명령을 터미널에서 직접 돌리려는 사람을 위해 키트 저장소를 받아 둡니다(`--dev`).

한 줄 실행 명령은 저장소의 README 에 있습니다. 주로 쓰는 옵션은 이렇습니다.

| 옵션 | 하는 일 |
|---|---|
| `--project 이름` | vault 안에 프로젝트 자리를 하나 함께 만듭니다 |
| `--detached` | 그 프로젝트의 설정을 코드 저장소가 아니라 vault 에 둡니다(`--project` 와 함께) |
| `--dev` | 키트를 `~/workspace/strata-kit` 에 클론하고(`--dir` 로 바꿈), 그 클론에서 만든 플러그인을 설치합니다 |
| `--no-plugin` | 플러그인 설치를 건너뜁니다 |
| `--write-rc` | 필요한 환경 변수를 셸 설정 파일(zsh 는 `~/.zshrc`, bash 는 `~/.bashrc`, 그 밖은 `~/.profile`)에 덧붙입니다. 이 옵션을 줄 때만 셸 설정이 바뀝니다 |
| `--dry-run` | 실행하지 않고 명령만 보여 줍니다 |

스크립트는 실행한 명령을 모두 보여 주고, 이미 있는 파일은 지우거나 덮어쓰지 않습니다. 전체 옵션은 `--help` 로 봅니다.

### 기여자를 위한 직접 설치

키트 자체를 고치는 사람은 마켓 대신 클론에서 플러그인을 만들어 씁니다. 훅과 MCP 서버는 `STRATA_KIT` 이 설정되어 있으면 플러그인 안의 엔진 대신 그 클론을 씁니다. 설치 스크립트의 `--dev` 가 아래 단계를 대신 하고, 여기서는 같은 일을 손으로 하는 순서를 적습니다.

1. 키트를 받고 Python 환경을 만듭니다. 클론이 있으면 Claude Code 세션은 이 환경의 Python(`"$STRATA_KIT/.venv/bin/python"`)을 `STRATA_PYTHON` 으로 넘기고, 아래 단계처럼 세션 밖에서는 이 경로로 직접 부릅니다. 시스템의 `python3` 에는 키트가 쓰는 PyYAML 이 없는 경우가 많아, 그것으로 부르면 `yaml` 모듈을 찾지 못하고 멈춥니다.

   ```sh
   git clone https://github.com/team-tatters/strata-kit.git ~/workspace/strata-kit
   export STRATA_KIT=~/workspace/strata-kit
   cd "$STRATA_KIT" && uv sync
   ```

2. vault 를 만듭니다. 이 명령은 만든 파일과 이미 있어서 그대로 둔 파일을 나열합니다. 팀 저장소에 아무것도 커밋하지 않으려면 `--detached` 를 더합니다([팀 저장소에서 혼자 쓰기](../guides/use-in-a-team-repo-alone.md)).

   ```sh
   "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" vault-init ~/workspace/vault --project my-app
   export STRATA_VAULT=~/workspace/vault
   ```

3. 플러그인을 클론에서 만들고 설치합니다. 마켓에서 받은 플러그인이 이미 있으면 먼저 제거합니다.

   ```sh
   "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/gen_claude_plugin.py"
   claude plugin marketplace add "$STRATA_KIT/dist/claude"
   claude plugin install strata-kit@strata-kit
   ```

4. `STRATA_KIT` 와 `STRATA_VAULT` 를 셸 설정 파일에 적습니다. Claude Code 가 띄우는 훅과 MCP 서버도 이 값을 읽어야 하므로, zsh 라면 대화형이 아닌 셸도 읽는 `~/.zshenv` 가 좋습니다. 설치 스크립트의 `--write-rc` 는 `~/.zshrc` 에 쓰므로, 개발용으로는 손으로 `~/.zshenv` 에 옮깁니다.

## 끝났는지 확인

새 세션 첫머리에 `strata` 로 시작하는 머리말이 보이면 플러그인의 세션 시작 훅이 키트를 실행한 것입니다. 지침을 만들지 않은 폴더에서는 마법사부터 돌리라는 안내가, 지침을 만든 프로젝트에서는 같은 자리에 프로젝트와 must 카드, 다음 할 일이 나옵니다. 어느 쪽이든 첫 줄 끝에 세션의 언어(`· locale en` 같은)가 붙습니다.

이렇게 보이면 고칠 것이 있습니다.

| 보이는 것 | 할 일 |
|---|---|
| 머리말이 uv 를 찾지 못했다고 말함 | [uv 를 설치](https://docs.astral.sh/uv/getting-started/installation/)하고 새 세션을 엽니다. uv 를 쓰지 않으려면 `STRATA_PYTHON` 을 PyYAML, numpy, mcp 가 있는 Python 3.11 이상으로 지정합니다 |
| 머리말이 환경을 준비하고 있다고 말함 | 처음 한 번은 정상입니다. 잠시 뒤 새 세션을 엽니다. 다음 세션에서도 같으면 그 줄에 적힌 기록 파일을 보거나, `sh <plugin>/hooks/run.sh sync` 로 환경을 지금 만들며 무엇이 막는지 봅니다 |
| 머리말이 `wizard header failed` 로 실패했다고 말함 | 그 줄 끝에 쓰인 Python 과 그 Python 을 어디서 얻었는지, 그리고 `run: sh <plugin>/hooks/run.sh sync, or set STRATA_PYTHON` 이 적혀 있습니다. 키트 환경이면 `sync` 로 다시 만듭니다. `STRATA_PYTHON` 을 직접 지정했다면 그 Python 에 키트의 의존성이 없는 경우가 대부분이라, 지정을 풀어 키트가 자기 환경을 쓰게 하면 됩니다 |
| 어느 Python 이 쓰이는지 모르겠음 | `sh <plugin>/hooks/run.sh where` 가 엔진 위치와 Python, 그 Python 을 어디서 얻었는지 한 줄로 보여 줍니다 |
| 아무 줄도 보이지 않음 | `claude plugin list` 에 `strata-kit@strata-kit` 이 있는지 확인합니다 |

## 다음에 읽을 것

- [첫 프로젝트에 지침 만들기](02-first-project.md) — 프로젝트에 마법사를 돌려 지침 파일을 만듭니다.
- 이 문서에 나온 낱말이 낯설다면 [용어](../glossary.md)를 보세요.
