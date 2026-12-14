---
title: 문서 형식
status: ready   # draft | ready — ready 만 공개된다
---

# 문서 형식

## 요약

vault 에 문서를 직접 쓰거나, 에이전트가 쓴 문서의 frontmatter 가 맞는지 확인하려는 사람이 찾아보는 페이지입니다. vault 의 모든 Markdown 문서는 맨 위에 YAML 칸인 frontmatter 를 둡니다. 세션 시작 때 보이는 [머리말](../glossary.md)과는 다른 것으로, 문서의 종류와 상태를 적는 칸입니다. 모든 문서에 필요한 것은 `title`·`type`·`created` 셋이고, 나머지 필수 항목은 `type` 에 따라 정해집니다. 이 페이지는 자주 쓰는 세 종류의 frontmatter 를 정리합니다.

- **지식 문서**(명세 `specification`, 개념 `concept` 등)는 지금 어떻게 되어 있는지를 적고 제자리에서 고쳐 씁니다. 명세와 개념은 `covers` 로 자신이 정본인 코드를 지정합니다.
- **기획 문서**(`planning`)는 바깥에서 들여온 기획 원문입니다. 원문은 고치지 않고, 끝의 `## 구현 검토` 절과 frontmatter 의 `implementation` 블록만 갱신합니다.
- **결정 노트**(`decision`)는 결정 레코드에서 생성되는 사람용 사본입니다. 손으로 쓰지 않습니다. 결정의 정본은 `decision add` 가 쓰는 YAML 레코드입니다.

필수 항목은 `_meta/taxonomy.yaml` 이 정하고, 값의 형식은 키트의 [문서 형식 정본](../../../core/docs/ko/knowledge-base/document-format.md)이 정합니다.

## 표

**모든 문서에 공통인 항목**

| 항목 | 필수 | 뜻 |
|---|---|---|
| `title` | 모든 문서 | 문서 제목 |
| `type` | 모든 문서 | 문서 종류. 필수 항목과 본문 구조가 이것으로 정해진다 |
| `created` | 모든 문서 | 만든 날, `YYYY-MM-DD` |
| `id` | 권장 | 이동과 개명에도 바뀌지 않는 문서 id |
| `project` | 프로젝트 문서 | 프로젝트 이름 |
| `status` | 종류에 따라 | 문서 상태. 기본 흐름은 `draft → active → review-needed → superseded → archived` |
| `nodes` | 명세·개념·결정·세션 등 | 이 문서가 속한 주제 [노드](../glossary.md) id 목록 |
| `sources` | 지식 문서를 고칠 때 | 근거가 된 세션·태스크로의 링크 |
| `updated` | 선택 | 마지막으로 고친 날. `kb stamp` 훅을 설치했으면 그 훅이 찍는다(플러그인은 이 훅을 설치하지 않는다) |
| `superseded_by` | `status: superseded` 일 때 | 이 문서를 대체한 문서 |
| `related` | 선택 | 언급 관계의 링크. 소유 관계는 `covers` 로 적는다 |
| `tags` | 선택 | `namespace/value` 형식 권장 (`project/shop-api`, `domain/refund`) |

**종류별 추가 필수 항목**

| `type` | 추가 필수 항목 |
|---|---|
| `specification` | `status`, `nodes` |
| `concept` | `nodes` |
| `planning` | `project`, `status`, `nodes`, `source`, `implementation` |
| `decision` | `project`, `status`, `nodes` |
| `session` | `project`, `machine`, `nodes` |

**`covers` 의 네 키** — 명세와 개념만 씁니다.

| 키 | 담는 것 | 예 |
|---|---|---|
| `paths` | 저장소 기준 상대 경로. 부분 문자열로 맞춘다 | `service/order-api/src/main/kotlin/com/example/order/refund/` |
| `symbols` | 클래스·함수 이름 | `RefundCalculationService` |
| `endpoints` | HTTP 메서드와 경로 접두 | `POST /v1/orders/{id}/refunds` |
| `tables` | 테이블 이름 | `refund_items` |

**기획 문서의 `implementation` 블록**

| 키 | 뜻 |
|---|---|
| `status` | 구현 검토 결과. `unreviewed`·`implemented`·`partial`·`diverged`·`not-implemented`·`superseded` 중 하나 |
| `reviewed` | 마지막으로 검토한 날. `unreviewed` 이면 생략 |
| `spec` | 이 기획을 반영한 지식 문서(구현을 기록한 명세) 링크. 있을 때만 |

