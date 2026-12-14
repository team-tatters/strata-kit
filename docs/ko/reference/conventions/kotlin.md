---
title: Kotlin · Spring 컨벤션
status: ready   # draft | ready — ready 만 공개된다
---

# Kotlin · Spring 컨벤션

## 요약

Kotlin·Spring 으로 백엔드를 만드는 사람이 코드를 어느 레이어에 두고, 어떤 이름을 붙이고, 레이어 방향을 무엇으로 막을지 찾아보는 페이지입니다. 프로필은 `backend.kotlin-spring-cqrs` 이고 active 입니다. 실제 프로젝트에서 이 프로필의 검사기를 돌린 기록이 있다는 뜻입니다.

코드는 명령(쓰기)과 조회(읽기)를 나눈 여섯 레이어로 나눕니다. 아래에서 위로 의존 없는 부품 레이어(L1), 공통 기반 레이어(LM1), 데이터 접근 레이어(L2), 도메인 조정 레이어(LM2), 유스케이스 조합 레이어(L3), 요청 진입 레이어(Route) 입니다. L 뒤의 숫자는 쌓이는 높이이고, LM 은 두 레이어 사이에서 바로 위 레이어를 돕는 중간 레이어입니다. JVM 에서는 디렉터리가 아니라 **패키지 이름의 한 조각**으로 레이어를 알아봅니다. 이것은 Gradle 모듈이 하나든 여럿이든 어느 프로젝트에서나 성립하고, 모듈은 그 위에 얹는 더 강한 경계입니다.

역할은 이렇게 나뉩니다. L2 는 단순한 데이터 제어만 합니다. 함수 하나가 엔티티 하나를 다루고, 트랜잭션을 직접 열지 않습니다. L3 는 여러 L2·LM2 호출을 묶고, 순수 계산을 불러 값을 만들고, 결과를 유스케이스의 응답 모양으로 정리합니다. 여러 엔티티가 한 번에 저장되어야 하면 그 트랜잭션도 L3 가 엽니다.

레이어 방향은 세 겹으로 막습니다. 빌드가 Gradle 모듈로 나뉘어 있으면 모듈 경계는 컴파일러가, 패키지 조각으로 본 레이어 방향은 ArchUnit 테스트가, 편집 중의 빠른 알림은 훅이 맡습니다. ArchUnit 테스트는 키트의 레이어 규칙 파일을 실행할 때 그대로 읽으므로 규칙을 테스트 코드에 옮겨 적지 않습니다.

전체 규칙은 [프로필 문서](../../../../profiles/backend.kotlin-spring-cqrs/docs/ko/backend-kotlin-spring.md)와 [CQRS 레이어 설명](../../../../core/docs/ko/architecture/backend-cqrs.md)에 있습니다.

## 표

레이어마다 맡는 일, 패키지 조각, 이름은 다음과 같습니다.

| 레이어 | 맡는 일 | 패키지 조각 | 이름 예 |
|---|---|---|---|
| 의존 없는 부품 레이어 (L1) | 프레임워크와 무관한 순수 함수·상수·타입 | `..component..` | `MoneyUtil` |
| 공통 기반 레이어 (LM1) | 기반 엔티티, 데이터베이스 설정, 감사 기록처럼 L2 가 주입받는 공통 기반 | `..inherite..` | `BaseEntity` |
| 데이터 접근 레이어 (L2) | 엔티티 하나의 저장과 조회 | `..data.{domain}..` | `PaymentQueryService` |
| 도메인 조정 레이어 (LM2) | 같은 도메인 관심사의 L2 호출을 묶어 L3 가 다시 쓰게 함 | `..coordinate.{domain}..` | `PaymentQueryCoordinator` |
| 유스케이스 조합 레이어 (L3) | 유스케이스 하나 — 묶고, 계산하고, 응답 모양으로 정리 | `..composite.{domain}..` | `CheckoutCommandCompositeService` |
| 요청 진입 레이어 (Route) | 요청 검증, 인증 맥락, 응답 변환 | `..controller..` | `CheckoutController` |

패키지 조각 `inherite` 는 레이어 ID(`LM1_Inherite`)에서 온 것이라 철자를 바꾸지 않습니다.

레이어 방향을 막는 도구와, 각 도구가 지금 실제로 막는 것은 다음과 같습니다.

