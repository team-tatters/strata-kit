---
title: Couches et noms
status: ready   # draft | ready — seules les pages ready sont publiées
translated_from: ff469a6ad49a
---

# Couches et noms

> Cette page s'adresse à ceux qui veulent appliquer les règles de couches du kit à leur propre langage et à leur stack. Après l'avoir lue, vous saurez expliquer pourquoi une couche se définit par un rôle et non par un dossier, comment ce rôle se manifeste en Kotlin ou en Go, et quels outils bloquent les violations.

## Résumé

Dans strata-kit, une couche se définit par le **rôle que joue le code**. Des rôles comme « un service qui traite des commandes », « un cas d'usage qui combine plusieurs services » ou « un point d'entrée qui reçoit des requêtes » sont les couches conceptuelles, et la règle dit quelle couche peut faire référence à quelle autre. La façon dont ce rôle apparaît dans le code, sous forme de dossiers et de noms, relève des **conventions du langage**. En Kotlin, il apparaît par les packages et les suffixes ; en Go, par les répertoires de couche sous `internal/` et les packages de préoccupation qu'ils contiennent.

La couche d'un fichier peut être consignée par un **marqueur** en commentaire. Autant que possible, ce sont les outils et non les personnes qui bloquent les violations : d'abord le compilateur et les règles de visibilité du langage, ensuite l'outil de contrôle d'architecture propre à chaque langage, les hooks du kit servant de voie rapide ; la revue ne s'occupe que de ce que les outils ne peuvent pas bloquer.

## Pourquoi c'est nécessaire

Si l'on définit les couches par des noms de dossiers, les règles se décalent chaque fois que l'on change de langage. Par exemple, ce qui indique la couche est un segment de package en Kotlin, mais un chemin de module en Rust, et des dossiers et des suffixes de fichier en TypeScript. Imposer tels quels à un autre langage les noms de dossiers d'un langage, ou l'habitude de créer une interface par structure, rend le code étranger au langage, et l'équipe cherche des moyens de contourner les règles au lieu de les respecter.

Si l'on définit les couches par le rôle, le sens reste le même quel que soit le langage, et seule l'expression s'adapte. La règle « un CommandService ne fait pas directement référence à un autre service de la même couche (du même étage) » veut dire la même chose en Kotlin et en Go, mais le moyen de la faire respecter diffère d'un langage à l'autre. En Kotlin, les services sont des classes distinctes, qu'un outil comme ArchUnit peut voir ; en Go, ce sont des types d'un même package de service de données, qu'un linter qui regarde les imports ne sait pas distinguer : la règle s'y tient donc en revue.

## Comment ça fonctionne

### Les couches conceptuelles

C'est `core/rules/layer-rules.yaml` qui fixe le sens de chaque couche et le sens des dépendances. Le backend sépare les commandes (écritures) des requêtes (lectures), et le tableau ci-dessous liste les couches de bas en haut. Les couches supérieures appellent les couches inférieures, jamais l'inverse.

Une couche s'écrit avec son nom complet et son abréviation. Le chiffre qui suit le L est la hauteur dans l'empilement, et LM désigne une couche intermédiaire, glissée entre deux couches, qui aide la couche juste au-dessus (hauteur 1,5 ou 2,5). À la première mention, un document écrit le nom complet avec l'abréviation, comme « Couche de composants sans dépendance (L1) », puis peut n'utiliser que l'abréviation. Les abréviations viennent des identifiants que lisent les vérificateurs et la layer map : elles ne changent pas.

| Couche | Rôle |
|---|---|
| Couche de composants sans dépendance (L1) | Briques qui ne connaissent ni le framework ni les autres couches, comme les fonctions pures, les constantes et les types |
| Couche de base partagée (LM1) | Socle commun que L2 reçoit par injection, comme les entités de base, la configuration de la base de données et la journalisation d'audit |
| Couche d'accès aux données (L2) | Stockage et lecture d'un domaine : services de commande et services de requête |
| Couche de coordination du domaine (LM2) | Coordination qui regroupe des services L2 relevant d'une même préoccupation pour que L3 les réutilise |
| Couche de composition des cas d'usage (L3) | Services de composition qui mènent un cas d'usage de bout en bout |
| Couche d'entrée des requêtes (Route) | Points d'entrée qui reçoivent et valident les requêtes et n'appellent que L3 |

Le frontend web utilise les couches Foundation → Contract → DataState → Primitive UI → Semantic Component → Feature Block → Route Surface → App Shell, dans cet ordre. Le même fichier indique, pour chaque couche, les couches auxquelles elle peut faire référence et si des couches du même étage peuvent se référencer entre elles.

### Transposer dans un langage

Trois principes s'appliquent quand on transpose les couches dans un langage.

- **Le contenant que tout projet possède sert de base.** La disposition des couches se dit avec ce que tout projet du langage possède : un segment de package en Kotlin, un chemin de package sous `internal/` en Go, un chemin de module en Rust, des dossiers et des suffixes de fichier en TypeScript.
- **Un contenant plus fort se pose par-dessus.** Quand il y a des modules Gradle, un workspace Cargo ou des modules Nest, le compilateur ou le conteneur tient le sens. Leur absence ne dispense pas de la disposition.
- **Les frontières sont gardées par le compilateur, le système de packages et le linter du langage.**

