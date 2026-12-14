---
title: "1. 설치"
sidebar: { order: 1 }
status: ready   # draft | ready — ready 만 공개된다
---

# 1. 설치

## 이 레슨에서 할 일

투어의 첫 레슨입니다. strata-kit 을 처음 써 보는 사람이 투어를 따라갈 준비를 끝내는 것이 목표입니다. 이 레슨을 마치면
여러분의 기계에 세 가지가 생깁니다.

- **Claude Code 의 strata-kit 플러그인** — 세션을 열 때마다 키트를 불러 주는 연결. 키트의 도구와 엔진이 함께 들어 있습니다
- **vault**(`~/workspace/vault`) — 세션 기록과 문서가 쌓일 Markdown 폴더
- **키트 클론**(`~/workspace/strata-kit`) — 투어는 무슨 일이 일어나는지 보이려고 키트의 명령을 터미널에서 직접 돌리므로, 키트 저장소를 하나 받아 둡니다

플러그인은 명령 두 줄로, vault 와 키트 클론은 설치 스크립트 한 줄로 만듭니다. 준비물은 Claude Code, git,
[uv](https://docs.astral.sh/uv/) 입니다.

## 해 보기

먼저 플러그인을 설치합니다. 첫 명령은 strata-kit 의 공개 저장소를 플러그인을 받을 마켓으로 더하고, 둘째 명령이 그
마켓에서 플러그인을 설치합니다.

```sh
$ claude plugin marketplace add team-tatters/strata-kit
$ claude plugin install strata-kit@strata-kit
```

다음으로 설치 스크립트를 받아 vault 와 키트 클론을 만듭니다. `--project shop-docs` 는 투어의 예시 프로젝트 `shop-docs`
의 자리를 vault 안에 함께 만들고, `--dev` 는 키트를 클론해 그 안에 Python 환경을 만듭니다. 플러그인은 방금 설치했으므로
`--no-plugin` 으로 스크립트가 플러그인을 다시 설치하지 않게 합니다. `--write-rc` 는 필요한 환경 변수를 셸 설정 파일에
덧붙입니다. 셸 설정이 바뀌는 것은 이 옵션을 줄 때뿐입니다.

```sh
$ curl -fsSL https://raw.githubusercontent.com/team-tatters/strata-kit/main/install.sh | sh -s -- --project shop-docs --dev --no-plugin --write-rc
```

스크립트 없이 손으로 하고 싶다면 [설치](../../getting-started/01-install.md)의 "기여자를 위한 직접 설치" 를 따르세요.
결과는 같습니다.

다음으로 이 기계의 **별칭**을 정합니다. 설치 스크립트가 vault 를 만들 때 기계 이름에서 별칭 하나를 지어 vault 의
`env-config.yaml` 에 등록해 두었습니다. 그 별칭을 읽어 `STRATA_ENV` 로 셸 설정에 덧붙입니다. 세션 기록과 오더 선점은 이
별칭으로 어느 기계가 쓴 것인지 적습니다. 새 터미널을 열어 `STRATA_VAULT` 가 잡힌 상태에서 실행합니다.

```sh
$ grep -A1 '^environments:' "$STRATA_VAULT/env-config.yaml"
environments:
  <machine>:
$ echo 'export STRATA_ENV=<machine>' >> ~/.zshrc   # <machine> 자리에 위에 나온 별칭을 넣습니다. bash 라면 ~/.bashrc
```

마지막으로 아무 폴더에서 Claude Code 를 새로 열고, 세션 첫머리의 머리말을 읽습니다.

## 이렇게 보이면 된 것

플러그인 명령 둘은 마켓이 더해졌고 플러그인이 설치됐다고 알립니다. 설치 스크립트는 단계마다 자기가 실행한 명령을
그대로 보여 주므로, 무엇이 어디에 생겼는지 화면에서 바로 확인할 수 있습니다. 처음 실행하면 이런 흐름입니다.

```text
==> 1. requirements
  uv 0.11.8 (<hash> <date> aarch64-apple-darwin): ok

==> 2. Claude Code plugin
  developer mode → kit clone at ~/workspace/strata-kit
  $ git clone --quiet --branch main https://github.com/team-tatters/strata-kit.git ~/workspace/strata-kit
  $ uv sync --quiet --directory ~/workspace/strata-kit
  plugin skipped (--no-plugin)

==> 3. the kit's Python environment
  the clone's .venv: ~/workspace/strata-kit/.venv

==> 4. vault → ~/workspace/vault
  $ ~/workspace/strata-kit/.venv/bin/python ~/workspace/strata-kit/kb vault-init ~/workspace/vault --project shop-docs
created  .gitignore
created  _meta/taxonomy.yaml
created  env-config.yaml
created  _index/projects.md
created  projects/
created  projects/shop-docs/overview.md
created  projects/shop-docs/_meta/taxonomy.yaml
created  projects/shop-docs/_meta/toc.yaml
created  projects/shop-docs/knowledge-base/domain/_index.md
created  projects/shop-docs/knowledge-base/architecture/_index.md
created  projects/shop-docs/knowledge-base/guides/_index.md
created  projects/shop-docs/knowledge-base/references/_index.md
created  projects/shop-docs/knowledge-base/_index.md
created  projects/shop-docs/sessions/
created  projects/shop-docs/tasks/

vault: ~/workspace/vault
next: export STRATA_VAULT=~/workspace/vault — and `git init` there if you want history and sync

==> 5. Codex skills
  skipped: codex is not on PATH

==> 6. environment
  appending to ~/.zshrc

==> done
  next: open a new Claude Code session in your project — the strata header appears at the top
  (the very first session may say the kit's Python environment is being prepared; the next one shows the header).
  then ask the agent: "set up strata guidance for this project".
  uninstall: claude plugin uninstall strata-kit@strata-kit, then rm -rf ~/.strata/runtime (and ~/.strata/codex if this script installed the Codex skills)
```

`codex` 가 설치된 기계라면 5단계에서 Codex 스킬도 함께 설치됩니다. 셸 설정에는 이 두 줄이 덧붙습니다.

```sh
# strata-kit
export STRATA_KIT="~/workspace/strata-kit"
export STRATA_VAULT="~/workspace/vault"
```

눈여겨볼 곳은 vault 단계의 `projects/shop-docs/…` 줄입니다. 예시 프로젝트의 자리가 생겼다는 뜻입니다.

새 세션 첫머리에는 `strata` 로 시작하는 줄이 나옵니다. 새 터미널에서 `STRATA_KIT` 이 잡혀 있으면 훅은 키트 클론과 그
안의 Python 환경을 쓰므로 바로 머리말이 나옵니다. 클론 없이 플러그인만 설치했다면 처음 연 세션에서 키트가 자기 Python
환경을 만듭니다. 15초 안에 준비되면(재어 보니 7초쯤 걸렸습니다) 그 세션에 바로 머리말이 나오고, 더 걸리면 머리말 대신
아래 한 줄이 나옵니다. 준비는 뒤에서 계속되어 다음 세션부터 머리말이 보입니다.

```text
strata: preparing the kit's Python environment (first run) in ~/.strata/runtime/<id> with uv — the header appears in the next session (log: ~/.strata/runtime/<id>.log)
```

머리말은, 아직 지침을 만들지 않은 폴더이므로 이 폴더에 strata 설정이 없으니 마법사부터 돌리라고 말합니다. 끝의
`locale en` 은 세션의 언어로, 3 레슨에서 지침을 만들 때 고릅니다. 이 줄이 보이면 플러그인의 세션 시작 훅이 키트를 찾아
실행한 것입니다.

```text
strata: no .strata/profile.yaml here → run strata.init-wizard first · locale en
```

마지막으로 셸 설정에 덧붙인 변수가 실제로 잡히는지 봅니다. 새 터미널을 열고 키트 클론과 vault 의 두 경로가 보이고,
별칭이 `registered` 로 나오면 설치가 끝난 것입니다.

```sh
$ echo $STRATA_KIT $STRATA_VAULT
~/workspace/strata-kit ~/workspace/vault
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" machine show
machine: <machine> (registered) — records and pending items carry this alias
  fingerprint here: <hash> · registry: ~/workspace/vault/env-config.yaml
```

## 무슨 일이 일어났나

- **플러그인**은 Claude Code 에 다섯 가지를 등록합니다. 세션이 열릴 때 현재 상태를 보여 주는 머리말 훅, 대화를 압축하기
  직전에 진행 상태를 파일로 남기는 훅, 스킬 16개, 역할 에이전트 여섯, 지식 기반 MCP 서버입니다. 플러그인은 하나이고
  여섯 언어를 모두 담고 있어서, 지침과 스킬의 언어는 3 레슨에서 지침을 만들 때 고릅니다. 투어의 출력은 한국어
  (`--locale ko`)로 기록했습니다. 다른 언어를 고르면 문구만 달라집니다.
- **여러분의 Python 은 그대로입니다.** 키트는 이미 있는 uv 를 빌려 자기 전용 환경을 `~/.strata/runtime/` 아래에
  만듭니다. 시스템 Python, 전역 pip, `PATH`, 기본 Python 버전은 바뀌지 않고, 맞는 Python 이 없으면 uv 가 자기 보관소에
  받아 옵니다. 세션을 열 때 플러그인은 `STRATA_KIT` 과 `STRATA_PYTHON` 을 그 세션에서 Claude Code 가 돌리는 Bash 명령에만
  넘기고, 셸 설정에는 아무것도 쓰지 않습니다. 지우는 법은 [설치](../../getting-started/01-install.md)의 "컴퓨터에 무엇이
  바뀌나" 에 있습니다.
- **vault** 는 평범한 Markdown 폴더입니다. 세션 기록, 태스크, 결정, 지식 문서가 여기에 쌓입니다. 코드 저장소와 따로
  두기 때문에 저장소를 옮기거나 에이전트를 바꿔도 기록은 그대로 남습니다.
- **키트 클론**에는 방법론(규칙을 적은 카드, 에이전트가 따르는 절차인 스킬, 일을 나누어 맡는 역할), 프로젝트에 지침을
  만들어 주는 마법사, vault 를 읽고 쓰는 지식 기반 엔진이 들어 있습니다. 플러그인 안에 있는 것과 같은 키트이고, 투어는
  이것으로 명령을 직접 돌려 보입니다. 키트는 여러분의 프로젝트에 복사되지 않습니다. 프로젝트가 갖는 것은 키트가 만들어
  준 지침 파일뿐입니다(3 레슨).
- **`--write-rc`** 는 `STRATA_KIT`·`STRATA_VAULT` 를 셸 설정에 덧붙였습니다. 엔진은 vault 위치를 짐작하지 않으므로,
  `STRATA_VAULT` 가 없으면 기록을 읽지도 쓰지도 못합니다. `STRATA_KIT` 이 잡혀 있으면 플러그인의 훅도 플러그인 안의 엔진
  대신 이 클론을 씁니다.
- **`STRATA_ENV`** 는 직접 덧붙인 기계 별칭입니다. 설치 스크립트는 별칭을 vault 에 등록만 하고 셸 설정에는 쓰지 않습니다.
  별칭이 없으면 머리말에 `machine: (none) — WARN no machine alias` 가 나오고, 오더 선점이 기계를 `unknown` 으로 적습니다.
- **투어의 명령**은 클론의 Python 을 `"$STRATA_KIT/.venv/bin/python"` 으로 적습니다. 클론 없이 플러그인만 쓰는 사람은 같은
  자리에 `"$STRATA_PYTHON"` 을 씁니다. Claude Code 세션이면 플러그인이 설정하고, 세션 밖에서는
  `sh <plugin>/hooks/run.sh where` 가 그 값을 보여 줍니다.

처음 보는 낱말은 [용어](../../glossary.md)에 한 줄씩 정리되어 있습니다.

## 막히면

| 보이는 것 | 할 일 |
|---|---|
| 머리말이 uv 를 찾지 못했다고 말함 | [uv 를 설치](https://docs.astral.sh/uv/getting-started/installation/)하고 새 세션을 엽니다 |
| 다음 세션에도 환경을 준비하고 있다고 말함 | 그 줄에 적힌 기록 파일을 열어 uv 가 멈춘 까닭을 봅니다 |
| 머리말이 `wizard header failed` 로 실패했다고 말함 | 그 줄이 권하는 대로 `sh <plugin>/hooks/run.sh sync` 로 환경을 다시 만들거나 `STRATA_PYTHON` 을 지정합니다. 어느 Python 이 쓰였는지는 `sh <plugin>/hooks/run.sh where` 가 보여 줍니다 |
| 세션을 열어도 머리말이 없음 | `claude plugin list` 에 `strata-kit@strata-kit` 이 있는지 확인합니다 |
| 설치 스크립트가 uv 나 git 이 없다고 멈춤 | 없는 것을 설치하고 같은 명령을 다시 실행합니다. 이미 끝난 단계는 건너뜁니다 |
| 설치 스크립트가 키트 자리에 git 클론이 아닌 폴더가 있다고 멈춤 | `--dir` 로 다른 위치를 고릅니다 |
| `machine show` 가 `(none) — WARN no machine alias` | `STRATA_ENV` 를 덧붙이지 않았거나 새 터미널을 열지 않았습니다. 위의 별칭 단계를 다시 합니다 |

설치 스크립트는 다시 실행해도 안전합니다. 이미 있는 파일은 지우거나 덮어쓰지 않습니다. 3 레슨에서 프로젝트에 지침을
만든 뒤에는 `"$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/doctor.py" <프로젝트 폴더>` 로 그 프로젝트에서 strata 가
제대로 돌고 있는지 언제든 점검할 수 있습니다.

## 다음 레슨

[2. vault 둘러보기](02-vault.md) — 방금 만든 vault 를 열어, 어느 폴더에 어떤 기록이 쌓이는지 봅니다.
