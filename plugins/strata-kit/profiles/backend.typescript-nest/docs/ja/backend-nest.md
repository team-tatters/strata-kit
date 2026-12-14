# バックエンド TypeScript(NestJS) — 概念モデルの投影

> 正本: strata-kit `profiles/backend.typescript-nest/docs/ja/backend-nest.md` (2026-10-29, DEC-2026-10-29-06 — 配置の土台は 2026-12-11 にフォルダとファイルの接尾辞へ変わった, DEC-2026-12-11-09)
> 概念モデル: `core/docs/ja/architecture/backend-cqrs.md`

## 要約

- レイヤーは `src/<domain>/` の下の**フォルダとファイルの接尾辞**として現れる(ドメインごとにフォルダ 1 つ)。これは Nest があってもなくても、どの TypeScript プロジェクトでも成り立つ。
- Nest は、その上に載せるより強い器である。Nest プロジェクトでは、ドメインは **Nest モジュール**でもあり、下のクラスがその provider である。NestJS はモジュール・DI・provider の構造が JVM の形とほぼ同じで、概念モデルが最もそのまま移る陣営である。
- 基準スタック: NestJS・ORM は Prisma(型付きクライアント)または TypeORM・`class-validator`(リクエスト検証)・テストは Jest。CQRS バス(`@nestjs/cqrs`)は任意である — 概念モデルのコマンド・クエリ分離はサービスの分離だけで十分で、バスはイベント処理が多いときに選ぶ。
- Nest プロジェクトの境界は Nest の DI が守る: **モジュールの `exports` に入れていない provider は、他のモジュールが注入できない。** そのため**部品はコンテナから受け取る** — 手でつないだクラスは `exports` から見えず、何も境界を守れない。ファイルの import 境界は `dependency-cruiser` が守り、Nest のないプロジェクトではこれが境界である。

## 配置

```
src/
  kit/                          L1 — 純粋関数・エラーコード・型 (Nest の import なし)
  platform/                     LM1 — PrismaService(または DataSource)、トランザクションヘルパー、設定モジュール
  order/
    order.module.ts             モジュール: providers と exports(公開するものだけ)
    data/
      order.repository.ts       L2 下段 — Prisma 呼び出しをラップした Repository
      order.template.ts         L2 下段 — 複雑な照会(raw SQL・結合)
      order-command.service.ts  L2 上段 — 書き込み、渡されたトランザクションクライアントで実行
      order-query.service.ts    L2 上段 — 読み取り専用、結合の結果をモデルとしてそのまま返す
      order.model.ts            エンティティではない型 — 読み取りモデル、サービスが上へ渡す状態・結果の型
    coordinate/                 LM2 — 同じ関心事の L2 の組み合わせ (必要なときだけ)
    order-command.composite-service.ts   L3 — ユースケース
    order.listener.ts           L3 — イベント処理 (@OnEvent)
    order.task.ts               L3 — スケジュール (@Cron)
    order.controller.ts         Route — DTO 検証・認証ガード・レスポンス変換、composite だけを呼ぶ
    dto/                        入口でだけ使うリクエスト・レスポンスの型 (class-validator)
  payment/ …
```

| 概念レイヤー | Nest では | 名前 |
|---|---|---|
| L1 | `src/kit`、ドメインフォルダの純粋関数 | `convertUnit()` |
| LM1 | `PlatformModule` | `PrismaService`, `TransactionHost` |
| L2 下段 | `@Injectable()` の Repository・Template | `OrderRepository`, `OrderTemplate` |
| L2 上段 | `@Injectable()` のサービス | `OrderCommandService`, `OrderQueryService` |
| LM2 | `@Injectable()` の Coordinator | `PaymentCoordinator` |
| L3 | `@Injectable()` の CompositeService・Listener・Task | `OrderCommandCompositeService` |
| Route | `@Controller()` | `OrderController` |

