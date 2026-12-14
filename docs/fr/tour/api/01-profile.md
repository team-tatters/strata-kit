---
title: "1. Choisir un profil"
sidebar: { order: 1 }
status: ready   # draft | ready — seules les pages ready sont publiées
translated_from: ec126813917e
---

# 1. Choisir un profil

## Ce que vous allez faire

Le parcours API s'adresse à ceux qui ont terminé le parcours commun et veulent apprendre seulement ce qui change dans un
dépôt backend. À la fin de cette leçon, vous saurez créer des consignes adaptées à un dépôt Kotlin et Spring, et
expliquer ce que le profil y a ajouté.

La démarche est la même que dans la leçon [3. Créer les consignes](../common/03-guidance.md) du parcours commun
(diagnostic → proposition → approbation par une personne → génération). Cette fois, l'assistant examine les fichiers
Gradle et trouve le **profil** `backend.kotlin-spring-cqrs`. Un profil regroupe, pour une stack donnée, une sélection de
cartes, un ordre de couches, des outils de contrôle et des conventions ([glossaire](../../glossary.md)). Ce profil ajoute
deux cartes. La première est une carte de couches qui sépare les commandes (écritures) des requêtes (lectures) (should) ;
la seconde est la carte de suppression logique. La carte de suppression logique est une **carte optionnelle (opt-in)**
(une carte qui devient must dès que le projet l'adopte), et ce profil la propose déjà adoptée par défaut.

Comme la leçon suppose que vous avez terminé le parcours commun, les variables d'environnement `STRATA_KIT` et
`STRATA_VAULT` doivent être définies. Si vous avez fait le parcours web d'abord, c'est le même déroulement : il suffit de
repérer les différences dans les sorties.

## À vous de jouer

Créez dans le vault l'emplacement où s'accumuleront les traces de `shop-api`, puis créez le dépôt d'exemple. Quelques
fichiers suffisent, car pour reconnaître la stack l'assistant ne regarde que `build.gradle.kts`, `settings.gradle.kts`
et la présence de `org.springframework` dans `build.gradle*`.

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

> L'environnement dans lequel cette visite a été écrite n'avait pas Gradle : ce fichier de build n'a donc jamais été
> construit. Utilisez les versions de votre propre projet. Les étapes de l'assistant dans cette leçon ne regardent que
> les fichiers, indépendamment du build.

Placez une classe `@SpringBootApplication` dans `src/main/kotlin/com/example/shop/ShopApiApplication.kt` et commitez.

### Diagnostic

Le diagnostic lit uniquement les fichiers du dépôt et note quel profil convient, avec ses justifications.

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

Vous devez voir trois lignes de justification sous `backend.kotlin-spring-cqrs` (deux fichiers, un contenu de fichier).

### Proposition

Reprenez telles quelles les réponses données dans le parcours commun et changez seulement `--profile`.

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

La ligne à regarder est `rec.data.soft-delete-only` (à cause de `--locale ko`, sa question est en coréen : « Adopter la
carte "suppression logique uniquement" comme must de ce projet ? Les données du domaine ne sont pas supprimées
physiquement ; elles restent avec une marque de suppression et sont exclues des requêtes par défaut. »).
`adopted (default from profile)` signifie que le profil l'a adoptée alors que vous ne l'avez pas choisie. C'est expliqué
plus bas, dans « Ce qui s'est passé ».

### Approbation et génération

Lisez la proposition `.strata/kit/proposal.yaml` ; si vous l'acceptez, passez-la à `approved: true`, puis générez les
fichiers de consignes et vérifiez-les.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" generate . --apply
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" verify .
```

## Ce que vous devez voir

L'essentiel de `verify` (abrégé). Regardez `budget: ok` et `approved_musts: 13`.

```text
always_loaded_total: 5605
budget: ok
approved_musts: 13
trigger_samples: 8/8
```

Dans le `AGENTS.md` généré, regardez trois lignes. De haut en bas : la carte must de suppression logique, la carte de
couches CQRS à la fin de la liste des cartes should, et l'ordre des couches avec son outil de contrôle (`프로필 레이어`
signifie « couches du profil », `집행` « appliqué par »).

```text
- **rec.data.soft-delete-only** — 도메인 데이터는 물리 삭제하지 않고 삭제 표시로 남겨 기본 조회에서 뺀다.
`rec.context.entry-view-budget` · … · `rec.structure.prepaid` · `rec.backend.cqrs-layers`
- 프로필 레이어: `L1 → LM1 → L2 → LM2 → L3 → Route` · 집행: archunit
```

## Ce qui s'est passé

- **must vaut 13**, un de plus que dans le parcours commun (12) : c'est la carte de suppression logique. Il s'agit en
  principe d'une carte optionnelle que le projet choisit, mais elle convient à presque tous les services qui stockent
  des données de domaine dans une base de données ; ce profil la propose donc adoptée par défaut. C'est le sens de
  `(default from profile)` sur cette ligne. C'est aussi le signe que vous n'avez pas encore répondu — vous répondrez
  explicitement dans la leçon 4.
- **`rec.backend.cqrs-layers`** (should) — de bas en haut, le code se répartit en Couche de composants sans dépendance
  (L1), Couche de base partagée (LM1), Couche d'accès aux données (L2), Couche de coordination du domaine (LM2), Couche
  de composition des cas d'usage (L3) et Couche d'entrée des requêtes (Route). Chaque couche n'utilise que les couches
  inférieures que les règles de couches lui permettent, et les commandes et les requêtes empruntent des chemins
  différents. C'est le sujet de la leçon 2.
- **Appliqué par archunit** — dans cette stack, le verdict final sur le sens des couches revient à ArchUnit, exécuté
  comme un test. Vous le mettrez en place dans la leçon 3.

## En cas de blocage

| Ce que vous voyez | Que faire |
|---|---|
| `matched_profiles: {}` | Vérifiez que `build.gradle.kts` (ou `build.gradle`, `settings.gradle.kts`) se trouve à la racine du dépôt et que le fichier de build contient `org.springframework` |
| must ne vaut pas 13 | Les cartes listées dans `wizard.adopt_cards` de `~/.strata/config.yaml` sont proposées adoptées dans tous les projets (`default from user`) |
| Le service n'a pas de base de données | La carte de suppression logique ne convient pas sans données de domaine persistantes. Voir « refuser » dans la leçon 4 |

## Leçon suivante

[2. Couches CQRS](02-cqrs-layers.md) — répartissez réellement la création d'une commande client (côté commande) et sa
consultation (côté requête) dans les six couches que listent les consignes.
