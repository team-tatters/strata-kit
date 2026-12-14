---
title: 企画と実装の乖離を判定する
status: ready   # draft | ready — ready のページだけが公開されます
translated_from: 1ad371225b15
---

# 企画と実装の乖離を判定する

## 概要

この文書は、企画文書とコードが食い違っているときに、どちらを信じるかを決めなければならない人のためのものです。読み終えると、判定の依頼を積み、四つのうち一つで判定し、判定に応じて次の作業を始められるようになります。

企画文書とコードが異なるとき、どちらが間違っているかは人が決めます。エージェントは証拠を集めて判定の依頼を積んでおくだけです。依頼はプロジェクトごとに一つのファイル（`$STRATA_VAULT/projects/<p>/_meta/divergence-inbox.yaml`）に集まり、人は四つの判定から一つを選びます。判定を記録するとその企画の検討日が今日に変わるので、すでに判定した変更のために再照合の依頼がまた出ることはありません。

## 準備するもの

- 乖離した企画文書（`type: planning`）の vault 内のパス。例: `projects/shop-api/planning/refund/partial-refund.md`。
- 乖離を示す証拠: コードの場所、テスト結果、画面。
- 判定する人。企画の漏れであれば企画文書のフロントマターにある `owner`、いなければあなたです。

このページのキットコマンドは `"$STRATA_PYTHON" "$STRATA_KIT/…"` と書いています。二つの値は Claude Code のセッションならプラグインが設定し、セッションの外では `sh <plugin>/hooks/run.sh where` が示します([インストール](../getting-started/01-install.md))。

## 手順

1. **依頼を積みます。** 仕様を書いている途中で（[機能仕様を書く](write-a-spec.md) の実装検討）差分を見つけると、エージェントが依頼を残します。自分で残すこともできます。

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" divergence add --project shop-api \
       --planning projects/shop-api/planning/refund/partial-refund.md \
       --diff "送料を返金しない" \
       --evidence "RefundCalculationService に送料の処理がない"
   ```

   ```text
   추가: DV-1
   ```

   出力の `DV-1`（「추가」は追加の意味）がこの依頼の番号で、判定するときにこの番号を使います。そのコードがいま行っていることを書いた仕様（as-built 仕様、[用語集](../glossary.md) の「現状仕様」）があれば、`--spec <パス>` を加えます。

   依頼はセッション終了時のカバレッジ検査からも生まれます。すでに実装済みの企画が担当するコードが変わると、検査が「再照合すること」の行を出し、`kb coverage-gate --divergence-inbox` で実行するとその行が同じファイルに判定の依頼として積まれます。

2. **待機中の依頼を見ます。**

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" divergence list --project shop-api
   ```

   ```text
   DV-1 [pending] projects/shop-api/planning/refund/partial-refund.md ↔ -: 送料を返金しない
   대기 1 · 전체 1 — $STRATA_VAULT/projects/shop-api/_meta/divergence-inbox.yaml
   ```

   一行が一つの依頼です。`↔` の左は企画文書、右はつながった仕様で、`-` は仕様を付けていないという意味です。最後の行の待機数（「대기」）が、まだ判定していない依頼の数です。`--all` は判定済みの依頼まで表示し、`"$STRATA_PYTHON" "$STRATA_KIT/kb" divergence count --project shop-api` は待機数だけを出します。

3. **判定します。** 四つのうち一つを選び、判定した人を書きます。

   | 判定 | 意味 | 次にすること |
   |---|---|---|
   | `consistent` 整合 | ファイルは変わったが、企画が述べる動作はそのままだ | なし。検討日だけが変わります |
   | `doc_stale` 文書が古い | コードが正しい | 企画文書や as-built 仕様をコードに合わせます（`strata.kb-update`、`strata.spec`） |
   | `plan_gap` 企画の漏れ | 企画がこのケースを見落としていた | 企画の所有者に補完を依頼し、答えを受け取ったら `strata.spec` で企画を直します |
   | `impl_defect` 実装の欠陥 | コードが間違っている | 実装を企画に合わせるバグタスクを起こします（`strata.order`） |

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" divergence judge --project shop-api DV-1 \
       --as impl_defect --by alice --note "送料返金のバグタスクにする"
   ```

   ```text
   DV-1 판정: 구현 결함 (alice, 2026-12-07) — 다음: 구현을 기획에 맞추는 버그 태스크를 연다 — strata.order
   ```

   出力末尾の「다음」（次）が、上の表の最後の列と同じです。判定だけでは作業は終わらないので、ここに書かれた作業を続けて起こします。

4. **企画文書の実装状態を直します。** 判定が変えるのは企画文書の `implementation.reviewed` を今日の日付にすることだけです。`implementation.status`（実装済み・一部実装・企画と異なる など）は、判定に合わせてエージェントが `strata.spec` の実装検討の段階で直します。上の例なら、実装の欠陥が直るまでは `diverged` が正しい値です。

### 判定が再照合の依頼を解消する仕組み

一度の判定で同じ質問が繰り返されなくなる理由は、検討日にあります。

- カバレッジ検査は、実装済み（`implementation.status: implemented`）と書かれた企画について、その仕様が担当するコードが検査期間（既定ではセッションを始めた日から）内に変わると、「実装済みなのにコードが変わった — 再照合」の行を出します。
- ただし、検討日（`implementation.reviewed`）がその期間の開始日と同じかそれより後の企画は、すでにそれらの変更と照合済みとみなして除きます。判定がこの日付を今日に動かすので、次のセッションではその後に生じた新しい変更だけを改めて尋ねます。
- 再照合の行は、プロジェクトの `coverage` 等級に従います。その等級が `default` や `block` なら、判定していない再照合がセッションの終了を妨げます。
- 判定は依頼ファイルにそのまま残ります。検査が同じファイルに新しい依頼を加えるときも、人が書いた判定は消しません。

## 終わったかを確認する

- `kb divergence count --project <p>` が 0 であるか、残った依頼ごとに判定する人が決まっています。
- 判定した企画文書の `implementation.reviewed` が判定した日で、`implementation.status` が判定と一致しています。
- 実装の欠陥ならバグタスクが、企画の漏れなら所有者に送った依頼が、文書が古いなら直した文書があります。

## 次に読むもの

- [仕様と収束](../concepts/specs-and-convergence.md) — 企画・目標仕様・as-built 仕様が一致していく過程
- [機能仕様を書く](write-a-spec.md) — 乖離を最初に見つけることになる実装検討の段階
- [等級を上げる](promote-a-grade.md) — 判定できていない依頼にセッション終了を止めさせるかどうかを決める
