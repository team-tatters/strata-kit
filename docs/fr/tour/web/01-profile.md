---
title: "1. Choisir un profil"
sidebar: { order: 1 }
status: ready   # draft | ready — seules les pages ready sont publiées
translated_from: 7a5b9dc20849
---

# 1. Choisir un profil

## Ce que vous allez faire

Le parcours web s'adresse à ceux qui ont terminé le parcours commun et veulent apprendre uniquement ce qui change dans un dépôt frontend. À la fin de cette leçon, vous saurez créer des consignes adaptées à un dépôt Next.js, et vous pourrez expliquer pourquoi l'assistant a choisi ce profil et ce que le profil a ajouté aux consignes.

Les étapes sont les mêmes que dans [3. Créer les consignes](../common/03-guidance.md) du parcours commun (diagnostic → proposition → approbation par une personne → génération). Une seule chose diffère. Contrairement à `shop-docs`, qui ne contenait que des documents, l'assistant examine cette fois les fichiers et trouve le **profil** `frontend.next-web`. Un profil regroupe, pour une stack donnée, une sélection de cartes, un ordre des couches, des outils de contrôle et des conventions ([glossaire](../../glossary.md)). Choisir ce profil ajoute aux cartes communes deux cartes frontend (couches et contrat de design), et inscrit dans les consignes l'ordre des couches et l'outil de contrôle.

Comme cette leçon suppose que vous avez terminé le parcours commun, les variables d'environnement `STRATA_KIT` et `STRATA_VAULT` doivent être définies.

## À vous de jouer

Créez d'abord, dans le vault, l'emplacement où s'accumuleront les traces de `shop-web`. Les fichiers existants ne sont pas écrasés : vous pouvez relancer la commande sans risque.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" vault-init "$STRATA_VAULT" --project shop-web
```

Créez ensuite le dépôt d'exemple. Pour un vrai projet, utilisez tel quel le dépôt créé par `create-next-app`. Quelques fichiers suffisent ici, comme ci-dessous, parce que pour reconnaître Next.js l'assistant ne regarde qu'un fichier `next.config.*` et la dépendance `"next"` dans `package.json`.

```sh
$ mkdir -p ~/workspace/shop-web && cd ~/workspace/shop-web && git init
$ cat > package.json <<'EOF'
{
  "name": "shop-web",
  "private": true,
  "scripts": { "dev": "next dev", "build": "next build" },
  "dependencies": {
    "next": "^15.0.0", "react": "^19.0.0", "react-dom": "^19.0.0",
    "@tanstack/react-query": "^5.0.0"
  },
  "devDependencies": { "typescript": "^5.6.0" }
}
EOF
$ printf 'const nextConfig = {};\nexport default nextConfig;\n' > next.config.ts
$ mkdir -p app/orders && printf 'export default function Page() {\n  return <main>주문</main>;\n}\n' > app/orders/page.tsx
$ git add -A && git commit -m init
```

### Diagnostic

Le diagnostic ne lit que les fichiers du dépôt et note quel profil convient et ce qu'il reste à demander.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" diagnose . --apply
```

```text
matched_profiles:
  frontend.next-web:
  - file:next.config.ts
  - content:package.json~"next"
always_loaded_total: 0
budget_ok: true
open_questions:
- key: domain
…
```

C'est bon si vous voyez, sous `matched_profiles`, `frontend.next-web` et deux lignes qui justifient ce jugement (un nom de fichier et le contenu d'un fichier).

### Proposition

Reprenez les réponses données dans le parcours commun et changez seulement `--profile frontend.next-web`. À partir de ces réponses et du diagnostic, l'assistant choisit les cartes à activer et rédige une proposition.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" recommend . \
    --profile frontend.next-web --uses-vault yes --domain personal --harness claude --locale ko \
    --answer team_size=1 --answer lifetime=years --answer shared_envs=none --answer runtime=uv-venv \
    --apply
```

```text
proposal: 21 cards (12 must), 0 waived, 0 problems → .strata/kit/proposal.yaml
  facts: uses_vault True, uses_quilt False, domain_work False
  = rec.decision.orchestrator-decisions-flow-to-records: not loaded (condition uses_quilt)
  = rec.kb.generated-views: loaded (condition uses_vault)
  = rec.kb.link-currency: loaded (condition uses_vault)
  ? rec.data.soft-delete-only: not adopted — “삭제는 소프트 삭제만” 카드를 이 프로젝트의 must 로 채택합니까? …
  …
  ? enforcement: none declared — undeclared families are block (coverage, stages: advisory); --enforce family=advisory|default|block (layers, naming, rules, coverage, links, stages)
  …
