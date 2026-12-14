---
title: "2. vault 둘러보기"
sidebar: { order: 2 }
status: ready   # draft | ready — ready 만 공개된다
---

# 2. vault 둘러보기

## 이 레슨에서 할 일

1 레슨의 설치 스크립트가 vault 를 만들어 두었습니다. 이 레슨에서는 그 안을 열어 보고, `shop-docs` 프로젝트의 기록이
어느 폴더에 쌓일지 익힙니다. 이 구분을 알아 두면 이후 레슨에서 에이전트가 "어디에 무엇을 쓰겠다" 고 말할 때 그 뜻을 바로
읽을 수 있습니다. 이 레슨에서는 파일을 하나도 바꾸지 않습니다.

## 해 보기

vault 로 들어가 git 저장소로 만들고, 예시 프로젝트의 폴더를 두 단계 깊이까지 나열합니다. `git init` 은 꼭 하지 않아도
되지만 권장합니다 — 기록의 이력이 남고, 다른 기계와 vault 를 맞출 수 있습니다.

```sh
$ cd "$STRATA_VAULT"
$ git init
$ find projects/shop-docs -maxdepth 2 | sort
```

## 이렇게 보이면 된 것

```text
Initialized empty Git repository in ~/workspace/vault/.git/
projects/shop-docs
projects/shop-docs/_meta
projects/shop-docs/_meta/taxonomy.yaml
projects/shop-docs/_meta/toc.yaml
projects/shop-docs/knowledge-base
projects/shop-docs/knowledge-base/_index.md
projects/shop-docs/knowledge-base/architecture
projects/shop-docs/knowledge-base/domain
projects/shop-docs/knowledge-base/guides
projects/shop-docs/knowledge-base/references
projects/shop-docs/overview.md
projects/shop-docs/sessions
projects/shop-docs/tasks
```

`sessions`, `tasks`, `knowledge-base` 세 폴더가 보이면 된 것입니다. 아직 모두 비어 있고, 다음 레슨부터 채워집니다.

## 무슨 일이 일어났나

프로젝트 하나의 자리는 성격이 다른 세 종류의 기록을 나누어 담습니다.

| 자리 | 기록의 종류 | 다루는 법 |
|---|---|---|
| `sessions/`, `tasks/` | **작업 이력** — 그날 일어난 일 | 한 번 쓰면 고치지 않고 쌓기만 합니다. 나중에 "왜 그렇게 했지?" 의 근거가 됩니다 |
| `knowledge-base/` 의 네 분류(도메인·아키텍처·가이드·참조), `overview.md` | **최신 문서** — 지금 어떻게 되어 있나 | 주제마다 문서 하나를 두고 그 자리에서 고쳐 씁니다. 고칠 때마다 근거가 된 작업 이력을 출처로 답니다 |
| `_index.md`, 결정 목록 같은 색인 | **색인** — 위 두 가지에서 만든 목록 | 손으로 고치지 않고 도구가 다시 만듭니다 |

이 구분이 strata-kit 의 중심입니다. 에이전트는 "지난번에 뭘 했지?" 에는 작업 이력을, "지금 환불 정책이 어떻게 되어
있지?" 에는 최신 문서를 읽습니다. 둘이 섞이지 않으니 오래된 메모가 현재 사실처럼 읽히는 일이 없습니다.

나머지 두 파일은 지금 손대지 않아도 됩니다. `_meta/taxonomy.yaml` 은 이 프로젝트에서 쓰는 분류와 태그를, `toc.yaml` 은
지식 문서의 차례(사람이 읽는 목차)를 정합니다. 템플릿 그대로 두고 시작하면 됩니다. `toc.yaml` 의 첫 주제는 5 레슨에서 에이전트가 더합니다.

세 자리가 왜 이렇게 나뉘었는지, 코드 저장소에는 무엇이 남는지는 [기록이 놓이는 곳](../../concepts/where-records-live.md)에
더 자세히 있습니다.

## 막히면

- `projects/shop-docs` 가 없다면 1 레슨에서 `--project` 를 빼고 설치한 것입니다. 지금 만들 수 있고, 이미 있는 파일은
  덮어쓰지 않습니다.

  ```sh
  $ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" vault-init "$STRATA_VAULT" --project shop-docs
  ```

## 다음 레슨

[3. 지침 만들기](03-guidance.md) — `shop-docs` 저장소를 만들고, 에이전트가 세션마다 읽을 지침 파일을 만듭니다.
