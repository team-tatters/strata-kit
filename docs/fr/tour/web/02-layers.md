---
title: "2. Couches frontend"
sidebar: { order: 2 }
status: ready   # draft | ready — seules les pages ready sont publiées
translated_from: bd0772ed7b63
---

# 2. Couches frontend

## Ce que vous allez faire

L'ordre des couches inscrit dans les consignes à la leçon 1 n'est encore que du texte. Dans cette leçon, vous découpez réellement un écran de liste des commandes selon ces huit couches, et vous écrivez une **layer map** (`.strata/layer-map.yaml`) qui dit à quelle couche appartient chaque chemin. À la fin, vous saurez décider vous-même dans quelle couche placer un nouveau fichier, et vérifier que la map couvre tout le dépôt.

Une couche est un rôle, pas un nom de dossier. Elle fixe « ce que ce fichier a le droit de connaître », et la map relie ce rôle aux chemins réels de votre dépôt. À la fin, vous verrez une fois l'avertissement qui apparaît quand un fichier ne respecte pas la forme de nom attendue par sa couche.

## À vous de jouer

### Huit couches

Plus une couche est basse, moins elle en sait. Chaque couche n'utilise que les couches que le tableau des règles de couches lui permet.

| Couche | Ce qu'elle fait | Dans `shop-web` |
|---|---|---|
| Foundation | Tokens, fonctions pures, constantes | `src/foundation/tokens.css`, `money.util.ts` (affichage en wons) |
| Contract | DTO, clés de cache | `src/contracts/OrderDTO.ts`, `order.keys.ts` |
| DataState | État serveur, transport | `src/data-state/order.service.ts` (fetch), `useOrderListQuery.ts` |
| Primitive UI | Éléments qui ignorent tout du domaine | `src/ui/primitives/Badge.tsx` |
| Semantic Component | Composants porteurs de sens qui n'appellent pas de données | `src/ui/semantic/OrderStatusBadge.tsx` |
| Feature Block | Un morceau d'écran pour un cas d'usage ; là où les données sont rassemblées | `src/features/order/OrderListSection.tsx` |
| Route Surface | L'entrée d'une adresse ; dispose les morceaux, préchargement côté serveur | `app/orders/page.tsx` |
| App Shell | Fournisseurs globaux, mise en page de l'application | `app/layout.tsx`, `src/app-shell/QueryProvider.tsx` |

Inutile de lire tous les fichiers. Regardez seulement les trois fichiers clés qui montrent comment les couches se répartissent. Le hook DataState récupère les données,

```ts
// src/data-state/useOrderListQuery.ts
import { useQuery } from '@tanstack/react-query';
import { orderKeys } from '../contracts/order.keys';
import { fetchOrders } from './order.service';

export const useOrderListQuery = () => useQuery({ queryKey: orderKeys.list(), queryFn: fetchOrders });
```

le Feature Block relie ce hook à un Semantic Component,

```tsx
// src/features/order/OrderListSection.tsx
'use client';
import { formatWon } from '../../foundation/money.util';
import { useOrderListQuery } from '../../data-state/useOrderListQuery';
import { OrderStatusBadge } from '../../ui/semantic/OrderStatusBadge';

export function OrderListSection() {
  const { data = [] } = useOrderListQuery();
  return (
    <ul>
      {data.map((o) => (
        <li key={o.id}>
          {o.customer} · {formatWon(o.amount)} <OrderStatusBadge status={o.status} />
        </li>
      ))}
    </ul>
  );
}
```

et la Route Surface se contente de placer le morceau.

```tsx
// app/orders/page.tsx
import { OrderListSection } from '../../src/features/order/OrderListSection';

export default function OrdersPage() {
  return (
    <main>
      <h1>주문</h1>
      <OrderListSection />
    </main>
  );
}
```

`OrderStatusBadge` reçoit la valeur du statut en props et ne fait que transmettre une intention (comme `intent="warning"`) à `Badge` ; il ne récupère pas les commandes.

### La layer map

