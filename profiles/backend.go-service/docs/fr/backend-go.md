# Backend Go — Projection du modèle conceptuel

> Référence : strata-kit `profiles/backend.go-service/docs/fr/backend-go.md` (2026-10-29, DEC-2026-10-29-06 — la disposition est passée aux paquets de couche le 2026-12-11, DEC-2026-12-11-09)
> Modèle conceptuel : `core/docs/fr/architecture/backend-cqrs.md` — le sens des couches, le sens des dépendances et l'interdiction de références au sein d'un même niveau y sont définis. Ce document décide seulement comment Go les exprime.

## Résumé

- L'unité d'encapsulation en Go est le **paquet**. Les couches apparaissent donc sous forme de **chemin de paquet** sous `internal/` : chaque couche a un répertoire (`kit`, `platform`, `dataservice`, `coordinate`, `usecase`, `handler`), et un sujet (un domaine ou une partie de domaine) y est un paquet. Comme les couches sont des paquets, ce sont le compilateur et le contrôle des imports, et non la revue, qui tiennent le sens.
- La disposition qui place un paquet de fonctionnalité par domaine et y fait apparaître les couches sous forme de **fichiers par rôle** (`store.go`, `command.go`, `query.go`, `usecase.go`, `http.go`) n'est pas la disposition par défaut. Elle ne subsiste que comme la disposition qu'un projet conserve telle quelle lorsqu'il porte déjà ainsi son stockage et ses cas d'usage (« Code déjà présent » dans la section Disposition ci-dessous).
- Pile de référence : `net/http` standard (routage par motifs de Go 1.22), `pgx`, `sqlc` (génère des fonctions de requête typées à partir de SQL), `log/slog`. Un framework (gin, echo) est facultatif et la projection reste la même.
- Les interfaces sont définies **du côté de l'utilisateur** et restent petites (« accept interfaces, return structs »). C'est le même principe que la propriété des ports dans l'architecture hexagonale. On ne crée pas d'avance une interface par struct.
- Les frontières sont imposées par le compilateur (pas d'import circulaire), le répertoire `internal/`, les identifiants en minuscule et `depguard` (golangci-lint).

## Disposition

```
cmd/api/main.go                 Assemblage de Route — démarrage du serveur, câblage des dépendances (DI écrite à la main). Le seul endroit qui choisit les implémentations
internal/
  kit/                          L1 — fonctions pures, codes d'erreur, types valeur, petits types que les sujets se montrent entre eux (aucun import de framework)
  platform/                     LM1 — pool db, aide de transaction (WithTx), configuration, configuration des journaux (pgxpool, slog)
  dataservice/
    order/                      L2 — paquet propriétaire des tables d'un sujet : store en minuscule, CommandService, QueryService, types d'entité
      models.go                 types qui ne sont pas des entités — modèles de lecture, types d'état et de résultat que les services transmettent vers le haut
      internal/db/              sortie générée de sqlc
    ledger/ …
  coordinate/
    payment/                    LM2 — combinaison que des cas d'usage partagent (seulement quand un deuxième cas d'usage en a besoin)
  usecase/
    order/                      L3 — cas d'usage : regroupe les services de données, calcule, met le résultat en forme, ouvre la transaction
  handler/                      Route — handler : validation, conversion de la réponse, correspondance des erreurs, n'importe que usecase
```

| Couche conceptuelle | En Go | Nom | Ce qu'elle peut référencer |
|---|---|---|---|
| L1 | `internal/kit`, un paquet par technologie externe (signature de jetons, courrier, stockage d'objets) qui l'enveloppe | `PageRequest`, `func Convert(...)` | rien de ce module |
| LM1 | `internal/platform` | `NewPool`, `WithTx` | L1 |
| L2 niveau inférieur | le store de `internal/dataservice/<sujet>` — enveloppe des `Queries` de sqlc | `type store struct{ q *db.Queries }` (minuscule : caché hors du paquet) | L1, LM1 — jamais un autre paquet `dataservice` |
| L2 niveau supérieur | les types de service du même paquet | `order.CommandService`, `order.QueryService` (avec plusieurs tables dans un paquet, `ItemCommandService`, `ItemQueryService`) | comme ci-dessus |
| LM2 | `internal/coordinate/<sujet>` | `PaymentCoordinator` | L2 et en dessous — jamais un autre paquet `coordinate` |
| L3 | `internal/usecase/<sujet>` | `type CommandCompositeService struct` | LM2, L2, L1 — jamais un autre paquet `usecase` |
| Route | `internal/handler`, `cmd/<app>` | `func (h *Handler) CreateOrder(w, r)` | L3 |

- Un paquet de service de données porte le nom d'un **sujet**, et non celui d'une table (`dataservice/order`, `dataservice/ledger`). Les tables qui servent un même sujet peuvent partager un paquet, mais chaque table a **exactement un propriétaire**, et aucun autre paquet ne la lit ni ne l'écrit. Le schéma se tient en **un fichier par table** (`<table>.sql` ou `<table>.hcl`), quel que soit le regroupement dans le code, et chaque fichier nomme le service de données propriétaire.
- Le store est un **type en minuscule** : aucun autre paquet ne peut l'utiliser. Un cas d'usage qui atteint un store ne compile pas. Le code généré par sqlc est toujours exporté en majuscules : on le place dans `internal/dataservice/<sujet>/internal/db` pour le cacher par la règle `internal` de Go.
- Le type qui dit à quoi ressemble une ligne stockée porte le nom même de l'entité (`Order` — sans suffixe `Row`, `Entity` ni `Model`). Quand la spécification donne déjà le type des lignes de cette table, ce type est l'entité. L'entité peut monter jusqu'aux couches qui appellent les services, et s'arrête avant l'entrée (Route).
- Que deux services d'un même paquet s'utilisent l'un l'autre, ni le compilateur ni le contrôle des imports ne le voient. **L'interdiction de références au sein d'un même niveau est tenue par la revue et les tests du paquet** : les types du niveau supérieur de L2 ne se détiennent pas mutuellement comme champs, et `store` ne connaît pas les types de service.
- Évitez le bégaiement dans les noms : `order.CommandService`, et non `order.OrderService`. La couche est dans le chemin : on ne la répète pas dans le nom du paquet (`dataservice/order`, et non `dataservice/orderdata`). On ne crée pas de paquets `util`, `common`, `helper` ou `manager`.
- **Code déjà présent.** Qu'une disposition existe se décide d'après ce que le code contient déjà, et non d'après l'existence de fichiers. Si la lecture et l'écriture d'un stockage, et le fait de les appeler pour mener à bien un travail, se trouvent déjà dans des paquets ou des fichiers par rôle qui leur sont propres, la disposition existe. On suit alors cette disposition et les règles d'import propres au projet, sans redisposer les paquets existants ni découper un service de données par table (on ne le fait que lorsque c'est la tâche). S'il n'y a qu'un fichier d'entrée, les types de contrat reçus, la configuration et l'outillage de test, ou si tout est posé à plat dans un seul paquet, il n'y a pas de disposition, et l'on dispose le code selon le tableau ci-dessus. On écrit lequel des deux cas s'applique dans `.strata/layer-map.yaml` avant la première modification, et les sessions suivantes lisent ce fichier. Un propriétaire par table, pas d'import latéral, et la règle des constructeurs ci-dessous se tiennent dès la première modification dans les deux cas.

## Dépendances et interfaces

```go
// internal/usecase/order/place.go — L3
type CommandCompositeService struct {
    pool     *pgxpool.Pool
    orders   *orderdata.CommandService          // internal/dataservice/order
    payments *paymentcoord.PaymentCoordinator   // internal/coordinate/payment — combinaison que d'autres cas d'usage utilisent aussi
}

func NewCommandCompositeService(pool *pgxpool.Pool, orders *orderdata.CommandService, payments *paymentcoord.PaymentCoordinator) *CommandCompositeService {
    return &CommandCompositeService{pool: pool, orders: orders, payments: payments}
}

func (s *CommandCompositeService) PlaceOrder(ctx context.Context, in PlaceOrderInput) (PlaceOrderResult, error) {
    var out PlaceOrderResult
    err := platform.WithTx(ctx, s.pool, func(tx pgx.Tx) error {
        o, err := s.orders.Create(ctx, tx, in.toNew())
        if err != nil { return err }
        out = resultOf(o)
        return s.payments.Authorize(ctx, tx, o.ID, in.Total)
    })
    return out, err
}
```

- Les paquets `dataservice` ne s'importent jamais entre eux, ni les paquets `coordinate` entre eux, ni les paquets `usecase` entre eux (L3 ↔ L3 interdit). Go interdit les imports circulaires : avec ces règles, les dépendances ne pointent que vers le bas. Un cas d'usage n'atteint un autre sujet que vers le bas : il appelle le service de données de ce sujet, ou passe par une combinaison (`<Concern>Coordinator`) que les deux cas d'usage appellent. Ne passez pas un cas d'usage à un autre sous forme d'interface pour contourner cette interdiction — descendez la partie partagée dans une combinaison.
- Une combinaison ne détient pas d'état et n'ouvre pas de transaction. Elle s'exécute dans la transaction ouverte par son appelant.
- Ne créez pas d'avance une interface par struct. Les interfaces n'existent qu'aux frontières qui exigent une substitution (doublures de test, implémentations alternatives).
- `cmd/<app>/main.go` construit tout et passe les implémentations. Aucun autre endroit ne choisit une implémentation.
- Hors de son propre paquet, un type se construit par son constructeur (`New<Type>(...)`), et non par un littéral de struct. Quand on ajoute une dépendance à un type que d'autres endroits construisent déjà, l'assemblage existant doit continuer à fonctionner sans être modifié : le constructeur fournit une valeur par défaut, ou le type la tire de ce qu'il détient déjà. Un champ ajouté ne doit pas provoquer de panique lorsqu'il n'a pas été renseigné (un littéral de struct auquel il manque un champ compile en Go et n'échoue qu'à l'exécution).

