---
title: Python の規約（提案）
status: ready   # draft | ready — ready のページだけが公開されます
translated_from: c0b66643071f
---

# Python の規約（提案）

## 概要

Python のプロジェクトに strata-kit のレイヤーの原則を当てはめてみたい人のためのページです。**キットにはまだ Python のプロファイルがありません。** ウィザードが Python のプロジェクトを見分ける検出ルールも、レイヤー検査器のテンプレートも、レイヤールールファイルの Python 向けの対応も、マーカーの形式もありません。このページは、ほかの言語のプロファイルと同じ原則を Python に移した最初の提案です。キットに入るには、プロファイルの文書、検査器のテンプレート、そしてそれを採用する決定が必要です。それまで Python のプロジェクトは、共通の指針だけを使う `core.generic` プロファイルで始めます。

役割の分け方はほかの言語と同じです。データアクセスレイヤー (L2) は単純なデータ制御だけを行い、トランザクションを自分では開きません。ユースケース組み立てレイヤー (L3) が複数の呼び出しをまとめ、計算し、レスポンスの形に整え、一度に保存するまとまりのトランザクションを開きます。

提案の要点は三つです。ドメイン一つをパッケージ一つにし、レイヤーはその中の**モジュール**で表します。ほかのドメインに対するポートは、使う側のパッケージが `typing.Protocol` で小さく定義します。Python には実行中に import を防ぐ仕組みがないので、レイヤーの方向は **import-linter の契約**で CI で守ります。

## 表

提案する配置では、レイヤーは次のように表れます（`src/shop/orders/` がドメイン一つ）。

| レイヤー | Python では | 名前の例 |
|---|---|---|
| 依存なし部品レイヤー (L1) | フレームワークを import しないモジュールの関数と値 | `money.convert()`、`orders/models.py` の frozen dataclass |
| ポート | `orders/ports.py` の `typing.Protocol` | `PaymentAuthorizer` |
| 共通基盤レイヤー (LM1) | `platform/db.py` — エンジン、セッションファクトリ、トランザクションポート | `session_scope()` |
| データアクセスレイヤー (L2) 下段 | `orders/repository.py` | `SqlOrderRepository` |
| データアクセスレイヤー (L2) 上段 | `orders/commands.py`, `orders/queries.py` | `create_order()`, `list_orders()` |
| ユースケース組み立てレイヤー (L3) | `orders/use_cases.py` | `place_order()` |
| リクエスト入口レイヤー (Route) | `orders/api.py` | `router = APIRouter(prefix="/orders")` |

境界ごとに守るツールは次のとおりです。

| 何を | ツール |
|---|---|
| ドメイン内のレイヤーの方向 | import-linter の `layers` 契約 |
| ドメインパッケージ同士の直接の import | import-linter の `independence` 契約 |
| L1 のフレームワークの import | import-linter の `forbidden` 契約 |
| コマンドサービスとクエリサービス同士の参照 | 同じ `layers` 契約で二つのモジュールを一行に `"commands \| queries"` と書き、互いに import できないようにする |
| フォーマット、リント、型、テスト | `ruff format --check`, `ruff check`、`mypy` または `pyright`、`pytest` |

## 補足

**土台。** [PEP 8](https://peps.python.org/pep-0008/) と [PEP 257](https://peps.python.org/pep-0257/)（docstring）に従います。推奨ツールは `uv`（依存関係と仮想環境）、[`ruff`](https://docs.astral.sh/ruff/)（フォーマットとリント）、`mypy` または `pyright`（型）、`pytest` です。テストがインストールされたパッケージを試験するように、[`src/` レイアウト](https://packaging.python.org/en/latest/discussions/src-layout-vs-flat-layout/)を勧めます。これらは推奨であって必須ではありません。キットのエンジンも、フラットなレイアウトと標準の `unittest` を使っています。サービスのバックエンドの例のスタックは FastAPI · SQLAlchemy 2.0 · Pydantic v2 ですが、ほかのフレームワークでもレイヤーの対応は同じです。

**命名。** モジュール・関数・変数は `snake_case`、クラスは `CapWords`、定数は `UPPER_SNAKE_CASE` です。ポートに `I` や `Abstract` の接頭辞を付けず、役割の名前のままにします。状態が要らなければクラスを作らず、モジュールの関数にします。モジュール名は目的がわかるように付けます（`money.py`, `pagination.py`）。`helpers.py`・`common.py` のように何でも入れられる名前は避け、寄せ集める場所がどうしても必要なら、キット共通の命名ルールどおり `util` を使います。

**ポートは Protocol。** Python は構造的型付けなので、実装がポートを継承する必要はありません。使う側のパッケージが必要なメソッドだけを `Protocol` で定義するのは、Go の「使う側で小さく定義するインターフェース」と同じ原則です。

**エラーとトランザクション。** ドメインごとに基底の例外を置き、具体的な例外をその下に置きます。包むときは `raise PlaceOrderError(...) from err` で原因をつなぎ、広い `except Exception` で握りつぶしません。トランザクションはユースケース（L3）が `with session.begin():` で開き、L2 のコマンド関数とストアはセッションを受け取るだけでコミットしません。ORM のモデルは L2 の外へ出さず、dataclass や Pydantic のモデルに変えます。

**import-linter の契約の例。** `pyproject.toml` に次のように書き、CI で `lint-imports` を実行します。契約の文法は [import-linter のドキュメント](https://import-linter.readthedocs.io/en/stable/contract_types.html)にあります。

```toml
[tool.importlinter]
root_package = "shop"
include_external_packages = true   # fastapi のような外部パッケージを禁止するには必要

[[tool.importlinter.contracts]]
name = "ドメイン内のレイヤーの方向"
type = "layers"
containers = ["shop.orders", "shop.payments"]
# 一行の "a | b" は同じ高さの兄弟 — 互いに import できない。括弧はなくてもよいレイヤー。
layers = ["api", "use_cases", "commands | queries", "repository", "(ports)", "models"]

[[tool.importlinter.contracts]]
name = "ドメイン同士の直接 import 禁止"
type = "independence"
modules = ["shop.orders", "shop.payments"]

[[tool.importlinter.contracts]]
name = "L1 はフレームワークを知らない"
type = "forbidden"
source_modules = ["shop.money", "shop.orders.models"]
forbidden_modules = ["fastapi", "sqlalchemy"]
```

**検査結果を記録する。** プロファイルがなくても、検査器を包むことはできます: `"$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family layers -- lint-imports`。詳しくは[既存の検査器を包む](../../guides/wrap-an-existing-checker.md)にあります。このページのキットコマンドは `"$STRATA_PYTHON" "$STRATA_KIT/…"` と書いています。二つの値は Claude Code のセッションならプラグインが設定し、セッションの外では `sh <plugin>/hooks/run.sh where` が示します（[インストール](../../getting-started/01-install.md)）。

**マーカー（提案）。** キットのマーカーのルールには、Python の形式がまだありません。ほかの言語のドキュメントコメントの形式に合わせ、docstring の最後の行に `@strata:layer L2` を、サービス名まで書くときは `@strata:port L2-OrderQueryService` を置く形を提案します。マーカーが何かは[レイヤーと命名](../../concepts/layers-and-naming.md)で説明しています。