| 겹 | 막는 것 | 강도 |
|---|---|---|
| Gradle 모듈 (빌드가 나뉘어 있을 때) | 모듈 경계 — 도메인마다 `:data:<domain>`, 배포 단위마다 `:service:<app>`. 선언하지 않은 모듈 의존은 컴파일 오류 | 컴파일러 |
| ArchUnit, 새 프로젝트용 템플릿 | 패키지 조각으로 본 레이어 방향, 도메인 사이 격리, 문자열 빈 조회 | 테스트 실패 |
| ArchUnit, 기존 프로젝트용 템플릿 | 레이어 지도로 본 레이어 방향. 도메인 격리와 문자열 빈 조회는 보지 않음 | 테스트 실패, 또는 경고 모드 |
| 훅(`kb check-layer`) | 편집 중의 빠른 알림 | 경고 수준의 추정 |

## 보충

**L2 의 두 단.** 아래 단은 Spring Data JPA 인터페이스(`*Repository`)와 jOOQ·QueryDSL 조회(`*Template`)이고, 위 단을 모릅니다. 위 단은 `*CommandService` 와 `*QueryService` 이며, 아래 단을 생성자로 주입받습니다. 같은 단끼리는 서로 부르지 않는다고 규칙에 적혀 있지만, 이 규칙은 아직 어느 템플릿도 검사하지 않습니다. 리뷰에서 봅니다. L2 는 엔티티마다 한 벌입니다. 엔티티(테이블)마다 자기 엔티티 타입, Repository, 명령 서비스, 조회 서비스를 갖습니다. 엔티티 둘이 함께 필요한 일은 L3 조합 서비스의 일이고, 조합 서비스끼리는 서로 참조하지 않습니다. 둘째 조합 서비스가 같은 조합을 필요로 하면 LM2 `*Coordinator` 로 내립니다. 주입이 필요 없는 계산은 `object` 로 빼서 어느 단에도 넣지 않습니다.

**트랜잭션.** L2 의 `*CommandService` 는 트랜잭션을 직접 열지 않고, 바깥에서 열린 트랜잭션 안에서 실행됩니다(예: `@Transactional(propagation = Propagation.MANDATORY)`). 트랜잭션은 유스케이스를 가진 L3 가 엽니다. 엔티티 여러 개를 한 번에 저장해야 하는 유스케이스라면 특히 그렇습니다. L3 는 트랜잭션 포트(`TransactionTemplate` 을 감싼 작은 인터페이스 같은 것)를 통해 열어, Spring 의 트랜잭션 구현에 직접 묶이지 않습니다. 조회는 `@Transactional(readOnly = true)` 를 씁니다. 트랜잭션 포트의 인터페이스는 L3 자신이나 의존 없는 부품 레이어(L1)에 두고 구현은 공통 기반 레이어(LM1)에 둡니다. 그래서 L3 가 LM1 을 직접 참조하지 않아도 되고, ArchUnit 의 레이어 방향 검사를 그대로 통과합니다. 기존 코드에서 L3 가 LM1 의 트랜잭션 실행기를 직접 부르고 있다면, 그 호출은 레이어 위반으로 보고됩니다. 포트를 사이에 두면 사라집니다.

**엔티티는 종단까지 가지 않습니다.** 컨트롤러가 받고 내보내는 것은 그 목적으로 정의한 타입이고 JPA 엔티티가 아닙니다. 변환은 답이 컨트롤러에 닿기 전에 끝냅니다. 도메인에서부터 쓰이는 타입은 그 도메인의 모델(`data.<domain>.models`)이고, 종단에서만 쓰이는 타입에는 들어오는 것과 나가는 것을 가르는 접미사(`Req` 와 `Res`, 또는 `Params` 와 `Result`)를 붙입니다. L3 는 묶고 계산해 응답 모양으로 정리하고, Route 는 그것을 HTTP 응답으로 옮기기만 합니다.

