---
title: Rust 컨벤션
status: ready   # draft | ready — ready 만 공개된다
---

# Rust 컨벤션

## 요약

Rust 로 서비스, 네이티브 셸(Tauri), 작은 도구를 만드는 사람이 레이어를 모듈과 크레이트에 어떻게 놓고 레이어 방향을 어떻게 막을지 찾아보는 페이지입니다. 프로필은 `service.rust` 이고 아직 draft 입니다. 문서와 규칙이 있고 단일 크레이트용 레이어 검사도 키트에 있지만, 그 검사를 실제 프로젝트에서 돌린 기록은 아직 없다는 뜻입니다. 검사는 2026-12-12 에 이 컨벤션대로 놓은 트리 다섯에서 위반 없이 통과했고, 손으로 넣은 위반은 모두 보고했습니다.

레이어는 **모듈 경로** 다섯(`kit`·`domain`·`infra`·`app`·`api`)으로 드러납니다. 이것은 어느 프로젝트에서나 성립합니다. 단일 크레이트에서는 크레이트의 최상위 모듈이고, Cargo 워크스페이스에서는 같은 이름의 크레이트입니다. 워크스페이스에서는 `Cargo.toml` 에 선언하지 않은 의존을 import 하면 컴파일 오류가 나므로 레이어 방향을 컴파일러가 지킵니다. 단일 크레이트는 단일 크레이트로 두고, 워크스페이스로 바꾸는 것이 과제일 때만 바꿉니다. 어느 쪽에서나 핵심은 `app` 이 `infra` 를 모르게 하는 것입니다. 명령·조회 모양이 아닌 작은 도구와 Tauri 셸은 크레이트 하나 안에서 진입점·핵심·어댑터의 역할을 모듈과 가시성으로 나눕니다.

이미 저장과 유스케이스를 자기 모듈이나 크레이트에 담고 있는 프로젝트는 그 배치를 유지합니다. 진입 파일과 설정뿐이거나 모든 파일이 `src/` 에 평평하게 놓인 프로젝트는 배치가 없는 것으로 보고 위 모듈대로 놓습니다. 어느 쪽인지는 첫 수정 전에 `.strata/layer-map.yaml` 에 적습니다.

역할 나눔은 다른 언어와 같습니다. 데이터 접근 레이어(L2)는 단순한 데이터 제어만 하고 트랜잭션을 직접 열지 않습니다. 유스케이스 조합 레이어(L3)가 여러 호출을 묶고, 계산하고, 응답 모양으로 정리하며, 한 번에 저장할 묶음의 트랜잭션을 엽니다.

전체 규칙은 [레이어 문서](../../../../profiles/service.rust/docs/ko/backend-rust-layers.md)와 [코드 스타일 문서](../../../../profiles/service.rust/docs/ko/backend-rust.md)에 있습니다.

## 표

서비스의 모듈과 레이어 대응은 다음과 같습니다. 워크스페이스에서는 같은 이름의 크레이트입니다.

| 모듈 | 레이어 | 담는 것 | 참조할 수 있는 모듈 |
|---|---|---|---|
| `kit` | 의존 없는 부품 레이어 (L1) | 순수 함수, 오류 코드, 페이지 타입 | 없음(serde 정도) |
| `domain` | L1(도메인)과 포트 | 엔티티, 값 객체, 불변식 검사, 저장소 트레이트 | `kit` |
| `infra` | 공통 기반 레이어 (LM1), 데이터 접근 레이어 (L2) 아래 단 | DB 풀과 트랜잭션, 포트 구현 | `kit`, `domain` |
| `app` | L2 위 단, 도메인 조정 레이어 (LM2), 유스케이스 조합 레이어 (L3) | CommandService, QueryService, Coordinator, UseCase | `kit`, `domain` |
| `api`, `main` | 요청 진입 레이어 (Route) | axum 라우터와 핸들러, 구현을 `app` 에 넣는 조립 | `app`, `infra`, `kit` |

명령·조회 모양이 아닌 작은 도구와 Tauri 셸은 크레이트 하나를 이렇게 나눕니다.

| 모듈 | 맡는 일 |
|---|---|
| `main.rs`·`lib.rs` 의 조립부 | 설정, 어댑터 생성, Tauri `Builder` 에 상태와 명령 등록 |
| `commands` (Tauri) 또는 `cli` | 요청 진입 레이어. `#[tauri::command]` 함수는 입력 검증과 응답 변환만 하고 핵심을 부름 |
| 핵심 모듈 | 일 자체. 필요한 바깥 기능은 트레이트로 정의 |
| 어댑터 모듈 | 파일·네트워크·프로세스·저장소. `pub(crate)` 로 크레이트 밖에 숨김 |

경계마다 막는 도구는 다음과 같습니다.

| 무엇 | 도구 |
|---|---|
| 워크스페이스의 레이어 방향(`app` 에서 `infra` 로 가는 의존 등) | 크레이트마다의 `Cargo.toml` 의존 선언 — 컴파일 시점 |
| 단일 크레이트의 레이어 모듈 사이 방향, 다른 도메인의 유스케이스를 참조하는 유스케이스 | 키트의 레이어 검사 — `"$STRATA_PYTHON" "$STRATA_KIT/tools/install_checks.py" . --apply` 로 `tools/strata/check_rust_layers.py` 와 `tests/strata_layers.rs` 를 설치하면 `cargo test` 가 검사를 돌림. `super::` 로 쓴 경로, 재내보내기, 매크로가 만든 경로는 보지 않음 — 리뷰 |
| 크레이트 밖 노출 | `pub(crate)`, 비공개 모듈 |
| 같은 크레이트 안 모듈끼리의 그 밖의 참조(한 모듈의 서비스 둘이 서로를 쓰는 것 등) | 컴파일러도 레이어 검사도 막지 못함 — 가시성과 리뷰 |
| 포맷, 린트, 테스트 | `cargo fmt --check`, `cargo clippy --no-deps -- -D warnings`, `cargo test` |

