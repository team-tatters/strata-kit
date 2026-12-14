---
title: Python 约定（提案）
status: ready   # draft | ready — 只有 ready 页面会公开
translated_from: c0b66643071f
---

# Python 约定（提案）

## 摘要

这是为想在 Python 项目中套用 strata-kit 分层原则的人准备的页面。**工具包目前还没有 Python 配置文件（profile）。** 既没有让向导识别 Python 项目的检测规则，也没有层检查器模板、层规则文件中的 Python 对应项和标记格式。本页是把其他语言配置文件的同一套原则移植到 Python 的第一份提案。要进入工具包，需要配置文件文档、检查器模板，以及采纳它们的决策。在那之前，Python 项目先用只含通用指引的 `core.generic` 配置文件起步。

职责划分与其他语言相同。数据访问层（L2）只做简单的数据控制，不自己开启事务。用例组合层（L3）把多个调用组合起来、做计算、整理成响应形状，并为需要一次保存的那一组开启事务。

提案的要点有三。一个领域对应一个包，层通过包内的**模块**体现。对其他领域的端口由使用方的包用 `typing.Protocol` 小而精地定义。Python 没有在运行时阻止 import 的机制，所以层的方向用 **import-linter 契约**在 CI 中守住。

## 表

在提议的布局中，各层体现如下（`src/shop/orders/` 是一个领域）。

| 层 | 在 Python 中 | 命名示例 |
|---|---|---|
| 无依赖组件层 (L1) | 不 import 框架的模块函数和值 | `money.convert()`，`orders/models.py` 中的 frozen dataclass |
| 端口 | `orders/ports.py` 中的 `typing.Protocol` | `PaymentAuthorizer` |
| 共享基础层 (LM1) | `platform/db.py`——引擎、会话工厂、事务端口 | `session_scope()` |
| 数据访问层 (L2) 下段 | `orders/repository.py` | `SqlOrderRepository` |
| 数据访问层 (L2) 上段 | `orders/commands.py`, `orders/queries.py` | `create_order()`, `list_orders()` |
| 用例组合层 (L3) | `orders/use_cases.py` | `place_order()` |
| 请求入口层 (Route) | `orders/api.py` | `router = APIRouter(prefix="/orders")` |

各条边界由以下工具守住。

| 什么 | 工具 |
|---|---|
| 领域内的层方向 | import-linter `layers` 契约 |
| 领域包之间的直接 import | import-linter `independence` 契约 |
| L1 import 框架 | import-linter `forbidden` 契约 |
| 命令服务与查询服务之间的引用 | 在同一个 `layers` 契约中把两个模块写在同一行 `"commands \| queries"`，使它们不能互相 import |
| 格式、lint、类型、测试 | `ruff format --check`、`ruff check`、`mypy` 或 `pyright`、`pytest` |

## 补充

**基础。** 遵循 [PEP 8](https://peps.python.org/pep-0008/) 和 [PEP 257](https://peps.python.org/pep-0257/)（docstring）。推荐工具是 `uv`（依赖与虚拟环境）、[`ruff`](https://docs.astral.sh/ruff/)（格式与 lint）、`mypy` 或 `pyright`（类型）、`pytest`。推荐采用 [`src/` 布局](https://packaging.python.org/en/latest/discussions/src-layout-vs-flat-layout/)，让测试针对已安装的包进行。这些是推荐而不是必需。工具包自己的引擎也用扁平布局和标准 `unittest`。服务后端的示例技术栈是 FastAPI · SQLAlchemy 2.0 · Pydantic v2，但换成其他框架，层的对应关系也一样。

**命名。** 模块·函数·变量用 `snake_case`，类用 `CapWords`，常量用 `UPPER_SNAKE_CASE`。端口不加 `I` 或 `Abstract` 前缀，直接用角色名。不需要状态就不建类，写成模块函数。模块名要能体现目的（`money.py`、`pagination.py`）。避免 `helpers.py`·`common.py` 这类什么都能装的名字；确实需要一个汇集的地方时，按工具包通用的命名规则用 `util`。

**端口用 Protocol。** Python 是结构化类型，实现不必继承端口。由使用方的包只把需要的方法定义成 `Protocol`，这与 Go 的“在使用方小而精地定义接口”是同一原则。

**错误与事务。** 每个领域设一个基础异常，具体异常放在它下面。包装时用 `raise PlaceOrderError(...) from err` 连接原因，不要用宽泛的 `except Exception` 吞掉异常。事务由用例（L3）用 `with session.begin():` 开启，L2 的命令函数和存储只接收会话、不提交。ORM 模型不传出 L2，转换为 dataclass 或 Pydantic 模型。

**import-linter 契约示例。** 在 `pyproject.toml` 中写入如下内容，并在 CI 中运行 `lint-imports`。契约语法见 [import-linter 文档](https://import-linter.readthedocs.io/en/stable/contract_types.html)。

```toml
[tool.importlinter]
root_package = "shop"
include_external_packages = true   # 要禁止 fastapi 这类外部包时需要

[[tool.importlinter.contracts]]
name = "领域内的层方向"
type = "layers"
containers = ["shop.orders", "shop.payments"]
# 同一行的 "a | b" 是同一高度的兄弟——不能互相 import。带括号的是可以没有的层。
layers = ["api", "use_cases", "commands | queries", "repository", "(ports)", "models"]

[[tool.importlinter.contracts]]
name = "禁止领域之间直接 import"
type = "independence"
modules = ["shop.orders", "shop.payments"]

[[tool.importlinter.contracts]]
name = "L1 不知道框架"
type = "forbidden"
source_modules = ["shop.money", "shop.orders.models"]
forbidden_modules = ["fastapi", "sqlalchemy"]
```

**记录检查结果。** 即使没有配置文件，也可以包装检查器：`"$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family layers -- lint-imports`。详见[包装已有检查器](../../guides/wrap-an-existing-checker.md)。本页的工具包命令写作 `"$STRATA_PYTHON" "$STRATA_KIT/…"`。在 Claude Code 会话中，这两个值由插件设置；在会话之外，`sh <plugin>/hooks/run.sh where` 会显示它们（[安装](../../getting-started/01-install.md)）。

**标记（提案）。** 工具包的标记规则中还没有 Python 格式。参照其他语言的文档注释格式，提议在 docstring 最后一行放 `@strata:layer L2`，连服务名一起写时放 `@strata:port L2-OrderQueryService`。标记是什么，见[层与命名](../../concepts/layers-and-naming.md)。
