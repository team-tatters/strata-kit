# 백엔드 Go — 개념 모델의 투영

> 정본: strata-kit `profiles/backend.go-service/docs/ko/backend-go.md` (2026-10-29, DEC-2026-10-29-06 — 배치는 2026-12-11 에 레이어 패키지로 바뀜, DEC-2026-12-11-09)
> 개념 모델: `core/docs/ko/architecture/backend-cqrs.md` — 레이어 의미·의존 방향·같은 단 참조 금지는 그쪽이 정본이다. 이 문서는 Go 에서 그것을 어떻게 드러내는지만 정한다.

## 요약

- Go 의 캡슐화 단위는 **패키지** 다. 그래서 레이어는 `internal/` 아래의 **패키지 경로** 로 드러낸다: 레이어마다 디렉터리가 하나 있고(`kit`·`platform`·`dataservice`·`coordinate`·`usecase`·`handler`), 관심사(도메인 또는 그 일부) 하나가 그 안의 패키지 하나다. 레이어가 패키지라서 방향을 리뷰가 아니라 컴파일러와 import 검사가 지킨다.
- 도메인마다 기능 패키지 하나를 두고 레이어를 그 안의 **역할 파일**(`store.go`·`command.go`·`query.go`·`usecase.go`·`http.go`)로 드러내는 배치는 기본이 아니다. 이미 그 배치로 저장과 유스케이스를 담고 있는 프로젝트가 그대로 유지하는 배치로만 남는다(아래 배치 절의 "이미 있는 코드").
- 기준 스택: 표준 `net/http`(Go 1.22 패턴 라우팅) · `pgx` · `sqlc`(SQL 에서 타입 있는 쿼리 함수 생성) · `log/slog`. 프레임워크(gin·echo)는 선택이고 투영은 같다.
- 인터페이스는 **쓰는 쪽에서** 작게 정의한다("accept interfaces, return structs"). 이것이 헥사고날의 포트 소유 원칙과 같다. 구조체마다 인터페이스를 미리 만들지는 않는다.
- 경계는 컴파일러(순환 import 금지)·`internal/` 디렉터리·소문자 식별자·`depguard`(golangci-lint) 가 막는다.

## 배치

```
cmd/api/main.go                 Route 조립 — 서버 시작, 의존 연결(손으로 쓰는 DI). 구현을 고르는 유일한 자리
internal/
  kit/                          L1 — 순수 함수·오류 코드·값 타입·관심사끼리 보여 주는 작은 타입 (프레임워크 import 없음)
  platform/                     LM1 — db 풀·트랜잭션 헬퍼(WithTx)·설정·로그 설정 (pgxpool, slog)
  dataservice/
    order/                      L2 — 관심사 하나의 테이블을 소유하는 패키지: 소문자 store, CommandService, QueryService, 엔티티 타입
      models.go                 엔티티가 아닌 타입 — 읽기 모델, 서비스가 위로 건네는 상태·결과 타입
      internal/db/              sqlc 생성물
    ledger/ …
  coordinate/
    payment/                    LM2 — 유스케이스들이 함께 쓰는 조합 (둘째 유스케이스가 필요로 할 때만)
  usecase/
    order/                      L3 — 유스케이스: 데이터 서비스를 묶고, 계산하고, 결과를 빚고, 트랜잭션을 연다
  handler/                      Route — 핸들러: 검증·응답 변환·오류 매핑, usecase 만 import
```

| 개념 레이어 | Go 에서 | 이름 | 참조할 수 있는 것 |
|---|---|---|---|
| L1 | `internal/kit`, 바깥 기술(토큰 서명·메일·객체 저장소)마다 그것을 감싼 패키지 하나 | `PageRequest`, `func Convert(...)` | 이 모듈의 어느 것도 참조하지 않는다 |
| LM1 | `internal/platform` | `NewPool`, `WithTx` | L1 |
| L2 아래 단 | `internal/dataservice/<관심사>` 의 store — sqlc `Queries` 래퍼 | `type store struct{ q *db.Queries }` (소문자: 패키지 밖에 숨김) | L1, LM1 — 다른 `dataservice` 패키지는 안 된다 |
| L2 위 단 | 같은 패키지의 서비스 타입 | `order.CommandService`, `order.QueryService` (한 패키지에 테이블이 여럿이면 `ItemCommandService`·`ItemQueryService`) | 위와 같다 |
| LM2 | `internal/coordinate/<관심사>` | `PaymentCoordinator` | L2 이하 — 다른 `coordinate` 패키지는 안 된다 |
| L3 | `internal/usecase/<관심사>` | `type CommandCompositeService struct` | LM2, L2, L1 — 다른 `usecase` 패키지는 안 된다 |
| Route | `internal/handler`, `cmd/<app>` | `func (h *Handler) CreateOrder(w, r)` | L3 |

