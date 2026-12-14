---
title: "2. Tour du vault"
sidebar: { order: 2 }
status: ready   # draft | ready — seules les pages ready sont publiées
translated_from: af26042aa569
---

# 2. Tour du vault

## Ce que vous allez faire

Le script d'installation de la leçon 1 a créé un vault. Dans cette leçon, vous l'ouvrez et vous apprenez dans quel dossier
s'accumuleront les traces du projet `shop-docs`. Une fois cette répartition connue, vous comprendrez d'emblée ce que veut
dire l'agent, dans les leçons suivantes, quand il annonce « je vais écrire telle chose à tel endroit ». Cette leçon ne
modifie aucun fichier.

## À vous de jouer

Entrez dans le vault, faites-en un dépôt git, puis listez les dossiers du projet d'exemple sur deux niveaux de profondeur.
`git init` n'est pas obligatoire mais recommandé : l'historique de vos traces est conservé, et vous pouvez synchroniser le
vault avec d'autres machines.

```sh
$ cd "$STRATA_VAULT"
$ git init
$ find projects/shop-docs -maxdepth 2 | sort
```

## Ce que vous devez voir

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

Si vous voyez les trois dossiers `sessions`, `tasks` et `knowledge-base`, c'est réussi. Ils sont tous vides pour l'instant
et commenceront à se remplir à partir de la leçon suivante.

## Ce qui s'est passé

La place d'un projet répartit trois sortes de traces de nature différente.

| Place | Sorte de trace | Comment on la traite |
|---|---|---|
| `sessions/`, `tasks/` | **Journal de travail** — ce qui s'est passé ce jour-là | Écrit une fois, jamais corrigé, seulement allongé. Il sert plus tard de preuve pour « pourquoi avons-nous fait ça ? » |
| Les quatre catégories de `knowledge-base/` (domaine, architecture, guides, références), `overview.md` | **Documents vivants** — l'état actuel des choses | Un document par sujet, mis à jour sur place. Chaque modification cite comme source le journal de travail sur lequel elle s'appuie |
| Les index comme `_index.md` et la liste des décisions | **Index** — des listes tirées des deux précédents | Jamais modifiés à la main ; les outils les régénèrent |

Cette répartition est au cœur de strata-kit. Pour « qu'avons-nous fait la dernière fois ? », l'agent lit le journal de
travail ; pour « quelle est la politique de remboursement en ce moment ? », il lit les documents vivants. Comme les deux ne
se mélangent pas, une vieille note n'est jamais lue comme un fait actuel.

Vous pouvez laisser de côté les deux fichiers restants pour l'instant. `_meta/taxonomy.yaml` fixe les catégories et les
tags utilisés dans ce projet, et `toc.yaml` fixe l'ordre des documents de connaissance (la table des matières que lisent
les personnes). Vous pouvez commencer en les laissant tels que le modèle les a créés. Le premier sujet de `toc.yaml` sera ajouté par l'agent à la leçon 5.

Pourquoi les trois places sont réparties ainsi, et ce qui reste dans le dépôt de code, est expliqué plus en détail dans
[Où vivent les traces](../../concepts/where-records-live.md).

## En cas de blocage

- Si `projects/shop-docs` n'existe pas, c'est que vous avez installé sans `--project` à la leçon 1. Vous pouvez le créer
  maintenant ; les fichiers déjà présents ne sont pas écrasés.

  ```sh
  $ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" vault-init "$STRATA_VAULT" --project shop-docs
  ```

## Leçon suivante

[3. Créer les consignes](03-guidance.md) — créez le dépôt `shop-docs` et les fichiers de consignes que l'agent lira à
chaque session.
