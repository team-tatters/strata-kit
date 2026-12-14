---
title: NestJS 컨벤션
status: ready   # draft | ready — ready 만 공개된다
---

# NestJS 컨벤션

## 요약

NestJS 로 백엔드를 만드는 사람이 폴더와 파일, 모듈과 provider 를 레이어에 어떻게 맞추고 경계를 무엇으로 막을지 찾아보는 페이지입니다. 프로필은 `backend.typescript-nest` 이고 아직 draft 입니다. 문서와 규칙은 있지만, 이 프로필의 검사기 템플릿이 아직 없고 실제 프로젝트에서 돌린 기록도 없다는 뜻입니다.

레이어는 `src/<domain>/` 아래의 **폴더와 파일 접미**로 드러납니다. 이것은 Nest 가 있든 없든 어느 TypeScript 프로젝트에서나 성립합니다. Nest 프로젝트에서는 도메인이 **Nest 모듈**이기도 하고, 아래 표의 클래스들이 그 모듈의 provider 입니다. NestJS 는 모듈·DI·provider 구조가 JVM 과 닮아서 레이어가 가장 그대로 옮겨지는 스택이고, 가장 강한 경계는 Nest DI 입니다. 모듈의 `exports` 에 넣지 않은 provider 는 다른 모듈이 주입받을 수 없으므로, 다른 도메인에는 **계약**(파사드나 유스케이스)만 공개합니다.

이미 저장과 유스케이스를 자기 폴더나 파일 종류에 담고 있는 프로젝트는 그 배치를 유지합니다. 진입 파일과 빈 애플리케이션 모듈, 설정뿐이거나 모든 파일이 한 폴더에 놓인 프로젝트는 배치가 없는 것으로 보고 아래의 폴더와 접미대로 놓습니다. 어느 쪽인지는 첫 수정 전에 `.strata/layer-map.yaml` 에 적습니다.

역할 나눔은 다른 언어와 같습니다. 데이터 접근 레이어(L2)는 단순한 데이터 제어만 하고 트랜잭션을 직접 열지 않습니다. 유스케이스 조합 레이어(L3)가 여러 호출을 묶고, 계산하고, 응답 모양으로 정리하며, 한 번에 저장할 묶음의 트랜잭션을 엽니다.

전체 규칙은 [NestJS 프로필 문서](../../../../profiles/backend.typescript-nest/docs/ko/backend-nest.md)에 있습니다.

## 표

레이어는 다음과 같이 드러납니다.

| 레이어 | Nest 에서 | 이름 예 |
|---|---|---|
| 의존 없는 부품 레이어 (L1) | `src/kit`, 도메인 폴더의 순수 함수 (Nest import 없음) | `convertUnit()` |
| 공통 기반 레이어 (LM1) | `PlatformModule` — ORM 클라이언트, 트랜잭션 포트, 설정 | `PrismaService` |
| 데이터 접근 레이어 (L2) 아래 단 | `data/` 의 `@Injectable()` Repository·Template | `OrderRepository`, `OrderTemplate` |
| 데이터 접근 레이어 (L2) 위 단 | `data/` 의 `@Injectable()` 서비스 | `OrderCommandService`, `OrderQueryService` |
| 도메인 조정 레이어 (LM2) | `coordinate/` 의 `@Injectable()` Coordinator | `PaymentCoordinator` |
| 유스케이스 조합 레이어 (L3) | `*.composite-service.ts`, `*.listener.ts`, `*.task.ts` 의 `@Injectable()` CompositeService, 이벤트 리스너, 스케줄 태스크 | `OrderCommandCompositeService` |
| 요청 진입 레이어 (Route) | `*.controller.ts` 의 `@Controller()` | `OrderController` |

경계마다 막는 도구는 다음과 같습니다.

| 무엇 | 도구 | 지금 상태 |
|---|---|---|
| 다른 모듈이 내보내지 않은 provider 의 주입 | 모듈 `exports` — 시작할 때 DI 오류 | 동작 — 컨테이너가 만든 provider 에만. `new` 로 만든 클래스는 보이지 않음 |
| 파일 import 방향(컨트롤러에서 Repository 로, 도메인 폴더끼리, `kit` 에서 밖으로) | dependency-cruiser | 키트 템플릿 없음 — Next.js 템플릿을 바탕으로 프로젝트가 씀 |
| 같은 모듈 안의 서비스끼리 주입 | 생성자 매개변수 타입 검사 | 아직 없음 — 리뷰 |
| 포맷, 린트, 타입 | `biome` 또는 `eslint`+`prettier`, `tsc --noEmit` | 동작 |

