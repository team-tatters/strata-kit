---
title: Conventions Go CLI · démons
status: ready   # draft | ready — seules les pages ready sont publiées
translated_from: 4c7f91b2d786
---

# Conventions Go CLI · démons

## Résumé

Cette page s'adresse à qui construit en Go un outil en ligne de commande ou un démon qui tourne longtemps, et cherche comment découper les packages et ce qui en garde les frontières. Le profil est `cli.go`, et il est active : le vérificateur de ce profil a été exécuté sur un projet réel (un démon Go à plusieurs binaires) et en a laissé une trace. Cette trace vient d'exécutions directes du vérificateur, et non de la CI ; on y voit le nombre de violations diminuer au fil du temps.

Au lieu des six couches d'un service backend, un outil en ligne de commande ou un démon prend la forme **point d'entrée → cœur → adaptateurs**. Le groupe de couches `cli` (Core, Adapter, Entry) du fichier de règles du kit fait référence pour cette forme. L'idée est la même. Les adaptateurs (fichiers, réseau, processus externes, stockage) ne font que du contrôle simple, les packages du cœur les combinent pour faire le travail, et un seul endroit, `cmd/<binaire>`, choisit les implémentations et les assemble. Le cœur définit lui-même, sous forme de petites interfaces (ports), les fonctions dont il a besoin, et ne connaît pas les adaptateurs. Les adaptateurs ne se connaissent pas non plus entre eux.

