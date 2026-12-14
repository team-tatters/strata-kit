# バックエンド Go — 概念モデルの投影

> 正本: strata-kit `profiles/backend.go-service/docs/ja/backend-go.md` (2026-10-29, DEC-2026-10-29-06 — 配置は 2026-12-11 にレイヤーパッケージへ変わった, DEC-2026-12-11-09)
> 概念モデル: `core/docs/ja/architecture/backend-cqrs.md` — レイヤーの意味・依存方向・同一段の参照禁止はそちらが正本である。この文書は、Go でそれをどう表すかだけを定める。

## 要約

- Go のカプセル化の単位は**パッケージ**である。そのため、レイヤーは `internal/` の下の**パッケージパス**として現れる: レイヤーごとにディレクトリが 1 つあり(`kit`・`platform`・`dataservice`・`coordinate`・`usecase`・`handler`)、関心事(ドメインまたはその一部)1 つがその中のパッケージ 1 つである。レイヤーがパッケージなので、方向はレビューではなくコンパイラと import 検査が守る。
- ドメインごとに機能パッケージを 1 つ置き、レイヤーをその中の**役割ファイル**(`store.go`・`command.go`・`query.go`・`usecase.go`・`http.go`)として表す配置は既定ではない。すでにその配置で保存とユースケースを収めているプロジェクトがそのまま維持する配置としてだけ残る(下の配置の節の「すでにあるコード」)。
- 基準スタック: 標準 `net/http`(Go 1.22 のパターンルーティング)・`pgx`・`sqlc`(SQL から型付きクエリ関数を生成)・`log/slog`。フレームワーク(gin・echo)は任意で、投影は同じである。
- インターフェースは**使う側で**小さく定義する("accept interfaces, return structs")。これはヘキサゴナルのポート所有の原則と同じである。構造体ごとに先回りしてインターフェースを作ることはしない。
- 境界はコンパイラ(循環 import 禁止)・`internal/` ディレクトリ・小文字の識別子・`depguard`(golangci-lint)が守る。

## 配置

```
cmd/api/main.go                 Route の組み立て — サーバー起動、依存の接続(手書きの DI)。実装を選ぶ唯一の場所
internal/
  kit/                          L1 — 純粋関数・エラーコード・値型・関心事同士が見せ合う小さな型 (フレームワークの import なし)
  platform/                     LM1 — db プール・トランザクションヘルパー(WithTx)・設定・ログ設定 (pgxpool, slog)
  dataservice/
    order/                      L2 — 関心事 1 つのテーブルを所有するパッケージ: 小文字の store, CommandService, QueryService, エンティティ型
      models.go                 エンティティではない型 — 読み取りモデル、サービスが上へ渡す状態・結果の型
      internal/db/              sqlc の生成物
    ledger/ …
  coordinate/
    payment/                    LM2 — ユースケース同士が共有する組み合わせ (2 つ目のユースケースが必要とするときだけ)
  usecase/
    order/                      L3 — ユースケース: データサービスをまとめ、計算し、結果を形作り、トランザクションを開く
  handler/                      Route — ハンドラー: 検証・レスポンス変換・エラーのマッピング、usecase だけを import
```

| 概念レイヤー | Go では | 名前 | 参照できるもの |
|---|---|---|---|
| L1 | `internal/kit`、外部の技術(トークン署名・メール・オブジェクトストレージ)ごとにそれをラップしたパッケージ 1 つ | `PageRequest`, `func Convert(...)` | このモジュールのどれも参照しない |
| LM1 | `internal/platform` | `NewPool`, `WithTx` | L1 |
| L2 下段 | `internal/dataservice/<関心事>` の store — sqlc `Queries` のラッパー | `type store struct{ q *db.Queries }` (小文字: パッケージ外から隠す) | L1, LM1 — 他の `dataservice` パッケージは不可 |
| L2 上段 | 同じパッケージのサービス型 | `order.CommandService`, `order.QueryService` (1 つのパッケージにテーブルが複数あるなら `ItemCommandService`・`ItemQueryService`) | 上と同じ |
| LM2 | `internal/coordinate/<関心事>` | `PaymentCoordinator` | L2 以下 — 他の `coordinate` パッケージは不可 |
| L3 | `internal/usecase/<関心事>` | `type CommandCompositeService struct` | LM2, L2, L1 — 他の `usecase` パッケージは不可 |
| Route | `internal/handler`, `cmd/<app>` | `func (h *Handler) CreateOrder(w, r)` | L3 |

