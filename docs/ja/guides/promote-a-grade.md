---
title: 等級を上げる
status: ready   # draft | ready — ready のページだけが公開されます
translated_from: 11d4cec1db94
---

# 等級を上げる

## 概要

この文書は、しばらく知らせるだけだった検査に、そろそろ実際に作業を止めさせたい人のためのものです。読み終えると、既存の欠落をベースラインとして除外し、実行記録を根拠に等級を一段階上げ、すぐには直せない違反を期限付きで先送りできるようになります。等級と検査グループが何かは [検査と等級](../concepts/grades-and-checks.md) にあります。

検査グループの等級は、`advisory`（記録だけ）→ `default`（理由と期限のあるオーバーライドがなければ失敗）→ `block`（常に失敗）の順に一段階ずつ上げます。上げる前に二つのことを整えます。導入前からあった欠落は**ベースライン**として保存して等級の外に置き、上げるかどうかは `kb enforce run` が vault に蓄積した**実行記録の数値**を見て決めます。上げた後にすぐには直せない違反は、**オーバーライド**に理由と期限を書いて先送りします。期限の過ぎたオーバーライドは効力を持ちません。

## 準備するもの

- [既存の検査器を包む](wrap-an-existing-checker.md) のとおりに `kb enforce run` で包み、しばらく実行してきた検査グループ。
- ガイダンスが生成されたプロジェクト。等級はプロジェクトの配置マニフェスト（`profile.yaml`）に書かれます。ガイダンスをコードリポジトリに置く embedded 配置ならリポジトリの `.strata/profile.yaml`、vault に置く detached 配置なら vault の `projects/<p>/strata/profile.yaml` です（[用語集](../glossary.md)）。

このページのキットコマンドは `"$STRATA_PYTHON" "$STRATA_KIT/…"` と書いています。二つの値は Claude Code のセッションならプラグインが設定し、セッションの外では `sh <plugin>/hooks/run.sh where` が示します([インストール](../getting-started/01-install.md))。

## 手順

1. **ベースラインを保存します。** ベースラインは「導入した日にすでにあった欠落」のリストです。その中の項目は等級を受けず、別に数えられます。検査ごとに自分のベースラインがあります。

   | 検査 | 保存するコマンド | 保存先 |
   |---|---|---|
   | カバレッジ（所有する仕様のないソース） | `"$STRATA_PYTHON" "$STRATA_KIT/kb" coverage-gate --project-dir <project> --write-baseline` | プロジェクトのガイダンスフォルダの `coverage-baseline.yaml` |
   | リンク（壊れたリンク、置き換えられた文書を指すリンク） | `"$STRATA_PYTHON" "$STRATA_KIT/kb" link-check --write-baseline` | `$STRATA_VAULT/.kb/link-baseline.json` |

   二つのコマンドは、それぞれ一行でどこに何件保存したかを知らせます。この数が「上げた後も等級を受けない古い欠落」の大きさです。

   ```text
   기준선 저장: <project>/.strata/coverage-baseline.yaml — 소유 명세 없는 소스 1개
   기준선 기록: 0건 → $STRATA_VAULT/.kb/link-baseline.json
   ```

   （一行目は「所有する仕様のないソース 1 件をベースラインに保存した」、二行目は「0 件をベースラインに記録した」という意味です。）

   カバレッジのベースラインに入ったファイルに仕様ができると、次の保存時にリストから外れます。リンクのベースラインはプロジェクトごとではなく vault 全体に一つで（`--project` と一緒には使えません）、直った項目は `link-check --shrink-baseline` で減らします。レイヤー検査器のような外部ツールは、そのツールのベースラインの方式（例: ArchUnit の許容違反数）をそのまま使います。

