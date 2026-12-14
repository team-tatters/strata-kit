# 백엔드 Rust — 개념 모델의 투영

> 정본: strata-kit `profiles/service.rust/docs/ko/backend-rust-layers.md` (2026-10-29, DEC-2026-10-29-06 — 배치의 바탕은 2026-12-11 에 모듈 경로로 바뀜, DEC-2026-12-11-09)
> 개념 모델: `core/docs/ko/architecture/backend-cqrs.md` · 코드 스타일·마커: `profiles/service.rust/docs/ko/backend-rust.md` (Google Rust Style Guide 바탕, DEC-2026-10-22-01)

## 요약

- 레이어는 **모듈 경로**(`kit`·`domain`·`infra`·`app`·`api`)로 드러낸다. 이것은 어느 프로젝트에서나 성립한다: 단일 크레이트에서는 크레이트의 최상위 모듈이고(`src/kit`·`src/domain`·`src/infra`·`src/app`·`src/api`), Cargo 워크스페이스에서는 같은 이름의 크레이트다.
- 워크스페이스는 그 위에 얹는 더 강한 그릇이다. `Cargo.toml` 에 의존을 선언하지 않으면 import 자체가 컴파일 오류가 되므로, 레이어 방향을 **컴파일 시점에** 컴파일러가 지킨다. 단일 크레이트는 단일 크레이트로 둔다 — 워크스페이스로 바꾸는 것이 과제일 때만 바꾼다.
- 기준 스택: `axum`(HTTP) · `tokio`(런타임) · `sqlx`(컴파일 시 검증되는 SQL) · `serde` · `thiserror`(라이브러리 오류)·`anyhow`(바이너리 오류) · `tracing`.
- 모듈(워크스페이스에서는 크레이트) 이름은 Rust 진영의 흔한 어휘(domain·app·infra·api)를 쓰고, 각각이 개념 레이어 어디에 해당하는지는 아래 표가 정한다. 마커(`@strata:layer`)는 개념 레이어 이름을 쓴다.
- 트레이트는 대체가 필요한 경계(저장소 포트·외부 시스템)에만 둔다. 코드를 묶으려고 만들지 않는다(backend-rust.md).

## 배치

단일 크레이트에서는 다섯 레이어가 `src/` 아래의 모듈이다. 워크스페이스에서는 같은 다섯이 `crates/` 아래의 크레이트이고(`[workspace] members = ["crates/*"]`), 아래의 "의존" 이 각 크레이트의 `Cargo.toml` 에 적힌다.

```
src/
  main.rs (또는 lib.rs)   다섯 모듈을 필요해지는 대로 선언한다. infra 구현을 만들어 app 에 넘기는 조립
  kit/          L1      순수 함수·오류 코드·페이지 타입. 의존: 없음(serde 정도)
  domain/       L1(도메인)·포트  엔티티·값 객체·불변식 검사·순수 계산, 저장소 트레이트(포트). 의존: kit
  infra/        LM1·L2 아래 단  sqlx PgPool·트랜잭션, 포트 구현(Repository·쿼리). 의존: kit, domain
  app/          L2 위 단·LM2·L3  CommandService·QueryService·Coordinator·UseCase. 의존: kit, domain (infra 를 모른다)
  api/          Route   axum Router·핸들러·추출기·응답 변환. 의존: app, infra, kit
```

| 개념 레이어 | 모듈(워크스페이스에서는 같은 이름의 크레이트) | 이름 예 |
|---|---|---|
| L1 | `kit`, `domain::<도메인>` 의 타입·자유 함수 | `PageRequest`, `fn convert_unit(...)` |
| LM1 | `infra::db` | `PgPool` 설정, `with_tx` |
| L2 아래 단 | `infra::<도메인>` — 포트 구현 | `PgOrderRepository`, `order_queries.rs` |
| L2 위 단 | `app::<도메인>::{command, query}` | `OrderCommandService`, `OrderQueryService` |
| LM2 | `app::<관심사>::coordinator` | `PaymentCoordinator` |
| L3 | `app::<도메인>::usecase` | `OrderCommandUseCase` |
| Route | `api::<도메인>`, `main` | `async fn create_order(State(app): State<AppState>, Json(body): Json<CreateOrder>)` |

