---
title: Conventions Python (proposition)
status: ready   # draft | ready — seules les pages ready sont publiées
translated_from: c0b66643071f
---

# Conventions Python (proposition)

## Résumé

Cette page s'adresse à qui veut essayer d'appliquer les principes de couches de strata-kit à un projet Python. **Le kit n'a pas encore de profil Python.** Il n'y a ni règle de détection permettant à l'assistant de reconnaître un projet Python, ni modèle de vérificateur de couches, ni correspondance Python dans le fichier de règles de couches, ni format de marqueur. Cette page est une première proposition qui transpose à Python les mêmes principes que les profils des autres langages. Pour entrer dans le kit, il faudra un document de profil, un modèle de vérificateur et une décision qui les adopte. D'ici là, un projet Python commence avec le profil `core.generic`, qui n'utilise que les consignes communes.

Les rôles se répartissent comme dans les autres langages. La Couche d'accès aux données (L2) ne fait que du contrôle de données simple et n'ouvre pas elle-même de transaction. La Couche de composition des cas d'usage (L3) regroupe plusieurs appels, calcule, met le résultat en forme de réponse et ouvre la transaction de l'ensemble à enregistrer d'un seul coup.

La proposition tient en trois points. Un domaine est un package, et les couches y apparaissent sous forme de **modules**. Les ports vers d'autres domaines sont définis, petits, par le package qui les utilise, avec `typing.Protocol`. Comme Python n'a aucun mécanisme pour bloquer les imports à l'exécution, le sens des couches est bloqué en CI par des **contrats import-linter**.

## Tableau

Dans l'organisation proposée, les couches apparaissent ainsi (`src/shop/orders/` est un domaine) :

| Couche | En Python | Exemple de nom |
|---|---|---|
| Couche de composants sans dépendance (L1) | Fonctions de module et valeurs qui n'importent aucun framework | `money.convert()`, les dataclasses frozen de `orders/models.py` |
| Ports | `typing.Protocol` dans `orders/ports.py` | `PaymentAuthorizer` |
| Couche de base partagée (LM1) | `platform/db.py` — moteur, fabrique de sessions, port de transaction | `session_scope()` |
| Couche d'accès aux données (L2), niveau inférieur | `orders/repository.py` | `SqlOrderRepository` |
| Couche d'accès aux données (L2), niveau supérieur | `orders/commands.py`, `orders/queries.py` | `create_order()`, `list_orders()` |
| Couche de composition des cas d'usage (L3) | `orders/use_cases.py` | `place_order()` |
| Couche d'entrée des requêtes (Route) | `orders/api.py` | `router = APIRouter(prefix="/orders")` |

Les outils qui gardent chaque frontière :

| Quoi | Outil |
|---|---|
| Sens des couches à l'intérieur d'un domaine | Contrat import-linter `layers` |
| Imports directs entre packages de domaine | Contrat import-linter `independence` |
| Imports de framework dans L1 | Contrat import-linter `forbidden` |
| Références entre services de commande et services de requête | Dans le même contrat `layers`, écrire les deux modules sur une même ligne, `"commands \| queries"`, pour qu'ils ne puissent pas s'importer l'un l'autre |
| Formatage, lint, types, tests | `ruff format --check`, `ruff check`, `mypy` ou `pyright`, `pytest` |

## Compléments

