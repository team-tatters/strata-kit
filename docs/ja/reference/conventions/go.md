---
title: Go サービスの規約
status: ready   # draft | ready — ready のページだけが公開されます
translated_from: 417944c3b16f
---

# Go サービスの規約

## 概要

Go でバックエンドサービスを作る人が、レイヤーをパッケージでどう表し、境界を何で守るかを引くページです。プロファイルは `backend.go-service` で、まだ draft です。文書とルール、import 検査のテンプレートはあるものの、実際のプロジェクトで実行した記録がまだないという意味です。コマンドラインツールとデーモンは別のプロファイル（`cli.go`）を使い、[Go CLI · デーモンの規約](cli-go.md)に別にまとめています。

Go のカプセル化の単位はパッケージです。そのため、レイヤーは `internal/` の下の**パッケージパス**で表します。レイヤーごとにディレクトリが 1 つあり（`kit`・`platform`・`dataservice`・`coordinate`・`usecase`・`handler`）、関心事（ドメインまたはその一部）1 つがその中のパッケージ 1 つです。レイヤーがパッケージなので、方向はコンパイラと import 検査が守ります。構造体ごとにあらかじめインターフェースを作ることはしません（[モジュールのレイアウト](https://go.dev/doc/modules/layout)）。

ドメインごとにパッケージを 1 つ置き、レイヤーをその中の**役割ファイル**（`store.go`・`command.go`・`query.go`・`usecase.go`・`http.go`）で表す配置は既定ではありません。すでにその配置で保存とユースケースを収めているプロジェクトは、その配置と自分の import ルールをそのまま維持します。配置があるかどうかは、コードがすでに収めているもので分けます。エントリファイルと設定しかないか、すべてが 1 つのパッケージに平らに置かれているプロジェクトは配置がないものと見なし、下の表のとおりに置きます。どちらであるかは最初の修正の前に `.strata/layer-map.yaml` に書きます。

役割の分け方はほかの言語と同じです。データアクセスレイヤー (L2) は単純なデータ制御だけを行い、トランザクションを自分では開きません。ユースケース組み立てレイヤー (L3) が複数の呼び出しをまとめ、計算し、レスポンスの形に整え、一度に保存するまとまりのトランザクションを開きます。

境界は、コンパイラ（循環 import の禁止）、`internal/` ディレクトリと小文字の識別子、そしてレイヤーパッケージ間の import を見る `depguard` ルールが守ります。同じパッケージ内の 2 つのサービスが互いを使うことはどのリンターも区別できないので、レビューで守ります。ルールの全体は [Go プロファイルの文書](../../../../profiles/backend.go-service/docs/ja/backend-go.md)にあります。

## 表

レイヤーは次のように表れます。

| レイヤー | Go では | 名前の例 |
|---|---|---|
| 依存なし部品レイヤー (L1) | `internal/kit` パッケージ、外部の技術ごとにそれを包んだパッケージ 1 つ | `PageRequest`, `func Convert(...)` |
| 共通基盤レイヤー (LM1) | `internal/platform` — DB プール、トランザクションヘルパー、設定 | `NewPool`, `WithTx` |
| データアクセスレイヤー (L2) 下段 | `internal/dataservice/<関心事>` の store — sqlc が生成したクエリ関数を包むストア | `type store struct{ q *db.Queries }` |
| データアクセスレイヤー (L2) 上段 | 同じパッケージのサービス型 | `order.CommandService`, `order.QueryService` |
| ドメイン調整レイヤー (LM2) | `internal/coordinate/<関心事>` | `PaymentCoordinator` |
| ユースケース組み立てレイヤー (L3) | `internal/usecase/<関心事>` | `CommandCompositeService` |
| リクエスト入口レイヤー (Route) | `internal/handler`, `cmd/<app>` | `func (h *Handler) CreateOrder(w, r)` |

境界ごとに守るツールは次のとおりです。

| 何を | ツール | 今の状態 |
|---|---|---|
| 循環依存 | コンパイラ | 動作 |
| パッケージ外への公開 | 小文字の識別子、`internal/` | 動作 |
| レイヤーの方向、`dataservice`・`coordinate`・`usecase` それぞれのパッケージ同士の import、`usecase` だけを import すべき `handler`、このモジュールの何も import してはならない `kit` | `depguard`（golangci-lint） | キットのテンプレートあり — `"$STRATA_PYTHON" "$STRATA_KIT/tools/install_checks.py" . --set MODULE=<モジュールパス> --apply` でインストール。役割ファイルの配置を維持するプロジェクトは `--choice depguard-rolefiles` |
| 同じパッケージ内の 2 つのサービスの参照 | なし | レビュー |
| フォーマットと静的検査、テスト | `gofmt`, `go vet`, `staticcheck`, `go test ./...` | 動作 |

## 補足

**命名。** パッケージ名が文脈を与えるので、名前の中で繰り返しません。`order.OrderService` ではなく `order.CommandService` です（[パッケージ名](https://go.dev/blog/package-names)）。レイヤーはパスにあるので、パッケージ名でも繰り返しません（`dataservice/orderdata` ではなく `dataservice/order`）。下段（`store`）は小文字の型にして、ユースケースやハンドラーが直接使えないようにします。ほかのパッケージが使うのは、サービスの型とエンティティ、モデルの型だけです。`internal/kit` は凝集した部品だけを入れ、あれこれを寄せ集める `util` パッケージにならないようにします。

**テーブルの所有者。** データサービスのパッケージはテーブルではなく関心事の名前を持ち、1 つの関心事を支えるテーブルは 1 つのパッケージにまとめて置けます。テーブルごとに所有者はちょうど 1 つで、ほかのパッケージはそのテーブルを読みも書きもしません。スキーマは、コードでどうまとめるかにかかわらず、テーブルごとにファイル 1 つ（`<table>.sql` または `<table>.hcl`）とします。

**sqlc の生成コード。** sqlc は `Queries` とモデルの型を常に大文字で公開し、小文字にする設定はありません。生成コードをほかのパッケージが直接使えないようにするには、`internal/dataservice/order/internal/db` のようにデータサービスのパッケージの下の `internal/` に置きます。そうすると Go の `internal` ルールが、そのパッケージの外からの import をコンパイル時に防ぎます。

**インターフェースは使う側で小さく。** 「インターフェースを受け取り、構造体を返す」という Go の慣習（[Code Review Comments](https://go.dev/wiki/CodeReviewComments#interfaces)）が、そのままポートの所有原則です。実装は `cmd/<app>/main.go` の一か所が作って渡します。インターフェースは、テストダブルや別の実装に差し替える境界でだけ作ります。そのため `store` はインターフェースではなく構造体です。キットのルールファイルにある「Repository はインターフェースの実装」は JVM のバインディングで、Go には当てはまりません。

**ほかの関心事。** `dataservice` パッケージ同士、`coordinate` パッケージ同士、`usecase` パッケージ同士は互いに import しません。ユースケースはほかの関心事に下向きにだけ触れます。その関心事のデータサービスを呼ぶか、2 つのユースケースが共に呼ぶ組み合わせ（`coordinate/<関心事>` の `<Concern>Coordinator`）を経由します。この禁止を回避するために、あるユースケースを別のユースケースへインターフェースとして渡すことはせず、共有する部分を組み合わせへ下ろします。

**型を作る。** 型は、自分のパッケージの外では構造体リテラルではなくコンストラクタ関数（`New<Type>(...)`）で作ります。すでに使われている型に依存を足すときは、既存の組み立てが直さなくても動くようにします。コンストラクタ関数が既定値を与えるか、型がすでに持っているものから得ます。フィールドが欠けた構造体リテラルは Go ではコンパイルが通り、実行時になって初めて失敗するからです。

**トランザクション。** L2 の `CommandService` のメソッドはトランザクションを自分では開かず、渡されたトランザクションの中で実行されます。ユースケース（`usecase/<関心事>`）が `platform.WithTx` でまとまりを開き、その中で複数の L2 の呼び出しを行います。読み取りは `QueryService` が sqlc のクエリ結果をそのまま返してよく、エンティティの型を経由しなくてもかまいません。ハンドラーが受け取り、返すものは、その目的のために定義した型であり、エンティティではありません。

**エラーと context。** 失敗を値として返す Go の慣習に従います。文脈を付けて包み（`fmt.Errorf("place order: %w", err)`）、呼び出し側が区別すべきエラーは `errors.Is`・`errors.As` で確認できるようにしておきます（[Go 1.13 のエラー](https://go.dev/blog/go1.13-errors)）。`context.Context` は最初の引数で受け取り、構造体には入れません（[Code Review Comments](https://go.dev/wiki/CodeReviewComments#contexts)）。

**検査結果を記録する。** インストールしたリンターを `"$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family layers -- golangci-lint run ./...` のように包むと、実行のたびに結果が vault に残ります。詳しくは[既存の検査器を包む](../../guides/wrap-an-existing-checker.md)にあります。このページのキットコマンドは `"$STRATA_PYTHON" "$STRATA_KIT/…"` と書いています。二つの値は Claude Code のセッションならプラグインが設定し、セッションの外では `sh <plugin>/hooks/run.sh where` が示します（[インストール](../../getting-started/01-install.md)）。

**プロファイルが既定でオンにするカード。** ストアを持つサービスなので、「削除はソフトデリートのみ」カードが採用の質問でオンの状態で提案されます。

**マーカー。** Go では godoc コメントに `@` なしで書きます。ファイルのレイヤーは `// strata:layer L2`、サービス名まで書くときは `// strata:port L2-QueryService` です。マーカーが何かは[レイヤーと命名](../../concepts/layers-and-naming.md)で説明しています。
