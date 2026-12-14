---
title: Conventions Rust
status: ready   # draft | ready — seules les pages ready sont publiées
translated_from: 551b84e31376
---

# Conventions Rust

## Résumé

Cette page s'adresse à qui construit en Rust un service, un shell natif (Tauri) ou un petit outil, et cherche comment disposer les couches dans les modules et les crates et comment bloquer le sens des couches. Le profil est `service.rust`, et il est encore draft : les documents et les règles existent et le kit a un contrôle des couches pour une crate unique, mais ce contrôle n'a encore été exécuté sur aucun projet réel. Le 2026-12-12, il est passé sans rien signaler sur cinq arborescences disposées selon cette convention, et il a signalé toutes les violations ajoutées à la main.

Les couches apparaissent sous forme de cinq **chemins de module** (`kit`, `domain`, `infra`, `app`, `api`). Cela vaut dans tout projet. Dans une crate unique, ce sont les modules de premier niveau de la crate ; dans un workspace Cargo, ce sont des crates de même nom. Dans un workspace, importer une dépendance qui n'est pas déclarée dans `Cargo.toml` est une erreur de compilation : le compilateur tient donc le sens des couches. Une crate unique reste une crate unique, et on ne la convertit en workspace que lorsque c'est la tâche. Dans les deux cas, le point clé est que `app` ne connaisse pas `infra`. Les petits outils et les shells Tauri qui n'ont pas la forme commande/requête répartissent les rôles de point d'entrée, de cœur et d'adaptateurs par modules et par visibilité à l'intérieur d'une seule crate.

Un projet qui porte déjà son stockage et ses cas d'usage dans des modules ou des crates qui leur sont propres conserve cette disposition. Un projet qui n'a qu'un fichier d'entrée et de la configuration, ou dont tous les fichiers sont posés à plat dans `src/`, est considéré comme sans disposition et se dispose selon les modules ci-dessus. On écrit lequel des deux cas s'applique dans `.strata/layer-map.yaml` avant la première modification.

Les rôles se répartissent comme dans les autres langages. La Couche d'accès aux données (L2) ne fait que du contrôle de données simple et n'ouvre pas elle-même de transaction. La Couche de composition des cas d'usage (L3) regroupe plusieurs appels, calcule, met le résultat en forme de réponse et ouvre la transaction de l'ensemble à enregistrer d'un seul coup.

Les règles complètes se trouvent dans le [document sur les couches](../../../../profiles/service.rust/docs/fr/backend-rust-layers.md) et dans le [document sur le style de code](../../../../profiles/service.rust/docs/fr/backend-rust.md).

## Tableau

La correspondance entre les modules d'un service et les couches. Dans un workspace, ce sont des crates de même nom.

| Module | Couche | Ce qu'il contient | Modules qu'il peut référencer |
|---|---|---|---|
| `kit` | Couche de composants sans dépendance (L1) | Fonctions pures, codes d'erreur, types de page | Aucun (à peine serde) |
| `domain` | L1 (domaine) et ports | Entités, objets valeur, contrôle des invariants, traits de stockage | `kit` |
| `infra` | Couche de base partagée (LM1), Couche d'accès aux données (L2) niveau inférieur | Pool de base de données et transactions, implémentations des ports | `kit`, `domain` |
| `app` | L2 niveau supérieur, Couche de coordination du domaine (LM2), Couche de composition des cas d'usage (L3) | CommandService, QueryService, Coordinator, UseCase | `kit`, `domain` |
| `api`, `main` | Couche d'entrée des requêtes (Route) | Routeur et handlers axum, assemblage qui injecte les implémentations dans `app` | `app`, `infra`, `kit` |

Un petit outil ou un shell Tauri qui n'a pas la forme commande/requête découpe ainsi une seule crate :

| Module | Ce qu'il fait |
|---|---|
| Partie assemblage de `main.rs` et `lib.rs` | Configuration, création des adaptateurs, enregistrement de l'état et des commandes dans le `Builder` de Tauri |
| `commands` (Tauri) ou `cli` | Couche d'entrée des requêtes. Une fonction `#[tauri::command]` ne fait que valider l'entrée et convertir la réponse, et appelle le cœur |
| Modules du cœur | Le travail lui-même. Définissent sous forme de traits les fonctions externes dont ils ont besoin |
| Modules d'adaptateurs | Fichiers, réseau, processus, stockage. Masqués hors de la crate par `pub(crate)` |

Les outils qui gardent chaque frontière :

| Quoi | Outil |
|---|---|
| Sens des couches dans un workspace (dépendance de `app` vers `infra`, etc.) | Déclarations de dépendances dans le `Cargo.toml` de chaque crate — à la compilation |
| Sens entre les modules de couche d'une crate unique, et un cas d'usage qui référence le cas d'usage d'un autre domaine | Le contrôle des couches du kit — s'installe avec `"$STRATA_PYTHON" "$STRATA_KIT/tools/install_checks.py" . --apply`, qui écrit `tools/strata/check_rust_layers.py` et `tests/strata_layers.rs` ; `cargo test` exécute alors le contrôle. Les chemins écrits avec `super::`, les réexports et les chemins construits par des macros ne sont pas contrôlés — revue |
| Exposition hors de la crate | `pub(crate)`, modules privés |
| Autres références entre modules d'une même crate (deux services d'un même module qui s'utilisent l'un l'autre, par exemple) | Ni le compilateur ni le contrôle des couches ne les bloquent — visibilité et revue |
| Formatage, lint, tests | `cargo fmt --check`, `cargo clippy --no-deps -- -D warnings`, `cargo test` |