Le dossier `app/` de Next.js est un emplacement imposé par le framework : il diffère donc du nom de dossier par défaut du kit (`src/routes/`). La map comble cet écart. Les lignes sont examinées de haut en bas pour voir si une partie du chemin correspond, et **la première ligne qui correspond** fixe la couche. C'est pourquoi `app/layout.tsx` est placé au-dessus de `app/`.

La mise en page racine de `shop-web` (`app/layout.tsx`) ne fait qu'envelopper toute l'application dans le fournisseur global (`QueryProvider`) : elle va donc dans App Shell. Une mise en page qui dispose les morceaux d'écran propres à une adresse (comme `app/orders/layout.tsx`) relèverait de Route Surface — la couche se décide d'après ce que fait le fichier, pas d'après son nom.

Dans un dépôt qui a déjà une structure de dossiers, n'écrivez pas la map à partir de zéro : copiez le modèle du profil, `$STRATA_KIT/profiles/frontend.next-web/enforcement/layer-map.yaml.template`, vers `.strata/layer-map.yaml`, puis corrigez les chemins selon le classement par rôle indiqué dans ses commentaires. Le modèle place `layout.tsx` dans Route Surface par défaut ; si votre mise en page racine ne contient que des fournisseurs, comme ci-dessus, déplacez cette ligne vers App Shell.

```yaml
# .strata/layer-map.yaml
variant: web
feature_root: "src/features/"

mappings:
  - { path: "src/foundation/",     layer: "Foundation" }
  - { path: "src/contracts/",      layer: "Contract" }
  - { path: "src/data-state/",     layer: "DataState" }
  - { path: "src/ui/primitives/",  layer: "Primitive_UI" }
  - { path: "src/ui/semantic/",    layer: "Semantic_Component" }
  - { path: "src/features/",       layer: "Feature_Block" }
  - { path: "app/layout.tsx",      layer: "App_Shell" }
  - { path: "src/app-shell/",      layer: "App_Shell" }
  - { path: "app/",                layer: "Route_Surface" }

exceptions: []
```

Une fois la map écrite, vérifiez que chaque fichier de code du dépôt est attrapé par l'une des lignes. Un fichier oublié par la map n'a pas de couche connue, et il échappe donc aussi aux contrôles.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" check-layer --audit
```

## Ce que vous devez voir

```text
check-layer audit — ~/workspace/shop-web/.strata/layer-map.yaml
  코드 파일 11 · 맵에 걸림 11 · 제외 범위 0 · 미대응 0
[strata] coverage: 레이어 맵이 덮는 비율 100% (미대응 0파일, 대상 11파일 = 코드 11 − 제외 범위 0)
       1  src/foundation/  → Foundation
       2  src/contracts/  → Contract
       2  src/data-state/  → DataState
       1  src/ui/primitives/  → Primitive_UI
       1  src/ui/semantic/  → Semantic_Component
       1  src/features/  → Feature_Block
       1  app/layout.tsx  → App_Shell
       1  src/app-shell/  → App_Shell
       2  app/  → Route_Surface
```

La sortie est en coréen : la deuxième ligne se lit « fichiers de code 11 · attrapés par la map 11 · exclus 0 · non couverts 0 », et la troisième donne la part couverte par la map. C'est bon avec une couverture de 100 % et `미대응 0` (non couverts 0). Chaque nombre est le compte des fichiers de code attrapés par ce chemin (les fichiers de style comme `tokens.css` ne sont pas comptés).

### Règles de nommage

Chaque couche a sa forme de nom. Créez deux noms volontairement incorrects et regardez ce que dit le **hook de nommage**, qui s'exécute quand l'agent s'apprête à écrire un fichier. `validate-naming` lance à la main le même contrôle que ce hook.

```sh
$ printf "export function OrderListBlock() { return null }\n" > src/features/order/OrderListBlock.tsx
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" validate-naming src/features/order/OrderListBlock.tsx
$ printf "export const useFetchOrders = () => null\n" > src/data-state/useFetchOrders.ts
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" validate-naming src/data-state/useFetchOrders.ts
```

```text
⚠ Strata 네이밍 컨벤션 경고 — OrderListBlock.tsx
  레이어: Feature_Block
  → 컴포넌트 'OrderListBlock' 이 금지 접미 'Block' 로 끝납니다 — Feature Block 은 {UseCase}Section(형태별 Panel·Dialog·Table), 렌더 절반은 {Domain}{Purpose}View
