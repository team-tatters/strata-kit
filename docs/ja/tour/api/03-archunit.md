---
title: "3. ArchUnit の検査"
sidebar: { order: 3 }
status: ready   # draft | ready — ready のページだけが公開されます
translated_from: 1fbb0ca89e45
---

# 3. ArchUnit の検査

## このレッスンですること

2 レッスンで決めたレイヤーの方向は、今のところ守るようにという言葉にすぎず、破っても何も止めません。このレッスンでは、その方向を
**テスト** で縛ります。ArchUnit は、クラス間の依存を JUnit のテストとして検査するライブラリです。プロファイルの ArchUnit
テンプレート（`StrataLayerRulesTest`）をコピーすると、`./gradlew test` がレイヤーの方向、ドメインの分離、さらに名前で Bean を探して
検査をすり抜ける抜け道までを確認します。終えると、このスタックでレイヤー違反を何が捕まえるのか（そして何は捕まえられないのか）が分かり、
検査の **等級**（違反が作業をどれだけ強く止めるか）を決められるようになります。

コントローラーが L2 を直接呼ぶ違反をわざと作ってみて、Web コースと同じ方法で等級を決めます。

> **このレッスンのテストの実行は、このツアーを書いた環境では動かせませんでした。** その環境には JDK はありましたが Gradle がなく、
> Gradle を別途入手して使うこともしませんでした。そのため `./gradlew test` の出力は載せていません。以下に載せた出力は、すべて
> 実際に実行したキットのコマンド（ファイルのコピー、編集フック、doctor、ウィザード）のものです。テストの段階は「実行したら確認すること」
> としてだけ書いています。

## やってみる

### テンプレートを入れる

二つのテンプレートをテストソースにコピーしながら、プレースホルダー `{{BASE_PACKAGE}}` をこのプロジェクトのルートパッケージに置き換えます。
最後の `grep` は、置き換えられずに残ったプレースホルダーがないかを数えます。

```sh
$ E="$STRATA_KIT/profiles/backend.kotlin-spring-cqrs/enforcement"
$ D=src/test/kotlin/com/example/shop/architecture
$ mkdir -p $D
$ for f in StrataRules StrataLayerRulesTest; do
    sed 's/{{BASE_PACKAGE}}/com.example.shop/g' "$E/$f.kt.template" > "$D/$f.kt"; done
$ grep -c "{{" $D/*.kt
```

```text
src/test/kotlin/com/example/shop/architecture/StrataRules.kt:0
src/test/kotlin/com/example/shop/architecture/StrataLayerRulesTest.kt:0
```

二つのファイルともに 0、つまりプレースホルダーが一つも残っていなければ大丈夫です。残っていると、テストはクラスを一つも見つけられません。
続いて、テストの依存関係を `build.gradle.kts` に加えます（プロファイルの `build.gradle.kts.snippet` そのままです。JUnit 5 は Spring Boot の
starter-test に含まれています）。

```kotlin
dependencies {
    testImplementation("com.tngtech.archunit:archunit:1.4.1")
    testImplementation("org.yaml:snakeyaml:2.2")
}
```

### 実行したら確認すること

```sh
$ ./gradlew test --tests '*StrataLayerRulesTest'
```

このコマンドはこの環境では実行できませんでした。ご自身の環境で実行したときに確認するのは、次の三つのテストがすべて通ることです。レッスン 2 のコードは、最初のテストが見る方式（層のあいだの呼び出しとフィールドアクセスを `can_reference` の表どおりに許可）に合わせて
書きました。L3 はエンティティの代わりに L2 の DTO だけを扱い、トランザクションは L1 のポートで開きます。ただし、この環境ではテストで確かめることは
できていません。

| テスト | 確認すること |
|---|---|
| `layer dependency direction - no can_reference violations` | 各層が `can_reference` に書かれた層だけを使っているか |
| `domain slice isolation - no cross-domain references in cross_reference false layers` | L2・LM2・L3 で、`data.order` が `data.refund` を呼ぶようなドメイン間の参照がないか |
| `no bean lookup by string name - blocks bypassing static layer checks` | `BeanFactory.getBean("…")` のように型の参照なしに Bean を探し、静的検査をすり抜ける道がないか |

