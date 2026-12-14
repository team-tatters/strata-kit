# Backend Rust — Projection du modèle conceptuel

> Référence : strata-kit `profiles/service.rust/docs/fr/backend-rust-layers.md` (2026-10-29, DEC-2026-10-29-06 — la base de la disposition est passée au chemin de module le 2026-12-11, DEC-2026-12-11-09)
> Modèle conceptuel : `core/docs/fr/architecture/backend-cqrs.md` · style de code et marqueurs : `profiles/service.rust/docs/fr/backend-rust.md` (fondé sur le Google Rust Style Guide, DEC-2026-10-22-01)

## Résumé

- Les couches apparaissent sous forme de **chemin de module** (`kit`, `domain`, `infra`, `app`, `api`). Cela vaut dans tout projet : dans un crate unique, ce sont les modules de premier niveau du crate (`src/kit`, `src/domain`, `src/infra`, `src/app`, `src/api`), et dans un workspace Cargo, ce sont des crates de même nom.
- Le workspace est un contenant plus fort que l'on pose par-dessus. Si une dépendance n'est pas déclarée dans `Cargo.toml`, l'import lui-même est une erreur de compilation ; le compilateur tient donc le sens des couches **à la compilation**. Un crate unique reste un crate unique — on ne le convertit en workspace que lorsque c'est la tâche.
- Pile de référence : `axum` (HTTP), `tokio` (runtime), `sqlx` (SQL vérifié à la compilation), `serde`, `thiserror` (erreurs de bibliothèque) / `anyhow` (erreurs de binaire), `tracing`.
- Les noms de module (de crate dans un workspace) utilisent le vocabulaire courant du camp Rust (domain, app, infra, api), et le tableau ci-dessous décide à quelle couche conceptuelle chacun correspond. Les marqueurs (`@strata:layer`) utilisent les noms des couches conceptuelles.
- Les traits n'existent qu'aux frontières qui exigent une substitution (ports de dépôt, systèmes externes). Ne les créez pas simplement pour regrouper du code (backend-rust.md).

## Disposition

Dans un crate unique, les cinq couches sont des modules sous `src/`. Dans un workspace, les mêmes cinq sont des crates sous `crates/` (`[workspace] members = ["crates/*"]`), et le « Dépend de » ci-dessous s'écrit dans le `Cargo.toml` de chaque crate.

```
src/
  main.rs (ou lib.rs)     déclare les cinq modules à mesure qu'ils deviennent nécessaires. Assemblage qui construit les implémentations d'infra et les passe à app
  kit/          L1      fonctions pures, codes d'erreur, types de page. Dépend de : rien (serde tout au plus)
  domain/       L1 (domaine), ports  entités, objets valeur, vérification d'invariants, calcul pur, traits de dépôt (ports). Dépend de : kit
  infra/        LM1, L2 niveau inférieur  sqlx PgPool, transactions, implémentations de ports (Repository, requêtes). Dépend de : kit, domain
  app/          L2 niveau supérieur, LM2, L3  CommandService, QueryService, Coordinator, UseCase. Dépend de : kit, domain (ne connaît pas infra)
  api/          Route   axum Router, handlers, extracteurs, conversion de la réponse. Dépend de : app, infra, kit
```

| Couche conceptuelle | Module (crate de même nom dans un workspace) | Exemples de noms |
|---|---|---|
| L1 | `kit`, types et fonctions libres de `domain::<domaine>` | `PageRequest`, `fn convert_unit(...)` |
| LM1 | `infra::db` | configuration de `PgPool`, `with_tx` |
| L2 niveau inférieur | `infra::<domaine>` — implémentations de ports | `PgOrderRepository`, `order_queries.rs` |
| L2 niveau supérieur | `app::<domaine>::{command, query}` | `OrderCommandService`, `OrderQueryService` |
| LM2 | `app::<sujet>::coordinator` | `PaymentCoordinator` |
| L3 | `app::<domaine>::usecase` | `OrderCommandUseCase` |
| Route | `api::<domaine>`, `main` | `async fn create_order(State(app): State<AppState>, Json(body): Json<CreateOrder>)` |