⚠ Strata 네이밍 컨벤션 경고 — useFetchOrders.ts
  레이어: DataState
  → 훅 'useFetchOrders' 이 금지 접두 'useFetch' 로 시작합니다 — HTTP 동사는 transport 어휘입니다. 대안: use{Entity}Query · use{Entity}{Action}Mutation
```

Chaque avertissement indique la forme interdite et le nom de remplacement. Le premier dit que le composant se termine par le suffixe interdit `Block` et qu'un Feature Block doit s'appeler `{UseCase}Section` (ou Panel, Dialog, Table selon sa forme) ; le second dit que le hook commence par le préfixe interdit `useFetch`, parce que les verbes HTTP relèvent du vocabulaire du transport, et propose `use{Entity}Query` ou `use{Entity}{Action}Mutation`. Ce ne sont que des avertissements : le code de sortie est donc 0. Une fois vérifié, supprimez les deux fichiers.

## Ce qui s'est passé

- **Direction** : les couches que chaque couche peut utiliser sont inscrites dans le fichier de règles des couches du kit (`core/rules/layer-rules.yaml`). Par exemple, Semantic Component ne peut utiliser que Foundation, Contract et Primitive UI, et pas DataState. Dès qu'un composant porteur de sens se met à appeler directement des données, il n'est plus une pièce qui se contente de dessiner ce qu'il reçoit en props, et on ne peut plus le réutiliser dans d'autres écrans. Route Surface peut utiliser Foundation, Contract, DataState, Feature Block et App Shell, mais DataState n'y sert qu'au préchargement côté serveur (récupérer avec `queryClient.prefetchQuery` et transmettre avec `HydrationBoundary`). Les hooks client de lecture ou de modification dans un fichier de route sont détectés par la règle diff (`no-client-datastate-in-route`) que vous brancherez aussi à la leçon 3. À la leçon 3, vous enfreindrez exprès la règle de direction.
- **La map appartient au projet, les règles appartiennent au kit.** Les règles ne sont pas copiées dans votre dépôt : quand le kit corrige une règle, le vérificateur suit sans avoir à être régénéré. Vous ne modifiez la map que lorsque les chemins changent.
- **Les Feature Blocks sont isolés par domaine.** Chaque dossier situé directement sous `feature_root` (`order/`) est un domaine. Une Section n'utilise pas la Section d'un autre domaine ; rassembler plusieurs domaines sur un même écran est le travail de la Route Surface.
- **Les règles de nommage** ne font qu'avertir pendant l'édition. Au lieu de `Block`, `Container` ou `Partial`, utilisez un nom de cas d'usage (`OrderListSection`) ; au lieu de verbes HTTP, utilisez `use{Cible}Query`. Quand un nom révèle sa couche, les personnes comme les agents connaissent la place d'un fichier à son seul nom.

## En cas de blocage

| Ce que vous voyez | Que faire |
|---|---|
| `미대응 N` (non couverts N) | Un fichier de code n'est attrapé par aucune ligne. Ajoutez son chemin à la map ou, si ce chemin ne doit pas être contrôlé, envoyez-le vers une couche dont le nom commence par `_` (comme `_test`) |
| Un fichier tombe dans la mauvaise couche | Un chemin plus court, situé plus haut, a correspondu en premier. Remontez le chemin le plus précis |
| `레이어 맵 없음` (pas de layer map) | Placez la map dans `.strata/layer-map.yaml` |
| Aucun nom ne convient à cette couche | Quand le nom ne convient pas, c'est généralement la place du fichier qui est fausse. Partez de ce que le fichier connaît |

## Leçon suivante

[3. Vérificateur de couches](03-layer-check.md) — pour l'instant, rien ne vous empêche d'enfreindre les règles de direction. Dans la leçon suivante, vous branchez dependency-cruiser et créez exprès une violation pour la voir se faire attraper.
