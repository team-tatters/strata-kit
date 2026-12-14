---
title: "3. ArchUnit 검사"
sidebar: { order: 3 }
status: ready   # draft | ready — ready 만 공개된다
---

# 3. ArchUnit 검사

## 이 레슨에서 할 일

2 레슨에서 정한 레이어 방향은 지금은 지키라는 말일 뿐, 어겨도 아무것도 막지 않습니다. 이 레슨에서는 그 방향을
**테스트**로 묶습니다. ArchUnit 은 클래스 사이의 의존을 JUnit 테스트로 검사하는 라이브러리입니다. 프로필의 ArchUnit
템플릿(`StrataLayerRulesTest`)을 복사하면 `./gradlew test` 가 레이어 방향, 도메인 격리, 이름으로 빈을 찾아 검사를 피해
가는 우회까지 확인합니다. 마치면 이 스택에서 레이어 위반을 무엇이 잡는지(그리고 무엇은 잡지 못하는지) 알고, 검사의
**등급**(위반이 일을 얼마나 세게 멈추게 하는지)을 정할 수 있습니다.

컨트롤러가 L2 를 바로 부르는 위반을 일부러 만들어 보고, 웹 코스와 같은 방법으로 등급을 정합니다.

> **이 레슨의 테스트 실행은 이 투어를 쓴 환경에서 돌리지 못했습니다.** 그 환경에는 JDK 는 있었지만 Gradle 이 없었고,
> Gradle 을 따로 받아 쓰지 않았습니다. 그래서 `./gradlew test` 의 출력은 싣지 않았습니다. 아래에 실린 출력은 모두
> 실제로 돌린 키트 명령(파일 복사, 편집 훅, doctor, 마법사)의 것입니다. 테스트 단계는 "돌리면 확인할 것" 으로만 적습니다.

## 해 보기

### 템플릿 설치

템플릿 둘을 테스트 소스로 복사하면서, 자리표시자 `{{BASE_PACKAGE}}` 를 이 프로젝트의 루트 패키지로 바꿉니다. 마지막
`grep` 은 바꾸지 못한 자리표시자가 남았는지 세어 봅니다.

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

두 파일 모두 0, 곧 자리표시자가 하나도 남지 않았으면 됩니다. 남아 있으면 테스트가 클래스를 하나도 찾지 못합니다.
이어서 테스트 의존성을 `build.gradle.kts` 에 더합니다(프로필의 `build.gradle.kts.snippet` 그대로입니다. JUnit 5 는 Spring Boot 의 starter-test 에 들어 있습니다).

```kotlin
dependencies {
    testImplementation("com.tngtech.archunit:archunit:1.4.1")
    testImplementation("org.yaml:snakeyaml:2.2")
}
```

### 돌리면 확인할 것

```sh
$ ./gradlew test --tests '*StrataLayerRulesTest'
```

이 명령은 이 환경에서 돌리지 못했습니다. 여러분의 환경에서 돌렸을 때 볼 것은 아래 세 테스트가 모두 통과하는
것입니다. 2 레슨의 코드는 첫 번째 테스트가 보는 방식(층 사이의 호출과 필드 접근을 `can_reference` 표대로 허용)에 맞춰
썼습니다 — L3 는 엔티티 대신 L2 의 DTO 만 다루고, 트랜잭션은 L1 의 포트로 엽니다. 다만 이 환경에서 테스트로 확인하지는
못했습니다.

| 테스트 | 확인하는 것 |
|---|---|
| `layer dependency direction - no can_reference violations` | 각 층이 `can_reference` 에 적힌 층만 쓰는지 |
| `domain slice isolation - no cross-domain references in cross_reference false layers` | L2·LM2·L3 에서 `data.order` 가 `data.refund` 를 부르는 식의 도메인 사이 참조가 없는지 |
| `no bean lookup by string name - blocks bypassing static layer checks` | `BeanFactory.getBean("…")` 처럼 타입 참조 없이 빈을 찾아 정적 검사를 피해 가는 길이 없는지 |

### 위반 하나 만들기

컨트롤러에서 조회 서비스(L2)를 바로 쓰려고 import 를 더합니다. 2 레슨에서 본 대로 컨트롤러는 쓰임새(L3)를 거쳐야
합니다.

```kotlin
// controller/OrderController.kt
import com.example.shop.data.order.OrderQueryService   // Route → L2: 금지
```

Route 는 L3 와 L1 만 쓸 수 있으므로 첫 번째 테스트가 이 의존을 잡아 실패해야 합니다(이 환경에서 확인하지 못함).
에이전트가 파일을 고친 직후에 도는 **편집 훅**도 같은 위반을 봅니다. `check-layer` 는 그 훅을 손으로 돌리는 명령입니다.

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

편집 훅은 import 줄의 패키지를 레이어 맵으로 층에 대응시켜, 지금 층이 쓸 수 있는 층의 목록과 함께 알려 줍니다.
Claude Code 에서는 이 메시지가 에이전트에게 바로 돌아가 에이전트가 스스로 고치게 됩니다. 다만 훅이 보는 것은 import
줄뿐입니다. 같은 패키지 안의 참조나 import 없이 이어지는 의존(예: import 없이 패키지까지 적은 전체 이름으로 쓴 타입)은
보지 못하므로, 이 스택에서 정본 판정은 CI 에서 도는 ArchUnit 테스트입니다. 확인했으면 import 를 지웁니다.

### 설치 확인

`doctor` 는 이 프로젝트에서 strata 가 실제로 돌고 있는지 여러 점검을 한데 모아 보여 주는 도구입니다. 여기서는
그중 검사기가 설치되었는지, 돌린 기록이 vault 에 있는지를 보려고 돌립니다.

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

