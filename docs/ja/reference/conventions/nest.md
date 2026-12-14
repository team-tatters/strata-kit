---
title: NestJS の規約
status: ready   # draft | ready — ready のページだけが公開されます
translated_from: 19275591889e
---

# NestJS の規約

## 概要

NestJS でバックエンドを作る人が、フォルダとファイル、モジュールと provider をレイヤーにどう対応させ、境界を何で守るかを引くページです。プロファイルは `backend.typescript-nest` で、まだ draft です。文書とルールはあるものの、このプロファイルの検査器テンプレートがまだなく、実際のプロジェクトで実行した記録もないという意味です。

レイヤーは `src/<domain>/` の下の**フォルダとファイルの接尾辞**で表します。これは Nest があってもなくても、どの TypeScript プロジェクトでも成り立ちます。Nest プロジェクトでは、ドメインは **Nest モジュール**でもあり、下の表のクラスがそのモジュールの provider です。NestJS はモジュール・DI・provider の構造が JVM に似ているため、レイヤーが最もそのまま移せるスタックで、最も強い境界は Nest の DI です。モジュールの `exports` に入れていない provider はほかのモジュールから注入できないので、ほかのドメインには**契約**（ファサードやユースケース）だけを公開します。

すでに保存とユースケースを自分のフォルダやファイルの種類に収めているプロジェクトは、その配置を維持します。エントリファイルと空のアプリケーションモジュール、設定しかないか、すべてのファイルが 1 つのフォルダに置かれているプロジェクトは配置がないものと見なし、下のフォルダと接尾辞のとおりに置きます。どちらであるかは最初の修正の前に `.strata/layer-map.yaml` に書きます。

役割の分け方はほかの言語と同じです。データアクセスレイヤー (L2) は単純なデータ制御だけを行い、トランザクションを自分では開きません。ユースケース組み立てレイヤー (L3) が複数の呼び出しをまとめ、計算し、レスポンスの形に整え、一度に保存するまとまりのトランザクションを開きます。

ルールの全体は [NestJS プロファイルの文書](../../../../profiles/backend.typescript-nest/docs/ja/backend-nest.md)にあります。

## 表

レイヤーは次のように表れます。

| レイヤー | Nest では | 名前の例 |
|---|---|---|
| 依存なし部品レイヤー (L1) | `src/kit`、ドメインフォルダの純粋関数（Nest の import なし） | `convertUnit()` |
| 共通基盤レイヤー (LM1) | `PlatformModule` — ORM クライアント、トランザクションポート、設定 | `PrismaService` |
| データアクセスレイヤー (L2) 下段 | `data/` の `@Injectable()` Repository・Template | `OrderRepository`, `OrderTemplate` |
| データアクセスレイヤー (L2) 上段 | `data/` の `@Injectable()` サービス | `OrderCommandService`, `OrderQueryService` |
| ドメイン調整レイヤー (LM2) | `coordinate/` の `@Injectable()` Coordinator | `PaymentCoordinator` |
| ユースケース組み立てレイヤー (L3) | `*.composite-service.ts`、`*.listener.ts`、`*.task.ts` の `@Injectable()` CompositeService、イベントリスナー、スケジュールタスク | `OrderCommandCompositeService` |
| リクエスト入口レイヤー (Route) | `*.controller.ts` の `@Controller()` | `OrderController` |

境界ごとに守るツールは次のとおりです。

| 何を | ツール | 今の状態 |
|---|---|---|
| ほかのモジュールがエクスポートしていない provider の注入 | モジュールの `exports` — 起動時に DI エラー | 動作 — コンテナが作った provider にだけ。`new` で作ったクラスは見えない |
| ファイルの import の方向（コントローラーから Repository へ、ドメインフォルダ同士、`kit` から外へ） | dependency-cruiser | キットのテンプレートなし — Next.js のテンプレートをもとにプロジェクトが書く |
| 同じモジュール内のサービス同士の注入 | コンストラクタ引数の型の検査 | まだない — レビュー |
| フォーマット、リント、型 | `biome` または `eslint`+`prettier`、`tsc --noEmit` | 動作 |