**Base.** On suit [PEP 8](https://peps.python.org/pep-0008/) et [PEP 257](https://peps.python.org/pep-0257/) (docstrings). Les outils recommandés sont `uv` (dépendances et environnement virtuel), [`ruff`](https://docs.astral.sh/ruff/) (formatage et lint), `mypy` ou `pyright` (types) et `pytest`. L'[organisation `src/`](https://packaging.python.org/en/latest/discussions/src-layout-vs-flat-layout/) est recommandée pour que les tests portent sur le package installé. Ce sont des recommandations, pas des obligations : le moteur du kit lui-même utilise une organisation plate et le `unittest` standard. La stack d'exemple pour un backend de service est FastAPI · SQLAlchemy 2.0 · Pydantic v2, mais avec un autre framework la correspondance des couches reste la même.

**Noms.** Modules, fonctions et variables en `snake_case`, classes en `CapWords`, constantes en `UPPER_SNAKE_CASE`. Pas de préfixe `I` ni `Abstract` pour les ports : ils portent tel quel le nom de leur rôle. Si aucun état n'est nécessaire, on ne crée pas de classe, on écrit une fonction de module. Les noms de modules disent leur but (`money.py`, `pagination.py`). Évitez les noms qui peuvent tout contenir, comme `helpers.py` ou `common.py` ; si un lieu de regroupement est vraiment nécessaire, appelez-le `util`, selon la règle de nommage commune du kit.

**Les ports sont des Protocol.** Python pratique le typage structurel : une implémentation n'a pas besoin d'hériter du port. Que le package utilisateur définisse avec `Protocol` seulement les méthodes dont il a besoin, c'est le même principe que « l'interface petite, définie du côté de qui l'utilise » de Go.

**Erreurs et transactions.** Chaque domaine a une exception de base, et les exceptions concrètes se placent en dessous. Quand vous enveloppez une erreur, reliez-la à sa cause avec `raise PlaceOrderError(...) from err`, et ne l'avalez pas avec un large `except Exception`. La transaction est ouverte par le cas d'usage (L3) avec `with session.begin():` ; les fonctions de commande et le stockage de L2 ne font que recevoir la session et ne valident pas. Les modèles ORM ne sortent pas de L2 : ils sont convertis en dataclasses ou en modèles Pydantic.

**Exemple de contrats import-linter.** Écrivez ceci dans `pyproject.toml` et exécutez `lint-imports` en CI. La syntaxe des contrats se trouve dans la [documentation d'import-linter](https://import-linter.readthedocs.io/en/stable/contract_types.html).

```toml
[tool.importlinter]
root_package = "shop"
include_external_packages = true   # nécessaire pour interdire des packages externes comme fastapi

[[tool.importlinter.contracts]]
name = "Sens des couches à l'intérieur d'un domaine"
type = "layers"
containers = ["shop.orders", "shop.payments"]
# "a | b" sur une même ligne : frères de même hauteur, qui ne peuvent pas s'importer. Entre parenthèses : couche facultative.
layers = ["api", "use_cases", "commands | queries", "repository", "(ports)", "models"]

[[tool.importlinter.contracts]]
name = "Pas d'import direct entre domaines"
type = "independence"
modules = ["shop.orders", "shop.payments"]

[[tool.importlinter.contracts]]
name = "L1 ne connaît aucun framework"
type = "forbidden"
source_modules = ["shop.money", "shop.orders.models"]
forbidden_modules = ["fastapi", "sqlalchemy"]
```

**Consigner les résultats du contrôle.** Même sans profil, on peut envelopper le vérificateur : `"$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family layers -- lint-imports`. Voir [Envelopper un vérificateur existant](../../guides/wrap-an-existing-checker.md). Les commandes du kit de cette page s'écrivent `"$STRATA_PYTHON" "$STRATA_KIT/…"`. Dans une session Claude Code, le plugin définit ces deux valeurs ; hors session, `sh <plugin>/hooks/run.sh where` les affiche ([Installation](../../getting-started/01-install.md)).

**Marqueurs (proposition).** Les règles de marqueurs du kit n'ont pas encore de format Python. Pour s'aligner sur le format des commentaires de documentation des autres langages, on propose de placer `@strata:layer L2` sur la dernière ligne de la docstring, et `@strata:port L2-OrderQueryService` quand on précise aussi le nom du service. Ce qu'est un marqueur est expliqué dans [Couches et noms](../../concepts/layers-and-naming.md).
