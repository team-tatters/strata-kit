# バックエンド Kotlin/Spring Convention

> 正本: strata-kit `profiles/backend.kotlin-spring-cqrs/docs/ja/backend-kotlin-spring.md` — strata `docs/05-conventions/backend-kotlin-spring.md` から移管（オーダー 2026.10.29-06、2026-10-29）。ルール YAML は `core/rules/`。

> Core の境界: `core/docs/ja/architecture/backend-cqrs.md`, `core/rules/layer-rules.yaml`
> 前払い原則と 3 つの境界（データ所有・ドメイン間の書き込み・ドメイン間の読み取り）: `core/docs/ja/architecture/prepaid-structure.md`

この文書は、Kotlin + Spring のプロジェクトが Core の CQRS レイヤーを実装するときの慣習を説明します。
Kotlin/Spring は Core の必須の前提ではありません。

## レイヤー ↔ パッケージのマッピング

JVM でレイヤーを識別する第一のキーは、ディレクトリではなく**パッケージセグメント**です
（`core/rules/layer-rules.yaml` の `language_patterns.kotlin.package_identifier`）。これは Gradle モジュールが 1 つでも複数でも、
どのプロジェクトでも成り立ちます。ビルドが Gradle モジュールに分かれていれば、レイヤーはモジュールでもあり、そのときはコンパイラが向きを守ります（下のモジュール境界）。

| レイヤー | パッケージセグメント | モジュール（ビルドが分かれているとき） | 例 |
|---|---|---|---|
| L1_Component | `..component..` | `:component` | `com.example.order.component.MoneyUtil` |
| LM1_Inherite | `..inherite..` | `:inherite` | `com.example.order.inherite.BaseEntity` |
| L2_DataLayer | `..data.{domain}..` | `:data:{domain}` | `com.example.order.data.payment.PaymentQueryService` |
| LM2_Coordinate | `..coordinate.{domain}..` | `:service:{app}` の中 | `com.example.order.coordinate.payment.PaymentQueryCoordinator` |
| L3_Composite | `..composite.{domain}..` | `:service:{app}` の中 | `com.example.order.composite.checkout.CheckoutCommandCompositeService` |
| Route_Controller | `..controller..` | `:service:{app}` の中 | `com.example.order.controller.CheckoutController` |

ファイル名は Core のデフォルトである PascalCase パターン（`{Domain}QueryService.kt` など）にそのまま従います。L3 の接尾辞は `CompositeService` です（`{Domain}CommandCompositeService`、振る舞いを示す必要があるときは `{Domain}{Action}CompositeService` — DEC-2026-10-29-05）。

実際のプロジェクトは、上のセグメントとは異なるパッケージを使うことがあります。たとえば shop-api は L3 を `rest/<domain>/services/` に、LM2 を `rest/<domain>/coordinator/` に置きます。レイヤーはパッケージ名ではなく、プロジェクトの `layer-map.yaml` にあるパスのマッピングで判定されるので、マッピングさえ合っていれば構いません。ストレージを読み書きするものと、それを呼んで 1 つの仕事をやり遂げるものを、すでに自分のパッケージやモジュールに収めているプロジェクトはその配置を維持し、新しいコードは、そのレイヤーの既存のコードがある場所に同じ形で置きます。アプリケーションクラス・受け取った契約の型・設定・テスト用の道具しかないか、すべてが 1 つのパッケージに平らに置かれているプロジェクトは配置がないものとし、上のセグメントのとおりに置きます。どちらであるかは最初の修正の前に `.strata/layer-map.yaml` に書きます。

## L2 の 2 段と同じ段の参照

| 段 | Kotlin の要素 | 参照 |
|---|---|---|
| 下の段 | `*Repository`（Spring Data JPA インターフェース）、`*Template`（jOOQ・QueryDSL の DSL） | 上の段を知らない。Repository ↔ Template は禁止。Repository 同士も参照しない |
| 上の段 | `*CommandService`（外側のトランザクションに参加、`MANDATORY`）、`*QueryService`（`readOnly`） | 下の段をコンストラクタ注入で使う。サービス ↔ サービスの注入は禁止 |

- L2 は**エンティティごとに一揃い**である: エンティティ（テーブル）ごとに自分のエンティティ型、自分の `<Entity>Repository`、自分の `<Entity>CommandService` と `<Entity>QueryService` を持つ。小さなテーブルだから、あるいは 2 つのテーブルがいつも一緒に使われるからといって、この規則を破らない。サービスは他のエンティティの Repository に触れない。
- 2 つのエンティティが一緒に必要な仕事は、L2 ではなく組み立てサービス（L3）の仕事である。組み立てサービス同士は互いを参照せず、2 つ目の組み立てサービスが同じ組み合わせを必要とするなら、LM2 の `*Coordinator` へ下ろす。まとめる基準は、同じドメインの関心事かどうかである。
- エンティティではないドメインの型（クエリサービスがクエリからそのまま埋める読み取りモデル、サービスが上へ渡す状態・結果の型）は `data.{domain}.models` に置く。
- 単位換算や算式のように注入が要らない計算は、`object` に切り出して段の外に置く（例: `UnitConversions.convert(...)`）。
- Kotlin の `internal` は Gradle モジュール単位の可視性である。モジュールがあるときにだけレイヤーの表示として使う: `:data:{domain}` ではサービス・エンティティ・モデルが public で Repository が `internal` なので、Repository に触れる組み立てサービスはコンパイルされない。単一モジュールでは `internal` はパッケージの間で何も隠せないので、レイヤーの表示としては使わない。