## 補足

**部品はコンテナから受け取る。** Nest プロジェクトでは、Repository、サービス、Coordinator、CompositeService はすべて、自分のドメインモジュールに宣言した `@Injectable()` の provider で、必要なものはコンストラクタで受け取ります。モジュールの provider 定義の外で `new` で作らず、コンテナがつなげるものを手でつなぎません。手でつないだクラスは `exports` から見えず、境界を守るものがないからです。起動時に外から来る接続、時計、設定、チャネルも provider として入ってきます。Nest のないプロジェクトは、同じフォルダと接尾辞を普通のクラスとして置き、エントリファイルの一か所で手でつなぎ、ファイルの import を境界とします。

**モジュールの境界と契約。** `exports` には L2 のサービスと Repository を入れません。モジュールは契約（ファサードやユースケース）だけをエクスポートし、ほかのドメインはそれだけを注入されます。CompositeService を別の CompositeService に注入することはせず、両者が共に使うものは `coordinate/` の Coordinator へ下ろします。モジュール間の循環（`forwardRef`）が必要になったら設計のシグナルと見なします（[循環依存](https://docs.nestjs.com/fundamentals/circular-dependency)）。一方をイベントに変えるか、関心事を LM2 に引き上げます。

**契約は実行時に残るもので。** TypeScript のインターフェースはコンパイル後に消えるので、DI のトークンになれません。契約は抽象クラスにするか、`Symbol` のようなトークンと `@Inject()` を使います（[custom providers](https://docs.nestjs.com/fundamentals/custom-providers)）。

**トランザクション。** L2 の `OrderCommandService` はトランザクションを自分では開かず、外側から渡されたトランザクションクライアントで実行します。トランザクションは L3 がトランザクションポートで開きます。`@nestjs-cls/transactional` の `TransactionHost` のように、トランザクションを複数のサービスにまたがって渡すツールを使うなら、開く場所を L3 に決めます。

**コマンドとクエリ。** `data/` の Repository とコマンド・クエリサービスは、エンティティごとに一揃いです。読み取りは `OrderQueryService` がクエリ結果をモデル（`*.model.ts`）にそのまま詰めます。サービスはエンティティを自分を呼ぶ側へ渡すことができ、エンティティはコントローラーの手前で止まります。コントローラーが受け取り、返すものは、その目的のために定義した型です。CQRS バス（[`@nestjs/cqrs`](https://docs.nestjs.com/recipes/cqrs)）は任意です。コマンドとクエリを分けるにはサービスを分けるだけで十分で、バスはイベント処理が多いときに選びます。

**dependency-cruiser。** このプロファイルにはまだ独自の執行テンプレートがありません。ファイルの import の方向のルールは、[Next.js の執行テンプレート](../../../../profiles/frontend.next-web/enforcement/README.md)をもとにプロジェクトが書きます。

**検査結果を記録する。** `"$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family layers -- npx depcruise --config .dependency-cruiser.cjs src` のように包むと、実行のたびに結果が vault に残ります。詳しくは[既存の検査器を包む](../../guides/wrap-an-existing-checker.md)にあります。このページのキットコマンドは `"$STRATA_PYTHON" "$STRATA_KIT/…"` と書いています。二つの値は Claude Code のセッションならプラグインが設定し、セッションの外では `sh <plugin>/hooks/run.sh where` が示します（[インストール](../../getting-started/01-install.md)）。

**プロファイルが既定でオンにするカード。** ストアを持つサービスなので、「削除はソフトデリートのみ」カードが採用の質問でオンの状態で提案されます。

**マーカー。** 役割は JSDoc に残します。ファイルのレイヤーは `/** @strata:layer L2 */`、サービス名まで書くときは `/** @strata:port L2-OrderQueryService */` です。マーカーが何かは[レイヤーと命名](../../concepts/layers-and-naming.md)で説明しています。