2. **数値を見ます。** `kb enforce run` は実行のたびに vault の `projects/<p>/measurements/violations.yaml` に一行を残します。各行には時刻、グループ、結果の種類（`violation`・`clean`・`checker_error`）、そのときの等級、終了コード、違反数、キットのリビジョンがあります。以下の二行は同じグループを二回実行した記録で、一行目は違反 2 件、二行目はきれいな実行です。

   ```text
   - {"at": "2026-12-07T13:49:24+00:00", "family": "layers", "kind": "violation", "grade": "advisory", "kit_revision": "<hash>", "command": "./lint.sh", "exit_code": 1, "count": 2, …}
   - {"at": "2026-12-07T13:49:24+00:00", "family": "layers", "kind": "clean", "grade": "advisory", "kit_revision": "<hash>", "command": "true", "exit_code": 0}
   ```

   上げるかどうかを判断するときに見るのは三つです。最近の実行が途切れずにあるか（実行されない検査は、上げても止められません）、違反数が 0 か減っているか、検査の失敗や判定不能がないか。`"$STRATA_PYTHON" "$STRATA_KIT/kb" enforce show` はいまの等級と記録の場所を、`"$STRATA_PYTHON" "$STRATA_KIT/tools/doctor.py" <project>` は最後の実行と記録数を表示します。

3. **一段階上げます。** ウィザードの `--enforce グループ=等級` で提案を作り直します。

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" recommend <project> --profile <id> --uses-vault yes \
       --enforce layers=default --apply
   ```

   すでに承認した提案書はそのまま残り、新しい提案が `.strata/kit/proposal.next.yaml` として隣にできます。読んだうえで名前を `proposal.yaml` に変え、`approved: true` にして承認し、`generate --apply` を実行するとマニフェストの `enforcement:` が変わります。ウィザードの提案・承認・生成の流れは [プロジェクトに導入する](set-up-a-project.md) と同じです。

   ```yaml
   enforcement:   # per rule family: advisory | default | block; undeclared = block
     layers: default
     naming: advisory
   ```

   等級を上げることはチームの働き方を変えることなので、[決定として記録](record-a-decision.md) します。`block` には、`default` でしばらくオーバーライドなしで過ごしてから上げます。

4. **オーバーライドを書きます。** `default` ですぐには直せない違反は、プロジェクトのガイダンスフォルダの `gate-overrides.yaml`（embedded なら `.strata/gate-overrides.yaml`）に残します。`check` と `key` で対象を指し、`reason` と `until` は必ず書きます。包んだ検査器のオーバーライドは `check: enforce`、`key: <グループ>` です。

   ```yaml
   overrides:
   - {check: enforce, key: naming, reason: "古いパッケージ名を整理中", until: 2026-12-31, by: alice}
   ```

   オーバーライドが効くと、検査の出力でそのグループは失敗ではなく、次のように `pass` と理由・期限付きで表示されます。

   ```text
   pass   enforce naming — 덮어씀: 古いパッケージ名を整理中 (~2026-12-31)
   ```

   期限が過ぎるとオーバーライドは効力を失って失敗が再び現れ、出力に「기한 지난 덮어쓰기」（期限切れのオーバーライド）と表示されます。理由や期限が欠けたオーバーライドは最初から効力がなく、「무효 덮어쓰기(사유·기한 필수)」（無効なオーバーライド。理由・期限は必須）と表示されます。`key` には `*` のようなパターンも使えます。`block` 等級にはオーバーライドが効きません。

## 終わったかを確認する

- マニフェストの `enforcement:` に上げた等級が書かれていて、`kb enforce show` が同じ等級を表示します。
- 上げた後の次の実行記録に、新しい等級（`"grade": "default"` など）が記録されています。
- 有効なオーバーライドにはすべて理由と期限があり、期限の過ぎたものは削除したか、新しい期限と理由で書き直しました。
- doctor の「理由と期限が必要なもの（default）」の節に、オーバーライドのない項目が残っていません。

## 次に読むもの

- [検査と等級](../concepts/grades-and-checks.md) — 三つの等級とベースラインが必要な理由
- [既存の検査器を包む](wrap-an-existing-checker.md) — 等級を上げる前の段階: 検査器を包んで記録を蓄積する
- [決定を記録する](record-a-decision.md) — 等級を上げた決定を残す
- [ハンドオフと再開](handoff-and-resume.md) — カバレッジの等級がセッション終了を止めるとき
