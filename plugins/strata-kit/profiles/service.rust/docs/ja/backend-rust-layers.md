# バックエンド Rust — 概念モデルの投影

> 正本: strata-kit `profiles/service.rust/docs/ja/backend-rust-layers.md` (2026-10-29, DEC-2026-10-29-06 — 配置の土台は 2026-12-11 にモジュールパスへ変わった, DEC-2026-12-11-09)
> 概念モデル: `core/docs/ja/architecture/backend-cqrs.md` · コードスタイル・マーカー: `profiles/service.rust/docs/ja/backend-rust.md` (Google Rust Style Guide が土台, DEC-2026-10-22-01)

## 要約

- レイヤーは**モジュールパス**(`kit`・`domain`・`infra`・`app`・`api`)として現れる。これはどのプロジェクトでも成り立つ: 単一クレートではクレートの最上位モジュールであり(`src/kit`・`src/domain`・`src/infra`・`src/app`・`src/api`)、Cargo ワークスペースでは同じ名前のクレートである。
- ワークスペースは、その上に載せるより強い器である。`Cargo.toml` に依存を宣言しなければ import 自体がコンパイルエラーになるので、レイヤーの方向を**コンパイル時に**コンパイラが守る。単一クレートは単一クレートのままにする — ワークスペースに変えることが課題であるときだけ変える。
- 基準スタック: `axum`(HTTP)・`tokio`(ランタイム)・`sqlx`(コンパイル時に検証される SQL)・`serde`・`thiserror`(ライブラリのエラー)/`anyhow`(バイナリのエラー)・`tracing`。
- モジュール(ワークスペースではクレート)の名前は Rust 陣営で一般的な語彙(domain・app・infra・api)を使い、それぞれが概念レイヤーのどこに当たるかは下の表が定める。マーカー(`@strata:layer`)は概念レイヤー名を使う。
- トレイトは置き換えが必要な境界(リポジトリポート・外部システム)にだけ置く。コードをまとめるために作らない(backend-rust.md)。

## 配置

単一クレートでは、五つのレイヤーは `src/` の下のモジュールである。ワークスペースでは、同じ五つが `crates/` の下のクレートであり(`[workspace] members = ["crates/*"]`)、下の「依存」が各クレートの `Cargo.toml` に書かれる。

```
src/
  main.rs (または lib.rs)   五つのモジュールを必要になり次第宣言する。infra の実装を作って app に渡す組み立て
  kit/          L1      純粋関数・エラーコード・ページ型。依存: なし(serde 程度)
  domain/       L1(ドメイン)・ポート  エンティティ・値オブジェクト・不変条件の検査・純粋な計算、リポジトリトレイト(ポート)。依存: kit
  infra/        LM1・L2 下段  sqlx PgPool・トランザクション、ポートの実装(Repository・クエリ)。依存: kit, domain
  app/          L2 上段・LM2・L3  CommandService・QueryService・Coordinator・UseCase。依存: kit, domain (infra を知らない)
  api/          Route   axum Router・ハンドラー・抽出器・レスポンス変換。依存: app, infra, kit
```

| 概念レイヤー | モジュール(ワークスペースでは同じ名前のクレート) | 名前の例 |
|---|---|---|
| L1 | `kit`、`domain::<ドメイン>` の型・自由関数 | `PageRequest`, `fn convert_unit(...)` |
| LM1 | `infra::db` | `PgPool` の設定, `with_tx` |
| L2 下段 | `infra::<ドメイン>` — ポートの実装 | `PgOrderRepository`, `order_queries.rs` |
| L2 上段 | `app::<ドメイン>::{command, query}` | `OrderCommandService`, `OrderQueryService` |
| LM2 | `app::<関心事>::coordinator` | `PaymentCoordinator` |
| L3 | `app::<ドメイン>::usecase` | `OrderCommandUseCase` |
| Route | `api::<ドメイン>`, `main` | `async fn create_order(State(app): State<AppState>, Json(body): Json<CreateOrder>)` |

- 要点は、`app` が `infra` に依存しないことである。`app` は `domain` のポートトレイトだけを見て、実装は組み立て地点の一か所(`main`、ライブラリならクレートのエントリ関数)が作って注入する。ワークスペースでは、この方向を `Cargo.toml` が強制する。単一クレートではコンパイラはこの方向を守れず、`cargo test` が実行するレイヤー検査(下の強制表)が守る。`src/app` の下に `use crate::infra` を書かず、`src/domain` と `src/kit` の下に `use crate::app`・`use crate::infra` を書かない。
- 次のレイヤーが必要とするものだけを公開し、残りの境界は**可視性**で表す。ワークスペースでは、他のクレートに公開するものだけ `pub`、クレート内だけで使うものは `pub(crate)`、モジュール内のものは非公開である。たとえば `app` のエンティティ単位の書き込みヘルパーは `pub(crate)` にして、`api` が直接呼べないようにする。単一クレートでは、クレート自身のインターフェースだけが `pub` で、レイヤーが次のレイヤーに見せるものは `pub(crate)`、自分のモジュールだけが使うものは非公開か `pub(super)` である — Repository 構造体は `infra::<ドメイン>` の中に非公開で置き、ポートを通して触れる。
- エンティティは `domain::<ドメイン>` の型であり、エンティティ自身の名前を持つ(`Item` — `Entity`・`Model` の接尾辞なし)。`app` はエンティティを扱い、自分を呼ぶ側へ渡すことができ、エンティティは入口(Route)の手前で止まる。列を移すだけの行構造体は `infra::<ドメイン>` の中に非公開で置く。
- **すでにあるコード。** ストレージを読み書きするものと、それを呼んで 1 つの仕事をやり遂げるものが、すでに自分のモジュールやクレートに収まっているなら、その配置に従い、敷き直さない。エントリファイル・受け取った契約の型・設定・テスト用の道具しかないか、すべてのファイルが `src/` に平らに置かれているなら、配置はないものとし、上のモジュールのとおりに置く。どちらであるかは最初の修正の前に `.strata/layer-map.yaml` に書く。
- L2 は**エンティティごとに一揃い**である: テーブルごとに自分のポートと `infra` の Repository、自分の `<Entity>CommandService` と `<Entity>QueryService` を持つ。
- 同一段の参照禁止(サービス ↔ サービス、ユースケース同士)は `app` 内のモジュール境界なので、コンパイラは防げない。単一クレートのレイヤー検査は、別のドメインのユースケースを参照するユースケースを報告し、一つのモジュールの二つのサービスが互いを使うことは見ない。それは可視性とレビューで守る。2 つのユースケースが共に使うものは、互いを呼ばずに `app::<関心事>::coordinator` の組み合わせへ下ろす。