- L'essentiel est que `app` ne dépend pas d'`infra`. `app` ne voit que les traits de port de `domain`, et un seul point d'assemblage (`main`, ou la fonction d'entrée du crate pour une bibliothèque) construit les implémentations et les fournit. Dans un workspace, `Cargo.toml` impose ce sens. Dans un crate unique, le compilateur ne le tient pas ; c'est le contrôle des couches exécuté par `cargo test` qui le tient (tableau d'application des règles ci-dessous). On n'écrit pas `use crate::infra` sous `src/app`, ni `use crate::app` ou `use crate::infra` sous `src/domain` et `src/kit`.
- On n'exporte que ce dont la couche suivante a besoin, et le reste des frontières se marque par la **visibilité**. Dans un workspace, seul ce qui est exporté vers d'autres crates est `pub`, ce qui n'est utilisé qu'au sein du crate est `pub(crate)`, et ce qui est dans un module est privé. Par exemple, les aides d'écriture au niveau de l'entité dans `app` sont `pub(crate)` pour que `api` ne puisse pas les appeler directement. Dans un crate unique, seule l'interface propre du crate est `pub`, ce qu'une couche montre à la couche suivante est `pub(crate)`, et ce que seul son propre module utilise est privé ou `pub(super)` — la struct de Repository reste privée dans `infra::<domaine>` et s'atteint par le port.
- Une entité est un type de `domain::<domaine>` et porte le nom même de l'entité (`Item` — sans suffixe `Entity` ni `Model`). `app` travaille sur les entités et peut les transmettre à son appelant ; l'entité s'arrête avant l'entrée (Route). Une struct de ligne qui ne fait que transporter des colonnes reste privée dans `infra::<domaine>`.
- **Code déjà présent.** Si la lecture et l'écriture d'un stockage, et le fait de les appeler pour mener à bien un travail, se trouvent déjà dans des modules ou des crates qui leur sont propres, on suit cette disposition sans la refaire. S'il n'y a qu'un fichier d'entrée, les types de contrat reçus, la configuration et l'outillage de test, ou si tous les fichiers sont posés à plat dans `src/`, il n'y a pas de disposition, et l'on dispose le code selon les modules ci-dessus. On écrit lequel des deux cas s'applique dans `.strata/layer-map.yaml` avant la première modification.
- L2 forme **un jeu par entité** : chaque table a son propre port et son Repository dans `infra`, son propre `<Entity>CommandService` et son propre `<Entity>QueryService`.
- L'interdiction de références au sein d'un même niveau (service ↔ service, cas d'usage à cas d'usage) est une frontière de module à l'intérieur d'`app`, donc le compilateur ne peut pas la bloquer. Le contrôle des couches d'un crate unique signale un cas d'usage qui référence le cas d'usage d'un autre domaine ; il ne regarde pas deux services d'un même module qui s'utilisent l'un l'autre. Cela se tient par la visibilité et la revue. Ce que deux cas d'usage partagent descend dans une combinaison de `app::<sujet>::coordinator`, sans qu'ils s'appellent l'un l'autre.

## Ports et commandes/requêtes

```rust
// src/domain/order/port.rs (dans un workspace, crates/domain/src/order/port.rs) — port (appartient au côté consommateur)
pub trait OrderStore: Send + Sync {
    // un async fn dans un trait public émet l'avertissement async_fn_in_trait (erreur avec -D warnings) : on écrit donc la forme qui précise Send
    fn insert(&self, tx: &mut Tx, new: NewOrder) -> impl Future<Output = Result<OrderId, StoreError>> + Send;
}

// src/app/order/usecase.rs — L3
pub struct OrderCommandUseCase<S: OrderStore, P: PaymentAuthorizer> {
    cmd: OrderCommandService<S>,
    payments: P,
}
```