Les frontières sont gardées par le compilateur (pas d'import circulaire), par `internal/` et par le modèle depguard du profil. Les usages Go pour les noms, les erreurs et le formatage sont les mêmes que dans [Conventions des services Go](go.md), qui renvoie vers la documentation officielle.

## Tableau

Ce que fait chaque package :

| Emplacement | Ce qu'il fait | Ce qu'il peut importer |
|---|---|---|
| `cmd/<binaire>` | Interprétation des options, lecture de la configuration, création et injection des adaptateurs, gestion des signaux, code de sortie | N'importe quoi |
| `internal/<fonctionnalité>` (cœur) | Le travail lui-même. Définit lui-même, sous forme de petites interfaces, les fonctions externes dont il a besoin | Les autres packages du cœur, la bibliothèque standard |
| `internal/adapters/<nom>` | La liaison avec l'extérieur — fichiers, réseau, processus, stockage —, contrôle simple uniquement | Les types définis par le cœur, la bibliothèque standard |

Le modèle depguard du profil (`.golangci.yml.template`) bloque ces deux règles :

| Règle | Ce qu'elle bloque |
|---|---|
| `adapters-stay-apart` | Un adaptateur qui importe un autre adaptateur ou `cmd` |
| `core-has-no-adapters` | Un package de `internal/` qui n'est pas un adaptateur et qui importe un adaptateur ou `cmd` |

`cmd/` n'a aucune règle : c'est l'endroit où l'on choisit et assemble les adaptateurs.

## Compléments

**Un `main` mince.** `cmd/<binaire>` est l'endroit où l'on assemble, pas celui où l'on travaille. Comme aucune règle de contrôle ne s'y applique, les frontières deviennent invisibles quand le travail s'y accumule. Dans un projet qui utilise réellement ce profil, le plus gros package de binaire a grossi jusqu'à des dizaines de milliers de lignes, et plusieurs fichiers y appelaient directement des adaptateurs. Ne gardez dans `main` que les options, la configuration, l'assemblage, les signaux et le code de sortie, et déplacez le reste dans les packages du cœur sous `internal/`. Si plusieurs binaires utilisent le même code, placez-le dans `internal/` et faites-le reprendre par chaque `cmd/`.

**`os.Exit` seulement dans `main`.** Le cœur et les adaptateurs renvoient des erreurs, et c'est `main` qui fixe le code de sortie. `os.Exit` saute les `defer` : appelé en profondeur, il empêche le code de nettoyage de s'exécuter.

**La durée de vie d'un démon.** Transformez les signaux en annulation de `context` avec `signal.NotifyContext`, et transmettez ce `context` au cœur. Toute goroutine qui tourne longtemps doit se terminer quand le `context` est annulé, et `main` attend qu'elles aient fini avant de sortir.

**Options et sous-commandes.** Si le `flag` standard suffit, utilisez-le. Ne choisissez une bibliothèque que lorsque les sous-commandes sont nombreuses et qu'il faut une aide et de l'autocomplétion, et n'en utilisez qu'une seule par projet.

**Journaux.** Unifiez-les sur une seule solution. Pour le nouveau code, le kit recommande le `log/slog` standard, qui produit des journaux structurés. Les packages du cœur reçoivent leur logger par injection et ne créent pas eux-mêmes de logger global.

**Code propre à une plateforme.** Les implémentations qui diffèrent selon le système d'exploitation se séparent par un suffixe de nom de fichier (`_windows.go`, `_darwin.go`) ou par une ligne `//go:build`. Les fichiers propres à chaque plateforme pour une même fonction restent dans le même package, et l'interface commune est définie du côté du cœur. La CI exécute la compilation et les tests sur chaque système d'exploitation pris en charge.

**Fichiers embarqués.** Les fichiers comme les gabarits, les écrans statiques ou la configuration par défaut s'embarquent dans le binaire avec `go:embed`. Placez les fichiers embarqués à côté du package qui les utilise.

**Tests.** `go test -race ./...` est la base, et les essais qui lancent plusieurs binaires ensemble vont dans un répertoire séparé (par exemple `e2e/`). Les fichiers de test (`*_test.go`) sont exclus par défaut des règles depguard (le `"!$test"` de `files`), parce que les tests peuvent utiliser un adaptateur comme doublure de test ; pour contrôler aussi les tests, retirez `"!$test"` des règles.

**Mettre en place le vérificateur.** Remplacez le `{{MODULE}}` du modèle par le chemin de module de `go.mod` et enregistrez le fichier sous le nom `.golangci.yml`. Un projet qui place ses adaptateurs ailleurs que dans `internal/adapters/` ne corrige que les chemins des deux règles. La première exécution fait apparaître les violations déjà présentes : répartissez-les entre celles à corriger et celles à garder en consignant la raison, puis réduisez-les peu à peu. En CI, branchez `go vet ./... && golangci-lint run ./... && go test -race ./...`. Le modèle est décrit dans le [guide des modèles d'application des règles](../../../../profiles/cli.go/enforcement/README.md).

**Consigner les résultats du contrôle.** Le modèle n'active que depguard : enveloppez-le avec `"$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family layers --count-regex '\(depguard\)' -- golangci-lint run ./...`, et seules les violations de couches sont comptées et laissées dans le vault. Voir [Envelopper un vérificateur existant](../../guides/wrap-an-existing-checker.md). Les commandes du kit de cette page s'écrivent `"$STRATA_PYTHON" "$STRATA_KIT/…"`. Dans une session Claude Code, le plugin définit ces deux valeurs ; hors session, `sh <plugin>/hooks/run.sh where` les affiche ([Installation](../../getting-started/01-install.md)).

**Cartes.** Ce profil n'active aucune carte par défaut. Pour un outil sans base de données, refusez dans la question d'adoption les cartes de stockage comme « Suppression logique uniquement », en consignant la raison.

**Marqueurs.** On les place dans le commentaire godoc, sans `@`. Un adaptateur indique ce qu'il enveloppe avec `// strata:adapter <bibliothèque>`. La couche d'un fichier s'écrit avec les noms du groupe `cli` du fichier de règles du kit, par exemple `// strata:layer Core`, `// strata:layer Adapter` ou `// strata:layer Entry`. Ce qu'est un marqueur est expliqué dans [Couches et noms](../../concepts/layers-and-naming.md).