### 違反を一つ作る

コントローラーからクエリのサービス（L2）を直接使おうとして import を加えます。2 レッスンで見たとおり、コントローラーはユースケース（L3）を
経由しなければなりません。

```kotlin
// controller/OrderController.kt
import com.example.shop.data.order.OrderQueryService   // Route → L2: 금지
```

（コメントの「금지」は「禁止」の意味です。）Route が使えるのは L3 と L1 だけなので、最初のテストがこの依存を捕まえて失敗するはずです
（この環境では確認できていません）。エージェントがファイルを直した直後に動く**編集フック**も、同じ違反を見ます。`check-layer` は、そのフックを手で実行するコマンドです。

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" check-layer src/main/kotlin/com/example/shop/controller/OrderController.kt; echo "exit $?"
```

```text
❌ Strata 레이어 위반 — 쓴 뒤 감지 — src/main/kotlin/com/example/shop/controller/OrderController.kt
   현재 레이어: Route_Controller
   참조 가능: ['L3_Composite', 'L1_Component']

   ⚠ [dependency_direction] Route_Controller에서 L2_DataLayer 참조 불가. 허용: ['L3_Composite', 'L1_Component'] — src/main/kotlin/com/example/shop/data/order/OrderQueryService.kt
     import: com.example.shop.data.order.OrderQueryService

exit 2
```

出力は「Strata のレイヤー違反 — 書き込み後に検出」で、現在のレイヤー（`현재 레이어`）、参照できるレイヤー（`참조 가능`）、そして「Route_Controller から L2_DataLayer は参照できない。許可されているのは…」という違反の内容を示しています。
編集フックは import の行のパッケージをレイヤーマップで層に対応させ、いまの層が使える層の一覧と一緒に知らせます。
Claude Code ではこのメッセージがそのままエージェントに返り、エージェントが自分で直すことになります。ただし、フックが見るのは import の
行だけです。同じパッケージの中の参照や、import なしにつながる依存（例: import なしにパッケージまで書いた完全修飾名で使った型）は
見えないので、このスタックで正本の判定は CI で動く ArchUnit のテストです。確認したら import を消します。

### インストールを確認する

`doctor` は、このプロジェクトで strata が実際に動いているかについて、いくつもの点検をまとめて見せてくれるツールです。ここでは、
そのうち検査器がインストールされているか、実行した記録が vault にあるかを見るために実行します。

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/doctor.py" .
```

```text
## 참고 (4)
…
- [enforcement] 검사기 설치됨
    근거: 프로필 backend.kotlin-spring-cqrs 템플릿 2개 중 2개를 Tier P enforcement/ 또는 저장소에서 찾음 (택일 묶음은 하나로 셈)
    고칠 방법: strata-kit/profiles/backend.kotlin-spring-cqrs/enforcement/README.md 대로 설치, 또는 프로젝트의 검사기를 kb enforce run 으로 감싼다
- [enforcement] 검사기 실행 증거 없음 — 직접 돌린 실행(run.sh 등)은 기록되지 않습니다
    근거: projects/shop-api/measurements/violations.yaml 없음
    고칠 방법: python3 -m kb enforce run --family <묶음> -- <검사기 명령> 으로 감싼다 (…)
…
```

doctor の出力は韓国語です。「参考」の下の一つ目の項目は「検査器がインストール済み — プロファイルのテンプレート 2 個のうち 2 個を見つけた（択一のまとまりは一つと数える）」、二つ目は
「検査器の実行の証拠なし」で、それぞれに根拠と直し方が添えられています。

- テンプレート 2 個のうち 2 個を見つけたと出れば、インストールはできています。新しいプロジェクト向けの `StrataLayerRulesTest` と既存のプロジェクト向けの
  `StrataLayerMapTest` は、どちらか一方だけを使うまとまりなので一つと数えます。doctor はインストールされたかをコミットされたファイルで見るので、コピーした
  テンプレートをコミットしてから実行します。
- 実行の証拠がないという行は、次の節で包んで実行すると消えます。

### 等級を決める

