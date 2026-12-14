# 백엔드 TypeScript(NestJS) — 개념 모델의 투영

> 정본: strata-kit `profiles/backend.typescript-nest/docs/ko/backend-nest.md` (2026-10-29, DEC-2026-10-29-06 — 배치의 바탕은 2026-12-11 에 폴더와 파일 접미로 바뀜, DEC-2026-12-11-09)
> 개념 모델: `core/docs/ko/architecture/backend-cqrs.md`

## 요약

- 레이어는 `src/<domain>/` 아래의 **폴더와 파일 접미** 로 드러난다(도메인마다 폴더 하나). 이것은 Nest 가 있든 없든 어느 TypeScript 프로젝트에서나 성립한다.
- Nest 는 그 위에 얹는 더 강한 그릇이다. Nest 프로젝트에서는 도메인이 **Nest 모듈** 이기도 하고 아래의 클래스들이 그 provider 다. NestJS 는 모듈·DI·provider 구조가 JVM 형상과 거의 같아, 개념 모델이 가장 그대로 옮겨지는 진영이다.
- 기준 스택: NestJS · ORM 은 Prisma(타입 있는 클라이언트) 또는 TypeORM · `class-validator`(요청 검증) · 테스트는 Jest. CQRS 버스(`@nestjs/cqrs`)는 선택이다 — 개념 모델의 명령·조회 분리는 서비스 분리만으로 충분하고, 버스는 이벤트 처리가 많을 때 고른다.
- Nest 프로젝트의 경계는 Nest DI 가 막는다: **모듈 `exports` 에 넣지 않은 provider 는 다른 모듈이 주입받을 수 없다.** 그래서 **부품은 컨테이너에서 받는다** — 손으로 엮은 클래스는 `exports` 에 보이지 않아 아무것도 경계를 지키지 못한다. 파일 import 경계는 `dependency-cruiser` 가 막고, Nest 가 없는 프로젝트에서는 이것이 경계다.

## 배치

```
src/
  kit/                          L1 — 순수 함수·오류 코드·타입 (Nest import 없음)
  platform/                     LM1 — PrismaService(또는 DataSource), 트랜잭션 헬퍼, 설정 모듈
  order/
    order.module.ts             모듈: providers 와 exports(공개할 것만)
    data/
      order.repository.ts       L2 아래 단 — Prisma 호출을 감싼 Repository
      order.template.ts         L2 아래 단 — 복잡 조회(raw SQL·조인)
      order-command.service.ts  L2 위 단 — 쓰기, 넘겨받은 트랜잭션 클라이언트로 실행
      order-query.service.ts    L2 위 단 — 읽기 전용, 조인 결과를 모델로 바로 반환
      order.model.ts            엔티티가 아닌 타입 — 읽기 모델, 서비스가 위로 건네는 상태·결과 타입
    coordinate/                 LM2 — 같은 관심사의 L2 조합 (필요할 때만)
    order-command.composite-service.ts   L3 — 유스케이스
    order.listener.ts           L3 — 이벤트 처리 (@OnEvent)
    order.task.ts               L3 — 스케줄 (@Cron)
    order.controller.ts         Route — DTO 검증·인증 가드·응답 변환, composite 만 호출
    dto/                        들어오는 길에서만 쓰는 요청·응답 타입 (class-validator)
  payment/ …
```

| 개념 레이어 | Nest 에서 | 이름 |
|---|---|---|
| L1 | `src/kit`, 도메인 폴더의 순수 함수 | `convertUnit()` |
| LM1 | `PlatformModule` | `PrismaService`, `TransactionHost` |
| L2 아래 단 | `@Injectable()` Repository·Template | `OrderRepository`, `OrderTemplate` |
| L2 위 단 | `@Injectable()` 서비스 | `OrderCommandService`, `OrderQueryService` |
| LM2 | `@Injectable()` Coordinator | `PaymentCoordinator` |
| L3 | `@Injectable()` CompositeService·Listener·Task | `OrderCommandCompositeService` |
| Route | `@Controller()` | `OrderController` |

- `data/` 의 세 종류(Repository 와 Template, 명령 서비스, 조회 서비스)는 **엔티티마다 한 벌** 이다. 테이블마다 자기 Repository 와 자기 명령·조회 서비스를 갖고 그 엔티티의 이름을 딴다.
- **이미 있는 코드.** 저장소를 읽고 쓰는 것과 그것을 불러 일 하나를 해내는 것이 이미 자기 폴더나 파일 종류에 담겨 있으면 그 배치를 따르고 다시 깔지 않는다. 진입 파일·빈 애플리케이션 모듈·받은 계약 타입·설정·시험 도구뿐이거나 모든 파일이 한 폴더에 놓여 있으면 배치가 없는 것이고, 위의 폴더와 접미대로 놓는다. 어느 쪽인지는 첫 수정 전에 `.strata/layer-map.yaml` 에 적는다.
- 표의 `@Injectable()` 은 Nest 프로젝트일 때다. **Nest 가 없으면** 같은 폴더와 파일 접미를 평범한 클래스로 두고, 한 곳(`main.ts` 나 진입 파일)에서 손으로 엮으며, 파일 import 를 경계로 삼는다.