## モジュール境界（Gradle マルチモジュール）

- パッケージセグメントが土台で、モジュールはその上の強制です。プロジェクトは Gradle モジュール 1 つのことも複数のこともあり、
  分けるかどうかはプロジェクトの決定です。すでにモジュールがあるプロジェクトはモジュールを維持し、単一モジュールのプロジェクトは単一モジュールのままにします
  （モジュールに分けることが課題であるときだけ分けます）。
- 分けるときはレイヤーに従います。`:component` と `:inherite` はモジュール 1 つずつです。L2 は**ドメインごとにモジュール 1 つ**
  （`:data:{domain}` — パッケージ `data.{domain}` のエンティティ・Repository・サービス・モデルを一緒に）で、L3 と Route は
  **デプロイ単位ごとにモジュール 1 つ**（`:service:{app}` — そのアプリケーションが提供するものの `composite.{domain}`・`coordinate.{domain}`・`controller` パッケージ）
  です。アプリケーションクラスと設定を持つのは `:service` モジュールだけです。
- モジュールの依存が `build.gradle.kts` に宣言されていなければ import がコンパイルエラーになるため、「L2 間の相互参照禁止」のような規則が
  ツールなしでコンパイラのレベルで強制されます。`:data` モジュールは他の `:data` モジュールに、`:service` モジュールは他の `:service` モジュールに
  依存しません。参照をコンパイルさせるために依存を足さず、コードを移します。2 つのドメインが互いに見せる契約の型は
  `:component` に置きます。
- モジュールの依存は `implementation(project(...))` を基本とします。`api(project(...))` は、モジュールの公開シグネチャが下のモジュールの
  型を運ぶときにだけ使います — 推移的な依存の漏れは、レイヤー迂回の経路になります。
- 新しいドメインは自分の `:data:{domain}` モジュールを持ち、`settings.gradle.kts` に登録します。複数のアプリケーションが必要とする
  Coordinator や組み立てサービスは自分のモジュール（`:coordinate:{domain}`、`:composite:{domain}`）を持てますが、2 つ目のアプリケーションが
  必要とするまでは作りません。
- モジュールが守れないものは、ArchUnit テストが正本として検証します（下の執行構造）: コントローラのシグネチャにあるエンティティ
  （コントローラと組み立てサービスは 1 つのモジュールにあります）、1 つの `:data` モジュールの中でサービスが別のサービスを参照すること。モジュールがあれば、
  このテストは、自分が提供するもののすべてのクラスが見える `:service:{app}` に置きます。

## Spring バインディングの慣習

- **依存性注入はコンストラクタ注入のみ**を使います。フィールドへの `@Autowired` や `lateinit var` による注入は禁止です。
  コンストラクタ注入はバイトコードに型参照を残し、これが静的なレイヤー検証が動作するための前提です。
- **文字列による Bean 取得の禁止**: `applicationContext.getBean("...")` や `@Qualifier` の乱用など、
  型参照を隠すパターンはレイヤー検証を迂回するため禁止です（ArchUnit が遮断）。
- **トランザクションは L3 が開きます**: L2 の CommandService はトランザクションを自分では開かず、外側で開かれたトランザクションの中で
  実行されます（`@Transactional(propagation = Propagation.MANDATORY)`）。ユースケース（L3）がトランザクションポート
  （`TransactionTemplate` を包んだ小さなインターフェース）でまとまりを開きます（DEC-2026-12-09-11）。QueryService は読み取り専用です —
  `@Transactional(readOnly = true)` か、省略します。
- **JPA Entity は入口の手前で止まります**: エンティティは自分のドメインの L2（`..data.{domain}..`）に
  エンティティ自身の名前で置き（`Order` — `Entity` 接尾辞なし）、L2 のサービスはエンティティを扱い、自分を呼ぶレイヤーへ渡すことができます。
  組み立てサービス（L3）は、自分が扱ったエンティティではなくモデルや結果型を返し、変換は応答がコントローラに届く前に終えます。
  LM1 にはエンティティが継承する基底（`BaseEntity`）だけを置きます。Controller がエンティティ型を参照すれば Route → L2 の参照であり、レイヤー方向の違反です。
- **Controller は薄く**: URI の定義、パラメータ検証（`@Valid`）、認証コンテキストの注入、
  Response DTO への変換だけを行います。ビジネス上の分岐は L3 へ。
- L1_Component は Spring の import 自体を禁止します（Core の規則「外部フレームワークの import 禁止」）。

## 執行構造（3 段）

| 階層 | 担当 | 強度 |
|---|---|---|
| Gradle モジュール（ビルドが分かれているとき） | モジュールの境界 — ドメインごとに `:data:{domain}`、デプロイ単位ごとに `:service:{app}` | コンパイラによる強制 |
| ArchUnit | レイヤーの向き + ドメインスライスの隔離 + getBean の遮断 | CI blocking（正本） |
| Hook | 編集時のリアルタイムなフィードバック | ヒューリスティック（warning） |

ArchUnit テストは `core/rules/layer-rules.yaml` を実行時に直接読むため、規則をテストコードに
複製しません。テンプレートと適用方法: `profiles/backend.kotlin-spring-cqrs/enforcement/README.md`

## マーカー

KDoc 形式を使います（`core/docs/ja/conventions/strata-markers.md`）:

```kotlin
/** @strata:port L2-PaymentQueryService */
```
