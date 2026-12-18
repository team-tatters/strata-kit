---
title: カード
status: ready
generated: true
---

# カード

> このページはソースから生成される — 手で編集しない。

推奨カードの一覧。must は交渉しない。should は理由を記録すれば外せる。may は助言。

| カード | 強度 | 主張 | 適用される場面 |
|---|---|---|---|
| `rec.architecture.no-layer-violation` | must | 宣言されたレイヤー方向にのみ依存し、検査器のブロックを回避しない。 | プロジェクトプロファイルがレイヤーマップを宣言している |
| `rec.data.soft-delete-only` | must | ドメインデータは物理削除せず、削除マークを付けて既定の照会から外す。 | 永続的なドメインエンティティ |
| `rec.decision.orchestrator-decisions-flow-to-records` | must | オーケストレーター(リレー・承認・フロー)で出た決定も、プロジェクトを担うセッションがレコードに残し、リレー・承認 id を出典に書く。 | Quilt や他のオーケストレーター下のセッション、クロスモデルレビュー |
| `rec.decision.record-immediately` | must | アーキテクチャ決定が下されたら同じセッションで記録する: `"$STRATA_PYTHON" "$STRATA_KIT/kb" decision add --slug … --topic … --decision … --reason …`。インデックスは手で直さない。 | 将来のコードを拘束するあらゆる選択：レイヤー、契約、データ配置、ポリシー |
| `rec.deploy.only-for-env-specific-verification` | must | ローカルで確認できることはデプロイで確認しない。デプロイ前に目的・事実と推定・戻し方を報告する。 | 共有環境：dev、stage、prod |
| `rec.handoff.pending-has-blocker` | must | ハンドオフの未決項目には blocker と unblocked_by を併記する。 | すべてのハンドオフと ledger close |
| `rec.kb.covers-owner` | must | 契約が依存するコードには所有文書(covers)が一つある。変えたらその文書を直すか、理由付きで doc_change: none を宣言する。 | ナレッジベースと covers 宣言のあるプロジェクト |
| `rec.kb.generated-views` | must | 生成ビュー(インデックス・DEC ノート・ノードページ・検索索引)は手で直さない。誤りは出典か生成器を直す。 | 共有ポリシーの generated_paths とインデックス manifest に記された全生成パス |
| `rec.kb.link-currency` | must | リンクはファイル名で、現行文書だけを指す。基準線を超える新しいリンク違反はセッション終了を止める。 | ウィキリンクを持つすべての vault 文書 |
| `rec.kb.session-records-in-vault` | must | ハンドオフ・ledger・タスク・オーダー・リレーパケットは vault に書き、コードリポジトリには書かない。 | すべてのプロジェクトのすべてのセッション |
| `rec.naming.follow-convention` | must | ファイルとシンボルの名前はこのガイダンスに書かれた規約に従い、規約が触れていない所は隣のコードの付け方に合わせる。外れるときは理由を書く。 | プロファイルに命名規約ファイルが含まれる |
| `rec.placement.minimal-strata-in-code-repo` | must | コードリポジトリには CI が実行する強制設定と .strata/profile.yaml ポインタだけを置く。指針・フック・記録はチームが kit を採用していなければ外に置く。 | 共有コードリポジトリ（業務領域）と他人がコミットするすべてのリポジトリ |
| `rec.process.confirm-before-state-change` | must | 状態を変える前(ファイル・コミット・デプロイ・削除・外部呼び出し)に目的・影響・戻し方を示して確認を取る。読み取りは例外。 | すべてのセッション、すべての実行モード |
| `rec.session.state-in-files` | must | 状態を変えるセッションは、アクティブタスク・進行状況・ハンドオフを会話ではなくファイル(ローカル active・vault)に置く。読み取り専用セッションは何も残さない。 | ファイルや外部の状態を変えるセッション(単一セッション・複数セッション・オーケストレーションのモード) |
| `rec.verify.evidence-not-impression` | must | 完了は証拠(テスト出力・終了コード・パス)と共にのみ報告し、検証できなかったこと、自分で決めたこと・指示と違うことをしたことは経緯とともに書く。 | すべてのタスク完了報告 |
| `rec.workflow.worktree-only-with-consent` | must | 単一のチェックアウトで作業し、並行できるなら必ずワークツリーを提案する(数は kb worktree plan、最大 4)。受諾後にのみ作り、追跡し、PR がマージされたら削除して報告する。 | 自動モードを含むすべてのモード |
| `rec.backend.cqrs-layers` | should | コードは L1 → LM1 → L2 → LM2 → L3 → Route の下方向にのみ依存する。コマンドとクエリは別経路。 | 複数の集約を持つ Spring 上の Kotlin または Java サービス |
| `rec.context.entry-view-budget` | should | すべてのセッションが行動前に読むものは 12KB 未満に保つ。 | すべてのプロジェクト |
| `rec.decision.extract-constraint` | should | 記録した決定がコードが従うべき規則（禁止呼び出し・必須パターン・レイヤー境界）を生むなら、同じセッションでその規則を決定 id を source にしてプロジェクトの constraint-registry に抽出する。規則が決定本文の中に留まらず、タスク仕様とレビューに届くためである。 | 決定本文がコード規則を含む決定レコード |
| `rec.frontend.design-contract` | should | 色・タイポ・間隔・角丸・モーションはデザイントークンで参照する。 | デザインシステムまたは共有 UI パッケージが存在する |
| `rec.frontend.layered-surfaces` | should | UIコードは Foundation → … → App Shell の層に分け、各層は表が許す層だけを参照する(表は一列ではなくグラフ)。データ取得は DataState に置き、ルート面は機能ブロックを組み立ててサーバーで先読みするだけで、ほかは所有しない。 | 画面が数枚以上あるか、共有コンポーネント群を持つアプリ |
| `rec.kb.document-roles` | should | 知識文書は現状の形を記しその場で更新する。企画文書は目標の形と実装レビューを持つ。アーカイブ文書（セッション・タスク・リレー）は証拠であり事後に編集しない。インデックスは生成物である。文書は役割を混ぜない。 | すべての vault 文書 |
| `rec.kb.update-in-place` | should | 知識文書はその場で直す。該当節を変え、updated と sources を記し、以前の状態は git 履歴にある。日付付きの新しい写し、文書内の変更履歴の追記、内容検討のない日付更新は更新ではない。 | 知識文書（現状） |
| `rec.session.split-at-task-boundary` | should | セッションは作業が完了するか形が変わる時、ハンドオフを書いた後に分ける。整理はコンテキストの約 75% で始め、作業・現在のエラー・編集中のファイルを守り、失敗した試行は結論だけ残す。二つの信号は単位を途中で切らずに分割を早める。会話が警告線（既定は約 40 万トークン、限界線は約 60 万、実測の裏付けのない出発値、ユーザー設定 session.restart_tokens・session.restart_limit）を超えたら、進行中の単位を仕上げて次の作業境界で、遅くとも限界線の前に分ける。試みが二度行き詰まったら三つ目の回避策を探さず、止まって実測した事実と選択肢を報告する。同じ仮説で二度失敗するとは、同じ原因推定に基づく二つの修正が同じ症状で失敗することである。このときハンドオフは確認した事実、確認できていない推定、捨てた仮説を分けて書く。 | 長いセッションと複数作業 |
| `rec.spec.desired-vs-as-built` | should | 要件と受け入れ基準は目標仕様に、現在の挙動は知識文書に置く。完了とは両者が一致することである。 | 企画文書のあるすべての機能作業 |
| `rec.structure.prepaid` | should | 変更コストを相殺する構造は最初から備える。今の規模が小さいからといってレイヤーを減らさない。 | 想定寿命が1年以上、またはデータを書き込むドメインが複数 |
