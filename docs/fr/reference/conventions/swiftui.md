---
title: Conventions SwiftUI
status: ready   # draft | ready — seules les pages ready sont publiées
translated_from: be4d97bc2115
---

# Conventions SwiftUI

## Résumé

Cette page s'adresse à qui construit une application avec SwiftUI et cherche dans quelle couche placer un type et où mettre l'état. Une application SwiftUI utilise le profil `frontend.swiftui`. Ce profil est active : les documents, les règles et les modèles de vérificateur existent, et le vérificateur du profil a été exécuté sur un projet réel et en a laissé une trace.

Les couches sont les mêmes huit que sur le web (Foundation → … → App Shell), avec les mêmes sens de référence. Ce qui change, c'est le critère qui fixe la couche. En Swift, on la fixe par **le rôle du type que contient le fichier**, et non par le répertoire ; les fichiers restent où ils sont et sont classés par rôle dans `.strata/layer-map.yaml`. La référence pour l'application des règles est le compilateur. Chaque couche que vous remontez dans un package SPM local fait apparaître sa frontière sous forme d'`import`, que le compilateur bloque, et le vérificateur de références de types (`check-swift-layers.py`) ne s'occupe que du sens entre fichiers à l'intérieur d'un même module.

Le propriétaire de l'état est le Feature Block. Créer les Store et les placer dans l'environnement se fait en un seul endroit, l'App Shell. Les noms suivent les Swift API Design Guidelines, et quand ils se heurtent aux règles de base du kit, l'usage Swift l'emporte. Les règles complètes se trouvent dans le [document du profil SwiftUI](../../../../profiles/frontend.swiftui/docs/fr/frontend-swiftui.md) et dans l'[explication des couches mobiles](../../../../core/docs/fr/architecture/frontend-mobile.md).

## Tableau

Ce qu'est chaque couche en Swift :

| Couche | En Swift | Signes distinctifs | Interdit |
|---|---|---|---|
| Foundation | Enums de tokens, `Shape` purs, constantes | `enum {Name}Tokens`, `static let` uniquement | Modèles observables, I/O, vues |
| Contract | Modèles `Codable`, valeurs d'état d'écran, règles de calcul pures, protocoles de port | Types valeur, `import Foundation` uniquement | Import de SwiftUI, le nom `ViewModel` |
| DataState | Propriétaires d'état sur l'acteur principal et I/O | `@MainActor @Observable final class {Name}Store`, `{Name}Repository` | Rendu de vues, référence au Store d'un autre domaine |
| Primitive UI | Vues de design system qui ne connaissent aucun domaine | `public struct {Name}: View` dans un package séparé | Modèles de domaine, Store |
| Semantic Component | Vues qui ne dessinent que les props reçues | `struct {Domain}{Purpose}View`, aucun objet d'environnement | Accès à un Store, création de Store |
| Feature Block | Propriétaire de l'état d'un fragment d'écran | `struct {UseCase}View` qui détient un Store | Référence à la Feature d'un domaine frère |
| Route Surface | Points d'entrée `TabView` et `NavigationStack`, interprétation des liens profonds | `MainTabView`, `{Flow}Flow` | Création et référence de Store |
| App Shell | `@main`, création des Store globaux et injection dans l'environnement | `{Name}App`, `{Name}Shell` | Logique de cas d'usage du domaine |

L'échelle qui garde les frontières :

| Niveau | Ce dont il s'occupe | Force |
|---|---|---|
| Packages SPM locaux | Détachent Foundation, Contract, DataState et Primitive UI de l'application. Entre packages, seul le sens déclaré dans `dependencies:` est permis | Compilateur — la référence |
| Cibles (application, widget, montre, tests) | Frontières entre cibles. Partager, c'est ajouter un fichier à une cible | Compilateur |
| `check-swift-layers.py` | Sens entre fichiers d'un même module, isolement des domaines, sens d'assemblage des Features, partage entre cibles | Échec en CI |
| `--style` ou règles SwiftLint | Nouvelles apparitions de `Color(hex:)` dans les vues, de littéraux de couleur hex et de polices système (les trois règles du modèle) | Échec en CI, de préférence sur les nouvelles lignes |
| Hook d'édition | Fichiers modifiés dans l'arbre de travail git (`--changed`) | Signale à l'agent par le code de sortie 2 |

## Compléments