**결정 레코드의 항목** — `decision add` 가 쓰는 YAML 의 `decision:` 아래 항목입니다.

| 항목 | 채우는 옵션 | 뜻 |
|---|---|---|
| `id`, `date` | 자동 | `DEC-<날짜>-<순번>` 과 기록한 날 |
| `topic` | `--topic` | 주제 |
| `decision` | `--decision` | 정한 것 |
| `reason` | `--reason` | 이유 |
| `alternatives` | `--alternative` (반복) | 검토했지만 고르지 않은 대안과 진 이유 |
| `background` | `--background` (반복) | 참고한 개념과 자료 |
| `affects` | `--affects` (반복) | 이 결정이 닿는 것 |
| `session`, `summary` | `--session`, `--summary` | 결정을 내린 세션과 한 줄 요약 |
| `nodes` | `--nodes` | 주제 노드 id |
| `supersedes` | `--supersedes` | 이 결정이 대체하는 이전 결정 |
| `verification_tier` | `--tier` | 검증 등급: `solo`·`self_verified`·`cross_verified` |
| `status`, `withdrawn_reason` | `decision withdraw` | 철회했을 때만 `withdrawn` 과 사유 |

## 보충

**`covers` 는 소유이지 언급이 아닙니다.** 코드 표면 하나는 정확히 한 문서가 소유합니다. 겹치면 검증이 경고합니다. 파일 하나하나가 아니라 모듈·패키지·라우트 접두처럼 이동에 안정적인 단위로 적습니다. 언급만 하는 관계는 `related` 에 둡니다. 이 구분이 흐려지면 한 파일을 여러 문서가 소유하게 되고, 바뀐 코드의 소유 문서를 찾는 검사가 소음이 됩니다. 코드 경로를 적는 것이지 코드를 vault 에 옮기는 것은 아닙니다.

**코드를 바꿨는데 문서를 고치지 않을 때.** 세션이나 태스크 문서에 `doc_change: none` 과 `doc_change_reason` 을 함께 적습니다. 사유 없는 `none` 은 허용되지 않습니다. 둘 다 없이 소유 문서도 갱신하지 않으면, 세션을 닫을 때 검사가 그 노드의 부채로 기록합니다.

**기획 문서의 두 상태.** frontmatter 의 `status` 는 기획 자체의 상태(`requested`·`planned`·`in-progress`·`realized`·`on-hold`·`archived`)이고, `implementation.status` 는 코드와 대조한 결과입니다. 둘은 다른 축입니다. 배포가 끝난(`realized`) 기획도 코드와 다를 수 있고, 그것이 `diverged` 입니다. `diverged` 나 `partial` 이면 `## 구현 검토` 표에 차이 행이 있어야 합니다. 표의 열은 `항목 | 기획 | 구현 | 차이 | 근거` 입니다. 차이를 어떻게 판정하는지는 [기획과 구현의 어긋남 판정](../guides/judge-a-divergence.md)에 있습니다.

**결정 노트는 생성물입니다.** `decision add`·`supersede`·`withdraw` 가 레코드를 쓰는 같은 실행 안에서 vault 의 `projects/<프로젝트>/decisions/` 에 노트를 다시 만듭니다. 노트의 frontmatter 에는 `title`·`id`·`type: decision`·`project`·`status`·`created`·`aliases`·`source_record` 가 들어갑니다. 대체된 결정의 `status: superseded` 는 레코드에 저장하지 않고, 다른 레코드의 `supersedes` 에서 유도합니다. 노트를 손으로 고치면 다음 생성 때 사라집니다. 노트가 레코드와 다르면 `decision regen-index` 로 다시 만들고, 결정 내용이 틀렸다면 새 결정으로 대체하거나 철회합니다. 결정을 남기는 절차는 [결정 기록하기](../guides/record-a-decision.md)에 있습니다.

**본문 규칙.** 본문의 제목은 `##` 부터 씁니다. `#` 은 frontmatter 의 `title` 과 겹치기 때문입니다. 종류별 본문 절 이름은 taxonomy 의 `body_sections` 가 정하고, 핸드오프 뼈대 같은 생성기도 거기서 제목을 가져옵니다.