- 데이터 서비스 패키지는 테이블이 아니라 **관심사** 의 이름을 갖는다(`dataservice/order`, `dataservice/ledger`). 한 관심사를 받치는 테이블들은 한 패키지에 함께 둘 수 있지만, 테이블마다 **주인은 정확히 하나** 이고 다른 패키지는 그 테이블을 읽지도 쓰지도 않는다. 스키마는 코드에서 어떻게 묶든 **테이블마다 파일 하나**(`<table>.sql` 또는 `<table>.hcl`)로 두고, 파일마다 주인인 데이터 서비스를 적는다.
- store 는 **소문자 타입** 이라 다른 패키지가 쓸 수 없다. 유스케이스가 store 에 닿는 코드는 컴파일되지 않는다. sqlc 생성 코드는 늘 대문자로 내보내지므로 `internal/dataservice/<관심사>/internal/db` 에 두어 Go 의 `internal` 규칙으로 숨긴다.
- 저장된 행 하나의 모양을 말하는 타입은 엔티티 자신의 이름을 갖는다(`Order` — `Row`·`Entity`·`Model` 접미 없음). 명세가 그 테이블 행의 타입을 이미 주었으면 그 타입이 엔티티다. 엔티티는 서비스를 부르는 레이어까지 올라갈 수 있고, 들어오는 길(Route) 앞에서 멈춘다.
- 같은 패키지 안의 두 서비스가 서로를 쓰는 것은 컴파일러도 import 검사도 보지 못한다. **같은 단 참조 금지는 리뷰와 패키지의 테스트** 로 지킨다: L2 위 단 타입끼리 필드로 갖지 않는다, `store` 는 서비스 타입을 모른다.
- 이름 말더듬을 피한다: `order.OrderService` 가 아니라 `order.CommandService`. 레이어는 경로에 있으므로 패키지 이름에 되풀이하지 않는다(`dataservice/orderdata` 가 아니라 `dataservice/order`). `util`·`common`·`helper`·`manager` 패키지는 만들지 않는다.
- **이미 있는 코드.** 배치가 있는지는 파일이 있느냐가 아니라 코드가 이미 무엇을 담고 있느냐로 가른다. 저장소를 읽고 쓰는 것과 그것을 불러 일 하나를 해내는 것이 이미 자기 패키지나 역할 파일에 담겨 있으면 그 배치가 있는 것이다. 그때는 그 배치와 프로젝트 자신의 import 규칙을 따르고, 기존 패키지를 다시 깔거나 데이터 서비스를 테이블별로 쪼개지 않는다(그것이 과제일 때만 한다). 진입 파일·받은 계약 타입·설정·시험 도구뿐이거나 모든 것이 한 패키지에 평평하게 놓여 있으면 배치가 없는 것이고, 위 표대로 놓는다. 어느 쪽인지는 첫 수정 전에 `.strata/layer-map.yaml` 에 적고, 뒤 세션은 그 파일을 읽는다. 테이블마다 주인 하나, 옆으로 가는 import 금지, 아래 생성 함수 규칙은 어느 쪽에서나 첫 수정부터 지킨다.

## 의존과 인터페이스

```go
// internal/usecase/order/place.go — L3
type CommandCompositeService struct {
    pool     *pgxpool.Pool
    orders   *orderdata.CommandService          // internal/dataservice/order
    payments *paymentcoord.PaymentCoordinator   // internal/coordinate/payment — 다른 유스케이스도 쓰는 조합
}

func NewCommandCompositeService(pool *pgxpool.Pool, orders *orderdata.CommandService, payments *paymentcoord.PaymentCoordinator) *CommandCompositeService {
    return &CommandCompositeService{pool: pool, orders: orders, payments: payments}
}

func (s *CommandCompositeService) PlaceOrder(ctx context.Context, in PlaceOrderInput) (PlaceOrderResult, error) {
    var out PlaceOrderResult
    err := platform.WithTx(ctx, s.pool, func(tx pgx.Tx) error {
        o, err := s.orders.Create(ctx, tx, in.toNew())
        if err != nil { return err }
        out = resultOf(o)
        return s.payments.Authorize(ctx, tx, o.ID, in.Total)
    })
    return out, err
}
```

