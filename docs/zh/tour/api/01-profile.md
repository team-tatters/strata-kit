---
title: "1. 选择配置文件"
sidebar: { order: 1 }
status: ready   # draft | ready — 只有 ready 页面会公开
translated_from: ec126813917e
---

# 1. 选择配置文件

## 本课要做的事

API 课程面向已经学完通用课程的人，只讲后端仓库中有所不同的部分。学完本课，你就能为 Kotlin · Spring 仓库生成合适的指引，并能说明配置文件给指引添加了什么。

步骤与通用课程的 [3. 生成指引](../common/03-guidance.md)相同（诊断 → 提案 → 人工批准 → 生成）。这一次，向导会根据 Gradle 文件找到**配置文件（profile）** `backend.kotlin-spring-cqrs`。配置文件是按技术栈打包好的卡片选择、层顺序、检查工具和约定（[术语](../../glossary.md)）。这个配置文件添加两张卡片：一张是把命令（写）和查询（读）分开的层卡片（should），另一张是软删除卡片。软删除卡片本是由项目自行选择的**采纳型卡片**（采纳后即成为 must 的卡片），但在这个配置文件中会以默认已采纳的状态提出。

由于假定你已学完通用课程，`STRATA_KIT`、`STRATA_VAULT` 环境变量应当已经设置好。如果先学了 Web 课程，流程相同，只需看输出的差别。

## 动手试试

在 vault 中为 `shop-api` 准备存放记录的位置，并创建示例仓库。只放最少的文件就够了，因为向导识别技术栈时只看 `build.gradle.kts`、`settings.gradle.kts` 以及 `build.gradle*` 中的 `org.springframework`。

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

> 编写本教程的环境里没有 Gradle，所以没有用这个构建文件实际构建过。版本请直接沿用你项目中的版本。本课的向导步骤与构建无关，只看文件。

在 `src/main/kotlin/com/example/shop/ShopApiApplication.kt` 中放一个 `@SpringBootApplication` 类，然后提交。

### 诊断

诊断只读取仓库中的文件，写下哪个配置文件合适以及依据。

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

在 `backend.kotlin-spring-cqrs` 下看到三行依据（两个文件、一处文件内容）即可。

### 提案

沿用在通用课程中给出的回答，只改 `--profile`。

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

输出中要看的是 `rec.data.soft-delete-only` 这一行（由于 `--locale ko`，问题是韩语，意思是“是否把‘删除只做软删除’卡片采纳为本项目的 must？领域数据不做物理删除，而是留下删除标记并从默认查询中排除。”）。`adopted (default from profile)` 表示你并没有选择，而是配置文件替你采纳了。下面的“发生了什么”中会解释。

### 批准与生成

阅读提案 `.strata/kit/proposal.yaml`，接受的话就改为 `approved: true`，然后生成指引文件并确认。

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" generate . --apply
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" verify .
```

## 看到这些就对了

`verify` 的要点（节选）。看 `budget: ok` 和 `approved_musts: 13`。

```text
always_loaded_total: 5605
budget: ok
approved_musts: 13
trigger_samples: 8/8
```

在生成的 `AGENTS.md` 中看三行。从上往下依次是：软删除 must 卡片、should 卡片列表末尾的 CQRS 层卡片、层顺序和检查工具。

```text
- **rec.data.soft-delete-only** — 도메인 데이터는 물리 삭제하지 않고 삭제 표시로 남겨 기본 조회에서 뺀다.
`rec.context.entry-view-budget` · … · `rec.structure.prepaid` · `rec.backend.cqrs-layers`
- 프로필 레이어: `L1 → LM1 → L2 → LM2 → L3 → Route` · 집행: archunit
```

## 发生了什么

- **must 有 13 张**。比通用课程（12 张）多出的一张是软删除卡片。这张卡片本是由项目选择的采纳型卡片，但对于把领域数据存入数据库的服务几乎总是适用，所以这个配置文件默认采纳并提出。那一行的 `(default from profile)` 就是这个意思。这也表明你还没有作答——第 4 课会明确作答。
- **`rec.backend.cqrs-layers`**（should）——代码自下而上分为无依赖组件层（L1）、共享基础层（LM1）、数据访问层（L2）、领域协调层（LM2）、用例组合层（L3）、请求入口层（Route）。每一层只使用层规则所允许的下层，命令和查询走不同的路径。这是第 2 课的主题。
- **执行（`집행`）：archunit**——在这个技术栈中，最终判定层方向的是作为测试运行的 ArchUnit。第 3 课接入。

## 遇到问题时

| 看到的现象 | 怎么做 |
|---|---|
| `matched_profiles: {}` | 确认 `build.gradle.kts`（或 `build.gradle`、`settings.gradle.kts`）位于仓库顶层，并且构建文件中有 `org.springframework` |
| must 不是 13 张 | 写在 `~/.strata/config.yaml` 的 `wizard.adopt_cards` 中的卡片，在所有项目中都会以已采纳状态提出（`default from user`） |
| 这是没有数据库的服务 | 没有持久化领域数据时，软删除卡片并不适用。参见第 4 课的“拒绝” |

## 下一课

[2. CQRS 分层](02-cqrs-layers.md)——把订单创建（命令）和订单查询（查询）真正分到指引中写明的六个层里。