Web コースの [3. レイヤー検査器](../web/03-layer-check.md) と同じ方法です。等級を決めなければ `block`（違反なら止まる）として扱われます。
既存の違反が多くてすぐには直せないなら、`advisory`（記録だけ）から始めます。等級もガイダンスの一部なので、ウィザードの提案書に書いて
承認を経ます。

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" recommend . \
    --profile backend.kotlin-spring-cqrs --uses-vault yes --domain personal --harness claude --locale ko \
    --enforce layers=advisory --apply
```

```text
…
  ? enforcement: layers advisory — undeclared families are block (coverage, stages: advisory); --enforce family=advisory|default|block (layers, naming, rules, coverage, links, stages)
```

ウィザードは、すでに承認した提案書の隣に `proposal.next.yaml` を作ります。読んで受け入れるなら差し替え、承認してから生成し直すと
等級が適用されます。テストを `kb enforce run` で包んで実行すると、結果が vault に記録され、等級に応じて止めるかどうかが決まります
（この環境では実行できていません）。

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" enforce run --family layers -- ./gradlew test --tests '*StrataLayerRulesTest'
```

## こう表示されれば成功

この環境で確認したこと:

- `grep -c "{{"` が二つのファイルともに 0 — テンプレートがパッケージに合わせてインストールされました。
- doctor が `검사기 설치됨 — 템플릿 2개 중 2개`（検査器がインストール済み — テンプレート 2 個のうち 2 個）と言います。
- 禁止の import を入れると、編集フックが `Route_Controller에서 L2_DataLayer 참조 불가` で知らせます（終了コード 2）。

ご自身の環境で確認すること:

- `./gradlew test --tests '*StrataLayerRulesTest'` で三つのテストがすべて通ります。
- 上の禁止された import を入れると `layer dependency direction` のテストが失敗し、消すとまた通ります。
- 包んで実行したあと、`"$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" enforce show` の記録ファイルに実行が残ります。

## 何が起きたか

- **テストはルールを持っていません。** `StrataRules.kt` が実行時に `layer-rules.yaml` を読んで、層と許可される方向を組み立てます。
  探す順序は `-Dstrata.layerRules=<パス>`、リポジトリの `.strata/layer-rules.yaml`、`$STRATA_KIT/core/rules/` です。
  CI には `STRATA_KIT` がないこともあるので、前の二つのどちらかを使います。
- **層はパッケージの一区切りで見分けます。** `..data..` を含むパッケージは L2 です。そのため `shop-api` のように新しく作るプロジェクトは、
  パッケージ名さえ合わせればマップなしで検査ができます。既存のパッケージ構造を変えられないプロジェクトは、
  `StrataLayerMapTest` とレイヤーマップを使います。
- **空のルールはきれいという意味ではありません。** `{{BASE_PACKAGE}}` の置き換えを誤ってクラスが一つも引っかからないと、ArchUnit は
  "failed to check any classes" で失敗します。この失敗を無効にする設定（`archRule.failOnEmptyShould=false`）は入れません。
- **等級** は Web コースと同じです。`advisory` は記録だけ、`default` は理由と期限のあるオーバーライドがなければ失敗、
  `block` は失敗。包んで実行したものは、きれいな結果まで含めて vault に記録されるので、数字を見て等級を上げる時期を決められます。

## 詰まったら

| 表示されるもの | すること |
|---|---|
| `failed to check any classes` | `{{BASE_PACKAGE}}` を実際のルートパッケージに置き換えたかを確認します |
| layer-rules.yaml が見つからない | CI では `-Dstrata.layerRules=<パス>` を渡すか、`.strata/layer-rules.yaml` にコピーしておきます |
| 既存の違反が数百件ある | プロファイルの README にある警告モード（`-Dstrata.warningMode=true`）を使います。違反をファイルに書き出し、固定したベースラインより増えたときだけ失敗します |
| Gradle の出力が見えず、包んだ実行が「判定不可」として残る | `-q` を外してください。テストの出力が隠れると、包む側は何も評価できません |

## 次のレッスン

[4. 選択式のルール: ソフトデリート](04-soft-delete.md) — レイヤーのように検査器があるルールではなく、プロジェクトが選ぶルールの一つに
答えて、それを守ってみます。返金の取り消しを、行の削除ではなく削除の印に変えます。
