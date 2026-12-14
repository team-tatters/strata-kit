---
title: Conventions NestJS
status: ready   # draft | ready — seules les pages ready sont publiées
translated_from: 19275591889e
---

# Conventions NestJS

## Résumé

Cette page s'adresse à qui construit un backend avec NestJS et cherche comment faire correspondre dossiers et fichiers, modules et providers aux couches, et ce qui en garde les frontières. Le profil est `backend.typescript-nest`, et il est encore draft : les documents et les règles existent, mais ce profil n'a pas encore de modèle de vérificateur, et il n'a jamais été exécuté sur un projet réel.

Les couches apparaissent sous forme de **dossiers et de suffixes de fichier** sous `src/<domain>/`. Cela vaut dans tout projet TypeScript, avec ou sans Nest. Dans un projet Nest, le domaine est aussi un **module Nest**, et les classes du tableau ci-dessous sont les providers de ce module. Comme NestJS a une structure de modules, d'injection de dépendances et de providers proche de celle de la JVM, c'est la stack où les couches se transposent le plus directement, et la frontière la plus forte est l'injection de dépendances de Nest : un provider absent des `exports` d'un module ne peut pas être injecté dans un autre module. On n'expose donc aux autres domaines que le **contrat** (une façade ou un cas d'usage).

Un projet qui porte déjà son stockage et ses cas d'usage dans des dossiers ou des sortes de fichier qui leur sont propres conserve cette disposition. Un projet qui n'a qu'un fichier d'entrée, un module d'application vide et de la configuration, ou dont tous les fichiers sont posés dans un seul dossier, est considéré comme sans disposition et se dispose selon les dossiers et les suffixes ci-dessous. On écrit lequel des deux cas s'applique dans `.strata/layer-map.yaml` avant la première modification.

Les rôles se répartissent comme dans les autres langages. La Couche d'accès aux données (L2) ne fait que du contrôle de données simple et n'ouvre pas elle-même de transaction. La Couche de composition des cas d'usage (L3) regroupe plusieurs appels, calcule, met le résultat en forme de réponse et ouvre la transaction de l'ensemble à enregistrer d'un seul coup.

Les règles complètes se trouvent dans le [document du profil NestJS](../../../../profiles/backend.typescript-nest/docs/fr/backend-nest.md).

## Tableau

Les couches apparaissent ainsi :

| Couche | Dans Nest | Exemple de nom |
|---|---|---|
| Couche de composants sans dépendance (L1) | `src/kit`, fonctions pures du dossier de domaine (sans import de Nest) | `convertUnit()` |
| Couche de base partagée (LM1) | `PlatformModule` — client ORM, port de transaction, configuration | `PrismaService` |
| Couche d'accès aux données (L2), niveau inférieur | Repository et Template `@Injectable()` dans `data/` | `OrderRepository`, `OrderTemplate` |
| Couche d'accès aux données (L2), niveau supérieur | Services `@Injectable()` dans `data/` | `OrderCommandService`, `OrderQueryService` |
| Couche de coordination du domaine (LM2) | Coordinator `@Injectable()` dans `coordinate/` | `PaymentCoordinator` |
| Couche de composition des cas d'usage (L3) | CompositeService `@Injectable()`, écouteurs d'événements, tâches planifiées dans `*.composite-service.ts`, `*.listener.ts`, `*.task.ts` | `OrderCommandCompositeService` |
| Couche d'entrée des requêtes (Route) | `@Controller()` dans `*.controller.ts` | `OrderController` |

Les outils qui gardent chaque frontière :