```

Une ligne `?` est une question à laquelle ce projet peut répondre ; une ligne `=` est une carte réglée automatiquement par un fait concernant le projet (s'il utilise un vault, etc.). L'exécution a utilisé `--locale ko`, d'où les questions en coréen — la ligne sur la suppression logique demande s'il faut adopter la carte « suppression logique uniquement » comme must pour ce projet. La dernière ligne, `? enforcement`, est expliquée plus bas, dans « Ce qui s'est passé ».

### Approbation et génération

Lisez la proposition `.strata/kit/proposal.yaml` ; si vous l'acceptez, remplacez `approved: false` tout en bas par `approved: true`, puis générez les fichiers de consignes. `verify` vérifie que les consignes générées tiennent dans leur budget de taille et que toutes les cartes must approuvées y figurent.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" generate . --apply
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" verify .
```

## Ce que vous devez voir

L'essentiel de `verify` (abrégé). Regardez `budget: ok` et `approved_musts: 12`.

```text
always_loaded_total: 5539
budget_bytes: 12288
budget: ok
approved_musts: 12
trigger_samples: 8/8
```

Et c'est bon si le `AGENTS.md` généré contient les deux cartes frontend (les deux `rec.frontend.…` en fin de ligne) et une section sur les couches (intitulée `레이어`, « Couches », à cause de `--locale ko`).

```text
## Should cards (on by default; full text in `$STRATA_KIT/core/cards/`)

`rec.context.entry-view-budget` · `rec.decision.extract-constraint` · `rec.kb.document-roles` · `rec.kb.update-in-place` · `rec.session.split-at-task-boundary` · `rec.spec.desired-vs-as-built` · `rec.structure.prepaid` · `rec.frontend.layered-surfaces` · `rec.frontend.design-contract`

## 레이어

- 프로필 레이어: `Foundation → Contract → DataState → Primitive UI → Semantic Component → Feature Block → Route Surface → App Shell` · 집행: dependency-cruiser
```

## Ce qui s'est passé

- **Le diagnostic** ne regarde que les fichiers. `next.config.ts` existe et `package.json` contient `"next"` : il a donc répondu que `frontend.next-web` convient. Dans le `shop-docs` du parcours commun, ce même endroit affichait `matched_profiles: {}`.
- **Les deux cartes ajoutées par le profil** sont toutes deux should. Elles sont activées par défaut, mais vous pouvez les désactiver en écrivant une raison (pour la force des cartes, voir [Cartes et règles de base](../../concepts/cards-and-constitution.md)).
  - `rec.frontend.layered-surfaces` — le code d'interface est découpé en huit couches, de Foundation jusqu'à App Shell, et chaque couche ne référence que les couches que le tableau lui permet (le tableau est un graphe, pas une simple ligne). Les appels de données se trouvent dans DataState, et un écran de route ne fait que disposer des blocs fonctionnels et précharger côté serveur, sans rien posséder d'autre. C'est le sujet des deux leçons suivantes.
  - `rec.frontend.design-contract` — couleurs, espacements et tailles de police viennent des tokens, et les composants utilisent des variantes nommées plutôt que des valeurs arbitraires. C'est le sujet de la leçon 4.
- Le nombre de cartes must (12) est le même que dans le parcours commun. Un profil ne change pas « la façon de travailler » ; il ajoute seulement, pour cette stack, « la façon de découper le code ».
- **La section sur les couches** consigne l'ordre des couches et l'outil de contrôle (dependency-cruiser) — `프로필 레이어` signifie « couches du profil » et `집행`, « appliqué par ». L'agent lit cette ligne pour décider dans quelle couche placer un nouveau fichier. Le blocage proprement dit est assuré par le vérificateur que vous brancherez à la leçon 3.
- `? enforcement: none declared` — aucun **niveau** de contrôle (la force avec laquelle un résultat de contrôle arrête le travail) n'a encore été fixé. Une famille de contrôles sans niveau est traitée comme `block` (une violation arrête le travail) ; seules `coverage` et `stages` se contentent de signaler. Vous changerez le niveau à la leçon 3.

## En cas de blocage

| Ce que vous voyez | Que faire |
|---|---|
| `matched_profiles: {}` | Vérifiez que `next.config.*` ou `package.json` (avec la dépendance `"next"`) se trouve à la racine du dépôt. Dans un monorepo, lancez la commande sur le dossier de l'application |
| Une question indiquant que deux profils ou plus conviennent | Choisissez votre stack principale avec `--profile` |
| must ne vaut pas 12 | Les cartes listées dans `wizard.adopt_cards` de `~/.strata/config.yaml` sont proposées comme adoptées dans tous les projets. Si `default from user` apparaît en fin de ligne, c'est ce cas |
| Une page à un seul écran | C'est un cas où la carte des couches ne convient pas (le « quand elle ne convient pas » de la carte). Désactivez-la avec `--waive rec.frontend.layered-surfaces=<raison>` |

## Leçon suivante

[2. Couches frontend](02-layers.md) — découpez réellement l'écran des commandes selon les huit couches indiquées dans les consignes, et écrivez la layer map qui dit à quelle couche appartient chaque chemin.
