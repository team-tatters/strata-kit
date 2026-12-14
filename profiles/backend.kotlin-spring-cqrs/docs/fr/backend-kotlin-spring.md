# Convention backend Kotlin/Spring

> Source canonique : strata-kit `profiles/backend.kotlin-spring-cqrs/docs/fr/backend-kotlin-spring.md` — migré depuis strata `docs/05-conventions/backend-kotlin-spring.md` (ordre 2026.10.29-06, 2026-10-29). Le YAML des règles se trouve dans `core/rules/`.

> Frontières de Core : `core/docs/fr/architecture/backend-cqrs.md`, `core/rules/layer-rules.yaml`
> Le principe du prépaiement et les trois frontières (propriété des données, écriture inter-domaines, lecture inter-domaines) : `core/docs/fr/architecture/prepaid-structure.md`

Ce document décrit les conventions par lesquelles un projet Kotlin + Spring implémente les couches CQRS de Core.
Kotlin/Spring n'est pas un prérequis de Core.

## Correspondance couche ↔ paquet

Sur la JVM, la clé première d'identification d'une couche est le **segment de paquet**, et non le répertoire
(`language_patterns.kotlin.package_identifier` de `core/rules/layer-rules.yaml`). Cela vaut dans tout projet, qu'il ait un seul module Gradle ou plusieurs.
Quand le build est découpé en modules Gradle, une couche est aussi un module, et c'est alors le compilateur qui tient le sens (voir Frontières de module ci-dessous).

| Couche | Segment de paquet | Module (quand le build est découpé) | Exemple |
|---|---|---|---|
| L1_Component | `..component..` | `:component` | `com.example.order.component.MoneyUtil` |
| LM1_Inherite | `..inherite..` | `:inherite` | `com.example.order.inherite.BaseEntity` |
| L2_DataLayer | `..data.{domain}..` | `:data:{domain}` | `com.example.order.data.payment.PaymentQueryService` |
| LM2_Coordinate | `..coordinate.{domain}..` | dans `:service:{app}` | `com.example.order.coordinate.payment.PaymentQueryCoordinator` |
| L3_Composite | `..composite.{domain}..` | dans `:service:{app}` | `com.example.order.composite.checkout.CheckoutCommandCompositeService` |
| Route_Controller | `..controller..` | dans `:service:{app}` | `com.example.order.controller.CheckoutController` |

Les noms de fichier suivent tel quel le motif PascalCase par défaut de Core (`{Domain}QueryService.kt`, etc.). Le suffixe de L3 est `CompositeService` (`{Domain}CommandCompositeService`, ou `{Domain}{Action}CompositeService` lorsque le comportement doit apparaître — DEC-2026-10-29-05).

Un projet réel peut utiliser des paquets différents des segments ci-dessus. Par exemple, shop-api place L3 dans `rest/<domain>/services/` et LM2 dans `rest/<domain>/coordinator/`. La couche n'est pas déterminée par le nom du paquet mais par la correspondance de chemins du `layer-map.yaml` du projet ; il suffit donc que la correspondance soit exacte. Un projet qui porte déjà, dans des paquets ou des modules qui leur sont propres, la lecture et l'écriture d'un stockage et le fait de les appeler pour mener à bien un travail conserve cette disposition, et le nouveau code se place là où se trouve le code existant de cette couche, sous la même forme. Un projet qui n'a que la classe d'application, les types de contrat reçus, la configuration et l'outillage de test, ou dont tout est posé à plat dans un seul paquet, n'a pas de disposition et se dispose selon les segments ci-dessus. On écrit lequel des deux cas s'applique dans `.strata/layer-map.yaml` avant la première modification.

## Les deux étages de L2 et la référence au sein d'un même étage

| Étage | Élément Kotlin | Références |
|---|---|---|
| Étage inférieur | `*Repository` (interface Spring Data JPA), `*Template` (DSL jOOQ · QueryDSL) | Ne connaît pas l'étage supérieur. Repository ↔ Template est interdit. Les Repository ne se référencent pas non plus entre eux |
| Étage supérieur | `*CommandService` (participe à la transaction extérieure, `MANDATORY`), `*QueryService` (`readOnly`) | Utilise l'étage inférieur par injection par constructeur. L'injection service ↔ service est interdite |