## Commandes et requêtes

- Écriture : les méthodes de `CommandService` n'ouvrent pas elles-mêmes de transaction et s'exécutent dans la transaction qu'on leur passe (elles y lient les `Queries` sqlc de leur propre paquet). C'est le cas d'usage (L3) qui ouvre l'ensemble avec `platform.WithTx` et le passe vers le bas (DEC-2026-12-09-11).
- Lecture : `QueryService` peut renvoyer tel quel le résultat des fonctions de requête générées par sqlc (jointures comprises). Il n'a pas à passer par les types d'entité, et ces modèles de lecture se placent dans `models.go`.
- Entrée : ce qu'un handler reçoit et renvoie, ce sont des types définis à cette fin, et non des entités. Un type qui ne sert que là porte un suffixe qui distingue ce qui entre de ce qui sort (`Req` et `Res`, ou `Params` et `Result`).

## Application des règles

| Quoi | Outil |
|---|---|
| Sens des couches ; pas d'import entre paquets au sein de `dataservice`, de `coordinate` et de `usecase` ; `handler` n'importe que `usecase` ; `kit` n'importe rien de ce module | règles `depguard` de `golangci-lint` (par chemin de paquet). On les installe une fois : `python3 $STRATA_KIT/tools/install_checks.py . --set MODULE=<chemin du module> --apply`. Un projet qui utilise `go-arch-lint` y écrit les mêmes règles |
| Règles d'import d'un projet qui conserve la disposition en fichiers par rôle | la même commande d'installation avec `--choice depguard-rolefiles` |
| Bloquer l'exposition hors du paquet | identifiants en minuscule, `internal/` — aucun contrôle n'a à le vérifier à part |
| Dépendances circulaires | le compilateur |
| Références entre deux services d'un même paquet | aucun outil — la revue et les tests du paquet |
| Formatage et vérifications statiques | `gofmt`, `go vet`, `staticcheck` |
| Tests | `go test ./...` (store contre un vrai PG via testcontainers) |

Quand un contrôle bloque un import, on change la conception, pas le contrôle. Les modèles et le relevé des vérifications se trouvent dans `profiles/backend.go-service/enforcement/README.md`.

## Marqueurs

En Go, le marqueur se place dans le commentaire godoc sans le `@` (`core/rules/naming-convention.yaml` markers.language_format.go, `core/docs/fr/conventions/strata-markers.md`) :

```go
// strata:port L2-QueryService
type QueryService struct{ … }
```
