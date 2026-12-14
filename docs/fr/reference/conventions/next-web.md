---
title: Conventions Next.js · React
status: ready   # draft | ready — seules les pages ready sont publiées
translated_from: bb8f06cafcd6
---

# Conventions Next.js · React

## Résumé

Cette page s'adresse à qui construit des écrans web avec Next.js et React et cherche dans quelle couche placer un composant et où mettre l'état. Un frontend web Next.js et React utilise le profil `frontend.next-web`. C'est un profil active : son vérificateur a été exécuté sur un projet réel et en a laissé une trace. Le code d'écran est découpé en huit couches (Foundation → Contract → DataState → Primitive UI → Semantic Component → Feature Block → Route Surface → App Shell), et il ne circule que dans un seul sens, de la route vers l'écran : route file → `Section` → `View` → Primitive.

La règle la plus importante est la place de l'état. Une `Section` (Feature Block) est propriétaire de l'état de son cas d'usage, et c'est aussi elle qui appelle directement les hooks d'état serveur (DataState). Une `View` (Semantic Component) ne fait que dessiner les props qu'elle reçoit, et un route file se contente d'interpréter les params, de garder l'authentification, de poser les metadata, de précharger côté serveur et de placer les Sections.

dependency-cruiser bloque le sens des couches en CI, et ce que l'analyse statique ne peut pas attraper (clés de requête inline, valeurs brutes dans les propriétés de design, etc.) est bloqué par des règles de diff qui ne contrôlent **que les lignes ajoutées**. Les règles complètes se trouvent dans les [conventions React](../../../../profiles/frontend.next-web/docs/fr/frontend-react.md), les [conventions Next.js](../../../../profiles/frontend.next-web/docs/fr/frontend-next.md) et l'[explication des couches web](../../../../core/docs/fr/architecture/frontend-web.md).

## Tableau

Les couches que chaque couche peut référencer. Toute référence hors de ce tableau est interdite.

| Couche | Peut référencer |
|---|---|
| Foundation | rien |
| Contract | Foundation |
| DataState | Foundation, Contract |
| Primitive UI | Foundation |
| Semantic Component | Foundation, Contract, Primitive UI |
| Feature Block | Foundation, Contract, DataState, Primitive UI, Semantic Component |
| Route Surface | Foundation, Contract, DataState (préchargement côté serveur uniquement), Feature Block, App Shell |
| App Shell | Foundation, Contract, DataState, Primitive UI, Semantic Component |

Le suffixe du nom d'un composant indique sa couche :

| Suffixe | Couche | Appel à DataState | Hooks de routeur |
|---|---|---|---|
| route file, `{Route}Page` | Route Surface | préchargement côté serveur uniquement | autorisé |
| `{UseCase}Section` | Feature Block | autorisé | interdit — la Page les transmet |
| `{UseCase}Panel` · `Dialog` · `Table` | Feature Block | autorisé | interdit |
| `{Domain}{Purpose}View` | Semantic Component | interdit | interdit |
| Composants Primitive | Primitive UI | interdit | interdit |

## Compléments

