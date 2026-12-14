---
title: "3. Vérificateur de couches"
sidebar: { order: 3 }
status: ready   # draft | ready — seules les pages ready sont publiées
translated_from: a7b8ba95701c
---

# 3. Vérificateur de couches

## Ce que vous allez faire

La direction des couches fixée à la leçon 2 n'est pour l'instant qu'une demande : l'enfreindre n'arrête rien. Dans cette leçon, vous branchez dependency-cruiser, le vérificateur qui juge réellement cette règle. À la fin, vous saurez où et comment une violation de couche est attrapée, et vous pourrez régler la sévérité du contrôle selon la situation de votre projet.

Vous commencez par créer exprès une violation, dans laquelle un Semantic Component, qui ne devrait recevoir que des props, appelle directement un hook de données, et vous regardez le vérificateur et le hook d'édition l'attraper. Ensuite, en laissant la violation en place, vous changez le **niveau** de contrôle de `advisory` (signaler seulement) → `default` (bloquer, sauf dérogation qui indique une raison et une échéance) → `block` (toujours bloquer), et vous observez comment le résultat change ([glossaire](../../glossary.md)).

## À vous de jouer

### Brancher le vérificateur

Installez dependency-cruiser et un parseur YAML comme dépendances de développement, puis copiez dans le dépôt les quatre modèles de vérificateur fournis par le profil.

```sh
$ npm install --save-dev dependency-cruiser yaml
$ mkdir -p scripts/strata
$ E="$STRATA_KIT/profiles/frontend.next-web/enforcement"
$ for f in depcruise-layers.cjs depcruise-layers.core.cjs check-diff-rules.cjs diff-rules.json; do
    cp "$E/$f.template" "scripts/strata/$f"; done
```

Ajoutez deux lignes aux `scripts` de `package.json`. Le modèle cherche la layer map à côté de son propre dossier : si vous l'avez placé dans `scripts/strata/`, indiquez-lui l'emplacement de la map avec `STRATA_LAYER_MAP`. La seconde ligne servira à la leçon 4.

```json
"depcruise:layers": "STRATA_LAYER_MAP=.strata/layer-map.yaml depcruise --config scripts/strata/depcruise-layers.cjs src app",
"check:diff-rules": "node scripts/strata/check-diff-rules.cjs --base-ref main"
```

Vérifiez d'abord que le vérificateur est bien branché et que le code de la leçon 2 est propre.

```sh
$ npm run depcruise:layers
```

```text
✔ no dependency violations found (12 modules, 12 dependencies cruised)
```

Les nombres entre parenthèses dépendent des fichiers du dépôt. S'il ne signale aucune violation, commitez ce que vous avez jusqu'ici. Vous reviendrez à cet état dans la section suivante.

### Créer une violation

Vous voulez que le badge d'état ne reçoive que l'id de la commande et aille chercher l'état lui-même : vous modifiez donc `OrderStatusBadge`, un Semantic Component, pour qu'il appelle directement le hook de données. Comme vous l'avez vu à la leçon 2, Semantic Component ne peut pas utiliser DataState : c'est une violation de la règle.

```tsx
// src/ui/semantic/OrderStatusBadge.tsx
import { Badge } from '../primitives/Badge';
import { useOrderListQuery } from '../../data-state/useOrderListQuery';

export function OrderStatusBadge({ id }: { id: number }) {
  const { data = [] } = useOrderListQuery();
  return <Badge intent="success">{data.find((o) => o.id === id)?.status}</Badge>;
}
```

```sh
$ npm run depcruise:layers
```

```text
  error layer:Semantic_Component: src/ui/semantic/OrderStatusBadge.tsx → src/data-state/useOrderListQuery.ts

x 1 dependency violations (1 errors, 0 warnings). 12 modules, 12 dependencies cruised.
```

