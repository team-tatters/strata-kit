---
title: Python 컨벤션 (제안)
status: ready   # draft | ready — ready 만 공개된다
---

# Python 컨벤션 (제안)

## 요약

Python 프로젝트에 strata-kit 의 레이어 원칙을 적용해 보려는 사람을 위한 페이지입니다. **키트에는 아직 Python 프로필이 없습니다.** 마법사가 Python 프로젝트를 알아보는 감지 규칙도, 레이어 검사기 템플릿도, 레이어 규칙 파일의 Python 대응도, 마커 형식도 없습니다. 이 페이지는 다른 언어 프로필과 같은 원칙을 Python 에 옮긴 첫 제안입니다. 키트에 들어가려면 프로필 문서, 검사기 템플릿, 그리고 그것을 채택하는 결정이 필요합니다. 그때까지 Python 프로젝트는 공통 지침만 쓰는 `core.generic` 프로필로 시작합니다.

역할 나눔은 다른 언어와 같습니다. 데이터 접근 레이어(L2)는 단순한 데이터 제어만 하고 트랜잭션을 직접 열지 않습니다. 유스케이스 조합 레이어(L3)가 여러 호출을 묶고, 계산하고, 응답 모양으로 정리하며, 한 번에 저장할 묶음의 트랜잭션을 엽니다.

제안의 요지는 셋입니다. 도메인 하나를 패키지 하나로 두고, 레이어는 그 안의 **모듈**로 드러냅니다. 다른 도메인에 대한 포트는 쓰는 쪽 패키지가 `typing.Protocol` 로 작게 정의합니다. Python 은 실행 중에 import 를 막는 장치가 없으므로, 레이어 방향은 **import-linter 계약**으로 CI 에서 막습니다.

## 표

제안하는 배치에서 레이어는 다음과 같이 드러납니다(`src/shop/orders/` 가 도메인 하나).

| 레이어 | Python 에서 | 이름 예 |
|---|---|---|
| 의존 없는 부품 레이어 (L1) | 프레임워크를 import 하지 않는 모듈 함수와 값 | `money.convert()`, `orders/models.py` 의 frozen dataclass |
| 포트 | `orders/ports.py` 의 `typing.Protocol` | `PaymentAuthorizer` |
| 공통 기반 레이어 (LM1) | `platform/db.py` — 엔진, 세션 팩토리, 트랜잭션 포트 | `session_scope()` |
| 데이터 접근 레이어 (L2) 아래 단 | `orders/repository.py` | `SqlOrderRepository` |
| 데이터 접근 레이어 (L2) 위 단 | `orders/commands.py`, `orders/queries.py` | `create_order()`, `list_orders()` |
| 유스케이스 조합 레이어 (L3) | `orders/use_cases.py` | `place_order()` |
| 요청 진입 레이어 (Route) | `orders/api.py` | `router = APIRouter(prefix="/orders")` |

경계마다 막는 도구는 다음과 같습니다.

| 무엇 | 도구 |
|---|---|
| 도메인 안의 레이어 방향 | import-linter `layers` 계약 |
| 도메인 패키지끼리의 직접 import | import-linter `independence` 계약 |
| L1 의 프레임워크 import | import-linter `forbidden` 계약 |
| 명령 서비스와 조회 서비스끼리의 참조 | 같은 `layers` 계약에서 두 모듈을 한 줄에 `"commands \| queries"` 로 적어 서로 import 하지 못하게 함 |
| 포맷, 린트, 타입, 테스트 | `ruff format --check`, `ruff check`, `mypy` 또는 `pyright`, `pytest` |

## 보충

