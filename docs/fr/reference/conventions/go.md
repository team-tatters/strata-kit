---
title: Conventions des services Go
status: ready   # draft | ready — seules les pages ready sont publiées
translated_from: 417944c3b16f
---

# Conventions des services Go

## Résumé

Cette page s'adresse à qui construit un service backend en Go et cherche comment faire apparaître les couches sous forme de packages et ce qui en garde les frontières. Le profil est `backend.go-service`, et il est encore draft : les documents, les règles et le modèle de contrôle des imports existent, mais il n'a encore jamais été exécuté sur un projet réel. Les outils en ligne de commande et les démons utilisent un autre profil (`cli.go`), décrit à part dans [Conventions Go CLI · démons](cli-go.md).

En Go, l'unité d'encapsulation est le package. Les couches apparaissent donc sous forme de **chemin de package** sous `internal/`. Chaque couche a un répertoire (`kit`, `platform`, `dataservice`, `coordinate`, `usecase`, `handler`), et une préoccupation (un domaine ou une partie de domaine) y est un package. Comme les couches sont des packages, le compilateur et le contrôle des imports tiennent le sens. On ne crée pas d'avance une interface pour chaque struct ([organisation des modules](https://go.dev/doc/modules/layout)).

La disposition qui place un package par domaine et y fait apparaître les couches sous forme de **fichiers de rôle** (`store.go`, `command.go`, `query.go`, `usecase.go`, `http.go`) n'est pas la disposition par défaut. Un projet qui porte déjà ainsi son stockage et ses cas d'usage conserve telle quelle cette disposition, avec ses propres règles d'import. Qu'une disposition existe se décide d'après ce que le code contient déjà : un projet qui n'a qu'un fichier d'entrée et de la configuration, ou dont tout est posé à plat dans un seul package, est considéré comme sans disposition et se dispose selon le tableau ci-dessous. On écrit lequel des deux cas s'applique dans `.strata/layer-map.yaml` avant la première modification.

Les rôles se répartissent comme dans les autres langages. La Couche d'accès aux données (L2) ne fait que du contrôle de données simple et n'ouvre pas elle-même de transaction. La Couche de composition des cas d'usage (L3) regroupe plusieurs appels, calcule, met le résultat en forme de réponse et ouvre la transaction de l'ensemble à enregistrer d'un seul coup.

