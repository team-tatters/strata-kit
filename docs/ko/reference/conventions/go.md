---
title: Go 서비스 컨벤션
status: ready   # draft | ready — ready 만 공개된다
---

# Go 서비스 컨벤션

## 요약

Go 로 백엔드 서비스를 만드는 사람이 레이어를 패키지로 어떻게 드러내고 경계를 무엇으로 막을지 찾아보는 페이지입니다. 프로필은 `backend.go-service` 이고 아직 draft 입니다. 문서와 규칙, import 검사 템플릿은 있지만, 실제 프로젝트에서 돌린 기록이 아직 없다는 뜻입니다. 명령줄 도구와 데몬은 다른 프로필(`cli.go`)을 쓰며 [Go CLI · 데몬 컨벤션](cli-go.md)에 따로 있습니다.

Go 의 캡슐화 단위는 패키지입니다. 그래서 레이어는 `internal/` 아래의 **패키지 경로**로 드러냅니다. 레이어마다 디렉터리가 하나 있고(`kit`·`platform`·`dataservice`·`coordinate`·`usecase`·`handler`), 관심사(도메인 또는 그 일부) 하나가 그 안의 패키지 하나입니다. 레이어가 패키지이므로 방향을 컴파일러와 import 검사가 지킵니다. 구조체마다 인터페이스를 미리 만들지는 않습니다([모듈 레이아웃](https://go.dev/doc/modules/layout)).

도메인마다 패키지 하나를 두고 레이어를 그 안의 **역할 파일**(`store.go`·`command.go`·`query.go`·`usecase.go`·`http.go`)로 드러내는 배치는 기본이 아닙니다. 이미 그 배치로 저장과 유스케이스를 담고 있는 프로젝트는 그 배치와 자기 import 규칙을 그대로 유지합니다. 배치가 있는지는 코드가 이미 담고 있는 것으로 가르며, 진입 파일과 설정뿐이거나 모든 것이 한 패키지에 평평하게 놓인 프로젝트는 배치가 없는 것으로 보고 아래 표대로 놓습니다. 어느 쪽인지는 첫 수정 전에 `.strata/layer-map.yaml` 에 적습니다.

역할 나눔은 다른 언어와 같습니다. 데이터 접근 레이어(L2)는 단순한 데이터 제어만 하고 트랜잭션을 직접 열지 않습니다. 유스케이스 조합 레이어(L3)가 여러 호출을 묶고, 계산하고, 응답 모양으로 정리하며, 한 번에 저장할 묶음의 트랜잭션을 엽니다.

경계는 컴파일러(순환 import 금지), `internal/` 디렉터리와 소문자 식별자, 그리고 레이어 패키지 사이의 import 를 보는 `depguard` 규칙이 막습니다. 같은 패키지 안의 두 서비스가 서로를 쓰는 것은 어떤 린터도 구별하지 못하므로 리뷰로 지킵니다. 전체 규칙은 [Go 프로필 문서](../../../../profiles/backend.go-service/docs/ko/backend-go.md)에 있습니다.

## 표

레이어는 다음과 같이 드러납니다.

| 레이어 | Go 에서 | 이름 예 |
|---|---|---|
| 의존 없는 부품 레이어 (L1) | `internal/kit` 패키지, 바깥 기술마다 그것을 감싼 패키지 하나 | `PageRequest`, `func Convert(...)` |
| 공통 기반 레이어 (LM1) | `internal/platform` — DB 풀, 트랜잭션 헬퍼, 설정 | `NewPool`, `WithTx` |
| 데이터 접근 레이어 (L2) 아래 단 | `internal/dataservice/<관심사>` 의 store — sqlc 가 만든 조회 함수를 감싼 저장 | `type store struct{ q *db.Queries }` |
| 데이터 접근 레이어 (L2) 위 단 | 같은 패키지의 서비스 타입 | `order.CommandService`, `order.QueryService` |
| 도메인 조정 레이어 (LM2) | `internal/coordinate/<관심사>` | `PaymentCoordinator` |
| 유스케이스 조합 레이어 (L3) | `internal/usecase/<관심사>` | `CommandCompositeService` |
| 요청 진입 레이어 (Route) | `internal/handler`, `cmd/<app>` | `func (h *Handler) CreateOrder(w, r)` |

경계마다 막는 도구는 다음과 같습니다.

| 무엇 | 도구 | 지금 상태 |
|---|---|---|
| 순환 의존 | 컴파일러 | 동작 |
| 패키지 밖 노출 | 소문자 식별자, `internal/` | 동작 |
| 레이어 방향, `dataservice`·`coordinate`·`usecase` 각각의 패키지끼리 import, `usecase` 만 import 해야 하는 `handler`, 이 모듈의 아무것도 import 하지 않아야 하는 `kit` | `depguard`(golangci-lint) | 키트 템플릿 있음 — `"$STRATA_PYTHON" "$STRATA_KIT/tools/install_checks.py" . --set MODULE=<모듈 경로> --apply` 로 설치. 역할 파일 배치를 유지하는 프로젝트는 `--choice depguard-rolefiles` |
| 같은 패키지 안 두 서비스의 참조 | 없음 | 리뷰 |
| 포맷과 정적 검사, 테스트 | `gofmt`, `go vet`, `staticcheck`, `go test ./...` | 동작 |

## 보충

**이름.** 패키지 이름이 맥락을 주므로 이름에 되풀이하지 않습니다. `order.OrderService` 가 아니라 `order.CommandService` 입니다([패키지 이름](https://go.dev/blog/package-names)). 레이어는 경로에 있으므로 패키지 이름에도 되풀이하지 않습니다(`dataservice/orderdata` 가 아니라 `dataservice/order`). 아래 단(`store`)은 소문자 타입으로 두어 유스케이스와 핸들러가 직접 쓰지 못하게 합니다. 다른 패키지가 쓰는 것은 서비스 타입과 엔티티, 모델 타입뿐입니다. `internal/kit` 은 응집된 부품만 담고, 이것저것 모으는 `util` 패키지가 되지 않게 합니다.

**테이블의 주인.** 데이터 서비스 패키지는 테이블이 아니라 관심사의 이름을 갖고, 한 관심사를 받치는 테이블들은 한 패키지에 함께 둘 수 있습니다. 테이블마다 주인은 정확히 하나이고 다른 패키지는 그 테이블을 읽지도 쓰지도 않습니다. 스키마는 코드에서 어떻게 묶든 테이블마다 파일 하나(`<table>.sql` 또는 `<table>.hcl`)로 둡니다.

**sqlc 생성 코드.** sqlc 는 `Queries` 와 모델 타입을 늘 대문자로 내보내고 소문자로 만드는 설정이 없습니다. 생성 코드를 다른 패키지가 직접 쓰지 못하게 하려면 `internal/dataservice/order/internal/db` 처럼 데이터 서비스 패키지 아래의 `internal/` 에 둡니다. 그러면 Go 의 `internal` 규칙이 그 패키지 밖의 import 를 컴파일 단계에서 막습니다.

**인터페이스는 쓰는 쪽에서 작게.** "인터페이스를 받고 구조체를 돌려준다" 는 Go 관례([Code Review Comments](https://go.dev/wiki/CodeReviewComments#interfaces))가 곧 포트의 소유 원칙입니다. 구현은 `cmd/<app>/main.go` 한 곳이 만들어 넘겨줍니다. 인터페이스는 테스트 대역이나 다른 구현으로 바꿔 끼울 경계에서만 만듭니다. 그래서 `store` 는 인터페이스가 아니라 구조체입니다. 키트 규칙 파일의 "Repository 는 인터페이스 구현" 은 JVM 바인딩이고 Go 에는 해당하지 않습니다.

**다른 관심사.** `dataservice` 패키지끼리, `coordinate` 패키지끼리, `usecase` 패키지끼리는 서로 import 하지 않습니다. 유스케이스는 다른 관심사에 아래로만 닿습니다. 그 관심사의 데이터 서비스를 부르거나, 두 유스케이스가 함께 부르는 조합(`coordinate/<관심사>` 의 `<Concern>Coordinator`)을 거칩니다. 이 금지를 돌아가려고 유스케이스 하나를 다른 유스케이스에 인터페이스로 넘기지 않고, 함께 쓰는 부분을 조합으로 내립니다.

**타입 만들기.** 타입은 자기 패키지 밖에서 구조체 리터럴이 아니라 생성 함수(`New<Type>(...)`)로 만듭니다. 이미 쓰이는 타입에 의존을 더할 때는 기존 조립이 고치지 않아도 돌아가게 합니다. 생성 함수가 기본값을 주거나 타입이 이미 가진 것에서 얻습니다. 필드가 빠진 구조체 리터럴은 Go 에서 컴파일되고 실행할 때에야 실패하기 때문입니다.

**트랜잭션.** L2 의 `CommandService` 메서드는 트랜잭션을 직접 열지 않고, 넘겨받은 트랜잭션 안에서 실행됩니다. 유스케이스(`usecase/<관심사>`)가 `platform.WithTx` 로 묶음을 열고, 그 안에서 여러 L2 호출을 부릅니다. 읽기는 `QueryService` 가 sqlc 조회 결과를 바로 돌려줄 수 있으며 엔티티 타입을 거치지 않아도 됩니다. 핸들러가 받고 내보내는 것은 그 목적으로 정의한 타입이고 엔티티가 아닙니다.

**오류와 context.** 실패를 값으로 돌려주는 Go 관례를 따릅니다. 맥락을 붙여 감싸고(`fmt.Errorf("place order: %w", err)`), 호출자가 가려야 하는 오류는 `errors.Is`·`errors.As` 로 확인할 수 있게 둡니다([Go 1.13 오류](https://go.dev/blog/go1.13-errors)). `context.Context` 는 첫 인자로 받고 구조체에 담지 않습니다([Code Review Comments](https://go.dev/wiki/CodeReviewComments#contexts)).

**검사 결과를 기록하기.** 설치한 린터를 `"$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family layers -- golangci-lint run ./...` 처럼 감싸면 실행마다 결과가 vault 에 남습니다. 자세한 것은 [기존 검사기 감싸기](../../guides/wrap-an-existing-checker.md)에 있습니다. 이 문서의 키트 명령은 `"$STRATA_PYTHON" "$STRATA_KIT/…"` 로 적었습니다. 두 값은 Claude Code 세션이면 플러그인이 설정하고, 세션 밖에서는 `sh <plugin>/hooks/run.sh where` 가 보여 줍니다([설치](../../getting-started/01-install.md)).

**프로필이 기본으로 켜는 카드.** 저장소가 있는 서비스라서 "삭제는 소프트 삭제만" 카드가 채택 질문에서 켜진 채로 제안됩니다.

**마커.** Go 는 godoc 주석에 `@` 없이 둡니다. 파일의 레이어는 `// strata:layer L2`, 서비스 이름까지 적을 때는 `// strata:port L2-QueryService` 입니다. 마커가 무엇인지는 [레이어와 이름](../../concepts/layers-and-naming.md)에서 설명합니다.