**바탕.** [PEP 8](https://peps.python.org/pep-0008/) 과 [PEP 257](https://peps.python.org/pep-0257/)(독스트링)을 따릅니다. 권장 도구는 `uv`(의존성과 가상 환경), [`ruff`](https://docs.astral.sh/ruff/)(포맷과 린트), `mypy` 또는 `pyright`(타입), `pytest` 입니다. 테스트가 설치된 패키지를 시험하도록 [`src/` 레이아웃](https://packaging.python.org/en/latest/discussions/src-layout-vs-flat-layout/)을 권합니다. 이것들은 권장이지 필수가 아닙니다. 키트의 엔진도 평평한 레이아웃과 표준 `unittest` 를 씁니다. 서비스 백엔드의 예시 스택은 FastAPI · SQLAlchemy 2.0 · Pydantic v2 이지만, 다른 프레임워크여도 레이어 대응은 같습니다.

**이름.** 모듈·함수·변수는 `snake_case`, 클래스는 `CapWords`, 상수는 `UPPER_SNAKE_CASE` 입니다. 포트에 `I` 나 `Abstract` 접두를 붙이지 않고 역할 이름 그대로 둡니다. 상태가 필요 없으면 클래스를 만들지 않고 모듈 함수로 둡니다. 모듈 이름은 목적이 드러나게 짓습니다(`money.py`, `pagination.py`). `helpers.py`·`common.py` 처럼 무엇이든 담을 수 있는 이름은 피하고, 모으는 자리가 꼭 필요하면 키트 공통 이름 규칙대로 `util` 을 씁니다.

**포트는 Protocol.** Python 은 구조적 타이핑이라 구현이 포트를 상속할 필요가 없습니다. 쓰는 쪽 패키지가 필요한 메서드만 `Protocol` 로 정의하는 것은 Go 의 "쓰는 쪽에서 작게 정의하는 인터페이스" 와 같은 원칙입니다.

**오류와 트랜잭션.** 도메인마다 기반 예외를 두고 구체 예외를 그 아래에 둡니다. 감쌀 때는 `raise PlaceOrderError(...) from err` 로 원인을 잇고, 넓은 `except Exception` 으로 삼키지 않습니다. 트랜잭션은 유스케이스(L3)가 `with session.begin():` 으로 열고, L2 의 명령 함수와 저장소는 세션을 받기만 하고 커밋하지 않습니다. ORM 모델은 L2 밖으로 내보내지 않고 dataclass 나 Pydantic 모델로 바꿉니다.

**import-linter 계약 예.** `pyproject.toml` 에 다음과 같이 적고 CI 에서 `lint-imports` 를 돌립니다. 계약 문법은 [import-linter 문서](https://import-linter.readthedocs.io/en/stable/contract_types.html)에 있습니다.

```toml
[tool.importlinter]
root_package = "shop"
include_external_packages = true   # fastapi 같은 바깥 패키지를 금지하려면 필요

[[tool.importlinter.contracts]]
name = "도메인 안의 레이어 방향"
type = "layers"
containers = ["shop.orders", "shop.payments"]
# 한 줄의 "a | b" 는 같은 높이의 형제 — 서로 import 하지 못한다. 괄호는 없어도 되는 레이어.
layers = ["api", "use_cases", "commands | queries", "repository", "(ports)", "models"]

[[tool.importlinter.contracts]]
name = "도메인끼리 직접 import 금지"
type = "independence"
modules = ["shop.orders", "shop.payments"]

[[tool.importlinter.contracts]]
name = "L1 은 프레임워크를 모른다"
type = "forbidden"
source_modules = ["shop.money", "shop.orders.models"]
forbidden_modules = ["fastapi", "sqlalchemy"]
```

**검사 결과를 기록하기.** 프로필은 없어도 검사기를 감싸는 것은 됩니다: `"$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family layers -- lint-imports`. 자세한 것은 [기존 검사기 감싸기](../../guides/wrap-an-existing-checker.md)에 있습니다. 이 문서의 키트 명령은 `"$STRATA_PYTHON" "$STRATA_KIT/…"` 로 적었습니다. 두 값은 Claude Code 세션이면 플러그인이 설정하고, 세션 밖에서는 `sh <plugin>/hooks/run.sh where` 가 보여 줍니다([설치](../../getting-started/01-install.md)).

**마커(제안).** 키트의 마커 규칙에는 Python 형식이 아직 없습니다. 다른 언어의 문서 주석 형식에 맞춰, 독스트링 마지막 줄에 `@strata:layer L2` 를, 서비스 이름까지 적을 때는 `@strata:port L2-OrderQueryService` 를 두는 형태를 제안합니다. 마커가 무엇인지는 [레이어와 이름](../../concepts/layers-and-naming.md)에서 설명합니다.
