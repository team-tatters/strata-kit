---
title: "1. Elegir un perfil"
sidebar: { order: 1 }
status: ready   # draft | ready — solo se publican las páginas ready
translated_from: ec126813917e
---

# 1. Elegir un perfil

## Qué harás en esta lección

El curso de API es para quien ya terminó el curso común y quiere aprender solo lo que cambia en un repositorio de
backend. Al terminar esta lección podrás crear una guía adecuada para un repositorio de Kotlin y Spring, y explicar qué
añadió el perfil a la guía.

El procedimiento es el mismo que en [3. Crear la guía](../common/03-guidance.md) del curso común (diagnóstico →
propuesta → aprobación de una persona → generación). Esta vez el asistente mira los archivos de Gradle y encuentra el
**perfil** `backend.kotlin-spring-cqrs`. Un perfil es la selección de tarjetas, el orden de capas, las herramientas de
comprobación y las convenciones agrupadas para cada stack ([glosario](../../glossary.md)). Este perfil añade dos
tarjetas. Una es la tarjeta de capas que separa comandos (escritura) y consultas (lectura) (should); la otra es la
tarjeta de borrado lógico. La tarjeta de borrado lógico es una **tarjeta adoptable** (una tarjeta que pasa a ser must
cuando el proyecto la adopta), pero este perfil la propone ya adoptada por defecto.

Como se da por hecho que terminaste el curso común, las variables de entorno `STRATA_KIT` y `STRATA_VAULT` tienen que
estar definidas. Si hiciste antes el curso web, el flujo es el mismo, así que basta con fijarte en las diferencias de la
salida.

## Pruébalo

Crea en el vault el lugar donde se irán acumulando los registros de `shop-api` y crea el repositorio de ejemplo. Basta
con dejar unos pocos archivos, porque lo único que mira el asistente para reconocer el stack es `build.gradle.kts`,
`settings.gradle.kts` y `org.springframework` dentro de `build.gradle*`.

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

> En el entorno donde se escribió este tour no había Gradle, así que este archivo de build no se llegó a compilar. Usa
> tal cual las versiones de tu propio proyecto. Los pasos del asistente en esta lección solo miran archivos, sin
> depender del build.

Pon una clase `@SpringBootApplication` en `src/main/kotlin/com/example/shop/ShopApiApplication.kt` y haz commit.

### Diagnóstico

El diagnóstico solo lee los archivos del repositorio y anota qué perfil encaja y por qué.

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

Está bien si bajo `backend.kotlin-spring-cqrs` aparecen tres líneas de evidencia (dos archivos y un contenido de
archivo).

### Propuesta

Usa tal cual las respuestas que diste en el curso común y cambia solo `--profile`.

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

La línea que hay que mirar en la salida es `rec.data.soft-delete-only` (por `--locale ko` su pregunta sale en coreano; en
español: «¿Adoptar la tarjeta "solo borrado lógico" como must de este proyecto? Los datos del dominio no se borran
físicamente: se dejan con una marca de borrado y se excluyen de las consultas por defecto»). `adopted (default from profile)` significa que tú no lo elegiste, pero el perfil lo dejó
adoptado. Se explica más abajo, en "Qué ha pasado".

### Aprobación y generación

Lee la propuesta `.strata/kit/proposal.yaml`; si la aceptas, cámbiala a `approved: true` y después genera los archivos
de guía y compruébalos.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" generate . --apply
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" verify .
```

## Qué deberías ver

Lo esencial de `verify` (abreviado). Mira `budget: ok` y `approved_musts: 13`.

```text
always_loaded_total: 5605
budget: ok
approved_musts: 13
trigger_samples: 8/8
```

En el `AGENTS.md` generado, mira tres líneas. De arriba abajo: la tarjeta must de borrado lógico, la tarjeta de capas
CQRS al final de la lista de tarjetas should, y el orden de capas con su herramienta de comprobación (`프로필 레이어` es
"capas del perfil" y `집행` es "aplicado por").

```text
- **rec.data.soft-delete-only** — 도메인 데이터는 물리 삭제하지 않고 삭제 표시로 남겨 기본 조회에서 뺀다.
`rec.context.entry-view-budget` · … · `rec.structure.prepaid` · `rec.backend.cqrs-layers`
- 프로필 레이어: `L1 → LM1 → L2 → LM2 → L3 → Route` · 집행: archunit
```

## Qué ha pasado

- **Hay 13 must.** La que sobra respecto al curso común (12) es la tarjeta de borrado lógico. En principio es una tarjeta
  adoptable que elige el proyecto, pero en un servicio que guarda datos del dominio en una base de datos encaja casi
  siempre, así que este perfil la propone adoptada por defecto. Eso es lo que significa `(default from profile)` en esa
  línea. También indica que todavía no has respondido: lo harás de forma explícita en la lección 4.
- **`rec.backend.cqrs-layers`** (should): el código se divide, de abajo arriba, en Capa de componentes sin dependencias (L1),
  Capa de base compartida (LM1), Capa de acceso a datos (L2), Capa de coordinación de dominio (LM2), Capa de composición de
  casos de uso (L3) y Capa de entrada de peticiones (Route). Cada capa usa solo las capas inferiores que permiten las reglas
  de capas, y los comandos y las consultas van por caminos distintos. Es el tema de la lección 2.
- **Aplicado por archunit**: en este stack, quien juzga en última instancia la dirección de las capas es ArchUnit, que
  se ejecuta como test. Lo añadirás en la lección 3.

## Si te atascas

| Lo que ves | Qué hacer |
|---|---|
| `matched_profiles: {}` | Comprueba que `build.gradle.kts` (o `build.gradle`, `settings.gradle.kts`) está en la raíz del repositorio y que el archivo de build contiene `org.springframework` |
| No hay 13 must | Las tarjetas que pusiste en `wizard.adopt_cards` de `~/.strata/config.yaml` se proponen adoptadas en todos los proyectos (`default from user`) |
| El servicio no tiene base de datos | La tarjeta de borrado lógico no encaja si no hay datos del dominio persistentes. Mira "rechazar" en la lección 4 |

## Siguiente lección

[2. Capas CQRS](02-cqrs-layers.md): reparte de verdad la creación de pedidos (comando) y la consulta de pedidos (consulta)
en las seis capas que indica la guía.