**L'échelle des packages SPM.** Une application existante commence par un seul package de design system (Foundation + Primitive UI), puis remonte Contract, puis DataState dans des packages. À chaque marche, cette frontière apparaît dans les `import`, et la part du vérificateur se réduit à l'intérieur de la cible de l'application (Semantic → Feature → Route → Shell). Les packages sont gérés par SPM seul, et le fichier de projet n'est pas modifié à la main : il est généré à partir d'un `project.yml` XcodeGen (ou de Tuist). Le graphe des cibles doit pouvoir se relire en texte pour que les décisions sur les couches et les cibles apparaissent dans la PR.

**Propriété de l'état.** L'injection par l'environnement est aussi une référence. Un fichier qui contient `@Environment(TodoStore.self) var store` (ou `@EnvironmentObject var store: TodoStore`) fait référence à `TodoStore` : un Semantic Component ne doit donc avoir aucun objet d'environnement. Créer un Store avec `@State` (ou `@StateObject`), c'est le posséder. Les Store globaux ne se créent que dans l'App Shell, et l'état limité à un écran que dans un Feature Block. Un Route Surface qui crée un Store est en violation. Les Features ne s'assemblent que du parent vers l'enfant dans un même arbre de domaine (`today` → `today/mood`), et un fragment que des frères partagent descend dans un Semantic Component.

**Modèle d'observation.** Si la cible de déploiement est iOS 17, macOS 14, watchOS 10 ou plus, `@MainActor` + `@Observable` est la base ([guide de migration d'Apple](https://developer.apple.com/documentation/swiftui/migrating-from-the-observable-object-protocol-to-the-observable-macro)). Si vous prenez en charge des cibles plus anciennes, utilisez `ObservableObject` + `@Published`. Les deux modèles diffèrent par leurs property wrappers et leur granularité de mise à jour : n'en utilisez qu'un par projet, et si le projet a choisi l'autre, consignez ce choix comme contrainte du projet pour qu'il passe avant la base du kit. Par exemple, une application qui a décidé de s'en tenir à `ObservableObject` jusqu'à ce qu'elle relève l'OS cible prend cette décision pour référence.

**Concurrence.** Tous les Store que touchent les vues sont `@MainActor`. L'état visé est d'isoler les I/O dans un `actor {Name}Repository`, de renvoyer leur résultat au Store de l'acteur principal et d'aligner les structs de modèle sur `Sendable`. Cela ne veut pas dire que les applications qui utilisent ce profil en sont déjà là. Le contrôle strict de la concurrence de Swift 6 ne s'active pas d'un coup, mais dans l'ordre `SWIFT_STRICT_CONCURRENCY = targeted` → `complete` → mode de langage 6 ([guide d'adoption de Swift 6](https://developer.apple.com/documentation/swift/adoptingswift6)).

**Noms.** On suit les [Swift API Design Guidelines](https://www.swift.org/documentation/api-design-guidelines/), qui diffèrent par endroits de la base du kit. Les cases d'enum et les constantes sont en lowerCamelCase (`static let graceDays`), et non en `UPPER_SNAKE`. Une valeur d'état d'écran s'appelle `{Name}UiState` et un propriétaire d'état `{Name}Store` ; sur mobile, ViewModel désigne un propriétaire d'état, on n'emploie donc pas ce nom pour un type valeur. Les suffixes `Manager`, `Helper` et `Impl` ne sont pas utilisés. Le nom de fichier est celui du type de premier niveau qu'il contient.

**Tokens.** La référence des tokens est le `tokens.json` du dépôt, et le fichier de tokens Swift en est le produit généré. Dans les vues, on n'utilise ni couleurs hex, ni polices système, ni valeurs numériques brutes, uniquement des noms d'alias. Une valeur provisoire porte une échéance avec `/// @strata:token-exception {raison} until YYYY-MM-DD`.

**Ordre de mise en place.** Créez `.strata/layer-map.yaml` à partir du `layer-map.yaml.template` du profil (`variant: mobile`), ramenez à zéro les fichiers non classés avec `check-swift-layers.py --summary`, puis regardez les violations avec `--all`. Répartissez les violations entre celles à corriger maintenant, celles à garder comme exceptions accompagnées d'une décision, et celles à figer avec `--write-baseline` pour ne bloquer que les nouvelles. En CI, branchez `--all --style --ignore-known`. La liste des modèles se trouve dans le [guide des modèles d'application des règles](../../../../profiles/frontend.swiftui/enforcement/README.md).

**Cartes que le profil active par défaut.** Deux cartes entrent comme should : « Couches frontend de la fondation au shell applicatif » et « Les valeurs de design viennent des tokens et variantes ».

**Marqueurs.** On les place dans un commentaire de documentation `///` : `/// @strata:layer Contract`. Ce qu'est un marqueur est expliqué dans [Couches et noms](../../concepts/layers-and-naming.md).
