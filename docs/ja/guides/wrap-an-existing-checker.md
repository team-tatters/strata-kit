---
title: 既存の検査器を包む
status: ready   # draft | ready — ready のページだけが公開されます
translated_from: 83e7fde33b14
---

# 既存の検査器を包む

## 概要

この文書は、プロジェクトにすでに検査器があり、その結果を strata-kit の等級と記録に結び付けたい人のためのものです。読み終えると、検査器を変更せずに包んで実行し、違反・クリーン・検査の失敗を区別して記録し、誤って残った記録を訂正できるようになります。

すでに使っている検査器（レイヤーテスト、dependency-cruiser、リント、プロジェクトの検査スクリプト）は変えずに、`kb enforce run` で包みます。包んだ検査器はこれまでどおり動きますが、実行のたびに結果が vault の記録ファイル（`projects/<p>/measurements/violations.yaml`）に一行ずつ蓄積され、違反が出たときに作業を止めるかどうかは、プロジェクトが決めた等級が決めます。クリーンな実行も記録されるので「実行されたが違反はなかった」と「実行されなかった」を区別でき、この数値があとで [等級を上げる](promote-a-grade.md) ときの根拠になります。

## 準備するもの

- ガイダンスが生成されたプロジェクトと `STRATA_VAULT`。記録は vault に書かれます。
- 包む検査器のコマンド。違反があるときにどの終了コードを返し、何を出力するかを知っている必要があります。
- その検査器が属する検査グループ（[用語集](../glossary.md)）の名前。通常は `layers`（レイヤーの依存）、`naming`（命名）、`rules`（そのほかのリントルール）、`boundaries`（データの境界）、`stages`（企画・デザインのような段階の検査）のいずれかです。

このページのキットコマンドは `"$STRATA_PYTHON" "$STRATA_KIT/…"` と書いています。二つの値は Claude Code のセッションならプラグインが設定し、セッションの外では `sh <plugin>/hooks/run.sh where` が示します([インストール](../getting-started/01-install.md))。

## 手順

1. **包んで実行します。** `--` の後ろに元のコマンドをそのまま書きます。`--count-regex` を指定すると、出力から違反数を読み取ります。最初の括弧のグループが数で、括弧がなければ一致した行数を数えます。

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family layers --count-regex '(\d+) violations' -- ./lint.sh
   ```

   等級が `advisory` なら違反があっても 0 で終わり、結果が記録されます。一行目が包んだ側が付けた要約（グループ、終了コード、違反数、記録の場所）で、その下には元の検査器の出力がそのまま出ます。

   ```text
   note   enforce layers — layers 위반 (exit 1, 2건) — 기록: $STRATA_VAULT/projects/shop-api/measurements/violations.yaml
   src/order/RefundController.kt -> order/infra: forbidden
   src/order/OrderView.kt -> order/infra: forbidden
   2 violations
   ```

   （一行目は「layers の違反（exit 1、2 件）— 記録先: …」という意味です。）等級が `block` か、宣言されていないグループなら、同じ結果が `BLOCK` の行と終了コード 2 になります。`default` なら `FAIL` の行と 2 になり、理由と期限のあるオーバーライドがあるときだけ通過します。

2. **何が違反かを伝えます。** 検査器が失敗する理由は違反だけではありません。起動できなかったり、設定が間違っていたり、途中で落ちたりすることもあります。そのため `kb enforce run` は、終了コードが `--violation-exit`（既定は `1`）に含まれるときだけ違反として数えます。`1-255` のように範囲で、`1,3` のようにリストで指定できます。`--violation-pattern` を指定すると、出力がその正規表現にも一致したときだけ違反になります。それ以外の失敗は等級に関係なく「検査の失敗」として記録され、失敗で終わります。`advisory` だからといって、壊れた検査器が通過として隠されることはありません。

3. **警告モードの検査器はパターンで捉えます。** 違反を出力しても 0 で終わる検査器（警告モードで動かす ArchUnit など）には、`--violation-exit 0` と `--violation-pattern` を一緒に指定します。0 で終わっても出力がパターンに一致すれば違反、一致しなければクリーンな実行です。パターンなしで `0` だけを指定すると、すべてのクリーンな実行が違反として数えられてしまうので、コマンドが拒否します。

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family layers \
       --violation-exit 0 --violation-pattern 'WARNING:' --count-regex 'WARNING:' -- ./gradlew archCheck
   ```

4. **何も検査しなかった実行を除外します。** `-q` のようなオプションで出力が隠されると、検査器が 0 で終わっても実際には何も評価していない場合があります。検査器が終わるたびに出す要約行を `--expect-pattern` で指定すると、その行のない実行はクリーンではなく「判定不能」として記録されます。

   ```text
   note   enforce layers — layers 판정 불가 — 선언이 코드와 맞지 않음 (깨끗함이 아님): 출력에 기대한 표식 'archCheck:' 이 없음 …
   ```

   （「layers 判定不能 — 宣言がコードと合っていない（クリーンではない）: 出力に期待した印 'archCheck:' がない」という意味です。）判定不能は違反と同じく等級に従います。`advisory` は警告付きで通過し、`default`・`block` は失敗します。

5. **フック・CI・スクリプトにそのまま入れます。** いま検査器を呼んでいる場所（git フック、CI のステップ、プロジェクトの実行スクリプト）で、元のコマンドの前に `"$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family <グループ> … --` を付けるだけです。プロファイルの `enforcement/README.md` に、そのプロファイルの検査器を包むコマンドの例があります。

6. **誤って残った記録は訂正します。** 記録ファイルは追記するだけです。試しに実行した記録のように誤って残ったものは、書き換えたり削除したりせず、その記録の時刻とグループを指す訂正を追記します。時刻は記録ファイルの `at` の値をそのまま使います。

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" enforce correct --family layers --at 2026-12-07T13:49:24+00:00 \
       --as void --reason "偽の検査器で試した記録"
   ```

   `--as` は `violation`（このときは `--count` で数も一緒に）、`clean`、`void` のいずれかで、`--reason` は必ず書きます。記録を読む側は、訂正を反映した値を見ます。

7. **結果を見ます。** 包んだ検査器が意図した等級で動いているかは `"$STRATA_PYTHON" "$STRATA_KIT/kb" enforce show` で確認します。このプロジェクトの等級の宣言と記録ファイルの場所を表示します。

   ```text
   enforcement: layers advisory · undeclared families: block (coverage: advisory)
   ledger: $STRATA_VAULT/projects/shop-api/measurements/violations.yaml
   ```

   検査器が実際に動いているかは `"$STRATA_PYTHON" "$STRATA_KIT/tools/doctor.py" <project>` で確認します。最後の検査器の実行とその結果、記録数、検査器がインストールされているかを、ほかの点検項目と一緒に表示します。

   ```text
   - [enforcement] 마지막 검사기 실행 2026-12-07 — violation (layers)
       근거: projects/shop-api/measurements/violations.yaml 기록 7건, kit <hash>
   ```

## 終わったかを確認する

- 検査器を一度実行したあと、`violations.yaml` にその実行の行があります。クリーンな実行なら `kind` が `clean` です。
- わざと壊したコマンド（存在しないパスなど）を包むと、等級に関係なく「検査の失敗」で終わります。
- doctor の enforcement の項目が、最後の実行日を表示します。

## 次に読むもの

- [検査と等級](../concepts/grades-and-checks.md) — なぜ検査器を変えずに包むのか
- [等級を上げる](promote-a-grade.md) — 次の段階: 蓄積した数値で等級を上げる
- [コマンド一覧](../reference/cli.md) — `kb enforce` のすべてのオプション