## ポートとコマンド・クエリ

```rust
// src/domain/order/port.rs (ワークスペースでは crates/domain/src/order/port.rs) — ポート(利用側が所有)
pub trait OrderStore: Send + Sync {
    // 公開トレイトの async fn は async_fn_in_trait の警告(-D warnings ではエラー)を出すので、Send を書いた形で書く
    fn insert(&self, tx: &mut Tx, new: NewOrder) -> impl Future<Output = Result<OrderId, StoreError>> + Send;
}

// src/app/order/usecase.rs — L3
pub struct OrderCommandUseCase<S: OrderStore, P: PaymentAuthorizer> {
    cmd: OrderCommandService<S>,
    payments: P,
}
```

- 書き込み: `OrderCommandService` はトランザクションを自分では開かず、渡されたトランザクション(`domain` の抽象、または `infra` が渡すハンドル)の中で実行する。ストアはトランザクションを受け取るだけでコミットしない。トランザクションはユースケース(L3)が開いてコミットする(DEC-2026-12-09-11)。
- 読み取り: `OrderQueryService` は `sqlx::query_as!` で結合結果を DTO にそのまま入れる。読み取りモデルはドメインエンティティを経由しなくてよい。
- ポートは上の例のように、`-> impl Future<Output = …> + Send` を返す形(Rust 1.75+)とジェネリクスで書くのが基本である。ネイティブ `async fn` のトレイトは `dyn` として使えないので、実行時に実装を差し替える必要があって `Arc<dyn Trait>` が要る場合は `async-trait` クレートを使う。

## クレート一つのツールと Tauri のシェル

コマンド・クエリの形ではない小さなツールと Tauri のシェルは、クレート一つの中でエントリポイント・コア・アダプターの役割をモジュールと可視性で分ける(DEC-2026-12-09-12)。保存される状態を持つサービスは、クレートが一つでも上の五つのモジュールで置く。

| モジュール | 役割 |
|---|---|
| `main.rs`・`lib.rs` の組み立て部 | 設定、アダプターの生成、Tauri の `Builder` への状態とコマンドの登録 |
| `commands`(Tauri)または `cli` | リクエスト入口レイヤー — `#[tauri::command]` 関数は入力の検証とレスポンスの変換だけを行い、コアを呼ぶ |
| コアモジュール | 仕事そのもの。外部の機能はトレイト(ポート)として定義する |
| アダプターモジュール | ファイル・ネットワーク・プロセス・ストア。`pub(crate)` で隠す |

- Tauri コマンドのエラーは画面へシリアライズされる。`Result<_, String>` の代わりに `thiserror` のエラー型に `serde::Serialize` を実装し、画面がエラーの種類を区別できるようにする。
- クレート一つの中では、コンパイラはモジュール間の方向を防げない。アダプターは `pub(crate)` にし、コアがアダプターを直接呼んでいないかはレビューで確認する。

## 強制

| 対象 | ツール |
|---|---|
| レイヤーの方向(`app` → `infra` 禁止など) | ワークスペース: 各クレートの `Cargo.toml` の依存宣言 — コンパイル時。import をコンパイルさせるために依存を足さず、コードを移す |
| 単一クレートのレイヤーモジュール間の方向、別のドメインのユースケースを参照するユースケース | コンパイラは守れない — `cargo test` が実行するレイヤー検査が守る。`python3 $STRATA_KIT/tools/install_checks.py . --apply` が `tools/strata/check_rust_layers.py` と `tests/strata_layers.rs` をインストールする。表が許していない `crate::<レイヤー>` パスは違反であり、コードを移す。`super::` で書いたパス、再エクスポート、マクロが作るパス、一つのモジュールの二つのサービスが互いを使うことは見ない — 可視性とレビュー。ワークスペースではこの検査は不要 |
| クレート・モジュール外への露出 | `pub(crate)`・`pub(super)`・非公開モジュール |
| フォーマット・リント | `cargo fmt --check`, `cargo clippy --no-deps -- -D warnings` |
| テスト | `cargo test`、`sqlx` のオフラインメタデータ(`cargo sqlx prepare`)で CI でもクエリを検証 |

## マーカー

ドキュメントコメントに概念レイヤー名で書く(`backend-rust.md` §Strata マーカー):

```rust
/// @strata:port L2-OrderQueryService
pub struct OrderQueryService { … }
```
