---
title: SwiftUI の規約
status: ready   # draft | ready — ready のページだけが公開されます
translated_from: be4d97bc2115
---

# SwiftUI の規約

## 概要

SwiftUI でアプリを作る人が、型をどの層に置き、状態をどこに置くかを引くページです。SwiftUI のアプリはプロファイル `frontend.swiftui` を使います。このプロファイルは active です。文書とルール、検査器のテンプレートがあり、そのプロファイルの検査器を実際のプロジェクトで実行した記録があるという意味です。

層は Web と同じ八つ（Foundation → … → App Shell）で、参照の方向も Web と同じです。違うのは層を決める基準です。Swift ではディレクトリではなく**ファイルが持つ型の役割**で層を決め、ファイルは移動せずに `.strata/layer-map.yaml` で役割ごとに分類します。執行の正本はコンパイラです。層をローカルの SPM パッケージとして一つずつ切り出すほど、境界が `import` に表れてコンパイラが防ぐようになり、型参照の検査器（`check-swift-layers.py`）は一つのモジュール内のファイル間の方向だけを受け持ちます。

状態の持ち主は Feature Block です。Store を作って環境に入れるのは App Shell の一か所だけで行います。名前は Swift API Design Guidelines に従い、キットの既定のルールとぶつかったら Swift の慣習が優先します。ルールの全体は [SwiftUI プロファイルの文書](../../../../profiles/frontend.swiftui/docs/ja/frontend-swiftui.md)と[モバイルレイヤーの説明](../../../../core/docs/ja/architecture/frontend-mobile.md)にあります。

## 表

層ごとに Swift で何にあたるかは次のとおりです。

| 層 | Swift では | 目印 | 禁止 |
|---|---|---|---|
| Foundation | トークンの enum、純粋な `Shape`、定数 | `enum {Name}Tokens`、`static let` だけ | 観測モデル、I/O、ビュー |
| Contract | `Codable` モデル、画面の状態の値、純粋な計算ルール、ポートのプロトコル | 値型、`import Foundation` だけ | SwiftUI の import、`ViewModel` という名前 |
| DataState | メインアクターの状態の持ち主と I/O | `@MainActor @Observable final class {Name}Store`, `{Name}Repository` | ビューの描画、ほかのドメインの Store の参照 |
| Primitive UI | ドメインを知らないデザインシステムのビュー | 別パッケージの `public struct {Name}: View` | ドメインモデル、Store |
| Semantic Component | props を受け取って描画するだけのビュー | `struct {Domain}{Purpose}View`、環境オブジェクトなし | Store へのアクセス、Store の生成 |
| Feature Block | 画面の断片の状態の持ち主 | Store を持つ `struct {UseCase}View` | 兄弟ドメインの Feature の参照 |
| Route Surface | `TabView`・`NavigationStack` の入口、ディープリンクの解釈 | `MainTabView`, `{Flow}Flow` | Store の生成と参照 |
| App Shell | `@main`、グローバルな Store の生成と環境への注入 | `{Name}App`, `{Name}Shell` | ドメインのユースケースのロジック |

境界を守るはしごは次のとおりです。

| 段 | 受け持つもの | 強さ |
|---|---|---|
| ローカル SPM パッケージ | Foundation・Contract・DataState・Primitive UI をアプリから切り離す。パッケージ間は `dependencies:` で宣言した方向だけ | コンパイラ — 正本 |
| ターゲット（アプリ・ウィジェット・ウォッチ・テスト） | ターゲット間の境界。共有はファイルをターゲットに追加すること | コンパイラ |
| `check-swift-layers.py` | 一つのモジュール内のファイル間の方向、ドメインの隔離、Feature の組み立ての方向、ターゲットの共有 | CI で失敗 |
| `--style` または SwiftLint のルール | ビューの `Color(hex:)`、hex の色リテラル、システムフォントの新たな流入（テンプレートの三つのルール） | CI で失敗、新しい行を基準にするのを推奨 |
| 編集フック | git の作業ツリーで変わったファイル（`--changed`） | 終了コード 2 でエージェントに通知 |

## 補足

