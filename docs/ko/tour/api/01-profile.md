---
title: "1. 프로필 고르기"
sidebar: { order: 1 }
status: ready   # draft | ready — ready 만 공개된다
---

# 1. 프로필 고르기

## 이 레슨에서 할 일

API 코스는 공통 코스를 마친 사람이 백엔드 저장소에서 달라지는 부분만 익히는 코스입니다. 이 레슨을 마치면 Kotlin·Spring
저장소에 맞는 지침을 만들 수 있고, 프로필이 지침에 무엇을 더했는지 설명할 수 있습니다.

절차는 공통 코스의 [3. 지침 만들기](../common/03-guidance.md)와 같습니다(진단 → 제안 → 사람의 승인 → 생성). 이번에는
마법사가 Gradle 파일을 보고 **프로필** `backend.kotlin-spring-cqrs` 를 찾습니다. 프로필은 스택마다 묶어 둔 카드 선택,
레이어 순서, 검사 도구, 컨벤션입니다([용어](../../glossary.md)). 이 프로필은 카드 둘을 더합니다. 하나는 명령(쓰기)과
조회(읽기)를 나눈 레이어 카드(should)이고, 다른 하나는 소프트 삭제 카드입니다. 소프트 삭제 카드는 프로젝트가 고르는
**채택형 카드**(채택하면 must 가 되는 카드)인데, 이 프로필에서는 기본으로 채택된 채 제안됩니다.

공통 코스를 마쳤다고 가정하므로 `STRATA_KIT`·`STRATA_VAULT` 환경 변수가 잡혀 있어야 합니다. 웹 코스를 먼저 했다면 같은
흐름이니 출력의 차이만 보면 됩니다.

## 해 보기

vault 에 `shop-api` 의 기록이 쌓일 자리를 만들고 예시 저장소를 만듭니다. 최소한의 파일만 두어도 되는 이유는, 마법사가
스택을 알아보려고 보는 것이 `build.gradle.kts`·`settings.gradle.kts` 와 `build.gradle*` 안의 `org.springframework` 뿐이기
때문입니다.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" vault-init "$STRATA_VAULT" --project shop-api
$ mkdir -p ~/workspace/shop-api && cd ~/workspace/shop-api && git init
$ echo 'rootProject.name = "shop-api"' > settings.gradle.kts
```

```kotlin
// build.gradle.kts
plugins {
    kotlin("jvm") version "2.5.0"
    kotlin("plugin.spring") version "2.5.0"
    kotlin("plugin.jpa") version "2.5.0"
    id("org.springframework.boot") version "4.2.0"
    id("io.spring.dependency-management") version "1.1.7"
}

group = "com.example"
version = "0.1.0"

java { toolchain { languageVersion = JavaLanguageVersion.of(25) } }

repositories { mavenCentral() }

dependencies {
    implementation("org.springframework.boot:spring-boot-starter-web")
    implementation("org.springframework.boot:spring-boot-starter-data-jpa")
    implementation("com.fasterxml.jackson.module:jackson-module-kotlin")
    implementation("org.jetbrains.kotlin:kotlin-reflect")
    runtimeOnly("com.h2database:h2")
    testImplementation("org.springframework.boot:spring-boot-starter-test")
    testRuntimeOnly("org.junit.platform:junit-platform-launcher")
}

tasks.withType<Test> { useJUnitPlatform() }
```

> 이 투어를 쓴 환경에는 Gradle 이 없어 이 빌드 파일로 빌드해 보지 않았습니다. 판(version)은 여러분 프로젝트의 것을
> 그대로 쓰세요. 이 레슨의 마법사 단계는 빌드와 상관없이 파일만 봅니다.

`src/main/kotlin/com/example/shop/ShopApiApplication.kt` 에 `@SpringBootApplication` 클래스 하나를 두고 커밋합니다.

### 진단

진단은 저장소의 파일만 읽고, 어떤 프로필이 맞는지와 그 근거를 적습니다.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" diagnose . --apply
```

```text
matched_profiles:
  backend.kotlin-spring-cqrs:
  - file:build.gradle.kts
  - file:settings.gradle.kts
  - content:build.gradle.kts~org.springframework
always_loaded_total: 0
budget_ok: true
…
```

`backend.kotlin-spring-cqrs` 아래에 근거 세 줄(파일 둘, 파일 내용 하나)이 보이면 됩니다.

### 제안

공통 코스에서 준 답을 그대로 쓰고 `--profile` 만 바꿉니다.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" recommend . \
    --profile backend.kotlin-spring-cqrs --uses-vault yes --domain personal --harness claude --locale ko \
    --answer team_size=1 --answer lifetime=years --answer shared_envs=none --answer runtime=uv-venv \
    --apply