**Spring 쪽 관례.** 의존성은 생성자 주입을 씁니다([Spring 문서](https://docs.spring.io/spring-framework/reference/core/beans/dependencies/factory-collaborators.html)). 키트가 이것을 강하게 권하는 이유가 하나 더 있습니다. 필드 주입과 `applicationContext.getBean("...")` 같은 문자열 빈 조회는 타입 참조를 숨겨서 정적 레이어 검사를 무력하게 합니다. 컨트롤러는 얇게 두고 비즈니스 분기는 L3 로 보냅니다. L1 은 Spring 을 import 하지 않습니다. 이름과 포맷은 [Kotlin 코딩 컨벤션](https://kotlinlang.org/docs/coding-conventions.html)을 따릅니다.

**모듈과 가시성.** 프로젝트는 Gradle 모듈 하나일 수도 여럿일 수도 있고, 나눌지는 프로젝트가 정합니다. 이미 모듈이 있으면 유지하고, 단일 모듈이면 단일 모듈로 둡니다. 나눌 때는 레이어를 따릅니다. `:component` 와 `:inherite` 는 모듈 하나씩, L2 는 도메인마다 `:data:<domain>`, L3 와 Route 는 배포 단위마다 `:service:<app>` 입니다. `:data` 모듈끼리, `:service` 모듈끼리는 의존하지 않습니다. 모듈 의존은 `implementation` 을 기본으로 하고, 모듈의 공개 시그니처가 아래 모듈의 타입을 실어 나를 때만 `api` 를 씁니다([Gradle java-library](https://docs.gradle.org/current/userguide/java_library_plugin.html#sec:java_library_separation)). Kotlin `internal` 은 모듈 단위의 가시성이라 모듈이 있을 때만 레이어 표시로 씁니다. `:data:<domain>` 에서 서비스·엔티티·모델은 public 이고 Repository 는 `internal` 이어서, Repository 에 닿는 조합 서비스는 컴파일되지 않습니다. 단일 모듈에서는 `internal` 이 패키지 사이에서 아무것도 숨기지 못하므로 레이어 표시로 쓰지 않습니다. 다른 도메인에는 계약(인터페이스, 요청·결과 타입, 이벤트)만 공개하고, 모듈이 있으면 계약 타입은 `:component` 에 둡니다.

모듈을 나누지 않은 단일 모듈 앱이라면 [Spring Modulith](https://docs.spring.io/spring-modulith/reference/verification.html)의 검증이 도메인 경계를 대신 막을 수 있습니다. Spring Modulith 는 모듈 사이 순환과 내부 패키지 접근을 막지만 여섯 레이어의 방향은 보지 않으므로, ArchUnit 템플릿과 함께 씁니다.

**기존 패키지 구조를 그대로 쓸 때.** 패키지가 위 조각과 다르면 `.strata/layer-map.yaml` 에 경로와 레이어의 대응을 적고 `StrataLayerMapTest` 템플릿을 씁니다. 처음부터 위 패키지 구조로 시작하면 `StrataLayerRulesTest` 를 씁니다. 기존 위반이 많은 프로젝트는 대부분 경고 모드(`-Dstrata.warningMode=true`)로 시작합니다. 같은 규칙으로 위반을 파일에 적고, 고정해 둔 기준선보다 늘어날 때만 실패합니다. 경고 모드는 기존 프로젝트용 템플릿과 경계 규칙에만 있습니다. 템플릿과 적용 순서는 [집행 템플릿 안내](../../../../profiles/backend.kotlin-spring-cqrs/enforcement/README.md)에 있습니다.

**키트의 기준선과 ArchUnit 의 동결.** ArchUnit 에는 기존 위반을 한 줄씩 기록해 두고 새 위반만 실패시키는 [FreezingArchRule](https://www.archunit.org/userguide/html/000_Index.html#_freezing_arch_rules)이 있습니다. 키트의 경고 모드 기준선은 규칙마다 위반 **개수**를 셉니다. 그래서 위반 하나를 고치고 다른 하나를 새로 만들면 개수가 그대로라 드러나지 않습니다. 대신 키트 쪽은 모듈별 개수와 검사 범위를 요약하고, 결과를 `kb enforce` 가 읽는 형식으로 남깁니다. 위반을 한 줄 단위로 막아야 하면 규칙을 `FreezingArchRule.freeze(...)` 로 감싸 함께 쓸 수 있습니다.

**검사 결과를 기록하기.** ArchUnit 실행을 `"$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family layers -- ./gradlew test` 처럼 감싸면 실행마다 결과가 vault 에 남고, 프로젝트가 정한 등급에 따라 경고로 둘지 막을지가 정해집니다. 자세한 것은 [기존 검사기 감싸기](../../guides/wrap-an-existing-checker.md)에 있습니다. 이 문서의 키트 명령은 `"$STRATA_PYTHON" "$STRATA_KIT/…"` 로 적었습니다. 두 값은 Claude Code 세션이면 플러그인이 설정하고, 세션 밖에서는 `sh <plugin>/hooks/run.sh where` 가 보여 줍니다([설치](../../getting-started/01-install.md)).

**프로필이 기본으로 켜는 카드.** 저장소가 있는 서비스라서 "삭제는 소프트 삭제만" 카드가 채택 질문에서 켜진 채로 제안되고, "명령과 조회를 나눈 백엔드 레이어" 카드가 should 로 들어갑니다.

**마커.** 역할은 KDoc 에 남깁니다. 파일의 레이어는 `/** @strata:layer L2 */`, 서비스 이름까지 적을 때는 `/** @strata:port L2-PaymentQueryService */` 입니다. 마커가 무엇인지는 [레이어와 이름](../../concepts/layers-and-naming.md)에서 설명합니다.