Les noms suivent les mêmes principes. Les règles communes (`core/rules/naming-convention.yaml`) ne fixent guère que la casse et les mots à éviter. Par exemple, on utilise `Coordinator` ou `Service` plutôt que `Manager`, dont la responsabilité est floue, `Util` plutôt que `Helper`, et on n'ajoute pas `Impl` à une classe d'implémentation. Tout le reste suit les conventions du langage. L'expression propre à chaque langage se trouve dans les [conventions de la référence](../reference/conventions/kotlin.md).

### Consigner le rôle par un marqueur

La couche et le domaine d'un fichier peuvent être écrits dans un marqueur en commentaire.

```kotlin
/**
 * @strata:layer L2
 * @strata:domain order
 */
class OrderCommandService(/* … */)
```

En Go, selon la convention godoc, on écrit `strata:layer L2` sans le `@`. Pour l'instant, les marqueurs servent aux personnes, qui les lisent et les retrouvent avec `grep`. Les hooks du kit ne lisent pas les marqueurs : ils déterminent la couche à partir de la layer map du projet (`.strata/layer-map.yaml`, qui attribue une couche à chaque chemin) et du chemin du fichier.

### L'ordre dans lequel les outils bloquent

Les moyens de bloquer les violations s'emploient du plus fort au plus faible.

1. **Le compilateur et la visibilité.** Si cela ne compile pas, la violation ne peut pas entrer. Le `internal/` de Go et son interdiction des imports circulaires, les dépendances entre modules et le `internal` d'un projet Kotlin découpé en modules Gradle, le sens des dépendances entre crates et `pub(crate)` dans un workspace Rust relèvent de ce niveau.
2. **L'outil de contrôle d'architecture de chaque langage, en CI.** Des outils comme ArchUnit, dependency-cruiser ou depguard lisent les règles de couches et les contrôlent. Le kit les enveloppe avec [`kb enforce run`](grades-and-checks.md) pour y ajouter un niveau et une trace.
3. **Les hooks du kit, comme voie rapide.** Un hook est une commande que l'application exécute automatiquement à un moment défini, par exemple quand elle écrit un fichier. `kb check-layer` et `kb validate-naming` sont des commandes de hook qui peuvent tourner à chaque écriture de fichier. Le projet les enregistre dans la configuration des hooks de son application ; elles signalent le problème tout de suite, sans attendre la CI.
4. **La revue.** Il ne lui reste que ce que les outils ne peuvent pas bloquer, comme les références entre fichiers d'un même package.

Une nouvelle règle commence en bas de cet ordre (revue, avertissements) et ne monte qu'une fois les chiffres vérifiés. La façon de faire monter une règle de niveau est expliquée dans [Contrôles et niveaux](grades-and-checks.md).

## Exemple

Vérifions « même sens, expression différente » sur un seul service. Le « service de commande » du domaine des commandes client est en couche L2 dans tous les langages, mais son emplacement et son nom diffèrent ainsi.

| Langage | Où | Nom |
|---|---|---|
| Kotlin · Spring | Package `com.example.shop.data.order` — le segment de package `data` signifie L2 | `OrderCommandService` |
| Go | Package `internal/dataservice/order` — le `dataservice` du chemin signifie L2 | `order.CommandService` — le package est déjà la préoccupation, on ne se répète donc pas avec `order.OrderService` |

Dans les deux cas, ce service ne détient pas comme champ un autre service du même étage, et Route ne l'appelle pas directement mais appelle le cas d'usage L3. Le sens est le même ; seule l'expression change.

## Idées reçues

- **« Les couches, c'est la structure des dossiers. »** Une couche est un rôle, et les dossiers ne sont qu'une façon de le montrer. Certains langages montrent les couches par des chemins de module, comme Rust, ou par des suffixes de fichier en plus des dossiers, comme TypeScript.
- **« Si j'ajoute des marqueurs, les hooks contrôlent les couches. »** Aujourd'hui, les hooks ne lisent pas les marqueurs. La couche est déterminée par la layer map et les chemins.
- **« Les couches, c'est trop pour un petit projet. »** La carte should du kit recommande de mettre en place les couches dès le départ si la durée de vie prévue est d'un an ou plus, ou si deux domaines ou plus écrivent des données. Les outils et scripts jetables font exception.
- **« Un seul jeu de règles de nommage communes s'applique à tous les langages. »** Les règles communes sont minimales ; le reste est fixé par les conventions du langage.

## Documents liés

Le degré de sévérité avec lequel les outils font respecter les règles de couches se poursuit dans [Contrôles et niveaux](grades-and-checks.md). Pour voir à quoi ressemblent couches et noms dans votre stack, consultez les conventions de votre langage.

- Conventions par langage : [Kotlin · Spring](../reference/conventions/kotlin.md) · [Next.js · React](../reference/conventions/next-web.md) · [Go](../reference/conventions/go.md) · [NestJS](../reference/conventions/nest.md) · [Rust](../reference/conventions/rust.md) · [SwiftUI](../reference/conventions/swiftui.md) · [Python (proposition)](../reference/conventions/python.md)
- Source des règles de couches : [layer-rules.yaml](../../../core/rules/layer-rules.yaml)