## 보충

**부품은 컨테이너에서 받는다.** Nest 프로젝트에서 Repository, 서비스, Coordinator, CompositeService 는 모두 자기 도메인 모듈에 선언한 `@Injectable()` provider 이고, 필요한 것은 생성자로 받습니다. 모듈의 provider 정의 밖에서 `new` 로 만들지 않고, 컨테이너가 엮을 수 있는 것을 손으로 엮지 않습니다. 손으로 엮은 클래스는 `exports` 에 보이지 않아 경계를 지킬 것이 없기 때문입니다. 시작할 때 밖에서 오는 연결, 시계, 설정, 채널도 provider 로 들어옵니다. Nest 가 없는 프로젝트는 같은 폴더와 접미를 평범한 클래스로 두고 진입 파일 한 곳에서 손으로 엮으며, 파일 import 를 경계로 삼습니다.

**모듈 경계와 계약.** `exports` 에는 L2 서비스와 Repository 를 넣지 않습니다. 모듈은 계약(파사드나 유스케이스)만 내보내고, 다른 도메인은 그것만 주입받습니다. CompositeService 를 다른 CompositeService 에 주입하지는 않으며, 둘이 함께 쓰는 것은 `coordinate/` 의 Coordinator 로 내립니다. 모듈 사이 순환(`forwardRef`)이 필요해지면 설계 신호로 봅니다([순환 의존](https://docs.nestjs.com/fundamentals/circular-dependency)). 한쪽을 이벤트로 바꾸거나 관심사를 LM2 로 올립니다.

**계약은 런타임에 남는 것으로.** TypeScript 인터페이스는 컴파일 뒤에 사라지므로 DI 토큰이 될 수 없습니다. 계약은 추상 클래스로 두거나, `Symbol` 같은 토큰과 `@Inject()` 를 씁니다([custom providers](https://docs.nestjs.com/fundamentals/custom-providers)).

**트랜잭션.** L2 의 `OrderCommandService` 는 트랜잭션을 직접 열지 않고, 바깥에서 넘겨받은 트랜잭션 클라이언트로 실행합니다. 트랜잭션은 L3 가 트랜잭션 포트로 엽니다. `@nestjs-cls/transactional` 의 `TransactionHost` 처럼 트랜잭션을 여러 서비스에 걸쳐 전달하는 도구를 쓴다면, 여는 자리를 L3 로 정합니다.

**명령과 조회.** `data/` 의 Repository 와 명령·조회 서비스는 엔티티마다 한 벌입니다. 읽기는 `OrderQueryService` 가 조회 결과를 모델(`*.model.ts`)에 바로 담습니다. 서비스는 엔티티를 자기를 부르는 쪽에 건넬 수 있고, 엔티티는 컨트롤러 앞에서 멈춥니다. 컨트롤러가 받고 내보내는 것은 그 목적으로 정의한 타입입니다. CQRS 버스([`@nestjs/cqrs`](https://docs.nestjs.com/recipes/cqrs))는 선택입니다. 명령과 조회를 나누는 데는 서비스를 나누는 것으로 충분하고, 버스는 이벤트 처리가 많을 때 고릅니다.

**dependency-cruiser.** 이 프로필에는 아직 자체 집행 템플릿이 없습니다. 파일 import 방향 규칙은 [Next.js 집행 템플릿](../../../../profiles/frontend.next-web/enforcement/README.md)을 바탕으로 프로젝트가 씁니다.

**검사 결과를 기록하기.** `"$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family layers -- npx depcruise --config .dependency-cruiser.cjs src` 처럼 감싸면 실행마다 결과가 vault 에 남습니다. 자세한 것은 [기존 검사기 감싸기](../../guides/wrap-an-existing-checker.md)에 있습니다. 이 문서의 키트 명령은 `"$STRATA_PYTHON" "$STRATA_KIT/…"` 로 적었습니다. 두 값은 Claude Code 세션이면 플러그인이 설정하고, 세션 밖에서는 `sh <plugin>/hooks/run.sh where` 가 보여 줍니다([설치](../../getting-started/01-install.md)).

**프로필이 기본으로 켜는 카드.** 저장소가 있는 서비스라서 "삭제는 소프트 삭제만" 카드가 채택 질문에서 켜진 채로 제안됩니다.

**마커.** 역할은 JSDoc 에 남깁니다. 파일의 레이어는 `/** @strata:layer L2 */`, 서비스 이름까지 적을 때는 `/** @strata:port L2-OrderQueryService */` 입니다. 마커가 무엇인지는 [레이어와 이름](../../concepts/layers-and-naming.md)에서 설명합니다.