- `data/` の 3 種類(Repository と Template、コマンドサービス、クエリサービス)は**エンティティごとに一揃い**である。テーブルごとに自分の Repository と自分のコマンド・クエリサービスを持ち、そのエンティティの名前を付ける。
- **すでにあるコード。** ストレージを読み書きするものと、それを呼んで 1 つの仕事をやり遂げるものが、すでに自分のフォルダやファイルの種類に収まっているなら、その配置に従い、敷き直さない。エントリファイル・空のアプリケーションモジュール・受け取った契約の型・設定・テスト用の道具しかないか、すべてのファイルが 1 つのフォルダに置かれているなら、配置はないものとし、上のフォルダと接尾辞のとおりに置く。どちらであるかは最初の修正の前に `.strata/layer-map.yaml` に書く。
- 表の `@Injectable()` は Nest プロジェクトの場合である。**Nest がなければ**、同じフォルダとファイルの接尾辞を普通のクラスとして置き、一か所(`main.ts` やエントリファイル)で手でつなぎ、ファイルの import を境界とする。

## モジュール境界

```ts
// order.module.ts
@Module({
  imports: [PlatformModule, PaymentModule],
  providers: [OrderRepository, OrderTemplate, OrderCommandService, OrderQueryService, OrderCommandCompositeService, OrderFacade],
  controllers: [OrderController],
  exports: [OrderFacade],     // 他のドメインには契約(ファサード)だけを公開 — L3 同士の参照は禁止(DEC-2026-12-09-11)
})
export class OrderModule {}
```

- Repository、サービス、Coordinator、CompositeService はすべて、自分のドメインモジュール(`<domain>.module.ts`)に宣言した `@Injectable()` の provider であり、必要なものはコンストラクタで受け取る。モジュールの provider 定義の外で `new` で作らず、コンテナがつなげるものを手でつながない。アプリケーションの起動時に外から来るもの(接続、時計、設定、チャネル)も provider として入ってくる — それを提供してエクスポートする動的モジュールで。
- `exports` に L2 サービスや Repository を入れない。他のドメインは、このモジュールのユースケース(または契約インターフェース)だけを注入される — L2 を飛ばす経路は DI の段階で遮断される。
- モジュール間の循環(`forwardRef`)が必要になったら、それは設計上のシグナルである。片側をイベントに置き換えるか、関心事を LM2 に引き上げる。
- 同一段の参照禁止(サービス ↔ サービス)は同じモジュール内なので DI では防げない。コンストラクタ注入対象の検査で守る(下記「強制」)。CompositeService を別の CompositeService に注入することもしない — 両者が共に使うものは `coordinate/` の `*Coordinator` へ下ろす。

## コマンドとクエリ

- 書き込み: `OrderCommandService` はトランザクションを自分では開かず、外側から渡されたトランザクションクライアントで実行する。トランザクション(`prisma.$transaction(...)`、TypeORM の `DataSource.transaction`、`TransactionHost`)はユースケース(L3)がトランザクションポートで開く(DEC-2026-12-09-11)。
- 読み取り: `OrderQueryService` は `select`・結合の結果をモデル(`*.model.ts`)にそのまま入れる。エンティティを経由しなくてよい。
- エンティティの型はエンティティ自身の名前を持つ(`Item` — 型に `Entity` の接尾辞なし。ORM がクラスを要求するなら `item.entity.ts`)。サービスはエンティティを扱い、自分を呼ぶ側へ渡すことができ、エンティティは入口(Route)の手前で止まる。コントローラーが受け取り、返すものは、その目的のために定義した型であり、そこでだけ使う型には、入ってくるものと出ていくものを区別する接尾辞(`Req`・`Res`、または `Params`・`Result`)を付ける。

## 強制

| 対象 | ツール |
|---|---|
| 他のモジュールの L2 の注入の遮断 | Nest モジュールの `exports` (起動時の DI エラー) — コンテナが作った provider にだけ効く。`new` で作ったクラスは見えずに通り抜ける |
| ファイル import の方向(コントローラー → repository 禁止、`kit` は何も import しない、ドメインフォルダ同士の禁止) | `dependency-cruiser` ルール(`profiles/frontend.next-web/enforcement/` の depcruise テンプレートと同じ方式) |
| 同一段サービスの注入禁止 | コンストラクタ引数の型の検査 — eslint のカスタムルールまたは dependency-cruiser のファイル単位ルール |
| フォーマット・リント・型 | `biome` または `eslint`+`prettier`, `tsc --noEmit` |

## マーカー

JSDoc に置く(`core/docs/ja/conventions/strata-markers.md`):

```ts
/** @strata:port L2-OrderQueryService */
@Injectable()
export class OrderQueryService { … }
```
