---
title: "3. ArchUnit check"
sidebar: { order: 3 }
status: ready   # draft | ready — only ready pages are published
translated_from: 1fbb0ca89e45
---

# 3. ArchUnit check

## What you will do in this lesson

The layer direction set in lesson 2 is, for now, only a request: breaking it stops nothing. In this lesson you tie that
direction into **tests**. ArchUnit is a library that checks dependencies between classes as JUnit tests. Once you copy
the profile's ArchUnit template (`StrataLayerRulesTest`), `./gradlew test` checks layer direction, domain isolation, and
even the detour of looking up beans by name to slip past the checks. By the end you know what catches layer violations
in this stack (and what does not), and you can set the check's **grade** (how hard a violation stops work).

You create, on purpose, a violation in which the controller calls L2 directly, and set the grade the same way as in the
web course.

> **The tests in this lesson could not be run in the environment where this tour was written.** That environment had a
> JDK but no Gradle, and Gradle was not downloaded separately. So the output of `./gradlew test` is not included. Every
> output shown below comes from kit commands that were actually run (copying files, the edit hook, doctor, the wizard).
> The test steps are written only as "what to check when you run it".

## Try it

### Install the templates

Copy the two templates into the test sources, replacing the placeholder `{{BASE_PACKAGE}}` with this project's root
package. The final `grep` counts any placeholders left unreplaced.

```sh
$ E="$STRATA_KIT/profiles/backend.kotlin-spring-cqrs/enforcement"
$ D=src/test/kotlin/com/example/shop/architecture
$ mkdir -p $D
$ for f in StrataRules StrataLayerRulesTest; do
    sed 's/{{BASE_PACKAGE}}/com.example.shop/g' "$E/$f.kt.template" > "$D/$f.kt"; done
$ grep -c "{{" $D/*.kt
```

```text
src/test/kotlin/com/example/shop/architecture/StrataRules.kt:0
src/test/kotlin/com/example/shop/architecture/StrataLayerRulesTest.kt:0
```

0 for both files, meaning no placeholder is left, is what you want. If one remains, the tests find no classes at all.
Next, add the test dependencies to `build.gradle.kts` (exactly the profile's `build.gradle.kts.snippet`; JUnit 5 comes
with Spring Boot's starter-test).

```kotlin
dependencies {
    testImplementation("com.tngtech.archunit:archunit:1.4.1")
    testImplementation("org.yaml:snakeyaml:2.2")
}
```

### What to check when you run it

```sh
$ ./gradlew test --tests '*StrataLayerRulesTest'
```

This command could not be run in this environment. When you run it in yours, what to look for is that all three tests
below pass. Lesson 2's code was written to fit the way the first test looks (calls and field access between layers are
allowed as the `can_reference` table says) — L3 handles only L2's DTOs instead of entities, and opens transactions
through an L1 port. It has not, however, been confirmed by the test in this environment.

| Test | What it checks |
|---|---|
| `layer dependency direction - no can_reference violations` | That each layer uses only the layers listed in its `can_reference` |
| `domain slice isolation - no cross-domain references in cross_reference false layers` | That in L2, LM2 and L3 there are no references between domains, such as `data.order` calling `data.refund` |
| `no bean lookup by string name - blocks bypassing static layer checks` | That there is no way around the static checks by finding beans without a type reference, such as `BeanFactory.getBean("…")` |

### Create a violation

Add an import so the controller can use the query service (L2) directly. As you saw in lesson 2, the controller must go
through the use case (L3).

```kotlin
// controller/OrderController.kt
import com.example.shop.data.order.OrderQueryService   // Route → L2: 금지
```

(The comment reads "Route → L2: forbidden".) Route may use only L3 and L1, so the first test should catch this dependency
and fail (not confirmed in this environment). The **edit hook**, which runs right after the agent changes a file, sees the
same violation too. `check-layer` runs that hook by hand.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" check-layer src/main/kotlin/com/example/shop/controller/OrderController.kt; echo "exit $?"
```

```text
❌ Strata 레이어 위반 — 쓴 뒤 감지 — src/main/kotlin/com/example/shop/controller/OrderController.kt
   현재 레이어: Route_Controller
   참조 가능: ['L3_Composite', 'L1_Component']

   ⚠ [dependency_direction] Route_Controller에서 L2_DataLayer 참조 불가. 허용: ['L3_Composite', 'L1_Component'] — src/main/kotlin/com/example/shop/data/order/OrderQueryService.kt
     import: com.example.shop.data.order.OrderQueryService

exit 2
```

The edit hook (its message is in Korean: "layer violation — detected after write", current layer, layers it may
reference) maps the package on the import line to a layer through the layer map, and reports it together with the list
of layers the current layer may use. In Claude Code this message goes straight back to the agent, so the agent fixes it
itself. The hook, however, looks only at import lines. It cannot see references within the same package or dependencies
that arrive without an import (for example, a type written by its fully qualified name with no import), so in this stack the
authoritative verdict is the ArchUnit test running in CI. Once you have seen this, remove the import.

### Check the installation

`doctor` gathers several checks of whether strata is actually running in this project into one view. Here you run it to
see, among those, whether the checker is installed and whether there is a record of running it in the vault.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/doctor.py" .
```

