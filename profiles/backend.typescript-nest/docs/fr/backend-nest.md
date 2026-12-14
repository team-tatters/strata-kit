# Backend TypeScript (NestJS) — Projection du modèle conceptuel

> Référence : strata-kit `profiles/backend.typescript-nest/docs/fr/backend-nest.md` (2026-10-29, DEC-2026-10-29-06 — la base de la disposition est passée aux dossiers et aux suffixes de fichier le 2026-12-11, DEC-2026-12-11-09)
> Modèle conceptuel : `core/docs/fr/architecture/backend-cqrs.md`

## Résumé

- Les couches apparaissent sous forme de **dossiers et de suffixes de fichier** sous `src/<domain>/` (un dossier par domaine). Cela vaut dans tout projet TypeScript, avec ou sans Nest.
- Nest est un contenant plus fort que l'on pose par-dessus. Dans un projet Nest, le domaine est aussi un **module Nest**, et les classes ci-dessous en sont les providers. NestJS a une structure de modules, de DI et de providers presque identique à la forme JVM ; c'est le camp où le modèle conceptuel se transpose le plus directement.
- Pile de référence : NestJS, Prisma (client typé) ou TypeORM comme ORM, `class-validator` (validation des requêtes), Jest pour les tests. Le bus CQRS (`@nestjs/cqrs`) est facultatif — pour la séparation commande/requête du modèle conceptuel, séparer les services suffit, et on choisit le bus quand il y a beaucoup de traitement d'événements.
- Dans un projet Nest, les frontières sont imposées par la DI de Nest : **un provider absent des `exports` du module ne peut pas être injecté par un autre module.** C'est pourquoi **les composants se reçoivent du conteneur** — une classe câblée à la main n'apparaît pas dans `exports`, et plus rien ne tient la frontière. Les frontières d'import de fichiers sont imposées par `dependency-cruiser` ; dans un projet sans Nest, ce sont elles la frontière.

## Disposition

```
src/
  kit/                          L1 — fonctions pures, codes d'erreur, types (aucun import de Nest)
  platform/                     LM1 — PrismaService (ou DataSource), aide de transaction, module de configuration
  order/
    order.module.ts             module : providers et exports (seulement ce qui est rendu public)
    data/
      order.repository.ts       L2 niveau inférieur — Repository enveloppant les appels Prisma
      order.template.ts         L2 niveau inférieur — requêtes complexes (SQL brut, jointures)
      order-command.service.ts  L2 niveau supérieur — écritures, s'exécute avec le client de transaction qu'on lui passe
      order-query.service.ts    L2 niveau supérieur — lecture seule, renvoie directement les résultats de jointures sous forme de modèles
      order.model.ts            types qui ne sont pas des entités — modèles de lecture, types d'état et de résultat que les services transmettent vers le haut
    coordinate/                 LM2 — combinaison de L2 pour un même sujet (seulement si nécessaire)
    order-command.composite-service.ts   L3 — cas d'usage
    order.listener.ts           L3 — traitement d'événements (@OnEvent)
    order.task.ts               L3 — planification (@Cron)
    order.controller.ts         Route — validation des DTO, garde d'authentification, conversion de la réponse, n'appelle que composite
    dto/                        types de requête et de réponse qui ne servent qu'à l'entrée (class-validator)
  payment/ …
```

| Couche conceptuelle | Dans Nest | Nom |
|---|---|---|
| L1 | `src/kit`, fonctions pures dans le dossier du domaine | `convertUnit()` |
| LM1 | `PlatformModule` | `PrismaService`, `TransactionHost` |
| L2 niveau inférieur | Repository / Template avec `@Injectable()` | `OrderRepository`, `OrderTemplate` |
| L2 niveau supérieur | services avec `@Injectable()` | `OrderCommandService`, `OrderQueryService` |
| LM2 | Coordinator avec `@Injectable()` | `PaymentCoordinator` |
| L3 | CompositeService / Listener / Task avec `@Injectable()` | `OrderCommandCompositeService` |
| Route | `@Controller()` | `OrderController` |