Une seule ligne montre quel fichier en a utilisé un autre et s'est fait attraper, et le code de sortie est 1. Le **hook d'édition**, qui s'exécute juste après que l'agent a modifié un fichier, voit la même violation. `check-layer` lance ce hook à la main.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" check-layer src/ui/semantic/OrderStatusBadge.tsx
```

```text
❌ Strata 레이어 위반 — 쓴 뒤 감지 — src/ui/semantic/OrderStatusBadge.tsx
   현재 레이어: Semantic_Component
   참조 가능: ['Foundation', 'Contract', 'Primitive_UI']

   ⚠ [dependency_direction] Semantic_Component에서 DataState 참조 불가. 허용: ['Foundation', 'Contract', 'Primitive_UI'] — src/data-state/useOrderListQuery.ts
     import: ../../data-state/useOrderListQuery
```

Le hook d'édition (son message est en coréen : « violation de couche — détectée après écriture », couche actuelle, couches qu'elle peut référencer) affiche en plus la liste des couches que la couche actuelle peut utiliser. Son code de sortie est 2 et, dans Claude Code, ce message revient directement à l'agent, qui corrige alors de lui-même.

### Changer le niveau

Quand vous enveloppez le vérificateur avec `kb enforce run`, le résultat est consigné dans le registre des violations du vault, et le niveau fixé par le projet décide s'il faut s'arrêter. Pour voir la différence entre les niveaux, lancez-le en laissant la violation en place.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" enforce run --family layers -- npm run --silent depcruise:layers
```

```text
BLOCK  enforce layers — layers 위반 (exit 1) — 기록: ~/workspace/vault/projects/shop-web/measurements/violations.yaml
…
```

Le `BLOCK` en début de ligne est le verdict (`위반` signifie « violation », `기록`, « consigné dans »). Aucun niveau n'ayant jamais été fixé, il est traité comme `block` et s'arrête avec le code de sortie 2. Un projet dont le code existant contient trop de violations pour les corriger tout de suite commence par `advisory`. Le niveau fait lui aussi partie des consignes : il est donc inscrit dans la proposition de l'assistant et passe par l'approbation.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" recommend . \
    --profile frontend.next-web --uses-vault yes --domain personal --harness claude --locale ko \
    --enforce layers=advisory --apply
```

```text
proposal: … → .strata/kit/proposal.next.yaml — .strata/kit/proposal.yaml is approved and kept; review proposal.next.yaml, then replace it and set approved: true
…
  ? enforcement: layers advisory — undeclared families are block (coverage, stages: advisory); …
```

L'assistant ne touche pas à la proposition déjà approuvée et écrit `proposal.next.yaml` à côté. Vérifiez ce qui change à l'aide d'un diff.

```sh
$ diff .strata/kit/proposal.yaml .strata/kit/proposal.next.yaml
```

```text
…
< enforcement: {}
---
> enforcement:
>   layers: advisory
…
< approved: true
---
> approved: false
```

Seules la ligne du niveau et la marque d'approbation changent. Si vous acceptez, remplacez l'ancienne proposition par la nouvelle, approuvez-la, régénérez, puis relancez le même contrôle.

```sh
$ mv .strata/kit/proposal.next.yaml .strata/kit/proposal.yaml   # puis approved: true
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" generate . --apply
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" enforce run --family layers -- npm run --silent depcruise:layers
```

```text
note   enforce layers — layers 위반 (exit 1) — 기록: ~/workspace/vault/projects/shop-web/measurements/violations.yaml
…
```

La même violation n'est cette fois que consignée comme `note`, et elle passe avec le code de sortie 0. Appliquez de la même manière `--enforce layers=default` et relancez :

```text
FAIL   enforce layers — layers 위반 (exit 1) — 기록: ~/workspace/vault/projects/shop-web/measurements/violations.yaml (default: 사유·기한으로 덮어쓸 수 있음)
…
```

`FAIL` est un échec mais, comme l'indique la note en fin de ligne (« peut être levé par une raison et une échéance »), il passe s'il existe une **dérogation** qui consigne une raison et une échéance. Corrigez maintenant la violation. Les données, c'est `OrderListSection`, un Feature Block, qui doit aller les chercher et passer la valeur de l'état au badge en props. Ici, restaurez simplement le fichier du badge.

```sh
$ git checkout src/ui/semantic/OrderStatusBadge.tsx
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" enforce run --family layers -- npm run --silent depcruise:layers
```

## Ce que vous devez voir

```text
enforce layers: clean (default)