- L2 forme **un jeu par entité** : chaque entité (table) a son propre type d'entité, son propre `<Entity>Repository`, son propre `<Entity>CommandService` et son propre `<Entity>QueryService`. On n'enfreint pas cette règle parce qu'une table est petite ou parce que deux tables servent toujours ensemble. Un service ne touche pas au Repository d'une autre entité.
- Un travail qui a besoin de deux entités ensemble relève du service de composition (L3), et non de L2. Les services de composition ne se référencent pas entre eux ; quand un deuxième service de composition a besoin de la même combinaison, on la descend dans un `*Coordinator` de LM2. Le critère de regroupement est de savoir s'il s'agit de la même préoccupation de domaine.
- Les types du domaine qui ne sont pas des entités (modèles de lecture qu'un service de requête remplit directement depuis la requête, types d'état et de résultat qu'un service transmet vers le haut) se placent dans `data.{domain}.models`.
- Les calculs qui n'ont pas besoin d'injection, comme les conversions d'unités ou les formules, sont extraits dans un `object` et laissés hors des étages (par exemple `UnitConversions.convert(...)`).
- Le `internal` de Kotlin est une visibilité à l'échelle du module Gradle. On ne l'utilise comme marque de couche que lorsqu'il y a des modules : dans `:data:{domain}`, les services, les entités et les modèles sont public et les Repository sont `internal`, si bien qu'un service de composition qui atteint un Repository ne compile pas. Dans un module unique, `internal` ne masque rien entre paquets : on ne l'utilise donc pas comme marque de couche.

## Frontières de module (Gradle multimodule)

- Le segment de paquet est la base, et le module est une contrainte posée par-dessus. Un projet peut avoir un seul module Gradle ou plusieurs,
  et le découpage est une décision du projet. Un projet qui a déjà des modules les garde, et un projet à module unique reste à module unique
  (on ne découpe en modules que lorsque c'est la tâche).
- Quand on découpe, on suit les couches. `:component` et `:inherite` sont chacun un module. L2 a **un module par domaine**
  (`:data:{domain}` — les entités, Repository, services et modèles du paquet `data.{domain}` ensemble), et L3 et Route ont
  **un module par unité de déploiement** (`:service:{app}` — les paquets `composite.{domain}`, `coordinate.{domain}` et `controller` de ce que cette application sert).
  Seuls les modules `:service` ont une classe d'application et de la configuration.
- Si la dépendance entre modules n'est pas déclarée dans `build.gradle.kts`, l'import devient une erreur de compilation ; des règles comme « pas de référence mutuelle entre L2 »
  sont donc imposées au niveau du compilateur, sans outil. Un module `:data` ne dépend pas d'un autre module `:data`, ni un module `:service` d'un autre module `:service`.
  On n'ajoute pas une dépendance pour faire compiler une référence : on déplace le code. Les types de contrat que deux domaines se montrent l'un à l'autre
  se placent dans `:component`.
- Les dépendances entre modules utilisent `implementation(project(...))` par défaut. `api(project(...))` n'est utilisé que lorsque la signature publique du module
  transporte des types d'un module inférieur — la fuite de dépendances transitives devient une voie de contournement des couches.
- Un nouveau domaine a son propre module `:data:{domain}` et s'enregistre dans `settings.gradle.kts`. Un Coordinator ou un service de composition dont plusieurs applications
  ont besoin peut avoir son propre module (`:coordinate:{domain}`, `:composite:{domain}`), mais on ne le crée pas avant qu'une deuxième application
  en ait besoin.
- Ce que les modules ne peuvent pas tenir est vérifié de façon canonique par les tests ArchUnit (voir la structure d'application ci-dessous) : une entité
  dans la signature d'un contrôleur (le contrôleur et le service de composition sont dans le même module), un service qui référence un autre service à l'intérieur d'un même module `:data`. Avec des modules,
  ces tests se placent dans `:service:{app}`, qui voit toutes les classes de ce qu'il sert.

## Conventions de liaison avec Spring

- **Pour l'injection de dépendances, on n'utilise que l'injection par constructeur.** L'injection par `@Autowired` sur un champ et par `lateinit var` est interdite.
  L'injection par constructeur laisse la référence de type dans le bytecode, ce qui est la condition pour que la vérification statique des couches fonctionne.
- **Recherche de bean par chaîne interdite** : les motifs qui masquent la référence de type, comme
  `applicationContext.getBean("...")` ou l'abus de `@Qualifier`, contournent la vérification des couches et sont interdits (ArchUnit les bloque).
- **C'est L3 qui ouvre la transaction** : le CommandService de L2 n'ouvre pas lui-même de transaction et s'exécute
  dans une transaction ouverte à l'extérieur (`@Transactional(propagation = Propagation.MANDATORY)`). Le cas d'usage (L3)
  ouvre l'ensemble par un port de transaction (une petite interface qui enveloppe `TransactionTemplate`) (DEC-2026-12-09-11).
  Le QueryService est en lecture seule — `@Transactional(readOnly = true)` ou omis.
- **L'Entity JPA s'arrête avant l'entrée** : l'entité se trouve dans le L2 de son domaine (`..data.{domain}..`)
  sous le nom propre de l'entité (`Order`, sans suffixe `Entity`) ; les services de L2 travaillent sur l'entité et peuvent la transmettre à la couche qui les appelle.
  Le service de composition (L3) renvoie un modèle ou un type de résultat, et non l'entité sur laquelle il a travaillé, et la conversion est terminée avant que la réponse n'atteigne le contrôleur.
  LM1 ne contient que les bases dont héritent les entités (`BaseEntity`). Un Controller qui référence un type d'entité référence L2 depuis Route : c'est une violation du sens des couches.
- **Controller mince** : seulement la définition des URI, la validation des paramètres (`@Valid`), l'injection du contexte d'authentification
  et la conversion en Response DTO. Les branchements métier vont dans L3.
- L1_Component interdit tout import de Spring (règle de Core « import de framework externe interdit »).

## Structure d'application (3 niveaux)

| Niveau | Responsable | Force |
|---|---|---|
| Modules Gradle (quand le build est découpé) | Frontières de module — `:data:{domain}` par domaine, `:service:{app}` par unité de déploiement | Imposé par le compilateur |
| ArchUnit | Direction des couches + isolation des tranches de domaine + blocage de getBean | CI blocking (canonique) |
| Hook | Retour en temps réel pendant l'édition | Heuristique (warning) |

Les tests ArchUnit lisent directement `core/rules/layer-rules.yaml` à l'exécution ; les règles ne sont donc pas
dupliquées dans le code de test. Modèle et méthode d'application : `profiles/backend.kotlin-spring-cqrs/enforcement/README.md`

## Marqueurs

On utilise le format KDoc (`core/docs/fr/conventions/strata-markers.md`) :

```kotlin
/** @strata:port L2-PaymentQueryService */
```
