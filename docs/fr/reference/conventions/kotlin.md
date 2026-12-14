---
title: Conventions Kotlin · Spring
status: ready   # draft | ready — seules les pages ready sont publiées
translated_from: db26104fb029
---

# Conventions Kotlin · Spring

## Résumé

Cette page s'adresse à qui construit un backend en Kotlin et Spring et cherche dans quelle couche placer le code, comment le nommer et ce qui garde le sens des couches. Le profil est `backend.kotlin-spring-cqrs`, et il est active : le vérificateur de ce profil a été exécuté sur un projet réel et en a laissé une trace.

Le code est découpé en six couches qui séparent commandes (écritures) et requêtes (lectures). De bas en haut : Couche de composants sans dépendance (L1), Couche de base partagée (LM1), Couche d'accès aux données (L2), Couche de coordination du domaine (LM2), Couche de composition des cas d'usage (L3) et Couche d'entrée des requêtes (Route). Le chiffre qui suit le L est la hauteur dans l'empilement, et LM désigne une couche intermédiaire, placée entre deux couches, qui aide la couche juste au-dessus. Sur la JVM, on reconnaît une couche à **un segment du nom de package**, et non au répertoire. Cela vaut dans tout projet, qu'il ait un seul module Gradle ou plusieurs, et les modules sont une frontière plus forte que l'on pose par-dessus.

Les rôles se répartissent ainsi. L2 ne fait que du contrôle de données simple : une fonction traite une seule entité et n'ouvre pas elle-même de transaction. L3 regroupe plusieurs appels à L2 et LM2, appelle des calculs purs pour produire des valeurs et met le résultat en forme de réponse du cas d'usage. Quand plusieurs entités doivent être enregistrées d'un seul coup, c'est aussi L3 qui ouvre cette transaction.

Le sens des couches est gardé à trois niveaux. Quand le build est découpé en modules Gradle, le compilateur tient les frontières de module, les tests ArchUnit tiennent le sens des couches vu par les segments de package, et un hook donne un retour rapide pendant l'édition. Les tests ArchUnit lisent tel quel le fichier de règles de couches du kit au moment où ils s'exécutent : les règles ne sont pas recopiées dans le code de test.

Les règles complètes se trouvent dans le [document du profil](../../../../profiles/backend.kotlin-spring-cqrs/docs/fr/backend-kotlin-spring.md) et dans l'[explication des couches CQRS](../../../../core/docs/fr/architecture/backend-cqrs.md).

## Tableau

Le rôle de chaque couche, son segment de package et ses noms :

| Couche | Ce qu'elle fait | Segment de package | Exemple de nom |
|---|---|---|---|
| Couche de composants sans dépendance (L1) | Fonctions pures, constantes et types indépendants du framework | `..component..` | `MoneyUtil` |
| Couche de base partagée (LM1) | Socle commun que L2 reçoit par injection, comme l'entité de base, la configuration de la base de données et la journalisation d'audit | `..inherite..` | `BaseEntity` |
| Couche d'accès aux données (L2) | Enregistrement et lecture d'une seule entité | `..data.{domain}..` | `PaymentQueryService` |
| Couche de coordination du domaine (LM2) | Regroupe les appels à L2 d'une même préoccupation de domaine pour que L3 les réutilise | `..coordinate.{domain}..` | `PaymentQueryCoordinator` |
| Couche de composition des cas d'usage (L3) | Un cas d'usage — regrouper, calculer, mettre en forme de réponse | `..composite.{domain}..` | `CheckoutCommandCompositeService` |
| Couche d'entrée des requêtes (Route) | Validation des requêtes, contexte d'authentification, conversion des réponses | `..controller..` | `CheckoutController` |

Le segment de package `inherite` vient de l'ID de couche (`LM1_Inherite`) : son orthographe ne change pas.

Les outils qui gardent le sens des couches, et ce que chacun bloque réellement aujourd'hui :