| Quoi | Outil | État actuel |
|---|---|---|
| Injection d'un provider qu'un autre module n'exporte pas | `exports` du module — erreur d'injection au démarrage | En place — seulement pour les providers créés par le conteneur. Une classe créée avec `new` n'est pas vue |
| Sens des imports de fichiers (du contrôleur vers un Repository, entre dossiers de domaine, de `kit` vers l'extérieur) | dependency-cruiser | Pas de modèle dans le kit — le projet l'écrit à partir du modèle Next.js |
| Injection entre services d'un même module | Contrôle du type des paramètres de constructeur | Pas encore — revue |
| Formatage, lint, types | `biome` ou `eslint`+`prettier`, `tsc --noEmit` | En place |

## Compléments

**Les composants se reçoivent du conteneur.** Dans un projet Nest, Repository, services, Coordinator et CompositeService sont tous des providers `@Injectable()` déclarés dans le module de leur domaine, et reçoivent ce dont ils ont besoin par leur constructeur. On ne les crée pas avec `new` hors de la définition des providers du module, et on ne câble pas à la main ce que le conteneur peut câbler : une classe câblée à la main n'apparaît pas dans `exports`, et plus rien ne tient la frontière. La connexion, l'horloge, la configuration et le canal qui viennent de l'extérieur au démarrage entrent aussi comme providers. Un projet sans Nest garde les mêmes dossiers et suffixes avec des classes ordinaires, les câble à la main en un seul endroit, le fichier d'entrée, et les imports de fichiers servent de frontière.

**Frontières de module et contrat.** Ne mettez dans `exports` ni les services de L2 ni les Repository. Le module n'exporte que le contrat (une façade ou un cas d'usage), et les autres domaines n'injectent que lui. On n'injecte pas un CompositeService dans un autre CompositeService : ce que les deux partagent descend dans un Coordinator de `coordinate/`. Si un cycle entre modules (`forwardRef`) devient nécessaire, voyez-y un signal de conception ([dépendances circulaires](https://docs.nestjs.com/fundamentals/circular-dependency)) : transformez l'un des côtés en événement, ou remontez la préoccupation dans LM2.

**Un contrat qui existe encore à l'exécution.** Une interface TypeScript disparaît après la compilation et ne peut donc pas servir de jeton d'injection. Faites du contrat une classe abstraite, ou utilisez un jeton comme un `Symbol` avec `@Inject()` ([custom providers](https://docs.nestjs.com/fundamentals/custom-providers)).

**Transactions.** L'`OrderCommandService` de L2 n'ouvre pas lui-même de transaction : il s'exécute avec le client de transaction qu'on lui passe de l'extérieur. C'est L3 qui ouvre la transaction, par un port de transaction. Si vous utilisez un outil qui propage la transaction à travers plusieurs services, comme le `TransactionHost` de `@nestjs-cls/transactional`, fixez à L3 l'endroit où elle s'ouvre.

**Commandes et requêtes.** Les Repository et les services de commande et de requête de `data/` forment un jeu par entité. Côté lecture, l'`OrderQueryService` place directement le résultat de la requête dans un modèle (`*.model.ts`). Les services peuvent transmettre les entités à leur appelant, et l'entité s'arrête avant le contrôleur. Ce qu'un contrôleur reçoit et renvoie, ce sont des types définis à cette fin. Le bus CQRS ([`@nestjs/cqrs`](https://docs.nestjs.com/recipes/cqrs)) est facultatif. Séparer les services suffit à séparer commandes et requêtes ; on choisit le bus quand le traitement d'événements est abondant.

**dependency-cruiser.** Ce profil n'a pas encore de modèle d'application des règles qui lui soit propre. Le projet écrit les règles de sens des imports de fichiers à partir du [modèle d'application des règles Next.js](../../../../profiles/frontend.next-web/enforcement/README.md).

**Consigner les résultats du contrôle.** Enveloppez le contrôle, comme dans `"$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family layers -- npx depcruise --config .dependency-cruiser.cjs src`, et chaque exécution laisse son résultat dans le vault. Voir [Envelopper un vérificateur existant](../../guides/wrap-an-existing-checker.md). Les commandes du kit de cette page s'écrivent `"$STRATA_PYTHON" "$STRATA_KIT/…"`. Dans une session Claude Code, le plugin définit ces deux valeurs ; hors session, `sh <plugin>/hooks/run.sh where` les affiche ([Installation](../../getting-started/01-install.md)).

**Cartes que le profil active par défaut.** Comme il s'agit d'un service doté d'un stockage, la carte « Suppression logique uniquement » est proposée déjà activée dans la question d'adoption.

**Marqueurs.** Le rôle se consigne dans le JSDoc. La couche d'un fichier s'écrit `/** @strata:layer L2 */`, et quand on précise aussi le nom du service, `/** @strata:port L2-OrderQueryService */`. Ce qu'est un marqueur est expliqué dans [Couches et noms](../../concepts/layers-and-naming.md).
