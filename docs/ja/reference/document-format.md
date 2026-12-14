---
title: 文書の形式
status: ready   # draft | ready — ready のページだけが公開されます
translated_from: 288878ad74a2
---

# 文書の形式

## 概要

vault に文書を自分で書くときや、エージェントが書いた文書のフロントマターが正しいかを確かめるときに引くページです。vault の Markdown 文書はすべて、先頭に YAML の欄であるフロントマターを置きます。セッション開始時に表示される[ヘッダー](../glossary.md)とは別物で、文書の種類と状態を書く欄です。すべての文書に必要なのは `title`・`type`・`created` の三つで、それ以外の必須項目は `type` によって決まります。このページでは、よく使う三種類の文書のフロントマターをまとめます。

- **知識文書**（仕様 `specification`、概念 `concept` など）は、いまどうなっているかを書き、その場で更新します。仕様と概念は、自分が正本であるコードを `covers` で指定します。
- **企画文書**（`planning`）は、外部から取り込んだ企画の原文です。原文は書き換えず、末尾の `## 구현 검토`（実装検討）節とフロントマターの `implementation` ブロックだけを更新します。
- **決定ノート**（`decision`）は、決定レコードから生成される人間向けの写しです。手では書きません。決定の正本は `decision add` が書く YAML レコードです。

必須項目は `_meta/taxonomy.yaml` が決め、値の形式はキットの[文書形式の正本](../../../core/docs/ja/knowledge-base/document-format.md)が決めます。

## 表

**すべての文書に共通の項目**

| 項目 | 必須 | 意味 |
|---|---|---|
| `title` | すべての文書 | 文書のタイトル |
| `type` | すべての文書 | 文書の種類。必須項目と本文の構成がこれで決まる |
| `created` | すべての文書 | 作成日、`YYYY-MM-DD` |
| `id` | 推奨 | 移動や改名でも変わらない文書 id |
| `project` | プロジェクトの文書 | プロジェクト名 |
| `status` | 種類による | 文書の状態。基本の流れは `draft → active → review-needed → superseded → archived` |
| `nodes` | 仕様・概念・決定・セッションなど | この文書が属する主題[ノード](../glossary.md)の id の一覧 |
| `sources` | 知識文書を更新するとき | 根拠となったセッション・タスクへのリンク |
| `updated` | 任意 | 最後に更新した日。`kb stamp` フックをインストールしていれば、そのフックが記入する（プラグインはこのフックをインストールしない） |
| `superseded_by` | `status: superseded` のとき | この文書を置き換えた文書 |
| `related` | 任意 | 言及関係のリンク。所有関係は `covers` に書く |
| `tags` | 任意 | `namespace/value` 形式を推奨（`project/shop-api`、`domain/refund`） |

**種類ごとの追加必須項目**

| `type` | 追加の必須項目 |
|---|---|
| `specification` | `status`, `nodes` |
| `concept` | `nodes` |
| `planning` | `project`, `status`, `nodes`, `source`, `implementation` |
| `decision` | `project`, `status`, `nodes` |
| `session` | `project`, `machine`, `nodes` |

**`covers` の四つのキー** — 仕様と概念だけが使います。

| キー | 入れるもの | 例 |
|---|---|---|
| `paths` | リポジトリ基準の相対パス。部分文字列で照合する | `service/order-api/src/main/kotlin/com/example/order/refund/` |
| `symbols` | クラス・関数の名前 | `RefundCalculationService` |
| `endpoints` | HTTP メソッドとパスの接頭辞 | `POST /v1/orders/{id}/refunds` |
| `tables` | テーブル名 | `refund_items` |

**企画文書の `implementation` ブロック**

| キー | 意味 |
|---|---|
| `status` | 実装検討の結果。`unreviewed`・`implemented`・`partial`・`diverged`・`not-implemented`・`superseded` のいずれか |
| `reviewed` | 最後に検討した日。`unreviewed` なら省略 |
| `spec` | この企画を反映した知識文書（現状仕様）へのリンク。あるときだけ |

**決定レコードの項目** — `decision add` が書く YAML の `decision:` 以下の項目です。

| 項目 | 埋めるオプション | 意味 |
|---|---|---|
| `id`, `date` | 自動 | `DEC-<日付>-<連番>` と記録した日 |
| `topic` | `--topic` | 主題 |
| `decision` | `--decision` | 決めたこと |
| `reason` | `--reason` | 理由 |
| `alternatives` | `--alternative`（繰り返し可） | 検討したが選ばなかった代替案と、選ばなかった理由 |
| `background` | `--background`（繰り返し可） | 参考にした概念と資料 |
| `affects` | `--affects`（繰り返し可） | この決定が影響するもの |
| `session`, `summary` | `--session`, `--summary` | 決定を下したセッションと一行の要約 |
| `nodes` | `--nodes` | 主題ノードの id |
| `supersedes` | `--supersedes` | この決定が置き換える以前の決定 |
| `verification_tier` | `--tier` | 検証の等級: `solo`・`self_verified`・`cross_verified` |
| `status`, `withdrawn_reason` | `decision withdraw` | 撤回したときだけ `withdrawn` と理由 |

## 補足

**`covers` は所有であって、言及ではありません。** 一つのコード表面を所有する文書は、ちょうど一つです。重なると検証が警告します。ファイル一つひとつではなく、モジュール・パッケージ・ルートの接頭辞のように移動に強い単位で書きます。言及するだけの関係は `related` に置きます。この区別があいまいになると、一つのファイルを複数の文書が所有することになり、変わったコードの所有文書を探す検査がノイズになります。書くのはコードのパスであって、コードを vault に移すわけではありません。

**コードを変えたのに文書を更新しないとき。** セッションまたはタスクの文書に `doc_change: none` と `doc_change_reason` を一緒に書きます。理由のない `none` は認められません。どちらも書かず、所有文書も更新しなければ、セッションを閉じるときに検査がそのノードの負債として記録します。

**企画文書の二つの状態。** フロントマターの `status` は企画そのものの状態（`requested`・`planned`・`in-progress`・`realized`・`on-hold`・`archived`）で、`implementation.status` はコードと照らし合わせた結果です。この二つは別の軸です。リリース済み（`realized`）の企画でもコードと異なることがあり、それが `diverged` です。`diverged` か `partial` なら、`## 구현 검토` の表に差分の行がなければなりません。表の列は `항목 | 기획 | 구현 | 차이 | 근거`（項目・企画・実装・差分・根拠）です。差分の判定方法は[企画と実装の乖離を判定する](../guides/judge-a-divergence.md)にあります。

**決定ノートは生成物です。** `decision add`・`supersede`・`withdraw` は、レコードを書くのと同じ実行の中で、vault の `projects/<プロジェクト>/decisions/` にノートを作り直します。ノートのフロントマターには `title`・`id`・`type: decision`・`project`・`status`・`created`・`aliases`・`source_record` が入ります。置き換えられた決定の `status: superseded` はレコードには保存せず、ほかのレコードの `supersedes` から導きます。ノートを手で直すと、次の生成で消えます。ノートがレコードと食い違っていれば `decision regen-index` で作り直し、決定の内容が誤っていたなら新しい決定で置き換えるか撤回します。決定を残す手順は[決定を記録する](../guides/record-a-decision.md)にあります。

**本文のルール。** 本文の見出しは `##` から使います。`#` はフロントマターの `title` と重なるからです。種類ごとの本文の節名は taxonomy の `body_sections` が決め、ハンドオフの骨組みのような生成器もそこから見出しを取ります。
