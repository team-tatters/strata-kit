---
title: "1. Choose a profile"
sidebar: { order: 1 }
status: ready   # draft | ready — only ready pages are published
translated_from: ec126813917e
---

# 1. Choose a profile

## What you will do in this lesson

The API course is for people who have finished the common course and want to learn only what changes in a backend
repository. By the end of this lesson you can create guidance that fits a Kotlin and Spring repository, and you can
explain what the profile added to the guidance.

The procedure is the same as in the common course's [3. Create guidance](../common/03-guidance.md) (diagnose → propose
→ a person approves → generate). This time the wizard looks at the Gradle files and finds the **profile**
`backend.kotlin-spring-cqrs`. A profile is the card selection, layer order, checking tools and conventions bundled for
one stack ([glossary](../../glossary.md)). This profile adds two cards. One is a layer card that separates commands
(writes) from queries (reads) (should); the other is the soft-delete card. The soft-delete card is an **opt-in card**
(one that becomes a must once the project adopts it), and this profile proposes it already adopted.

Because the lesson assumes you finished the common course, the `STRATA_KIT` and `STRATA_VAULT` environment variables
must be set. If you did the web course first, it is the same flow, so you only need to watch for differences in the
output.

## Try it

Create the place in the vault where `shop-api`'s records will accumulate, and create the example repository. A handful
of files is enough because, to recognise the stack, the wizard looks only at `build.gradle.kts`, `settings.gradle.kts`
and `org.springframework` inside `build.gradle*`.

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

> The environment this tour was written in had no Gradle, so this build file was never built. Use the versions from your
> own project. The wizard steps in this lesson look only at files, regardless of the build.

Put one `@SpringBootApplication` class in `src/main/kotlin/com/example/shop/ShopApiApplication.kt` and commit.

### Diagnose

Diagnosis reads only the repository's files and writes down which profile fits and why.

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

You are looking for three lines of evidence (two files, one file content) under `backend.kotlin-spring-cqrs`.

### Propose

Reuse the answers you gave in the common course and change only `--profile`.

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

The line to look at is `rec.data.soft-delete-only` (because of `--locale ko` its question is in Korean: "Adopt the
'soft delete only' card as a must for this project? Domain data is not physically deleted; it is left with a deletion
mark and excluded from default queries."). `adopted (default from profile)` means the profile adopted it although you
did not choose it. This is explained under "What happened" below.

### Approve and generate

Read the proposal `.strata/kit/proposal.yaml`; if you accept it, change it to `approved: true`, then generate the
guidance files and check them.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" generate . --apply
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" verify .
```

## What you should see

The gist of `verify` (trimmed). Look at `budget: ok` and `approved_musts: 13`.

```text
always_loaded_total: 5605
budget: ok
approved_musts: 13
trigger_samples: 8/8
```

In the generated `AGENTS.md`, look at three lines. From the top: the soft-delete must card, the CQRS layer card at the
end of the should card list, and the layer order with its checking tool (`프로필 레이어` is "profile layers", `집행` is
"enforced by").

```text
- **rec.data.soft-delete-only** — 도메인 데이터는 물리 삭제하지 않고 삭제 표시로 남겨 기본 조회에서 뺀다.
`rec.context.entry-view-budget` · … · `rec.structure.prepaid` · `rec.backend.cqrs-layers`
- 프로필 레이어: `L1 → LM1 → L2 → LM2 → L3 → Route` · 집행: archunit
```

## What happened

- **must is 13**, one more than the common course (12): the soft-delete card. It is really an opt-in card the project
  chooses, but it fits almost every service that stores domain data in a database, so this profile proposes it adopted
  by default. That is what `(default from profile)` on that line means. It is also a sign that you have not answered
  yet — you answer explicitly in lesson 4.
- **`rec.backend.cqrs-layers`** (should) — from the bottom up, code is split into the No-Dependency Component Layer (L1), the
  Shared Base Layer (LM1), the Data Access Layer (L2), the Domain Coordination Layer (LM2), the Use-Case Composition
  Layer (L3) and the Request Entry Layer (Route). Each layer uses only the lower layers the layer rules allow, and
  commands and queries take different paths. This is the subject of lesson 2.
- **Enforced by archunit** — in this stack, the final verdict on layer direction comes from ArchUnit running as a test.
  You attach it in lesson 3.

## If you get stuck

| What you see | What to do |
|---|---|
| `matched_profiles: {}` | Check that `build.gradle.kts` (or `build.gradle`, `settings.gradle.kts`) is at the top of the repository and that the build file contains `org.springframework` |
| must is not 13 | Cards listed in `wizard.adopt_cards` in `~/.strata/config.yaml` are proposed as adopted in every project (`default from user`) |
| The service has no database | The soft-delete card does not fit when there is no persistent domain data. See "decline" in lesson 4 |

## Next lesson

[2. CQRS layers](02-cqrs-layers.md) — divide order creation (a command) and order lookup (a query) into the six layers
the guidance lists.