## 보충

**가시성으로 단을 나눈다.** 다음 레이어가 필요로 하는 것만 내보내고 나머지 경계는 가시성으로 표시합니다. 워크스페이스에서는 다른 크레이트에 내보낼 것만 `pub`, 크레이트 안에서만 쓸 것은 `pub(crate)`, 모듈 안의 것은 비공개입니다. 단일 크레이트에서는 크레이트 자신의 인터페이스만 `pub` 이고, 레이어가 다음 레이어에 보여 주는 것은 `pub(crate)`, 자기 모듈만 쓰는 것은 비공개나 `pub(super)` 입니다. 예를 들어 워크스페이스에서 `app` 의 엔티티 단위 쓰기 헬퍼를 `pub(crate)` 로 두면 `api` 가 직접 부를 수 없습니다. 서비스에서 `infra` 는 공통 기반과 L2 아래 단을 함께 담으므로, 둘 사이는 컴파일러가 아니라 모듈 가시성과 리뷰가 지킵니다.

**유스케이스끼리는 서로를 쓰지 않는다.** 유스케이스 둘이 함께 쓰는 것은 `app::<관심사>::coordinator` 의 조합으로 내리고, 각 유스케이스가 그것을 부릅니다. 조합은 상태를 갖지 않고 트랜잭션을 열지 않습니다.

**포트와 비동기.** 포트는 쓰는 쪽(`domain` 또는 핵심 모듈)이 소유하는 트레이트입니다. 공개 트레이트에 `async fn` 을 그대로 쓰면 반환 future 가 `Send` 인지 약속하지 못해 컴파일러가 `async_fn_in_trait` 경고를 내고, `-D warnings` 게이트에서 오류가 됩니다. tokio 다중 스레드에서 쓸 포트는 반환 타입에 `Send` 를 적습니다([Rust 블로그](https://blog.rust-lang.org/2023/12/21/async-fn-rpit-in-traits.html)).

```rust
pub trait OrderStore {
    fn insert(&self, order: NewOrder) -> impl Future<Output = Result<OrderId, StoreError>> + Send;
}
```

실행 중에 구현을 바꿔 끼워야 해서 `Arc<dyn Trait>` 가 필요할 때만 `async-trait` 크레이트를 씁니다. 인터페이스용 트레이트는 바꿔 끼울 경계에서만 만들고, 코드를 묶으려고 만들지 않습니다.

**트랜잭션.** L2 의 `OrderCommandService` 는 트랜잭션을 직접 열지 않고, 넘겨받은 트랜잭션(`&mut sqlx::Transaction` 같은 것) 안에서 실행합니다. 저장소는 트랜잭션을 받기만 하고 커밋하지 않습니다. 유스케이스(L3)가 트랜잭션을 열고 여러 L2 호출을 부른 뒤 커밋합니다. 읽기는 `OrderQueryService` 가 `sqlx::query_as!` 로 조회 결과를 DTO 에 바로 담으며 도메인 엔티티를 거치지 않아도 됩니다.

**Tauri 명령의 오류.** `#[tauri::command]` 의 오류는 화면으로 직렬화되어 넘어갑니다. `Result<_, String>` 으로 뭉개지 말고, `thiserror` 로 만든 오류 타입에 `serde::Serialize` 를 구현해 화면이 오류 종류를 구별할 수 있게 합니다.

**이름과 오류, 도구.** 이름은 [Rust API Guidelines](https://rust-lang.github.io/api-guidelines/naming.html)를 따릅니다(`as_`·`to_`·`into_`, `get_` 없는 getter, `new`·`try_new`, `Ext` 접미). 단순한 부재는 `Option`, 호출자가 사정을 알아야 하면 `Result`, 버그와 불변식 위반은 `panic!` 이고, 라이브러리 오류는 `thiserror`, 바이너리 오류는 `anyhow` 를 씁니다. `unwrap()` 대신 `?` 나 이유를 적은 `expect("...")` 를 씁니다. 포맷은 [rustfmt](https://rust-lang.github.io/rustfmt/) 기본값, `cargo clippy` 경고 0 이 CI 문턱이며, 모든 `unsafe` 블록에는 `// SAFETY:` 로 이유를 적습니다. 워크스페이스 공통 린트는 `[workspace.lints]` 에 한 번 적고, 지원하는 최소 Rust 버전은 `rust-version` 으로 밝힙니다.

**검사 결과를 기록하기.** 단일 크레이트에 설치한 레이어 검사를 `"$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family layers -- python3 tools/strata/check_rust_layers.py .` 처럼 감싸면 실행마다 결과가 vault 에 남습니다. 워크스페이스에서는 이 검사가 필요 없고, 크레이트마다의 `Cargo.toml` 이 방향을 지킵니다. 자세한 것은 [기존 검사기 감싸기](../../guides/wrap-an-existing-checker.md)에 있습니다. 이 문서의 키트 명령은 `"$STRATA_PYTHON" "$STRATA_KIT/…"` 로 적었습니다. 두 값은 Claude Code 세션이면 플러그인이 설정하고, 세션 밖에서는 `sh <plugin>/hooks/run.sh where` 가 보여 줍니다([설치](../../getting-started/01-install.md)).

**마커.** 문서 주석에 남깁니다. 파일의 레이어는 `/// @strata:layer L2`, 서비스 이름까지 적을 때는 `/// @strata:port L2-OrderQueryService` 입니다. 마커가 무엇인지는 [레이어와 이름](../../concepts/layers-and-naming.md)에서 설명합니다.