✔ no dependency violations found (12 modules, 12 dependencies cruised)
```

La valeur entre parenthèses est le niveau en vigueur. Montez jusqu'à `--enforce layers=block`, relancez une fois et, quand vous voyez `clean (block)`, c'est terminé. `enforce show` indique le niveau actuel et l'endroit où les traces s'accumulent.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" enforce show
```

```text
enforcement: layers block · undeclared families: block (coverage: advisory)
ledger: ~/workspace/vault/projects/shop-web/measurements/violations.yaml
```

## Ce qui s'est passé

- **Le vérificateur ne contient pas les règles.** À l'exécution, `depcruise-layers.cjs` lit le `layer-rules.yaml` du kit et votre layer map, et en tire les règles d'interdiction. Quand une règle change, vous n'avez pas besoin de recopier le modèle.
- **Deux niveaux de vérification** : le hook d'édition (`kb check-layer`) est la voie rapide qui prévient l'agent juste après l'écriture, et dependency-cruiser, exécuté en CI, rend le verdict qui fait foi. Le hook d'édition ne bloque que les violations **créées par cette édition** ; celles qui existaient déjà dans le fichier sont seulement signalées.
- **Les règles que le sens des imports ne suffit pas à trancher** relèvent des règles diff. Un fichier de route peut utiliser DataState pour précharger côté serveur : qu'il appelle un hook client de lecture (`use…Query`) n'est donc pas une violation du seul point de vue du sens des imports. dependency-cruiser et le hook d'édition le laissent passer, et c'est la règle diff copiée en même temps (`no-client-datastate-in-route`) qui l'attrape sur les nouvelles lignes. Vous lancerez les règles diff à la leçon 4.
- **Le niveau** décide comment une même violation est traitée.

  | Niveau | En cas de violation |
  |---|---|
  | `advisory` | Consigner et laisser passer |
  | `default` | Échec — sauf s'il existe une dérogation (`.strata/gate-overrides.yaml`) avec une raison et une échéance |
  | `block` | Échec |

  Une famille sans niveau fixé est en `block` (seules `coverage` et `stages` se contentent de signaler). Le but est que le kit ne relâche pas en silence ce qu'un vérificateur existant arrêtait.
- **Chaque exécution est consignée**, y compris les exécutions propres. À partir des nombres accumulés dans `violations.yaml`, vous jugez que « les violations restent désormais à 0, on peut monter de niveau ». Monter de niveau est aussi une décision : cela passe par une proposition et une approbation.
- Quel que soit le niveau, la règle de l'agent reste la même : ne pas écrire de nouvelle violation et, s'il finit par en écrire une, la signaler. Le niveau ne fait que déterminer la force avec laquelle le harnais bloque.

## En cas de blocage

| Ce que vous voyez | Que faire |
|---|---|
| Le vérificateur échoue en cherchant `scripts/strata/.strata/layer-map.yaml` | Le modèle cherche la map à côté de son propre dossier. Placez `STRATA_LAYER_MAP=.strata/layer-map.yaml` devant la commande |
| Le vérificateur ne trouve pas de module YAML | `npm install --save-dev yaml` (ou `js-yaml`) |
| `warn layer:unmapped-target` | Vous avez utilisé un fichier qu'aucune ligne de la map n'attrape. Élargissez la map ou envoyez-le vers une couche `_` |
| L'exécution enveloppée échoue alors qu'il n'y a pas de violation | Le vérificateur n'a pas pu démarrer ou sa configuration est cassée. C'est une erreur du vérificateur, pas une violation : elle échoue donc même en `advisory` — un niveau ne masque pas un contrôle en panne |
| Trop de violations existantes | Commencez par `advisory`, observez les nombres, puis montez de niveau. Inscrivez les exceptions voulues dans `exceptions:` de la map, avec l'id de la décision qui les a autorisées |

La procédure pour monter de niveau est décrite à part dans [Faire monter de niveau](../../guides/promote-a-grade.md).

## Leçon suivante

[4. Contrat de design](04-design-contract.md) — avec le contrôle des règles de diff copié dans cette leçon, voyez comment se font attraper les couleurs et les espacements écrits directement dans le code.