```

```text
proposal: 21 cards (13 must), 0 waived, 0 problems → .strata/kit/proposal.yaml
  facts: uses_vault True, uses_quilt False, domain_work False
  = rec.decision.orchestrator-decisions-flow-to-records: not loaded (condition uses_quilt)
  = rec.kb.generated-views: loaded (condition uses_vault)
  = rec.kb.link-currency: loaded (condition uses_vault)
  ? rec.data.soft-delete-only: adopted (default from profile) — “삭제는 소프트 삭제만” 카드를 이 프로젝트의 must 로 채택합니까? 도메인 데이터는 물리 삭제하지 않고 삭제 표시로 남겨 기본 조회에서 뺀다.
  ? rec.kb.covers-owner: adopted (default from fact:uses_vault) — …
  ? rec.kb.session-records-in-vault: adopted (default from fact:uses_vault) — …
  ? rec.placement.minimal-strata-in-code-repo: not adopted — …
  ? rec.workflow.worktree-only-with-consent: not adopted — …
  …
```

출력에서 볼 줄은 `rec.data.soft-delete-only` 입니다. `adopted (default from profile)` — 여러분이 고르지 않았는데
프로필이 채택해 둔 상태라는 뜻입니다. 아래 "무슨 일이 일어났나" 에서 설명합니다.

### 승인과 생성

제안서 `.strata/kit/proposal.yaml` 을 읽고, 받아들이면 `approved: true` 로 바꾼 뒤 지침 파일을 만들고 확인합니다.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" generate . --apply
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" verify .
```

## 이렇게 보이면 된 것

`verify` 의 요점(줄임). `budget: ok` 와 `approved_musts: 13` 을 봅니다.

```text
always_loaded_total: 5605
budget: ok
approved_musts: 13
trigger_samples: 8/8
```

생성된 `AGENTS.md` 에서는 세 줄을 봅니다. 위에서부터 소프트 삭제 must 카드, should 카드 목록 끝의 CQRS 레이어 카드,
레이어 순서와 검사 도구입니다.

```text
- **rec.data.soft-delete-only** — 도메인 데이터는 물리 삭제하지 않고 삭제 표시로 남겨 기본 조회에서 뺀다.
`rec.context.entry-view-budget` · … · `rec.structure.prepaid` · `rec.backend.cqrs-layers`
- 프로필 레이어: `L1 → LM1 → L2 → LM2 → L3 → Route` · 집행: archunit
```

## 무슨 일이 일어났나

- **must 가 13** 입니다. 공통 코스(12)보다 하나 많은 것은 소프트 삭제 카드입니다. 이 카드는 원래 프로젝트가 고르는
  채택형 카드인데, 데이터베이스에 도메인 데이터를 저장하는 서비스에서는 거의 언제나 맞으므로 이 프로필이 기본으로 채택해 제안합니다. 그 줄의
  `(default from profile)` 이 그 뜻입니다. 여러분이 아직 답하지 않았다는 표시이기도 합니다 — 4 레슨에서 명시적으로
  답합니다.
- **`rec.backend.cqrs-layers`**(should) — 코드는 아래에서 위로 의존 없는 부품 레이어(L1), 공통 기반 레이어(LM1), 데이터
  접근 레이어(L2), 도메인 조정 레이어(LM2), 유스케이스 조합 레이어(L3), 요청 진입 레이어(Route)로 나뉩니다. 각 층은
  레이어 규칙이 허용한 아래 층만 쓰고, 명령과 조회는 다른 경로로 갑니다. 2 레슨의 주제입니다.
- **집행: archunit** — 이 스택에서 레이어 방향을 최종 판정하는 것은 테스트로 도는 ArchUnit 입니다. 3 레슨에서
  붙입니다.

## 막히면

| 보이는 것 | 할 일 |
|---|---|
| `matched_profiles: {}` | `build.gradle.kts`(또는 `build.gradle`·`settings.gradle.kts`)가 저장소 맨 위에 있는지, 빌드 파일에 `org.springframework` 가 있는지 봅니다 |
| must 가 13이 아니다 | `~/.strata/config.yaml` 의 `wizard.adopt_cards` 에 적은 카드는 모든 프로젝트에서 채택된 채로 제안됩니다(`default from user`) |
| 데이터베이스가 없는 서비스다 | 소프트 삭제 카드는 영속 도메인 데이터가 없으면 맞지 않습니다. 4 레슨의 "거절" 을 봅니다 |

## 다음 레슨

[2. CQRS 레이어](02-cqrs-layers.md) — 지침에 적힌 여섯 층에 주문 생성(명령)과 주문 조회(조회)를 실제로 나눠 놓습니다.