## 모듈 경계

```ts
// order.module.ts
@Module({
  imports: [PlatformModule, PaymentModule],
  providers: [OrderRepository, OrderTemplate, OrderCommandService, OrderQueryService, OrderCommandCompositeService, OrderFacade],
  controllers: [OrderController],
  exports: [OrderFacade],     // 다른 도메인에는 계약(파사드)만 공개 — L3 끼리의 참조는 금지(DEC-2026-12-09-11)
})
export class OrderModule {}
```

- Repository, 서비스, Coordinator, CompositeService 는 모두 자기 도메인 모듈(`<domain>.module.ts`)에 선언한 `@Injectable()` provider 이고, 필요한 것은 생성자로 받는다. 모듈의 provider 정의 밖에서 `new` 로 만들지 않고, 컨테이너가 엮을 수 있는 것을 손으로 엮지 않는다. 애플리케이션이 시작할 때 밖에서 오는 것(연결, 시계, 설정, 채널)도 provider 로 들어온다 — 그것을 제공하고 내보내는 동적 모듈로.
- `exports` 에 L2 서비스나 Repository 를 넣지 않는다. 다른 도메인은 이 모듈의 유스케이스(또는 계약 인터페이스)만 주입받는다 — L2 를 건너뛰는 경로가 DI 단계에서 막힌다.
- 모듈 사이 순환(`forwardRef`)이 필요해지면 설계 신호다. 한쪽을 이벤트로 바꾸거나 관심사를 LM2 로 올린다.
- 같은 단 참조 금지(서비스 ↔ 서비스)는 같은 모듈 안이라 DI 가 막지 못한다. 생성자 주입 대상 검사로 지킨다(아래 집행). CompositeService 를 다른 CompositeService 에 주입하지도 않는다 — 둘이 함께 쓰는 것은 `coordinate/` 의 `*Coordinator` 로 내린다.

## 명령과 조회

- 쓰기: `OrderCommandService` 는 트랜잭션을 직접 열지 않고, 바깥에서 넘겨받은 트랜잭션 클라이언트로 실행한다. 트랜잭션(`prisma.$transaction(...)`, TypeORM `DataSource.transaction`, `TransactionHost`)은 유스케이스(L3)가 트랜잭션 포트로 연다(DEC-2026-12-09-11).
- 읽기: `OrderQueryService` 는 `select`·조인 결과를 모델(`*.model.ts`)에 바로 담는다. 엔티티를 거치지 않아도 된다.
- 엔티티 타입은 엔티티 자신의 이름을 갖는다(`Item` — 타입에 `Entity` 접미 없음. ORM 이 클래스를 요구하면 `item.entity.ts`). 서비스는 엔티티를 다루고 자기를 부르는 쪽에 건넬 수 있으며, 엔티티는 들어오는 길(Route) 앞에서 멈춘다. 컨트롤러가 받고 내보내는 것은 그 목적으로 정의한 타입이고, 거기서만 쓰는 타입에는 들어오는 것과 나가는 것을 가르는 접미(`Req`·`Res`, 또는 `Params`·`Result`)를 붙인다.

## 집행

| 무엇 | 도구 |
|---|---|
| 다른 모듈의 L2 주입 차단 | Nest 모듈 `exports` (시작할 때 DI 오류) — 컨테이너가 만든 provider 에만 듣는다. `new` 로 만든 클래스는 보이지 않고 지나간다 |
| 파일 import 방향(컨트롤러 → repository 금지, `kit` 은 아무것도 import 하지 않음, 도메인 폴더끼리 금지) | `dependency-cruiser` 규칙(`profiles/frontend.next-web/enforcement/` 의 depcruise 템플릿과 같은 방식) |
| 같은 단 서비스 주입 금지 | 생성자 매개변수 타입 검사 — eslint 커스텀 규칙 또는 dependency-cruiser 의 파일 단위 규칙 |
| 포맷·린트·타입 | `biome` 또는 `eslint`+`prettier`, `tsc --noEmit` |

## 마커

JSDoc 에 둔다(`core/docs/ko/conventions/strata-markers.md`):

```ts
/** @strata:port L2-OrderQueryService */
@Injectable()
export class OrderQueryService { … }
```
