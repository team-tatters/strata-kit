# 백엔드 Kotlin/Spring Convention

> 정본: strata-kit `profiles/backend.kotlin-spring-cqrs/docs/ko/backend-kotlin-spring.md` — strata `docs/05-conventions/backend-kotlin-spring.md` 에서 이관 (오더 2026.10.29-06, 2026-10-29). 규칙 YAML 은 `core/rules/`.

> Core 경계: `core/docs/ko/architecture/backend-cqrs.md`, `core/rules/layer-rules.yaml`
> 선지불 원칙과 세 경계(데이터 소유·도메인 간 쓰기·도메인 간 읽기): `core/docs/ko/architecture/prepaid-structure.md`

이 문서는 Kotlin + Spring 프로젝트가 Core CQRS 레이어를 구현할 때의 관례를 설명합니다.
Kotlin/Spring은 Core의 필수 전제가 아닙니다.

## 레이어 ↔ 패키지 매핑

JVM에서 레이어 식별의 1급 키는 디렉토리가 아닌 **패키지 세그먼트**입니다
(`core/rules/layer-rules.yaml`의 `language_patterns.kotlin.package_identifier`). 이것은 Gradle 모듈이 하나든 여럿이든
어느 프로젝트에서나 성립합니다. 빌드가 Gradle 모듈로 나뉘어 있으면 레이어는 모듈이기도 하고, 그때는 컴파일러가 방향을 지킵니다(아래 모듈 경계).

| 레이어 | 패키지 세그먼트 | 모듈 (빌드가 나뉘어 있을 때) | 예시 |
|---|---|---|---|
| L1_Component | `..component..` | `:component` | `com.example.order.component.MoneyUtil` |
| LM1_Inherite | `..inherite..` | `:inherite` | `com.example.order.inherite.BaseEntity` |
| L2_DataLayer | `..data.{domain}..` | `:data:{domain}` | `com.example.order.data.payment.PaymentQueryService` |
| LM2_Coordinate | `..coordinate.{domain}..` | `:service:{app}` 안 | `com.example.order.coordinate.payment.PaymentQueryCoordinator` |
| L3_Composite | `..composite.{domain}..` | `:service:{app}` 안 | `com.example.order.composite.checkout.CheckoutCommandCompositeService` |
| Route_Controller | `..controller..` | `:service:{app}` 안 | `com.example.order.controller.CheckoutController` |

파일명은 Core 기본 PascalCase 패턴(`{Domain}QueryService.kt` 등)을 그대로 따릅니다. L3 접미는 `CompositeService` 입니다(`{Domain}CommandCompositeService`, 행위가 드러나야 하면 `{Domain}{Action}CompositeService` — DEC-2026-10-29-05).

실제 프로젝트는 위 세그먼트와 다른 패키지를 쓸 수 있습니다. 예를 들어 shop-api 는 L3 를 `rest/<domain>/services/`, LM2 를 `rest/<domain>/coordinator/` 에 둡니다. 레이어는 패키지 이름이 아니라 프로젝트 `layer-map.yaml` 의 경로 매핑으로 판정되므로, 매핑만 맞으면 됩니다. 저장소를 읽고 쓰는 것과 그것을 불러 일 하나를 해내는 것을 이미 자기 패키지나 모듈에 담고 있는 프로젝트는 그 배치를 유지하고, 새 코드는 그 레이어의 기존 코드가 있는 자리에 같은 모양으로 놓습니다. 애플리케이션 클래스·받은 계약 타입·설정·시험 도구뿐이거나 모든 것이 한 패키지에 평평하게 놓인 프로젝트는 배치가 없는 것이고, 위 세그먼트대로 놓습니다. 어느 쪽인지는 첫 수정 전에 `.strata/layer-map.yaml` 에 적습니다.

## L2 두 단과 같은 단 참조

