---
title: 用語集
status: ready   # draft | ready — ready のページだけが公開されます
translated_from: 42ebb5684d8e
---

# 用語集

## 概要

文書を読んでいて見慣れない言葉に出会ったときに引くページです。日本語の用語を五十音順に、続けて英語の用語をアルファベット順に、一行ずつ定義します。一行で足りないときは、右の列の文書で詳しく読めます。

## 表

| 用語 | 意味 | 詳しく |
|---|---|---|
| アクティブファイル | 進行中のセッションの状態を書くマシンごとのファイル（`.strata/local/active/`）。ヘッダーに出る次にやることはここから来ます | [ハンドオフと再開](guides/handoff-and-resume.md) |
| アダプター | コアから生成され、特定のアプリが読むファイル。Claude Code プラグイン、Codex バンドル、`AGENTS.md`・`CLAUDE.md` | [全体像](concepts/overview.md) |
| 圧力シナリオ | スキルごとに置いた試験。スキルなしで動かすとエージェントが手順を飛ばし、スキルがあれば手順に従うことを確かめます | [スキルと作業の流れ](concepts/skills-and-flow.md) |
| 入口スキル | すべてのセッションが最初に通るスキル `using-strata`。ヘッダーを表示し、作業を担当のスキルへ振り分けます | [スキルと作業の流れ](concepts/skills-and-flow.md) |
| 受け入れ基準 | 作業が終わったときに真でなければならない条件。目標仕様に、項目ごとに証拠と一緒に書きます | [機能仕様を書く](guides/write-a-spec.md) |
| オーダー | 承認された仕様を、レイヤー・ワーカーごとのタスクファイルに分けた作業指示 | [スキルと作業の流れ](concepts/skills-and-flow.md) |
| オーバーライド | default 等級の失敗を、理由と期限を書いて一時的に通す記録。期限が過ぎると効力を失います | [検査と等級](concepts/grades-and-checks.md) |
| ガイダンスウィザード | プロジェクトを診断してカードを提案し、承認を受けてからガイダンスファイルを作るツール（`tools/wizard.py`） | [最初のプロジェクトにガイダンスを作る](getting-started/02-first-project.md) |
| 乖離の判定 | 企画とコードが違うときに人が選ぶ四つの判定: 整合、文書が古い、企画の漏れ、実装の欠陥 | [企画と実装の乖離を判定する](guides/judge-a-divergence.md) |
| カバレッジゲート | セッションを閉じるとき、変わったコードを所有する仕様と照らし合わせ、所有する仕様も `doc_change` の宣言もない変更を数える検査 | [仕様と収束](concepts/specs-and-convergence.md) |
| 企画バンドル | 外部の企画ソースを、原文、根拠（事実リスト・対照表）、整理版に分けて収めたフォルダ | [機能仕様を書く](guides/write-a-spec.md) |
| 基本ルール | すべてのプロジェクトが従う八枚の must カード（constitution）。ウィザードはこれをオフにしません | [カードと基本ルール](concepts/cards-and-constitution.md) |
| 決定ノート | 決定レコードから生成され、vault の `decisions/` に置かれる人向けの写し。手で直しません | [記録の置き場所](concepts/where-records-live.md) |
| 決定レコード | アーキテクチャ上の決定を一件だけ収めたファイル。決定 CLI でのみ書き、変えるときは新しい決定で置き換えるか撤回します | [決定を記録する](guides/record-a-decision.md) |
| 検査グループ | まとめて等級を受けるルールの束。`layers`、`naming`、`rules`、`coverage`、`links`、`stages`、`boundaries` があります | [検査と等級](concepts/grades-and-checks.md) |
| 現状仕様 | いまのコードが実際に何をしているかを書いた知識文書（as-built）。コードが変わるたびにその場で直します | [仕様と収束](concepts/specs-and-convergence.md) |
| コア | ツールに依存しない方法論そのもの。基本ルール、推奨カード、役割、レイヤー・命名ルール、スキル、文書が入っており、アダプターはここから作られます | [全体像](concepts/overview.md) |
| コンテキスト圧縮（コンパクション） | アプリが長い会話を縮めること。その直前にフックが進行状態をファイルに残します | [ハンドオフと再開](guides/handoff-and-resume.md) |
| 再照合 | 実装済みと書かれた企画なのにそのコードが変わり、企画とコードを照らし合わせ直す必要がある状態 | [企画と実装の乖離を判定する](guides/judge-a-divergence.md) |
| 採用型カード | ウィザードが採用するかを尋ね、採用するとそのプロジェクトで must になるカード | [カードと基本ルール](concepts/cards-and-constitution.md) |
| 実装検討 | 企画文書の末尾の節と `implementation` ブロック。企画がコードにどう実装されたかを項目ごとに書きます | [仕様と収束](concepts/specs-and-convergence.md) |
| 収束 | 目標仕様と現状仕様が一致すること。strata-kit での「完了」の意味です | [仕様と収束](concepts/specs-and-convergence.md) |
| 条件付きカード | vault を使うかどうかのようなプロジェクトの事実が当てはまれば、尋ねずに must としてオンになるカード | [カードと基本ルール](concepts/cards-and-constitution.md) |
| 推奨カード | ルール一つを、主張、強度、適用条件、根拠、反例、検証方法で書いたファイル | [カードと基本ルール](concepts/cards-and-constitution.md) |
| スキル | エージェントが従う手順。段階ごとに残す証拠があり、検証項目が真になって初めて終わります | [スキルと作業の流れ](concepts/skills-and-flow.md) |
| 生成ビュー | 索引、決定ノート、ノードページ、検索インデックスのように、元の記録から作られる文書。手で直しません | [記録の置き場所](concepts/where-records-live.md) |
| 知識ベースエンジン | vault を読み書きするコマンドラインツール `kb` と、同じ機能を持つ MCP サーバー。検索、ゲート、決定 CLI を含みます | [全体像](concepts/overview.md) |
| 着手宣言 | オーダーを始める前に「いまこのマシンのこのセッションが作業している」とオーダーファイルに書いておくこと。別のセッションが同じ作業を重ねてしないようにします | [ツアー: タスクと実装](tour/common/07-task-and-build.md) |
| 等級 | 検査の結果が作業を止める強さ。advisory（知らせるだけ）、default（オーバーライドがなければ止める）、block（常に止める） | [検査と等級](concepts/grades-and-checks.md) |
| ノード | 人が読む目次の主題の単位。仕様、決定、セッションの記録を一つの画面に集める鍵です | [文書の形式](reference/document-format.md) |
| ハーネス | Claude Code・Codex のように、エージェントを動かすアプリ | [ほかのアプリで使う](guides/other-harnesses.md) |
| 配置 | Tier P をコードリポジトリの中（embedded）に置くか、vault の中（detached）に置くかの選択 | [記録の置き場所](concepts/where-records-live.md) |
| 配置マニフェスト | プロジェクト id、配置、検査グループの等級を書く Tier P のファイル `profile.yaml` | [記録の置き場所](concepts/where-records-live.md) |
| ハンドオフ | セッションを閉じるときに vault に残す記録。終えた作業、進行中の作業とそれが止まっている理由、決定、注意点が入ります | [ハンドオフと再開](guides/handoff-and-resume.md) |
| フック | セッション開始、コンテキスト圧縮の直前、ファイル編集のような決まった瞬間に、アプリが自動で実行するコマンド | [ハンドオフと再開](guides/handoff-and-resume.md) |
| プロファイル | スタックごとにまとめたカードの選択、レイヤーマップ、検査器のテンプレート、規約。active と draft があります | [プロファイル一覧](reference/profiles.md) |
| ベースライン | 導入した時点ですでにあった問題の一覧。ベースライン内の問題は等級を受けず、新しい問題だけを数えます | [検査と等級](concepts/grades-and-checks.md) |
| ヘッダー | セッション開始時に表示される数行。プロジェクト、must カード、次にやること、最後のハンドオフを示します | [最初のセッション](getting-started/03-first-session.md) |
| マーカー | ファイルのレイヤーやドメインを書くコメント（`@strata:layer L2`）。いまは人が読み、検索するためのものです | [レイヤーと命名](concepts/layers-and-naming.md) |
| 目標仕様 | 作りたいものの目標、範囲、証拠付きの受け入れ基準、制約、差分リスト | [仕様と収束](concepts/specs-and-convergence.md) |
| 役割 | 作業を分担する単位。builder、worker、reviewer、supporter、operator、librarian の六つがあります | [スキルと作業の流れ](concepts/skills-and-flow.md) |
| レイヤー | コードが担う役割によって分けた層。レイヤー間には参照してよい方向が決まっていて、検査器がその方向を守らせます | [レイヤーと命名](concepts/layers-and-naming.md) |
| レイヤーマップ | プロジェクトのパスごとにレイヤーを書いたファイル（`.strata/layer-map.yaml`）。フックと検査器はマーカーではなく、このマップとパスでレイヤーを判断します | [レイヤーと命名](concepts/layers-and-naming.md) |
| `covers` | 現状仕様が、自分が正本であるコードの表面（パス、シンボル、エンドポイント、テーブル）を書く欄。一つの表面の所有者は一つだけです | [仕様と収束](concepts/specs-and-convergence.md) |
| detached | Tier P を vault に置き、コードリポジトリには何もコミットしない配置 | [チームのリポジトリで一人で使う](guides/use-in-a-team-repo-alone.md) |
| `doc_change: none` | コードは変えたが形は変わらないので文書を直さなかった、というセッションの宣言。必ず理由が要ります | [仕様と収束](concepts/specs-and-convergence.md) |
| embedded | Tier P をコードリポジトリの `.strata/` に置く既定の配置 | [記録の置き場所](concepts/where-records-live.md) |
| frontmatter | 文書の先頭にある YAML の欄（フロントマター）。文書の種類と状態を書きます。セッションを開いたときに表示されるヘッダーとは別のものです | [文書の形式](reference/document-format.md) |
| ledger | 複数のセッションが順に書き足していく進行記録のファイル（レジャー）。閉じるときに次のセッションを指定します | [ハンドオフと再開](guides/handoff-and-resume.md) |
| MCP | アプリが外部のツールを呼び出す標準的な方式。知識ベースエンジンも MCP サーバーとして同じ機能を提供します | [ほかのアプリで使う](guides/other-harnesses.md) |
| must · should · may | カードの強度。must は交渉せず、should は理由を添えてオフにでき、may は助言です | [カードと基本ルール](concepts/cards-and-constitution.md) |
| no-go | カバレッジゲートの等級が解消されず、セッションを完了として閉じられない状態 | [仕様と収束](concepts/specs-and-convergence.md) |
| Tier L · P · V | ファイルが置かれる三つの場所。L はマシンごとに異なる揮発性の状態、P はプロジェクトのガイダンス、V は vault の履歴と成果物 | [記録の置き場所](concepts/where-records-live.md) |
| vault | セッションの記録、タスク、知識文書、計測が積み重なるプレーンな Markdown フォルダ。エンジンは `STRATA_VAULT` で見つけます | [記録の置き場所](concepts/where-records-live.md) |