```text
## 참고 (4)
…
- [enforcement] 검사기 설치됨
    근거: 프로필 backend.kotlin-spring-cqrs 템플릿 2개 중 2개를 Tier P enforcement/ 또는 저장소에서 찾음 (택일 묶음은 하나로 셈)
    고칠 방법: strata-kit/profiles/backend.kotlin-spring-cqrs/enforcement/README.md 대로 설치, 또는 프로젝트의 검사기를 kb enforce run 으로 감싼다
- [enforcement] 검사기 실행 증거 없음 — 직접 돌린 실행(run.sh 등)은 기록되지 않습니다
    근거: projects/shop-api/measurements/violations.yaml 없음
    고칠 방법: python3 -m kb enforce run --family <묶음> -- <검사기 명령> 으로 감싼다 (…)
…
```

The output is in Korean. The first item says "checker installed" (2 of the profile's 2 templates were found; a set of
alternatives counts as one); the second says "no evidence the checker ran — runs started directly (run.sh and so on) are
not recorded" (there is no `violations.yaml`), and suggests wrapping the checker with `kb enforce run`.

- When it says 2 of 2 templates were found, the installation is done. `StrataLayerRulesTest` for new projects and
  `StrataLayerMapTest` for existing projects form a set of which you use only one, so they count as one. doctor judges
  the installation by committed files, so run it after committing the copied templates.
- The line about missing run evidence disappears once you run the check wrapped, in the next section.

### Set the grade

It is the same method as in the web course's [3. Layer checker](../web/03-layer-check.md). With no grade set, a check is
treated as `block` (a violation stops work). If there are too many existing violations to fix right away, start with
`advisory` (record only). A grade is part of the guidance too, so it is written into the wizard's proposal and goes
through approval.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" recommend . \
    --profile backend.kotlin-spring-cqrs --uses-vault yes --domain personal --harness claude --locale ko \
    --enforce layers=advisory --apply
```

```text
…
  ? enforcement: layers advisory — undeclared families are block (coverage, stages: advisory); --enforce family=advisory|default|block (layers, naming, rules, coverage, links, stages)
```

The wizard writes `proposal.next.yaml` next to the already approved proposal. Read it, and if you accept, swap it in,
approve it and generate again; the grade then takes effect. When you run the tests wrapped with `kb enforce run`, the
result is recorded in the vault and the grade decides whether to stop (not run in this environment).

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" enforce run --family layers -- ./gradlew test --tests '*StrataLayerRulesTest'
```

## What you should see

Confirmed in this environment:

- `grep -c "{{"` gives 0 for both files — the templates are installed for the package.
- doctor says `검사기 설치됨 — 템플릿 2개 중 2개` (checker installed — 2 of 2 templates).
- With the forbidden import in place, the edit hook reports `Route_Controller에서 L2_DataLayer 참조 불가` (L2_DataLayer may not be referenced from Route_Controller), with exit code 2.

To confirm in your environment:

- `./gradlew test --tests '*StrataLayerRulesTest'` passes all three tests.
- With the forbidden import above, the `layer dependency direction` test fails; remove it and it passes again.
- After a wrapped run, the run appears in the ledger file shown by `"$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" enforce show`.

## What happened

- **The tests do not hold the rules.** At run time `StrataRules.kt` reads `layer-rules.yaml` and builds the layers and
  the allowed directions. It looks, in order, at `-Dstrata.layerRules=<path>`, the repository's
  `.strata/layer-rules.yaml`, and `$STRATA_KIT/core/rules/`. CI may not have `STRATA_KIT`, so use one of the first two.
- **Layers are recognised by one package segment.** A package containing `..data..` is L2. So a new project like
  `shop-api` gets checks without a map just by naming packages correctly. A project that cannot change its existing
  package structure uses `StrataLayerMapTest` and a layer map.
- **An empty rule is not a clean result.** If `{{BASE_PACKAGE}}` is replaced wrongly and no class is caught, ArchUnit
  fails with "failed to check any classes". Do not add the setting that turns this failure off
  (`archRule.failOnEmptyShould=false`).
- **Grades** are the same as in the web course: `advisory` only records, `default` fails unless there is an override
  with a reason and an expiry, `block` fails. Wrapped runs, clean ones included, are recorded in the vault, so you decide
  when to raise the grade from the numbers.

## If you get stuck

| What you see | What to do |
|---|---|
| `failed to check any classes` | Check that you replaced `{{BASE_PACKAGE}}` with the real root package |
| layer-rules.yaml cannot be found | In CI, pass `-Dstrata.layerRules=<path>` or copy it to `.strata/layer-rules.yaml` |
| Hundreds of existing violations | Use the warning mode in the profile README (`-Dstrata.warningMode=true`). It writes the violations to a file and fails only when they grow beyond a fixed baseline |
| No Gradle output, and the wrapped run is left as "cannot judge" | Drop `-q`. If the test output is hidden, the wrapper has nothing to evaluate |

## Next lesson

[4. Optional rule: soft delete](04-soft-delete.md) — not a rule with a checker like layers, but a rule the project
chooses: you answer it and keep it, changing refund cancellation from deleting rows to leaving a deletion mark.