Les frontières sont gardées par le compilateur (pas d'import circulaire), par le répertoire `internal/` et les identifiants en minuscules, et par les règles `depguard` qui regardent les imports entre packages de couche. Aucun linter ne sait distinguer deux services d'un même package qui s'utilisent l'un l'autre : cette frontière-là se tient en revue. Les règles complètes se trouvent dans le [document du profil Go](../../../../profiles/backend.go-service/docs/fr/backend-go.md).

## Tableau

Les couches apparaissent ainsi :

| Couche | En Go | Exemple de nom |
|---|---|---|
| Couche de composants sans dépendance (L1) | Package `internal/kit`, un package par technologie externe qui l'enveloppe | `PageRequest`, `func Convert(...)` |
| Couche de base partagée (LM1) | `internal/platform` — pool de base de données, aide de transaction, configuration | `NewPool`, `WithTx` |
| Couche d'accès aux données (L2), niveau inférieur | Le store de `internal/dataservice/<préoccupation>` — stockage qui enveloppe les fonctions de requête générées par sqlc | `type store struct{ q *db.Queries }` |
| Couche d'accès aux données (L2), niveau supérieur | Les types de service du même package | `order.CommandService`, `order.QueryService` |
| Couche de coordination du domaine (LM2) | `internal/coordinate/<préoccupation>` | `PaymentCoordinator` |
| Couche de composition des cas d'usage (L3) | `internal/usecase/<préoccupation>` | `CommandCompositeService` |
| Couche d'entrée des requêtes (Route) | `internal/handler`, `cmd/<app>` | `func (h *Handler) CreateOrder(w, r)` |

Les outils qui gardent chaque frontière :

| Quoi | Outil | État actuel |
|---|---|---|
| Dépendances circulaires | Compilateur | En place |
| Exposition hors du package | Identifiants en minuscules, `internal/` | En place |
| Sens des couches, imports entre packages au sein de `dataservice`, de `coordinate` et de `usecase`, `handler` qui ne doit importer que `usecase`, `kit` qui ne doit rien importer de ce module | `depguard` (golangci-lint) | Modèle dans le kit — s'installe avec `"$STRATA_PYTHON" "$STRATA_KIT/tools/install_checks.py" . --set MODULE=<chemin du module> --apply`. Un projet qui conserve la disposition en fichiers de rôle ajoute `--choice depguard-rolefiles` |
| Références entre deux services d'un même package | Aucun | Revue |
| Formatage, analyse statique, tests | `gofmt`, `go vet`, `staticcheck`, `go test ./...` | En place |

## Compléments

**Noms.** Le nom du package donne le contexte : ne le répétez pas dans les noms. On écrit `order.CommandService`, et non `order.OrderService` ([noms de packages](https://go.dev/blog/package-names)). La couche est dans le chemin : ne la répétez pas non plus dans le nom du package (`dataservice/order`, et non `dataservice/orderdata`). Le niveau inférieur (`store`) est un type en minuscules, pour que les cas d'usage et les handlers ne puissent pas l'utiliser directement. Les autres packages n'utilisent que les types de service, les entités et les types de modèle. `internal/kit` ne contient que des briques cohérentes ; ne le laissez pas devenir un package `util` fourre-tout.

**Propriétaire des tables.** Un package de service de données porte le nom d'une préoccupation, et non celui d'une table, et les tables qui servent une même préoccupation peuvent partager un package. Chaque table a exactement un propriétaire, et aucun autre package ne la lit ni ne l'écrit. Le schéma se tient en un fichier par table (`<table>.sql` ou `<table>.hcl`), quel que soit le regroupement dans le code.

**Code généré par sqlc.** sqlc exporte toujours `Queries` et les types de modèle en majuscules, et aucune option ne les met en minuscules. Pour que les autres packages ne puissent pas utiliser directement le code généré, placez-le dans un `internal/` sous le package de service de données, comme `internal/dataservice/order/internal/db`. La règle `internal` de Go bloque alors à la compilation tout import venant de l'extérieur de ce package.

**Des interfaces petites, du côté de qui les utilise.** L'usage Go « accepter des interfaces, renvoyer des structs » ([Code Review Comments](https://go.dev/wiki/CodeReviewComments#interfaces)) est précisément le principe de propriété des ports. Un seul endroit, `cmd/<app>/main.go`, construit les implémentations et les passe. On ne crée d'interface qu'aux frontières où l'on échange l'implémentation contre une doublure de test ou une autre implémentation. C'est pourquoi `store` est une struct et non une interface. La phrase « le Repository est l'implémentation d'une interface » du fichier de règles du kit relève de la liaison JVM et ne s'applique pas à Go.

**Autres préoccupations.** Les packages `dataservice` ne s'importent pas entre eux, ni les packages `coordinate` entre eux, ni les packages `usecase` entre eux. Un cas d'usage n'atteint une autre préoccupation que vers le bas. Il appelle le service de données de cette préoccupation, ou passe par une combinaison (le `<Concern>Coordinator` de `coordinate/<préoccupation>`) que les deux cas d'usage appellent. On ne passe pas un cas d'usage à un autre sous forme d'interface pour contourner cette interdiction : on descend la partie partagée dans une combinaison.

**Construire un type.** Hors de son propre package, un type se construit par son constructeur (`New<Type>(...)`), et non par un littéral de struct. Quand on ajoute une dépendance à un type déjà utilisé, l'assemblage existant doit continuer à fonctionner sans être modifié. Le constructeur fournit une valeur par défaut, ou le type la tire de ce qu'il détient déjà. En effet, un littéral de struct auquel il manque un champ compile en Go et n'échoue qu'à l'exécution.

**Transactions.** Les méthodes du `CommandService` de L2 n'ouvrent pas elles-mêmes de transaction : elles s'exécutent dans la transaction qu'on leur passe. Le cas d'usage (`usecase/<préoccupation>`) ouvre l'ensemble avec `platform.WithTx` et y appelle plusieurs fonctions de L2. Côté lecture, le `QueryService` peut renvoyer directement le résultat d'une requête sqlc, sans avoir à passer par les types d'entité. Ce qu'un handler reçoit et renvoie, ce sont des types définis à cette fin, et non des entités.

**Erreurs et context.** Suivez l'usage Go qui renvoie l'échec comme une valeur. Enveloppez l'erreur en y ajoutant du contexte (`fmt.Errorf("place order: %w", err)`), et laissez les erreurs que l'appelant doit distinguer vérifiables par `errors.Is` et `errors.As` ([erreurs de Go 1.13](https://go.dev/blog/go1.13-errors)). `context.Context` se reçoit en premier argument et ne se range pas dans une struct ([Code Review Comments](https://go.dev/wiki/CodeReviewComments#contexts)).

**Consigner les résultats du contrôle.** Enveloppez le linter installé, comme dans `"$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family layers -- golangci-lint run ./...`, et chaque exécution laisse son résultat dans le vault. Voir [Envelopper un vérificateur existant](../../guides/wrap-an-existing-checker.md). Les commandes du kit de cette page s'écrivent `"$STRATA_PYTHON" "$STRATA_KIT/…"`. Dans une session Claude Code, le plugin définit ces deux valeurs ; hors session, `sh <plugin>/hooks/run.sh where` les affiche ([Installation](../../getting-started/01-install.md)).

**Cartes que le profil active par défaut.** Comme il s'agit d'un service doté d'un stockage, la carte « Suppression logique uniquement » est proposée déjà activée dans la question d'adoption.

**Marqueurs.** En Go, on les place dans le commentaire godoc, sans `@`. La couche d'un fichier s'écrit `// strata:layer L2`, et quand on précise aussi le nom du service, `// strata:port L2-QueryService`. Ce qu'est un marqueur est expliqué dans [Couches et noms](../../concepts/layers-and-naming.md).