| Niveau | Ce qu'il bloque | Force |
|---|---|---|
| Modules Gradle (quand le build est découpé) | Frontières de module — `:data:<domain>` par domaine, `:service:<app>` par unité de déploiement. Une dépendance de module non déclarée est une erreur de compilation | Compilateur |
| ArchUnit, modèle pour un nouveau projet | Sens des couches vu par les segments de package, isolement entre domaines, recherche de bean par chaîne | Échec des tests |
| ArchUnit, modèle pour un projet existant | Sens des couches vu par la layer map. Ne regarde ni l'isolement des domaines ni la recherche de bean par chaîne | Échec des tests, ou mode avertissement |
| Hook (`kb check-layer`) | Retour rapide pendant l'édition | Estimation au niveau d'un avertissement |

## Compléments

**Les deux niveaux de L2.** Le niveau inférieur regroupe les interfaces Spring Data JPA (`*Repository`) et les requêtes jOOQ ou QueryDSL (`*Template`) ; il ne connaît pas le niveau supérieur. Le niveau supérieur regroupe `*CommandService` et `*QueryService`, qui reçoivent le niveau inférieur par leur constructeur. Les règles disent que les classes d'un même niveau ne s'appellent pas entre elles, mais aucun modèle ne contrôle encore cette règle : on la vérifie en revue. L2 forme un jeu par entité. Chaque entité (table) a son propre type d'entité, son Repository, son service de commande et son service de requête. Un travail qui a besoin de deux entités ensemble relève du service de composition de L3, et les services de composition ne se référencent pas entre eux. Quand un deuxième service de composition a besoin de la même combinaison, descendez-la dans un `*Coordinator` de LM2. Un calcul qui n'a besoin d'aucune injection va dans un `object`, hors de tout niveau.

**Transactions.** Le `*CommandService` de L2 n'ouvre pas lui-même de transaction : il s'exécute à l'intérieur d'une transaction ouverte à l'extérieur (par exemple `@Transactional(propagation = Propagation.MANDATORY)`). C'est L3, qui porte le cas d'usage, qui ouvre la transaction, en particulier quand le cas d'usage doit enregistrer plusieurs entités d'un seul coup. L3 l'ouvre par un port de transaction (par exemple une petite interface qui enveloppe `TransactionTemplate`), pour ne pas être lié directement à l'implémentation des transactions de Spring. Les lectures utilisent `@Transactional(readOnly = true)`. L'interface du port de transaction se place dans L3 lui-même ou dans la Couche de composants sans dépendance (L1), et son implémentation dans la Couche de base partagée (LM1). L3 n'a donc pas besoin de référencer LM1 directement et passe tel quel le contrôle du sens des couches d'ArchUnit. Si, dans du code existant, L3 appelle directement l'exécuteur de transactions de LM1, cet appel est signalé comme violation de couche. Avec le port entre les deux, elle disparaît.

**Les entités n'atteignent pas l'entrée.** Ce qu'un contrôleur reçoit et renvoie, ce sont des types définis à cette fin, jamais une entité JPA ; la conversion est terminée avant que la réponse n'atteigne le contrôleur. Un type utilisé à partir du domaine est un modèle de ce domaine (`data.<domain>.models`) ; un type utilisé seulement à l'entrée porte un suffixe qui distingue ce qui entre de ce qui sort (`Req` et `Res`, ou `Params` et `Result`). L3 regroupe, calcule et met le résultat en forme de réponse, et Route se contente de le transposer en réponse HTTP.

**Pratiques côté Spring.** Les dépendances passent par l'injection par constructeur ([documentation Spring](https://docs.spring.io/spring-framework/reference/core/beans/dependencies/factory-collaborators.html)). Le kit a une raison de plus de la recommander fortement : l'injection par champ et la recherche de bean par chaîne comme `applicationContext.getBean("...")` masquent les références de type et neutralisent le contrôle statique des couches. Gardez les contrôleurs minces et envoyez les embranchements métier vers L3. L1 n'importe pas Spring. Les noms et le formatage suivent les [conventions de codage Kotlin](https://kotlinlang.org/docs/coding-conventions.html).