| 단 | Kotlin 요소 | 참조 |
|---|---|---|
| 아래 단 | `*Repository`(Spring Data JPA 인터페이스), `*Template`(jOOQ·QueryDSL DSL) | 위 단을 모른다. Repository ↔ Template 금지. Repository 끼리도 참조하지 않는다 |
| 위 단 | `*CommandService`(바깥 트랜잭션에 참여, `MANDATORY`), `*QueryService`(`readOnly`) | 아래 단을 생성자 주입으로 쓴다. 서비스 ↔ 서비스 주입 금지 |

- L2 는 **엔티티마다 한 벌** 이다: 엔티티(테이블)마다 자기 엔티티 타입, 자기 `<Entity>Repository`, 자기 `<Entity>CommandService` 와 `<Entity>QueryService` 를 갖는다. 작은 테이블이라서, 또는 두 테이블이 늘 함께 쓰여서 이 규칙을 깨지 않는다. 서비스는 다른 엔티티의 Repository 를 건드리지 않는다.
- 엔티티 둘이 함께 필요한 일은 L2 가 아니라 조합 서비스(L3)의 일이다. 조합 서비스끼리는 서로 참조하지 않으며, 둘째 조합 서비스가 같은 조합을 필요로 하면 LM2 `*Coordinator` 로 내린다. 묶는 기준은 같은 도메인 관심사인가다.
- 엔티티가 아닌 도메인의 타입(조회 서비스가 쿼리에서 바로 채우는 읽기 모델, 서비스가 위로 건네는 상태·결과 타입)은 `data.{domain}.models` 에 둔다.
- 단위 환산·산식처럼 주입이 필요 없는 계산은 `object` 로 빼서 단 밖에 둔다(예: `UnitConversions.convert(...)`).
- Kotlin `internal` 은 Gradle 모듈 단위의 가시성이다. 모듈이 있을 때만 레이어 표시로 쓴다: `:data:{domain}` 에서 서비스·엔티티·모델은 public 이고 Repository 는 `internal` 이라, Repository 에 닿는 조합 서비스는 컴파일되지 않는다. 단일 모듈에서는 `internal` 이 패키지 사이에서 아무것도 숨기지 못하므로 레이어 표시로 쓰지 않는다.

## 모듈 경계 (Gradle 멀티모듈)

- 패키지 세그먼트가 바탕이고 모듈은 그 위의 강제입니다. 프로젝트는 Gradle 모듈 하나일 수도 여럿일 수도 있고,
  나눌지는 프로젝트의 결정입니다. 이미 모듈이 있는 프로젝트는 모듈을 유지하고, 단일 모듈 프로젝트는 단일 모듈로 둡니다
  (모듈로 나누는 것이 과제일 때만 나눕니다).
- 나눌 때는 레이어를 따릅니다. `:component` 와 `:inherite` 는 모듈 하나씩입니다. L2 는 **도메인마다 모듈 하나**
  (`:data:{domain}` — 패키지 `data.{domain}` 의 엔티티·Repository·서비스·모델을 함께)이고, L3 와 Route 는
  **배포 단위마다 모듈 하나**(`:service:{app}` — 그 애플리케이션이 제공하는 것의 `composite.{domain}`·`coordinate.{domain}`·`controller` 패키지)
  입니다. 애플리케이션 클래스와 설정을 갖는 것은 `:service` 모듈뿐입니다.
- 모듈 의존이 `build.gradle.kts`에 선언되지 않으면 import가 컴파일 에러가 되므로, "L2 간 상호참조 금지"류 규칙이
  도구 없이 컴파일러 수준에서 강제됩니다. `:data` 모듈은 다른 `:data` 모듈에, `:service` 모듈은 다른 `:service` 모듈에
  의존하지 않습니다. 참조를 컴파일시키려고 의존을 더하지 않고 코드를 옮깁니다. 두 도메인이 서로에게 보여 주는 계약 타입은
  `:component` 에 둡니다.
- 모듈 의존은 `implementation(project(...))`을 기본으로 합니다. `api(project(...))`는 모듈의 공개 시그니처가 아래 모듈의
  타입을 실어 나를 때만 사용합니다 — 전이 의존 누수는 레이어 우회의 통로가 됩니다.