- データサービスのパッケージは、テーブルではなく**関心事**の名前を持つ(`dataservice/order`, `dataservice/ledger`)。1 つの関心事を支えるテーブルは 1 つのパッケージにまとめて置けるが、テーブルごとに**所有者はちょうど 1 つ**で、他のパッケージはそのテーブルを読みも書きもしない。スキーマは、コードでどうまとめるかにかかわらず**テーブルごとにファイル 1 つ**(`<table>.sql` または `<table>.hcl`)とし、ファイルごとに所有者であるデータサービスを書く。
- store は**小文字の型**なので、他のパッケージからは使えない。ユースケースが store に触れるコードはコンパイルされない。sqlc の生成コードは常に大文字で公開されるので、`internal/dataservice/<関心事>/internal/db` に置いて Go の `internal` ルールで隠す。
- 保存された行 1 つの形を表す型は、エンティティ自身の名前を持つ(`Order` — `Row`・`Entity`・`Model` の接尾辞なし)。仕様がそのテーブルの行の型をすでに与えているなら、その型がエンティティである。エンティティはサービスを呼ぶレイヤーまで上がることができ、入口(Route)の手前で止まる。
- 同じパッケージ内の 2 つのサービスが互いを使うことは、コンパイラにも import 検査にも見えない。**同一段の参照禁止はレビューとパッケージのテスト**で守る: L2 上段の型同士をフィールドとして持たない、`store` はサービス型を知らない。
- 名前の重複(stutter)を避ける: `order.OrderService` ではなく `order.CommandService`。レイヤーはパスにあるので、パッケージ名で繰り返さない(`dataservice/orderdata` ではなく `dataservice/order`)。`util`・`common`・`helper`・`manager` パッケージは作らない。
- **すでにあるコード。** 配置があるかどうかは、ファイルがあるかではなく、コードがすでに何を収めているかで分ける。ストレージを読み書きするものと、それを呼んで 1 つの仕事をやり遂げるものが、すでに自分のパッケージや役割ファイルに収まっているなら、その配置がある。その場合はその配置とプロジェクト自身の import ルールに従い、既存のパッケージを敷き直したり、データサービスをテーブルごとに分割したりしない(それが課題であるときだけ行う)。エントリファイル・受け取った契約の型・設定・テスト用の道具しかないか、すべてが 1 つのパッケージに平らに置かれているなら、配置はないものとし、上の表のとおりに置く。どちらであるかは最初の修正の前に `.strata/layer-map.yaml` に書き、後のセッションはそのファイルを読む。テーブルごとに所有者 1 つ、横向きの import の禁止、下のコンストラクタ関数のルールは、どちらの場合も最初の修正から守る。

## 依存とインターフェース

```go
// internal/usecase/order/place.go — L3
type CommandCompositeService struct {
    pool     *pgxpool.Pool
    orders   *orderdata.CommandService          // internal/dataservice/order
    payments *paymentcoord.PaymentCoordinator   // internal/coordinate/payment — 他のユースケースも使う組み合わせ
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

- `dataservice` パッケージ同士、`coordinate` パッケージ同士、`usecase` パッケージ同士は互いを import しない(L3 ↔ L3 禁止)。Go は循環 import を禁止しているので、これらのルールと合わせて依存は下にだけ向かう。ユースケースは他の関心事に下向きにだけ触れる: その関心事のデータサービスを呼ぶか、2 つのユースケースが共に呼ぶ組み合わせ(`<Concern>Coordinator`)を経由する。この禁止を回避するために、あるユースケースを別のユースケースへインターフェースとして渡すことはしない — 共有する部分を組み合わせへ下ろす。
- 組み合わせは状態を持たず、トランザクションを開かない。自分を呼んだ側が開いたトランザクションの中で実行される。
- 構造体ごとに先回りしてインターフェースを作らない。インターフェースは、置き換え(テストダブル・別実装)が必要な境界にだけ置く。
- `cmd/<app>/main.go` がすべてを作り、実装を渡す。他の場所では実装を選ばない。
- 型は、自分のパッケージの外では構造体リテラルではなくコンストラクタ関数(`New<Type>(...)`)で作る。他の場所ですでに作って使われている型に依存を足すときは、既存の組み立てが直さなくても動かなければならない: コンストラクタ関数が既定値を与えるか、型がすでに持っているものから得る。足したフィールドは、埋められていないときにパニックしてはならない(フィールドが欠けた構造体リテラルは Go ではコンパイルが通り、実行時になって初めて失敗する)。

## コマンドとクエリ

- 書き込み: `CommandService` のメソッドはトランザクションを自分では開かず、渡されたトランザクションの中で実行される(自分のパッケージの sqlc `Queries` をそのトランザクションに結び付けて使う)。ユースケース(L3)が `platform.WithTx` でまとまりを開き、下へ渡す(DEC-2026-12-09-11)。
- 読み取り: `QueryService` は sqlc が生成した照会関数(結合を含む)の結果をそのまま返してよい。エンティティ型を経由しなくてよく、そのような読み取りモデルは `models.go` に置く。
- 入口: ハンドラーが受け取り、返すものは、その目的のために定義した型であり、エンティティではない。そこでだけ使う型には、入ってくるものと出ていくものを区別する接尾辞(`Req`・`Res`、または `Params`・`Result`)を付ける。

## 強制

| 対象 | ツール |
|---|---|
| レイヤーの方向、`dataservice`・`coordinate`・`usecase` それぞれのパッケージ同士の import 禁止、`handler` は `usecase` だけを import、`kit` はこのモジュールの何も import しない | `golangci-lint` の `depguard` ルール(パッケージパス基準)。一度インストールする: `python3 $STRATA_KIT/tools/install_checks.py . --set MODULE=<モジュールパス> --apply`。`go-arch-lint` を使うプロジェクトは同じルールをそちらに書く |
| 役割ファイルの配置を維持するプロジェクトの import ルール | 同じインストールコマンドに `--choice depguard-rolefiles` |
| パッケージ外への露出の遮断 | 小文字の識別子、`internal/` — 検査が別に見る必要はない |
| 循環依存 | コンパイラ |
| 同じパッケージ内の 2 つのサービスの参照 | ツールなし — レビューとパッケージのテスト |
| フォーマット・静的検査 | `gofmt`, `go vet`, `staticcheck` |
| テスト | `go test ./...` (store は testcontainers の実際の PG で) |

検査が import を止めたら、検査ではなく設計を変える。テンプレートと確認の記録は `profiles/backend.go-service/enforcement/README.md` にある。

## マーカー

Go では godoc コメントに `@` なしで置く(`core/rules/naming-convention.yaml` markers.language_format.go、`core/docs/ja/conventions/strata-markers.md`):

```go
// strata:port L2-QueryService
type QueryService struct{ … }
```