- `app` 이 `infra` 를 의존하지 않는 것이 핵심이다. `app` 은 `domain` 의 포트 트레이트만 보고, 구현은 조립 지점 한 곳(`main`, 라이브러리면 크레이트의 진입 함수)이 만들어 넣는다. 워크스페이스에서는 이 방향을 `Cargo.toml` 이 강제한다. 단일 크레이트에서는 컴파일러가 이 방향을 지키지 못하고 `cargo test` 가 돌리는 레이어 검사(아래 집행표)가 지킨다. `src/app` 아래에 `use crate::infra` 를 쓰지 않고 `src/domain` 과 `src/kit` 아래에 `use crate::app`·`use crate::infra` 를 쓰지 않는다.
- 다음 레이어가 필요로 하는 것만 내보내고, 나머지 경계는 **가시성** 으로 표시한다. 워크스페이스에서는 다른 크레이트에 내보낼 것만 `pub`, 크레이트 안에서만 쓸 것은 `pub(crate)`, 모듈 안 것은 비공개다. 예를 들어 `app` 의 엔티티 단위 쓰기 헬퍼는 `pub(crate)` 로 두어 `api` 가 직접 못 부르게 한다. 단일 크레이트에서는 크레이트 자신의 인터페이스만 `pub` 이고, 레이어가 다음 레이어에 보여 주는 것은 `pub(crate)`, 자기 모듈만 쓰는 것은 비공개나 `pub(super)` 다 — Repository 구조체는 `infra::<도메인>` 안에 비공개로 두고 포트로 닿는다.
- 엔티티는 `domain::<도메인>` 의 타입이고 엔티티 자신의 이름을 갖는다(`Item` — `Entity`·`Model` 접미 없음). `app` 은 엔티티를 다루고 자기를 부르는 쪽에 건넬 수 있으며, 엔티티는 들어오는 길(Route) 앞에서 멈춘다. 열을 옮기기만 하는 행 구조체는 `infra::<도메인>` 안에 비공개로 둔다.
- **이미 있는 코드.** 저장소를 읽고 쓰는 것과 그것을 불러 일 하나를 해내는 것이 이미 자기 모듈이나 크레이트에 담겨 있으면 그 배치를 따르고 다시 깔지 않는다. 진입 파일·받은 계약 타입·설정·시험 도구뿐이거나 모든 파일이 `src/` 에 평평하게 놓여 있으면 배치가 없는 것이고, 위 모듈대로 놓는다. 어느 쪽인지는 첫 수정 전에 `.strata/layer-map.yaml` 에 적는다.
- L2 는 **엔티티마다 한 벌** 이다: 테이블마다 자기 포트와 `infra` 의 Repository, 자기 `<Entity>CommandService` 와 `<Entity>QueryService` 를 갖는다.
- 같은 단 참조 금지(서비스 ↔ 서비스, 유스케이스끼리)는 `app` 안의 모듈 경계라 컴파일러가 막지 못한다. 단일 크레이트의 레이어 검사는 다른 도메인의 유스케이스를 참조하는 유스케이스를 보고하고, 한 모듈의 서비스 둘이 서로를 쓰는 것은 보지 않는다. 그것은 가시성과 리뷰로 지킨다. 유스케이스 둘이 함께 쓰는 것은 서로를 부르지 않고 `app::<관심사>::coordinator` 의 조합으로 내린다.

## 포트와 명령·조회

```rust
// src/domain/order/port.rs (워크스페이스에서는 crates/domain/src/order/port.rs) — 포트(소비자 쪽 소유)
pub trait OrderStore: Send + Sync {
    // 공개 트레이트의 async fn 은 async_fn_in_trait 경고(-D warnings 에서 오류)를 내므로 Send 를 적은 형태로 쓴다
    fn insert(&self, tx: &mut Tx, new: NewOrder) -> impl Future<Output = Result<OrderId, StoreError>> + Send;
}

// src/app/order/usecase.rs — L3
pub struct OrderCommandUseCase<S: OrderStore, P: PaymentAuthorizer> {
    cmd: OrderCommandService<S>,
    payments: P,
}
```