**Modules et visibilité.** Un projet peut avoir un seul module Gradle ou plusieurs, et c'est le projet qui décide du découpage. S'il a déjà des modules, il les garde ; s'il est à module unique, il le reste. Quand on découpe, on suit les couches. `:component` et `:inherite` sont chacun un module, L2 a un `:data:<domain>` par domaine, et L3 et Route ont un `:service:<app>` par unité de déploiement. Les modules `:data` ne dépendent pas les uns des autres, ni les modules `:service`. Les dépendances de module sont `implementation` par défaut ; n'utilisez `api` que lorsque la signature publique du module transporte des types d'un module inférieur ([Gradle java-library](https://docs.gradle.org/current/userguide/java_library_plugin.html#sec:java_library_separation)). Le `internal` de Kotlin est une visibilité à l'échelle du module : on ne l'utilise comme marque de couche que lorsqu'il y a des modules. Dans `:data:<domain>`, les services, les entités et les modèles sont public et les Repository sont `internal`, si bien qu'un service de composition qui atteint un Repository ne compile pas. Dans un module unique, `internal` ne masque rien entre packages : on ne l'utilise donc pas comme marque de couche. N'exposez aux autres domaines que le contrat (interfaces, types de requête et de résultat, événements) ; avec des modules, les types de contrat se placent dans `:component`.

Dans une application à module unique, sans découpage en modules, la vérification de [Spring Modulith](https://docs.spring.io/spring-modulith/reference/verification.html) peut tenir les frontières de domaine à la place. Spring Modulith bloque les cycles entre modules et l'accès aux packages internes, mais ne regarde pas le sens des six couches : on l'utilise donc avec le modèle ArchUnit.

**Garder une structure de packages existante.** Si vos packages diffèrent des segments ci-dessus, écrivez la correspondance entre chemins et couches dans `.strata/layer-map.yaml` et utilisez le modèle `StrataLayerMapTest`. Si vous partez dès le début de la structure de packages ci-dessus, utilisez `StrataLayerRulesTest`. La plupart des projets qui ont beaucoup de violations existantes commencent en mode avertissement (`-Dstrata.warningMode=true`) : les mêmes règles écrivent leurs violations dans un fichier et n'échouent que lorsqu'elles dépassent une base de référence figée. Le mode avertissement n'existe que dans le modèle pour projet existant et dans les règles de frontière. Les modèles et l'ordre d'application se trouvent dans le [guide des modèles d'application des règles](../../../../profiles/backend.kotlin-spring-cqrs/enforcement/README.md).

**La base de référence du kit et le gel d'ArchUnit.** ArchUnit propose [FreezingArchRule](https://www.archunit.org/userguide/html/000_Index.html#_freezing_arch_rules), qui consigne les violations existantes ligne par ligne et ne fait échouer que les nouvelles. La base de référence du mode avertissement du kit compte, règle par règle, le **nombre** de violations. Si vous corrigez une violation et en créez une autre, le nombre ne bouge pas et rien n'apparaît. En contrepartie, le kit résume les nombres par module et la portée du contrôle, et laisse le résultat dans le format que lit `kb enforce`. Si vous devez bloquer les violations ligne par ligne, vous pouvez envelopper la règle dans `FreezingArchRule.freeze(...)` et utiliser les deux ensemble.

**Consigner les résultats du contrôle.** Enveloppez l'exécution d'ArchUnit, comme dans `"$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family layers -- ./gradlew test`, et chaque exécution laisse son résultat dans le vault ; le niveau choisi par le projet décide si une violation se contente d'avertir ou si elle bloque. Voir [Envelopper un vérificateur existant](../../guides/wrap-an-existing-checker.md). Les commandes du kit de cette page s'écrivent `"$STRATA_PYTHON" "$STRATA_KIT/…"`. Dans une session Claude Code, le plugin définit ces deux valeurs ; hors session, `sh <plugin>/hooks/run.sh where` les affiche ([Installation](../../getting-started/01-install.md)).

**Cartes que le profil active par défaut.** Comme il s'agit d'un service doté d'un stockage, la carte « Suppression logique uniquement » est proposée déjà activée dans la question d'adoption, et la carte « Couches backend avec séparation commandes/requêtes » entre comme should.

**Marqueurs.** Le rôle se consigne dans le KDoc. La couche d'un fichier s'écrit `/** @strata:layer L2 */`, et quand on précise aussi le nom du service, `/** @strata:port L2-PaymentQueryService */`. Ce qu'est un marqueur est expliqué dans [Couches et noms](../../concepts/layers-and-naming.md).