- Les trois sortes de `data/` (Repository et Template, service de commande, service de requête) forment **un jeu par entité**. Chaque table a son propre Repository et ses propres services de commande et de requête, nommés d'après l'entité.
- **Code déjà présent.** Si la lecture et l'écriture d'un stockage, et le fait de les appeler pour mener à bien un travail, se trouvent déjà dans des dossiers ou des sortes de fichier qui leur sont propres, on suit cette disposition sans la refaire. S'il n'y a qu'un fichier d'entrée, un module d'application vide, les types de contrat reçus, la configuration et l'outillage de test, ou si tous les fichiers sont posés dans un seul dossier, il n'y a pas de disposition, et l'on dispose le code selon les dossiers et les suffixes ci-dessus. On écrit lequel des deux cas s'applique dans `.strata/layer-map.yaml` avant la première modification.
- Le `@Injectable()` du tableau vaut pour un projet Nest. **Sans Nest**, on garde les mêmes dossiers et suffixes de fichier avec des classes ordinaires, on les câble à la main en un seul endroit (`main.ts` ou le fichier d'entrée), et les imports de fichiers servent de frontière.

## Frontières de module

```ts
// order.module.ts
@Module({
  imports: [PlatformModule, PaymentModule],
  providers: [OrderRepository, OrderTemplate, OrderCommandService, OrderQueryService, OrderCommandCompositeService, OrderFacade],
  controllers: [OrderController],
  exports: [OrderFacade],     // seul le contrat (la façade) est exposé aux autres domaines — les références entre L3 sont interdites (DEC-2026-12-09-11)
})
export class OrderModule {}
```

- Repository, services, Coordinator et CompositeService sont tous des providers `@Injectable()` déclarés dans le module de leur domaine (`<domain>.module.ts`), et reçoivent ce dont ils ont besoin par leur constructeur. On ne les crée pas avec `new` hors de la définition des providers du module, et on ne câble pas à la main ce que le conteneur peut câbler. Ce qui vient de l'extérieur au démarrage de l'application (connexion, horloge, configuration, canal) entre aussi comme provider — par un module dynamique qui le fournit et l'exporte.
- Ne mettez pas de services L2 ni de Repositories dans `exports`. Les autres domaines n'injectent que les cas d'usage de ce module (ou des interfaces de contrat) — un chemin qui saute L2 est bloqué dès l'étape de DI.
- Si un cycle entre modules (`forwardRef`) devient nécessaire, c'est un signal de conception. Transformez un des côtés en événement, ou remontez le sujet en LM2.
- L'interdiction de références au sein d'un même niveau (service ↔ service) ne peut pas être bloquée par la DI, car ils sont dans le même module. On la tient par une vérification des cibles d'injection par constructeur (voir Application des règles ci-dessous). On n'injecte pas non plus un CompositeService dans un autre CompositeService — ce que les deux partagent descend dans un `*Coordinator` de `coordinate/`.

## Commandes et requêtes

- Écriture : `OrderCommandService` n'ouvre pas lui-même de transaction et s'exécute avec le client de transaction qu'on lui passe de l'extérieur. La transaction (`prisma.$transaction(...)`, `DataSource.transaction` de TypeORM, `TransactionHost`) est ouverte par le cas d'usage (L3), par un port de transaction (DEC-2026-12-09-11).
- Lecture : `OrderQueryService` place directement les résultats de `select` et de jointures dans des modèles (`*.model.ts`). Il n'a pas à passer par les entités.
- Le type d'entité porte le nom même de l'entité (`Item` — sans suffixe `Entity` sur le type ; `item.entity.ts` si l'ORM exige une classe). Les services travaillent sur les entités et peuvent les transmettre à leur appelant ; l'entité s'arrête avant l'entrée (Route). Ce qu'un contrôleur reçoit et renvoie, ce sont des types définis à cette fin, et un type qui ne sert que là porte un suffixe qui distingue ce qui entre de ce qui sort (`Req` et `Res`, ou `Params` et `Result`).

## Application des règles

| Quoi | Outil |
|---|---|
| Bloquer l'injection du L2 d'un autre module | `exports` du module Nest (erreur de DI au démarrage) — n'agit que sur les providers créés par le conteneur. Une classe créée avec `new` passe sans être vue |
| Sens des imports de fichiers (contrôleur → repository interdit, `kit` n'importe rien, pas d'import entre dossiers de domaine) | règles `dependency-cruiser` (même approche que le modèle depcruise de `profiles/frontend.next-web/enforcement/`) |
| Pas d'injection de services du même niveau | vérification des types des paramètres du constructeur — une règle eslint personnalisée ou une règle par fichier de dependency-cruiser |
| Format, lint, types | `biome` ou `eslint`+`prettier`, `tsc --noEmit` |

## Marqueurs

On les place dans la JSDoc (`core/docs/fr/conventions/strata-markers.md`) :

```ts
/** @strata:port L2-OrderQueryService */
@Injectable()
export class OrderQueryService { … }
```