**SPM パッケージのはしご。** すでにあるアプリは、デザインシステム（Foundation + Primitive UI）のパッケージ一つから始め、Contract、DataState の順にパッケージを切り出します。一段上がるたびにその境界は `import` に表れ、検査器の受け持ちはアプリターゲットの内側（Semantic → Feature → Route → Shell）に狭まります。パッケージ管理は SPM 一つで行い、プロジェクトファイルは手で直さず XcodeGen の `project.yml`（または Tuist）から生成します。ターゲットのグラフがテキストでレビューされてこそ、層とターゲットに関する決定が PR に表れるからです。

**状態の所有。** 環境への注入も参照です。`@Environment(TodoStore.self) var store`（または `@EnvironmentObject var store: TodoStore`）があるファイルは `TodoStore` を参照しているので、Semantic Component には環境オブジェクトがあってはなりません。`@State`（または `@StateObject`）で Store を作るのは所有です。グローバルな Store は App Shell で、画面に限られた状態は Feature Block でだけ作ります。Route Surface が Store を作れば違反です。Feature は同じドメインのツリーの親から子へだけ組み立て（`today` → `today/mood`）、兄弟が共有する断片は Semantic Component に下ろします。

**観測モデル。** 配布対象が iOS 17・macOS 14・watchOS 10 以上なら `@MainActor` + `@Observable` が既定です（[Apple の移行ガイド](https://developer.apple.com/documentation/swiftui/migrating-from-the-observable-object-protocol-to-the-observable-macro)）。それより低い対象をサポートするなら `ObservableObject` + `@Published` を使います。二つのモデルはプロパティラッパーと更新の単位が違うので、一つのプロジェクトでは一つだけを使い、プロジェクトがもう一方に決めたなら、その決定をプロジェクトの制約として残し、キットの既定より優先させます。たとえば対象 OS を上げるまで `ObservableObject` に統一すると決めたアプリでは、その決定が基準です。

**並行性。** ビューが触る Store はすべて `@MainActor` です。目標の状態は、I/O を `actor {Name}Repository` に隔離してから結果をメインアクターの Store に戻し、モデルの構造体を `Sendable` に揃えることです。今このプロファイルを使っているアプリがすでにそうなっているという意味ではありません。Swift 6 の厳格な並行性検査は一度に有効にせず、`SWIFT_STRICT_CONCURRENCY = targeted` → `complete` → 言語モード 6 の順に有効にします（[Swift 6 の導入ガイド](https://developer.apple.com/documentation/swift/adoptingswift6)）。

**命名。** [Swift API Design Guidelines](https://www.swift.org/documentation/api-design-guidelines/) に従い、キットの既定と異なる点があります。enum の case と定数は `UPPER_SNAKE` ではなく lowerCamelCase（`static let graceDays`）です。画面の状態の値は `{Name}UiState`、状態の持ち主は `{Name}Store` で、モバイルでは ViewModel は状態の持ち主を指すので、値型にその名前を使いません。`Manager`・`Helper`・`Impl` の接尾辞は使いません。ファイル名は、持っている最上位の型と同じにします。

**トークン。** トークンの正本はリポジトリの `tokens.json` で、Swift のトークンファイルはその生成物です。ビューでは hex の色、システムフォント、raw の数値を使わず、alias の名前だけを使います。一時的な値には `/// @strata:token-exception {理由} until YYYY-MM-DD` で期限を付けます。

**導入の順序。** プロファイルの `layer-map.yaml.template` で `.strata/layer-map.yaml` を作り（`variant: mobile`）、`check-swift-layers.py --summary` で分類されていないファイルをゼロにしてから、`--all` で違反を見ます。違反は、今直すもの、決定とともに例外にするもの、`--write-baseline` で固定して新しいものだけを防ぐものに分けます。CI には `--all --style --ignore-known` を掛けます。テンプレートの一覧は[執行テンプレートの案内](../../../../profiles/frontend.swiftui/enforcement/README.md)にあります。

**プロファイルが既定でオンにするカード。** 「基盤からアプリシェルまでのフロントエンド層」と「デザイン値はトークンとバリアントから」の二枚が should として入ります。

**マーカー。** `///` のドキュメントコメントに残します: `/// @strata:layer Contract`。マーカーが何かは[レイヤーと命名](../../concepts/layers-and-naming.md)で説明しています。