- 쓰기: `OrderCommandService` 는 트랜잭션을 직접 열지 않고, 넘겨받은 트랜잭션(`domain` 의 추상 또는 `infra` 가 넘긴 핸들) 안에서 실행한다. 저장소는 트랜잭션을 받기만 하고 커밋하지 않는다. 트랜잭션은 유스케이스(L3)가 열고 커밋한다(DEC-2026-12-09-11).
- 읽기: `OrderQueryService` 는 `sqlx::query_as!` 로 조인 결과를 DTO 에 바로 담는다. 읽기 모델은 도메인 엔티티를 거치지 않아도 된다.
- 포트는 위 예처럼 `-> impl Future<Output = …> + Send` 반환(Rust 1.75+)과 제네릭으로 쓰는 것이 기본이다. 네이티브 `async fn` 트레이트는 `dyn` 으로 쓸 수 없으므로, 실행 시 구현을 갈아 끼워야 해서 `Arc<dyn Trait>` 가 필요하면 `async-trait` 크레이트를 쓴다.

## 크레이트 하나짜리 도구와 Tauri 셸

명령·조회 모양이 아닌 작은 도구와 Tauri 셸은 크레이트 하나 안에서 진입점·핵심·어댑터의 역할을 모듈과 가시성으로 나눈다(DEC-2026-12-09-12). 저장 상태를 가진 서비스는 크레이트가 하나여도 위의 다섯 모듈로 놓는다.

| 모듈 | 역할 |
|---|---|
| `main.rs`·`lib.rs` 의 조립부 | 설정, 어댑터 생성, Tauri `Builder` 에 상태와 명령 등록 |
| `commands`(Tauri) 또는 `cli` | 요청 진입 레이어 — `#[tauri::command]` 함수는 입력 검증과 응답 변환만 하고 핵심을 부른다 |
| 핵심 모듈 | 일 자체. 바깥 기능은 트레이트(포트)로 정의 |
| 어댑터 모듈 | 파일·네트워크·프로세스·저장소. `pub(crate)` 로 숨긴다 |

- Tauri 명령의 오류는 화면으로 직렬화된다. `Result<_, String>` 대신 `thiserror` 오류 타입에 `serde::Serialize` 를 구현해 화면이 오류 종류를 구별하게 한다.
- 크레이트 하나 안에서는 컴파일러가 모듈 사이 방향을 막지 못한다. 어댑터는 `pub(crate)` 로 두고, 핵심이 어댑터를 직접 부르지 않는지는 리뷰로 본다.

## 집행

| 무엇 | 도구 |
|---|---|
| 레이어 방향(`app` → `infra` 금지 등) | 워크스페이스: 각 크레이트 `Cargo.toml` 의 의존 선언 — 컴파일 시점. import 를 컴파일시키려고 의존을 더하지 않고 코드를 옮긴다 |
| 단일 크레이트의 레이어 모듈 사이 방향, 다른 도메인의 유스케이스를 참조하는 유스케이스 | 컴파일러가 지키지 못한다 — `cargo test` 가 돌리는 레이어 검사가 지킨다. `python3 $STRATA_KIT/tools/install_checks.py . --apply` 가 `tools/strata/check_rust_layers.py` 와 `tests/strata_layers.rs` 를 설치한다. 표가 허용하지 않는 `crate::<레이어>` 경로는 위반이고, 코드를 옮긴다. `super::` 로 쓴 경로, 재내보내기, 매크로가 만든 경로, 한 모듈의 서비스 둘이 서로를 쓰는 것은 보지 않는다 — 가시성과 리뷰. 워크스페이스에서는 이 검사가 필요 없다 |
| 크레이트·모듈 밖 노출 | `pub(crate)`·`pub(super)`·비공개 모듈 |
| 포맷·린트 | `cargo fmt --check`, `cargo clippy --no-deps -- -D warnings` |
| 테스트 | `cargo test`, `sqlx` 오프라인 메타데이터(`cargo sqlx prepare`)로 CI 에서도 쿼리 검증 |

## 마커

문서 주석에 개념 레이어 이름으로 적는다(`backend-rust.md` §Strata 마커):

```rust
/// @strata:port L2-OrderQueryService
pub struct OrderQueryService { … }
```