- 새 도메인은 자기 `:data:{domain}` 모듈을 갖고 `settings.gradle.kts` 에 등록합니다. 여러 애플리케이션이 필요로 하는
  Coordinator 나 조합 서비스는 자기 모듈(`:coordinate:{domain}`, `:composite:{domain}`)을 가질 수 있지만, 둘째 애플리케이션이
  필요로 하기 전에는 만들지 않습니다.
- 모듈이 지키지 못하는 것은 ArchUnit 테스트가 정본으로 검증합니다 (아래 집행 구조): 컨트롤러 시그니처의 엔티티
  (컨트롤러와 조합 서비스가 한 모듈에 있습니다), 한 `:data` 모듈 안에서 서비스가 다른 서비스를 참조하는 것. 모듈이 있으면
  이 테스트는 자기가 제공하는 것의 모든 클래스를 보는 `:service:{app}` 에 둡니다.

## Spring 바인딩 관례

- **의존성 주입은 생성자 주입만** 사용합니다. 필드 `@Autowired`·`lateinit var` 주입 금지.
  생성자 주입은 타입 참조를 바이트코드에 남겨 정적 레이어 검증이 동작하는 전제입니다.
- **문자열 빈 조회 금지**: `applicationContext.getBean("...")`, `@Qualifier` 남용 등
  타입 참조를 숨기는 패턴은 레이어 검증을 우회하므로 금지 (ArchUnit이 차단).
- **트랜잭션은 L3 가 엽니다**: L2 CommandService 는 트랜잭션을 직접 열지 않고 바깥에서 열린 트랜잭션 안에서
  실행됩니다(`@Transactional(propagation = Propagation.MANDATORY)`). 유스케이스(L3)가 트랜잭션 포트
  (`TransactionTemplate` 을 감싼 작은 인터페이스)로 묶음을 엽니다(DEC-2026-12-09-11). QueryService는 읽기 전용 —
  `@Transactional(readOnly = true)` 또는 생략.
- **JPA Entity는 종단 앞에서 멈춥니다**: 엔티티는 자기 도메인의 L2(`..data.{domain}..`)에
  엔티티 자신의 이름으로 두고(`Order` — `Entity` 접미 없음), L2 서비스는 엔티티를 다루며 자기를 부르는 레이어에 건넬 수 있습니다.
  조합 서비스(L3)는 자기가 다룬 엔티티가 아니라 모델이나 결과 타입을 돌려주고, 변환은 답이 컨트롤러에 닿기 전에 끝냅니다.
  LM1 에는 엔티티가 상속하는 기반(`BaseEntity`)만 둡니다. Controller 가 엔티티 타입을 참조하면 Route → L2 참조이므로 레이어 방향 위반입니다.
- **Controller는 얇게**: URI 정의, 파라미터 검증(`@Valid`), 인증 컨텍스트 주입,
  Response DTO 변환만. 비즈니스 분기는 L3로.
- L1_Component는 Spring import 자체를 금지합니다 (Core 규칙 "외부 프레임워크 import 금지").

## 집행 구조 (3단)

| 계층 | 담당 | 강도 |
|---|---|---|
| Gradle 모듈 (빌드가 나뉘어 있을 때) | 모듈 경계 — 도메인마다 `:data:{domain}`, 배포 단위마다 `:service:{app}` | 컴파일러 강제 |
| ArchUnit | 레이어 방향 + 도메인 슬라이스 격리 + getBean 차단 | CI blocking (정본) |
| Hook | 편집 시 실시간 피드백 | 휴리스틱 (warning) |

ArchUnit 테스트는 `core/rules/layer-rules.yaml`을 런타임에 직접 읽으므로 규칙을 테스트 코드에
복제하지 않습니다. 템플릿과 적용 방법: `profiles/backend.kotlin-spring-cqrs/enforcement/README.md`

## 마커

KDoc 형식을 사용합니다 (`core/docs/ko/conventions/strata-markers.md`):

```kotlin
/** @strata:port L2-PaymentQueryService */
```