- 템플릿 2개 중 2개를 찾았다고 나오면 설치는 된 것입니다. 새 프로젝트용 `StrataLayerRulesTest` 와 기존 프로젝트용
  `StrataLayerMapTest` 는 둘 중 하나만 쓰는 묶음이라 하나로 셉니다. doctor 는 설치 여부를 커밋된 파일로 보니, 복사한
  템플릿을 커밋한 뒤에 돌립니다.
- 실행 증거가 없다는 줄은 다음 절에서 감싸 돌리면 사라집니다.

### 등급 정하기

웹 코스의 [3. 레이어 검사기](../web/03-layer-check.md)와 같은 방법입니다. 등급을 정하지 않으면 `block`(위반이면
멈춤)으로 다룹니다. 기존 위반이 많아 바로 고칠 수 없다면 `advisory`(기록만)로 시작합니다. 등급도 지침의 일부라
마법사의 제안서에 적고 승인을 거칩니다.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" recommend . \
    --profile backend.kotlin-spring-cqrs --uses-vault yes --domain personal --harness claude --locale ko \
    --enforce layers=advisory --apply
```

```text
…
  ? enforcement: layers advisory — undeclared families are block (coverage, stages: advisory); --enforce family=advisory|default|block (layers, naming, rules, coverage, links, stages)
```

마법사는 이미 승인한 제안서 옆에 `proposal.next.yaml` 을 만듭니다. 읽고 받아들여 바꿔 놓고 승인한 뒤 다시 생성하면
등급이 적용됩니다. 테스트를 `kb enforce run` 으로 감싸서 돌리면 결과가 vault 에 기록되고 등급에 따라 멈출지가
정해집니다(이 환경에서 돌리지 못함).

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" enforce run --family layers -- ./gradlew test --tests '*StrataLayerRulesTest'
```

## 이렇게 보이면 된 것

이 환경에서 확인한 것:

- `grep -c "{{"` 가 두 파일 모두 0 — 템플릿이 패키지에 맞게 설치되었습니다.
- doctor 가 `검사기 설치됨 — 템플릿 2개 중 2개` 라고 말합니다.
- 금지 import 를 넣으면 편집 훅이 `Route_Controller에서 L2_DataLayer 참조 불가` 로 알려 줍니다(종료 코드 2).

여러분의 환경에서 확인할 것:

- `./gradlew test --tests '*StrataLayerRulesTest'` 가 세 테스트 모두 통과합니다.
- 위의 금지 import 를 넣으면 `layer dependency direction` 테스트가 실패하고, 지우면 다시 통과합니다.
- 감싸 돌린 뒤 `"$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" enforce show` 의 기록 파일에 실행이 남습니다.

## 무슨 일이 일어났나

- **테스트는 규칙을 들고 있지 않습니다.** `StrataRules.kt` 가 실행할 때 `layer-rules.yaml` 을 읽어 층과 허용 방향을
  만듭니다. 찾는 순서는 `-Dstrata.layerRules=<경로>`, 저장소의 `.strata/layer-rules.yaml`, `$STRATA_KIT/core/rules/` 입니다.
  CI 에는 `STRATA_KIT` 이 없을 수 있으니 앞의 둘 중 하나를 씁니다.
- **층은 패키지 한 마디로 알아봅니다.** `..data..` 가 들어간 패키지는 L2 입니다. 그래서 `shop-api` 처럼 새로 만드는
  프로젝트는 패키지 이름만 맞추면 맵 없이 검사가 됩니다. 기존 패키지 구조를 바꿀 수 없는 프로젝트는
  `StrataLayerMapTest` 와 레이어 맵을 씁니다.
- **빈 규칙은 깨끗함이 아닙니다.** `{{BASE_PACKAGE}}` 를 잘못 바꿔 클래스가 하나도 잡히지 않으면 ArchUnit 은
  "failed to check any classes" 로 실패합니다. 이 실패를 끄는 설정(`archRule.failOnEmptyShould=false`)을 넣지 않습니다.
- **등급**은 웹 코스와 같습니다: `advisory` 는 기록만, `default` 는 사유와 기한이 있는 덮어쓰기가 없으면 실패,
  `block` 은 실패. 감싸 돌린 실행은 깨끗한 것까지 vault 에 기록되어, 숫자를 보고 올릴 때를 정합니다.

## 막히면

| 보이는 것 | 할 일 |
|---|---|
| `failed to check any classes` | `{{BASE_PACKAGE}}` 를 실제 루트 패키지로 바꿨는지 봅니다 |
| layer-rules.yaml 을 못 찾는다 | CI 에서는 `-Dstrata.layerRules=<경로>` 를 주거나 `.strata/layer-rules.yaml` 로 복사해 둡니다 |
| 기존 위반이 수백 건이다 | 프로필 README 의 경고 모드(`-Dstrata.warningMode=true`)를 씁니다. 위반을 파일로 적고, 고정한 기준선보다 늘어날 때만 실패합니다 |
| Gradle 출력이 안 보이고 감싼 실행이 "판정 불가" 로 남는다 | `-q` 를 빼세요. 테스트 출력이 숨겨지면 감싸는 쪽이 아무것도 평가하지 못합니다 |

## 다음 레슨

[4. 선택형 규칙: 소프트 삭제](04-soft-delete.md) — 레이어처럼 검사기가 있는 규칙이 아니라, 프로젝트가 고르는 규칙
하나에 답하고 지켜 봅니다. 환불 취소를 행 삭제 대신 삭제 표시로 바꿉니다.