- `dataservice` 패키지끼리, `coordinate` 패키지끼리, `usecase` 패키지끼리는 서로 import 하지 않는다(L3 ↔ L3 금지). Go 는 순환 import 를 금지하므로 이 규칙들과 함께 의존은 아래로만 향한다. 유스케이스는 다른 관심사에 아래로만 닿는다: 그 관심사의 데이터 서비스를 부르거나, 두 유스케이스가 함께 부르는 조합(`<Concern>Coordinator`)을 거친다. 이 금지를 돌아가려고 유스케이스 하나를 다른 유스케이스에 인터페이스로 넘기지 않는다 — 함께 쓰는 부분을 조합으로 내린다.
- 조합은 상태를 갖지 않고 트랜잭션을 열지 않는다. 자기를 부른 쪽이 연 트랜잭션 안에서 실행된다.
- 구조체마다 인터페이스를 미리 만들지 않는다. 인터페이스는 대체(테스트 대역·다른 구현)가 필요한 경계에서만.
- `cmd/<app>/main.go` 가 모든 것을 만들고 구현을 넘겨준다. 다른 자리에서는 구현을 고르지 않는다.
- 타입은 자기 패키지 밖에서 구조체 리터럴이 아니라 생성 함수(`New<Type>(...)`)로 만든다. 다른 곳에서 이미 만들어 쓰는 타입에 의존을 더할 때는 기존 조립이 고치지 않아도 돌아가야 한다: 생성 함수가 기본값을 주거나, 타입이 이미 가진 것에서 얻는다. 더한 필드는 채워지지 않았을 때 패닉하지 않아야 한다(필드가 빠진 구조체 리터럴은 Go 에서 컴파일되고 실행할 때에야 실패한다).

## 명령과 조회

- 쓰기: `CommandService` 메서드는 트랜잭션을 직접 열지 않고 넘겨받은 트랜잭션 안에서 실행된다(자기 패키지의 sqlc `Queries` 를 그 트랜잭션에 묶어 쓴다). 유스케이스(L3)가 `platform.WithTx` 로 묶음을 열고 아래로 넘긴다(DEC-2026-12-09-11).
- 읽기: `QueryService` 는 sqlc 가 만든 조회 함수(조인 포함)의 결과를 그대로 돌려줄 수 있다. 엔티티 타입을 거치지 않아도 되고, 그런 읽기 모델은 `models.go` 에 둔다.
- 들어오는 길: 핸들러가 받고 내보내는 것은 그 목적으로 정의한 타입이고 엔티티가 아니다. 거기서만 쓰는 타입에는 들어오는 것과 나가는 것을 가르는 접미(`Req`·`Res`, 또는 `Params`·`Result`)를 붙인다.

## 집행

| 무엇 | 도구 |
|---|---|
| 레이어 방향, `dataservice`·`coordinate`·`usecase` 각각의 패키지끼리 import 금지, `handler` 는 `usecase` 만 import, `kit` 은 이 모듈의 아무것도 import 하지 않음 | `golangci-lint` 의 `depguard` 규칙(패키지 경로 기준). 한 번 설치한다: `python3 $STRATA_KIT/tools/install_checks.py . --set MODULE=<모듈 경로> --apply`. `go-arch-lint` 를 쓰는 프로젝트는 같은 규칙을 그쪽에 적는다 |
| 역할 파일 배치를 유지하는 프로젝트의 import 규칙 | 같은 설치 명령에 `--choice depguard-rolefiles` |
| 패키지 밖 노출 차단 | 소문자 식별자, `internal/` — 검사가 따로 볼 필요가 없다 |
| 순환 의존 | 컴파일러 |
| 같은 패키지 안 두 서비스의 참조 | 도구 없음 — 리뷰와 패키지의 테스트 |
| 포맷·정적 검사 | `gofmt`, `go vet`, `staticcheck` |
| 테스트 | `go test ./...` (store 는 testcontainers 의 실제 PG 로) |

검사가 import 를 막으면 검사가 아니라 설계를 바꾼다. 템플릿과 확인 기록은 `profiles/backend.go-service/enforcement/README.md` 에 있다.

## 마커

Go 는 godoc 주석에 `@` 없이 둔다(`core/rules/naming-convention.yaml` markers.language_format.go, `core/docs/ko/conventions/strata-markers.md`):

```go
// strata:port L2-QueryService
type QueryService struct{ … }
```