**Composants serveur et composants client.** Dans l'App Router, `page.tsx` et `layout.tsx` sont des composants serveur, et les `Section` et `View` qui ont un état et des effets sont des composants client marqués `'use client'`. L'endroit où l'on place `'use client'` décide si l'arbre en dessous peut avoir un état ; la frontière se place donc entre Route Surface et Feature Block. Les server actions sont vues comme un moyen de transport de DataState ([documentation Next.js](https://nextjs.org/docs/app/getting-started/server-and-client-components)).

**Précharger dans `page.tsx`.** Route Surface n'utilise pas directement les données, mais elle peut les précharger côté serveur. Appelez `queryClient.prefetchQuery(...)` avec la fabrique de clés et les options de requête de DataState, puis transmettez le résultat par `HydrationBoundary` : le même hook de requête de la Section reprend ce cache ([documentation TanStack Query](https://tanstack.com/query/latest/docs/framework/react/guides/advanced-ssr)). Les appels de mutation et les hooks client restent interdits. Les hooks de requête et de mutation client dans un route file sont repérés sur les nouvelles lignes par la règle de diff (`no-client-datastate-in-route`).

**Suffixes et noms de hooks interdits.** N'utilisez pas les suffixes `Container`, `Block` ou `Partial` ; utilisez `Section`. Les hooks d'état serveur prennent la forme `use{Entity}Query` et `use{Entity}{Action}Mutation` ; les noms qui commencent par un verbe HTTP, comme `useFetch`, `useGet`, `usePost`, `usePut`, `usePatch` ou `useDelete`, ne sont pas utilisés, car les verbes HTTP appartiennent à la couche de transport.

**Noms des props.** En s'appuyant sur les [conventions d'événements de React](https://react.dev/learn/responding-to-events), nommez une prop de sorte que son nom seul dise qui possède l'état, dans quel sens il circule et s'il s'agit d'une valeur ou d'une action. Une valeur possédée par le parent est un nom sans préfixe (`selectedIds`), une demande de modification est `on{State}Change`, un événement est `on{Event}`, et une paire valeur-modification partagée par plusieurs enfants est un regroupement `{state}Control`. Ne transmettez pas un setter tel quel sous forme de prop `set*`. Un handler à l'intérieur du composant s'appelle `handle{Event}`, pour le distinguer de la prop transmise à un enfant (`on{Event}`).

**Ce qui reste dans une Section.** L'état local, les effets et les hooks que seule cette Section utilise restent à l'intérieur ; les extraire dans un hook n'est pas obligatoire. Seuls les appels de service (HTTP, stockage, SDK externes) et la logique de traitement utilisée par deux Sections ou plus sont sortis.

**Vérificateurs.** Le profil a quatre modèles d'application des règles. La configuration dependency-cruiser (`depcruise-layers.cjs`, `depcruise-layers.core.cjs`) lit les règles de couches du kit et contrôle le sens des imports entre couches ; avec beaucoup de violations existantes, vous pouvez figer une base de référence et ne bloquer que les nouvelles (`--ignore-known`). Le script de règles de diff (`check-diff-rules.cjs`) ne lit pas les règles de couches : il ne lit que son propre jeu de règles (`diff-rules.json`) et contrôle les nouvelles lignes de `git diff`. Comme il ne regarde que les nouvelles lignes dès le départ, il n'a pas besoin de base de référence. Un projet qui garde sa structure de dossiers existante part du modèle de layer map (`layer-map.yaml.template`) et classe les chemins par rôle. L'ordre d'application se trouve dans le [guide des modèles d'application des règles](../../../../profiles/frontend.next-web/enforcement/README.md).

**Ce que les règles de diff attrapent.** Le jeu par défaut attrape les noms de hooks qui commencent par un verbe HTTP, les suffixes de composant interdits, les `queryKey` inline hors des fichiers de fabrique de clés, les `invalidateQueries` hors des hooks de mutation, les valeurs brutes dans les propriétés de design comme l'espacement, la taille de police et la couleur, les classes de palette hors de Foundation, les exceptions de token dont l'échéance est passée, et les `any` sur les nouvelles lignes. Pour une valeur calculée à l'exécution, ajoutez `@strata:computed {raison}` sur la même ligne ou sur la ligne juste au-dessus ; pour une valeur de design utilisée une seule fois, ajoutez `@strata:token-exception {raison} until YYYY-MM-DD`.

**Utiliser React sans Next.** Si vous construisez des écrans React avec un outil comme Vite, les règles de couches et de noms s'appliquent telles quelles. Seules les parties propres à Next disparaissent (route file, composants serveur, préchargement dans `page.tsx`), et Route Surface devient la configuration du routeur et les composants d'entrée des écrans. Le modèle dependency-cruiser s'utilise de la même façon. Il n'existe pas encore de profil distinct pour ce type d'écrans.

**Une structure à laquelle se comparer.** Si l'on met en correspondance avec [Feature-Sliced Design](https://feature-sliced.design/), issu de la communauté, App Shell correspond à app, Route Surface à pages, Feature Block à widgets et features, Semantic Component à l'affichage des entities, DataState à l'api et au model des entities et features, Primitive UI à shared/ui, et Foundation à shared/lib et config. La différence est le sens du découpage. FSD découpe toutes les couches par domaine ; les couches de ce kit traversent les domaines, et l'isolement des domaines ne se fait que dans Feature Block et DataState.

**Cartes que le profil active par défaut.** Deux cartes entrent comme should : « Couches frontend de la fondation au shell applicatif » et « Les valeurs de design viennent des tokens et variantes ».

**Consigner les résultats du contrôle.** Enveloppez les deux contrôles, comme dans `"$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family layers -- pnpm depcruise:layers`, et chaque exécution laisse son résultat dans le vault. Voir [Envelopper un vérificateur existant](../../guides/wrap-an-existing-checker.md). Les commandes du kit de cette page s'écrivent `"$STRATA_PYTHON" "$STRATA_KIT/…"`. Dans une session Claude Code, le plugin définit ces deux valeurs ; hors session, `sh <plugin>/hooks/run.sh where` les affiche ([Installation](../../getting-started/01-install.md)).
