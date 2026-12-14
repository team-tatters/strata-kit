---
title: "2. vault を見て回る"
sidebar: { order: 2 }
status: ready   # draft | ready — ready のページだけが公開されます
translated_from: af26042aa569
---

# 2. vault を見て回る

## このレッスンですること

レッスン 1 のインストールスクリプトが vault を作ってくれました。このレッスンではその中を開いてみて、`shop-docs`
プロジェクトの記録がどのフォルダに積み重なるのかを覚えます。この区分を知っておくと、以降のレッスンでエージェントが
「どこに何を書きます」と言ったとき、その意味をすぐに読み取れます。このレッスンではファイルを一つも変更しません。

## やってみる

vault に移動して git リポジトリにし、サンプルプロジェクトのフォルダを二階層の深さまで一覧します。`git init` は必須では
ありませんが推奨します。記録の履歴が残り、別のマシンと vault を揃えられるからです。

```sh
$ cd "$STRATA_VAULT"
$ git init
$ find projects/shop-docs -maxdepth 2 | sort
```

## こう表示されれば成功

```text
Initialized empty Git repository in ~/workspace/vault/.git/
projects/shop-docs
projects/shop-docs/_meta
projects/shop-docs/_meta/taxonomy.yaml
projects/shop-docs/_meta/toc.yaml
projects/shop-docs/knowledge-base
projects/shop-docs/knowledge-base/_index.md
projects/shop-docs/knowledge-base/architecture
projects/shop-docs/knowledge-base/domain
projects/shop-docs/knowledge-base/guides
projects/shop-docs/knowledge-base/references
projects/shop-docs/overview.md
projects/shop-docs/sessions
projects/shop-docs/tasks
```

`sessions`、`tasks`、`knowledge-base` の三つのフォルダが見えれば成功です。まだどれも空で、次のレッスンから中身が
入っていきます。

## 何が起きたか

一つのプロジェクトの場所は、性質の異なる三種類の記録を分けて収めます。

| 場所 | 記録の種類 | 扱い方 |
|---|---|---|
| `sessions/`、`tasks/` | **作業ログ** — その日に起きたこと | 一度書いたら直さず、積み重ねるだけです。後で「なぜそうしたのか」の根拠になります |
| `knowledge-base/` の四つの分類（ドメイン・アーキテクチャ・ガイド・リファレンス）、`overview.md` | **生きた文書** — いまどうなっているか | トピックごとに文書を一つ置き、その場で書き直します。直すたびに、根拠になった作業ログを出典として付けます |
| `_index.md` や決定一覧のような索引 | **索引** — 上の二つから作った一覧 | 手で直さず、ツールが作り直します |

この区分が strata-kit の中心です。エージェントは「前回は何をしたっけ」には作業ログを、「いま返金ポリシーはどうなって
いるか」には生きた文書を読みます。二つが混ざらないので、古いメモが現在の事実のように読まれることがありません。

残りの二つのファイルは、いまは触らなくてかまいません。`_meta/taxonomy.yaml` はこのプロジェクトで使う分類とタグを、
`toc.yaml` は知識文書の目次（人が読む目次）を決めます。テンプレートのまま始めれば十分です。`toc.yaml` の最初のトピックは、レッスン 5 でエージェントが加えます。

三つの場所がなぜこのように分かれているのか、コードリポジトリには何が残るのかは、[記録の置き場所](../../concepts/where-records-live.md)で
詳しく説明しています。

## 詰まったら

- `projects/shop-docs` がない場合は、レッスン 1 で `--project` を付けずにインストールしています。いまから作ることができ、
  既存のファイルは上書きされません。

  ```sh
  $ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" vault-init "$STRATA_VAULT" --project shop-docs
  ```

## 次のレッスン

[3. ガイダンスを作る](03-guidance.md) — `shop-docs` リポジトリを作り、エージェントがセッションごとに読むガイダンスファイルを作ります。