- Écriture : `OrderCommandService` n'ouvre pas lui-même de transaction et s'exécute dans la transaction qu'on lui passe (une abstraction de `domain` ou un handle transmis par `infra`). Le stockage ne fait que recevoir la transaction et ne la valide pas. C'est le cas d'usage (L3) qui ouvre et valide la transaction (DEC-2026-12-09-11).
- Lecture : `OrderQueryService` place directement les résultats de jointures dans des DTO avec `sqlx::query_as!`. Le modèle de lecture n'a pas à passer par les entités de domaine.
- Par défaut, les ports s'écrivent avec un retour `-> impl Future<Output = …> + Send` (Rust 1.75+) et des génériques, comme dans l'exemple ci-dessus. Les traits à `async fn` natif ne peuvent pas être utilisés comme `dyn` ; si vous avez besoin de `Arc<dyn Trait>` parce que l'implémentation doit être échangée à l'exécution, utilisez le crate `async-trait`.

## Outils à un seul crate et shells Tauri

Les petits outils et les shells Tauri qui n'ont pas la forme commande/requête répartissent les rôles de point d'entrée, de cœur et d'adaptateurs par modules et par visibilité à l'intérieur d'un seul crate (DEC-2026-12-09-12). Un service qui détient un état stocké se dispose selon les cinq modules ci-dessus, même s'il n'a qu'un seul crate.

| Module | Rôle |
|---|---|
| Partie assemblage de `main.rs` et `lib.rs` | Configuration, création des adaptateurs, enregistrement de l'état et des commandes dans le `Builder` de Tauri |
| `commands` (Tauri) ou `cli` | Couche d'entrée des requêtes — une fonction `#[tauri::command]` ne fait que valider l'entrée et convertir la réponse, et appelle le cœur |
| Modules du cœur | Le travail lui-même. Les fonctions externes sont définies sous forme de traits (ports) |
| Modules d'adaptateurs | Fichiers, réseau, processus, stockage. Masqués par `pub(crate)` |

- Les erreurs des commandes Tauri sont sérialisées vers l'écran. Au lieu de `Result<_, String>`, implémentez `serde::Serialize` sur un type d'erreur `thiserror` pour que l'écran puisse distinguer les sortes d'erreur.
- À l'intérieur d'un seul crate, le compilateur ne peut pas bloquer le sens entre modules. Les adaptateurs sont `pub(crate)`, et on vérifie en revue que le cœur n'appelle pas directement les adaptateurs.

## Application des règles

| Quoi | Outil |
|---|---|
| Sens des couches (`app` → `infra` interdit, etc.) | workspace : déclarations de dépendances dans le `Cargo.toml` de chaque crate — à la compilation. On n'ajoute pas une dépendance pour faire compiler un import : on déplace le code |
| Sens entre les modules de couche d'un crate unique, et un cas d'usage qui référence le cas d'usage d'un autre domaine | le compilateur ne peut pas le tenir — c'est le contrôle des couches exécuté par `cargo test` qui le tient. `python3 $STRATA_KIT/tools/install_checks.py . --apply` installe `tools/strata/check_rust_layers.py` et `tests/strata_layers.rs`. Un chemin `crate::<couche>` que le tableau n'autorise pas est une violation : on déplace le code. Ne sont pas contrôlés : les chemins écrits avec `super::`, les réexports, les chemins construits par des macros et deux services d'un même module qui s'utilisent l'un l'autre — visibilité et revue. Un workspace n'a pas besoin de ce contrôle |
| Exposition hors du crate ou du module | `pub(crate)`, `pub(super)`, modules privés |
| Format et lint | `cargo fmt --check`, `cargo clippy --no-deps -- -D warnings` |
| Tests | `cargo test` ; les requêtes sont aussi vérifiées en CI grâce aux métadonnées hors ligne de `sqlx` (`cargo sqlx prepare`) |

## Marqueurs

Écrivez-les dans les commentaires de documentation avec le nom de la couche conceptuelle (`backend-rust.md` §Marqueurs Strata) :

```rust
/// @strata:port L2-OrderQueryService
pub struct OrderQueryService { … }
```