## Compléments

**Séparer les niveaux par la visibilité.** On n'exporte que ce dont la couche suivante a besoin, et le reste des frontières se marque par la visibilité. Dans un workspace, seul ce qui est exporté vers d'autres crates est `pub`, ce qui ne sert qu'à l'intérieur de la crate est `pub(crate)`, et ce qui reste dans un module est privé. Dans une crate unique, seule l'interface propre de la crate est `pub`, ce qu'une couche montre à la couche suivante est `pub(crate)`, et ce que seul son propre module utilise est privé ou `pub(super)`. Par exemple, dans un workspace, si les fonctions d'aide à l'écriture par entité de `app` sont `pub(crate)`, `api` ne peut pas les appeler directement. Dans un service, `infra` contient à la fois le socle commun et le niveau inférieur de L2 : entre les deux, ce n'est pas le compilateur mais la visibilité des modules et la revue qui tiennent la frontière.

**Les cas d'usage ne s'utilisent pas entre eux.** Ce que deux cas d'usage partagent descend dans une combinaison de `app::<préoccupation>::coordinator`, et chaque cas d'usage l'appelle. Une combinaison ne détient pas d'état et n'ouvre pas de transaction.

**Ports et asynchrone.** Un port est un trait possédé par le côté qui l'utilise (`domain` ou un module du cœur). Si l'on écrit tel quel `async fn` dans un trait public, on ne peut pas promettre que la future renvoyée est `Send` : le compilateur émet l'avertissement `async_fn_in_trait`, qui devient une erreur derrière la porte `-D warnings`. Pour un port utilisé avec le runtime multithread de tokio, écrivez `Send` dans le type de retour ([blog Rust](https://blog.rust-lang.org/2023/12/21/async-fn-rpit-in-traits.html)).

```rust
pub trait OrderStore {
    fn insert(&self, order: NewOrder) -> impl Future<Output = Result<OrderId, StoreError>> + Send;
}
```

N'utilisez la crate `async-trait` que lorsqu'il faut échanger l'implémentation à l'exécution et qu'un `Arc<dyn Trait>` est donc nécessaire. Ne créez de trait d'interface qu'aux frontières où l'on échange l'implémentation, pas pour regrouper du code.

**Transactions.** L'`OrderCommandService` de L2 n'ouvre pas lui-même de transaction : il s'exécute dans la transaction qu'on lui passe (par exemple un `&mut sqlx::Transaction`). Le stockage ne fait que recevoir la transaction et ne la valide pas. Le cas d'usage (L3) ouvre la transaction, appelle plusieurs fonctions de L2, puis valide. Côté lecture, l'`OrderQueryService` place directement le résultat de la requête dans un DTO avec `sqlx::query_as!`, sans avoir à passer par les entités du domaine.

**Erreurs des commandes Tauri.** Les erreurs d'une `#[tauri::command]` sont sérialisées et transmises à l'écran. Ne les écrasez pas dans un `Result<_, String>` : implémentez `serde::Serialize` sur un type d'erreur construit avec `thiserror`, pour que l'écran puisse distinguer les sortes d'erreur.

**Noms, erreurs et outils.** Les noms suivent les [Rust API Guidelines](https://rust-lang.github.io/api-guidelines/naming.html) (`as_`, `to_`, `into_`, getters sans `get_`, `new` et `try_new`, suffixe `Ext`). Une simple absence est un `Option`, un cas dont l'appelant doit connaître la raison est un `Result`, un bug ou une violation d'invariant est un `panic!` ; les erreurs de bibliothèque utilisent `thiserror`, celles des binaires `anyhow`. À la place de `unwrap()`, utilisez `?` ou un `expect("...")` qui en donne la raison. Le formatage suit les valeurs par défaut de [rustfmt](https://rust-lang.github.io/rustfmt/), zéro avertissement de `cargo clippy` est le seuil de la CI, et chaque bloc `unsafe` porte sa raison dans un `// SAFETY:`. Les lints communs au workspace s'écrivent une seule fois dans `[workspace.lints]`, et la version minimale de Rust prise en charge se déclare avec `rust-version`.

**Consigner les résultats du contrôle.** Enveloppez le contrôle des couches installé dans une crate unique, comme dans `"$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family layers -- python3 tools/strata/check_rust_layers.py .`, et chaque exécution laisse son résultat dans le vault. Un workspace n'a pas besoin de ce contrôle : le `Cargo.toml` de chaque crate tient le sens. Voir [Envelopper un vérificateur existant](../../guides/wrap-an-existing-checker.md). Les commandes du kit de cette page s'écrivent `"$STRATA_PYTHON" "$STRATA_KIT/…"`. Dans une session Claude Code, le plugin définit ces deux valeurs ; hors session, `sh <plugin>/hooks/run.sh where` les affiche ([Installation](../../getting-started/01-install.md)).

**Marqueurs.** On les place dans les commentaires de documentation. La couche d'un fichier s'écrit `/// @strata:layer L2`, et quand on précise aussi le nom du service, `/// @strata:port L2-OrderQueryService`. Ce qu'est un marqueur est expliqué dans [Couches et noms](../../concepts/layers-and-naming.md).
