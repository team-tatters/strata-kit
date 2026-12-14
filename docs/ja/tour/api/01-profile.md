---
title: "1. プロファイルを選ぶ"
sidebar: { order: 1 }
status: ready   # draft | ready — ready のページだけが公開されます
translated_from: ec126813917e
---

# 1. プロファイルを選ぶ

## このレッスンですること

API コースは、共通コースを終えた人が、バックエンドのリポジトリで変わる部分だけを身につけるコースです。このレッスンを終えると、
Kotlin・Spring のリポジトリに合ったガイダンスを作れるようになり、プロファイルがガイダンスに何を加えたかを説明できるようになります。

手順は共通コースの [3. ガイダンスを作る](../common/03-guidance.md) と同じです（診断 → 提案 → 人の承認 → 生成）。今回は
ウィザードが Gradle ファイルを見て **プロファイル** `backend.kotlin-spring-cqrs` を見つけます。プロファイルとは、スタックごとにまとめた
カードの選択、レイヤーの順序、検査ツール、規約のことです（[用語集](../../glossary.md)）。このプロファイルはカードを二枚加えます。
一枚はコマンド（書き込み）とクエリ（読み取り）を分けるレイヤーのカード（should）で、もう一枚はソフトデリートのカードです。
ソフトデリートのカードはプロジェクトが選ぶ **採用型カード**（採用すると must になるカード）ですが、このプロファイルでは最初から
採用された状態で提案されます。

共通コースを終えていることが前提なので、環境変数 `STRATA_KIT`・`STRATA_VAULT` が設定されている必要があります。Web コースを先に
済ませた場合は同じ流れなので、出力の違いだけを見れば十分です。

## やってみる

vault に `shop-api` の記録が溜まる場所を作り、サンプルリポジトリを作ります。最小限のファイルだけで足りるのは、ウィザードがスタックを
見分けるために見るのが `build.gradle.kts`・`settings.gradle.kts` と、`build.gradle*` の中の `org.springframework` だけだからです。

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

> このツアーを書いた環境には Gradle がなく、このビルドファイルで実際にビルドはしていません。バージョンはご自身のプロジェクトの
> ものをそのまま使ってください。このレッスンのウィザードの段階は、ビルドとは関係なくファイルだけを見ます。

`src/main/kotlin/com/example/shop/ShopApiApplication.kt` に `@SpringBootApplication` クラスを一つ置いてコミットします。

### 診断

診断はリポジトリのファイルだけを読み、どのプロファイルが合うかとその根拠を書き出します。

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

`backend.kotlin-spring-cqrs` の下に根拠が三行（ファイルが二つ、ファイルの内容が一つ）表示されれば大丈夫です。

### 提案

共通コースで答えた内容をそのまま使い、`--profile` だけを変えます。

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

出力で見るべき行は `rec.data.soft-delete-only` です。`adopted (default from profile)` は、あなたが選んでいないのにプロファイルが
採用しておいた状態だという意味です。（この行の韓国語は `--locale ko` で生成したため表示されるカードの問いかけで、「『削除はソフトデリートのみ』
カードをこのプロジェクトの must として採用しますか? ドメインデータは物理削除せず、削除の印を付けて残し、既定のクエリから除外する」と
いう内容です。）詳しくは下の「何が起きたか」で説明します。

### 承認と生成

提案書 `.strata/kit/proposal.yaml` を読み、受け入れるなら `approved: true` に変えてから、ガイダンスファイルを作って確認します。

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" generate . --apply
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" verify .
```

## こう表示されれば成功

`verify` の要点です（一部省略）。`budget: ok` と `approved_musts: 13` を確認します。

```text
always_loaded_total: 5605
budget: ok
approved_musts: 13
trigger_samples: 8/8
```

生成された `AGENTS.md` では三行を確認します。上から順に、ソフトデリートの must カード、should カード一覧の末尾にある CQRS レイヤーの
カード、レイヤーの順序と検査ツールです。

```text
- **rec.data.soft-delete-only** — 도메인 데이터는 물리 삭제하지 않고 삭제 표시로 남겨 기본 조회에서 뺀다.
`rec.context.entry-view-budget` · … · `rec.structure.prepaid` · `rec.backend.cqrs-layers`
- 프로필 레이어: `L1 → LM1 → L2 → LM2 → L3 → Route` · 집행: archunit
```

（韓国語ロケールで生成したため、カードの説明と「プロファイルのレイヤー」「執行」というラベルが韓国語で書かれています。）

## 何が起きたか

- **must が 13** です。共通コース（12）より一つ多いのはソフトデリートのカードです。このカードは本来プロジェクトが選ぶ採用型カードですが、
  データベースにドメインデータを保存するサービスではほぼ常に当てはまるため、このプロファイルが最初から採用した状態で提案します。
  その行の `(default from profile)` がその意味です。同時に、あなたがまだ答えていないという印でもあります。4 レッスンで明示的に
  答えます。
- **`rec.backend.cqrs-layers`**（should）— コードは下から上へ、依存なし部品レイヤー (L1)、共通基盤レイヤー (LM1)、データ
  アクセスレイヤー (L2)、ドメイン調整レイヤー (LM2)、ユースケース組み立てレイヤー (L3)、リクエスト入口レイヤー (Route) に分かれます。各層は
  レイヤールールが許した下の層だけを使い、コマンドとクエリは別の経路を通ります。2 レッスンのテーマです。
- **執行: archunit** — このスタックでレイヤーの方向を最終的に判定するのは、テストとして動く ArchUnit です。3 レッスンで
  組み込みます。

## 詰まったら

| 表示されるもの | すること |
|---|---|
| `matched_profiles: {}` | `build.gradle.kts`（または `build.gradle`・`settings.gradle.kts`）がリポジトリの最上位にあるか、ビルドファイルに `org.springframework` があるかを確認します |
| must が 13 にならない | `~/.strata/config.yaml` の `wizard.adopt_cards` に書いたカードは、すべてのプロジェクトで採用された状態で提案されます（`default from user`） |
| データベースのないサービスだ | ソフトデリートのカードは、永続化されるドメインデータがなければ当てはまりません。4 レッスンの「断る」を見てください |

## 次のレッスン

[2. CQRS のレイヤー](02-cqrs-layers.md) — ガイダンスに書かれた六つの層に、注文の作成（コマンド）と注文の照会（クエリ）を実際に分けて置きます。
