---
title: Vue d'ensemble
status: ready   # draft | ready — seules les pages ready sont publiées
translated_from: 46a2645db777
---

# Vue d'ensemble

> La première page de concepts à lire si vous découvrez strata-kit. Après l'avoir lue, vous saurez expliquer de quelles parties se compose le kit, où une règle est écrite une seule fois et comment elle se diffuse à partir de là, et ce que le kit s'abstient délibérément de faire.

## Résumé

strata-kit se divise en trois couches. Le **cœur** est la méthodologie elle-même, liée à aucune application (règles de base, cartes de recommandation, rôles, règles de couches et de nommage, skills, documents). Les **adaptateurs** sont des fichiers générés à partir du cœur, que lisent des applications comme Claude Code ou Codex. Les **outils** sont les programmes qui font réellement tourner le cœur, comme l'assistant et le moteur de base de connaissances. Les règles sont écrites une seule fois, dans le cœur, et tous les fichiers dont chaque application et chaque projet a besoin en sont générés.

Le kit respecte cinq principes et s'abstient délibérément de certaines choses. Les deux sont présentés plus bas, dans « Comment ça fonctionne ».

## Pourquoi c'est nécessaire

Le moyen le plus simple d'expliquer à un agent comment travailler est d'écrire des règles en prose dans un fichier de consignes. Avec un seul projet, cela suffit. Mais à mesure que les projets et les applications se multiplient, les mêmes règles se retrouvent copiées dans plusieurs fichiers, chacune un peu différente. On ne sait plus quel fichier est à jour, et corriger une règle à un endroit ne la corrige pas dans les autres projets.

strata-kit garde la source des règles à un seul endroit, le cœur, et génère à partir de cette source les fichiers dont chaque projet et chaque application a besoin. Chaque fichier généré indique la révision du cœur (un commit du dépôt du kit) qui l'a produit. Ainsi, quand le cœur change, vous voyez immédiatement quels projets ont des consignes en retard.

## Comment ça fonctionne

### Les trois couches

Le tableau ci-dessous montre ce que contient chaque couche et dans quel dossier du dépôt du kit elle se trouve. Les unités qui sélectionnent et regroupent le cœur pour un projet (profils et skills) ont leur propre ligne.

| Couche | Ce qu'elle contient | Dossiers du kit |
|---|---|---|
| Cœur | Règles de base, cartes de recommandation, les six rôles, schémas, règles de couches et de nommage, documents de méthodologie | `core/` |
| Unités qui regroupent le cœur | Sélection de cartes et vérificateurs par stack (profils), procédures des skills et table de routage | `profiles/`, `skills/` |
| Adaptateurs | Le plugin Claude Code, le paquet Codex, les `AGENTS.md` et `CLAUDE.md` générés pour chaque projet | Générés à partir des entrées de `adapters/` vers `dist/` et vers chaque projet |
| Outils | L'assistant de guidage, les générateurs de plugin et de paquet, le moteur de base de connaissances (`kb`) et son serveur MCP, des vérificateurs comme doctor | `tools/`, `kb/` |

Le cœur ne connaît le nom d'aucune application. Une carte qui dit « consigner une décision dans la même session » est la même dans toutes les applications ; la façon de l'intégrer aux consignes de Claude Code est l'affaire de l'adaptateur. C'est pourquoi prendre en charge une nouvelle application ne demande pas de modifier le cœur.

Les adaptateurs ne se modifient jamais à la main. La première ligne d'un `AGENTS.md` généré indique `core_revision` et `adapter_revision`, et quand le cœur change, vous le régénérez avec la commande `generate` de l'assistant.

### Les cinq principes du kit

1. **En surface, c'est du développement piloté par les spécifications ; en dessous, c'est de la connaissance personnelle.** Ce qui a été fait et pourquoi (les alternatives écartées, le contexte consulté, jusqu'aux revues et aux objections) est conservé, pour que les agents le retrouvent et l'utilisent avec précision et que les personnes puissent y revenir plus tard pour apprendre. Lors des rétrospectives et de l'idéation, l'agent ne fournit pas de conclusions ni d'idées à votre place ; il donne des questions et une démarche.
2. **Les recommandations s'écrivent sous forme de cartes.** Une règle est consignée dans des champs fixes, jusqu'à sa force (must, should, may), ses conditions d'application, ses preuves, ses contre-exemples et sa méthode de vérification. Voir [Cartes et règles de base](cards-and-constitution.md).
3. **Une skill n'est pas un document à lire, mais une procédure à suivre, et elle se termine par une preuve.** Voir [Les skills et le déroulement du travail](skills-and-flow.md).
4. **La spécification décrit la forme visée, le document de connaissance la forme réalisée, et le travail est terminé quand les deux coïncident.** Voir [Spécifications et convergence](specs-and-convergence.md).
5. **Les règles n'existent qu'une fois, dans le cœur.** Les adaptateurs sont générés et portent la révision du cœur qui les a produits.

### Ce que le kit ne fait pas

- **Il n'impose pas l'ordre du travail.** Quand une skill se termine, elle propose ce qui peut suivre, mais la liste contient toujours « ne rien faire », et c'est la personne qui choisit.
- **Il ne juge pas à la place des personnes.** Quand la planification et le code divergent, c'est une personne qui décide lequel a tort ; c'est une personne qui choisit où envoyer un indicateur qui s'est dégradé. L'agent rassemble les preuves et laisse la question.
- **Il ne devine pas où se trouve le vault.** Le vault est le dossier Markdown où s'accumulent les traces ([glossaire](../glossary.md)). Sans la variable d'environnement `STRATA_VAULT`, le moteur ne lit ni n'écrit aucune trace.
- **Il n'écrit pas dans les flux du produit.** Les indicateurs d'exploitation ne sont collectés que par des commandes en lecture seule désignées par le projet, et le traitement des incidents et des retours du produit reste le travail du produit.
- **Il ne déploie pas pour vérifier.** Ne pas vérifier par un déploiement ce qui peut l'être en local fait partie des règles de base.
- **Il n'implante pas de consignes dans un dépôt dont l'équipe ne l'a pas adopté.** Dans un dépôt partagé, les consignes et les traces peuvent rester hors du dépôt ([Où vivent les traces](where-records-live.md)).

## Exemple

Quand vous lancez l'assistant dans le projet de documentation `shop-docs`, les cartes du cœur qui s'appliquent à ce projet sont sélectionnées et générées dans `AGENTS.md`. La première ligne indique de quel kit provient le fichier :

```text
<!-- generated by strata-kit wizard | core_revision: <hash> | adapter_revision: <hash> | profile: core.generic | 2026-12-07 -->
```

Supposons que, quelques semaines plus tard, vous mettiez le kit à jour et que la formulation d'une carte change. Le retard des consignes se voit dans l'en-tête affiché au démarrage de la session : la révision qui a servi à créer les consignes et la révision actuelle du kit y apparaissent côte à côte sur une même ligne.

```text
core revision: <hash> · adapter revision: <hash> (kit now: <hash>)
```

Si les deux valeurs diffèrent, créez une nouvelle proposition avec `"$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" recommend`, lisez-la et approuvez-la, puis réécrivez les consignes avec `generate`. Les fichiers pour Codex sont générés à partir des mêmes cartes : les deux applications ne lisent donc jamais des règles différentes.

Les commandes du kit de cette page s'écrivent `"$STRATA_PYTHON" "$STRATA_KIT/…"`. Une session Claude Code avec le plugin définit les deux ; hors session, `sh <plugin>/hooks/run.sh where` les affiche ([Installation](../getting-started/01-install.md)).

## Idées reçues

- **« strata-kit est un plugin Claude Code. »** Le plugin n'est qu'un des adaptateurs. La méthodologie se trouve dans le cœur, et les autres applications ou les personnes qui lisent `AGENTS.md` et `SKILL.md` suivent les mêmes règles.
- **« On change les règles en modifiant le `AGENTS.md` généré. »** Il est écrasé à la génération suivante. Pour changer les règles d'un projet, adoptez des cartes avec l'assistant ou désactivez-les en donnant une raison ; pour changer les règles de tout le kit, modifiez les cartes du cœur.
- **« Utiliser le kit oblige à travailler dans un ordre fixé. »** L'ordre n'est qu'une suggestion. Ce qu'il faut absolument respecter, ce sont les cartes must, et la plupart portent sur « laisser une trace » et « fournir une preuve ».
- **« Il est prouvé que cette méthode est meilleure. »** Pour l'instant, les preuves viennent d'une seule personne sur quelques projets. Elles n'ont été ni reproduites ailleurs ni mesurées face à d'autres façons de travailler.

## Documents liés

Après cette page, lisez la page de concepts consacrée à chaque principe. Si vous préférez essayer par vous-même, passez à la prise en main.

- [Cartes et règles de base](cards-and-constitution.md) — à quoi ressemble une règle et quelle est sa force
- [Les skills et le déroulement du travail](skills-and-flow.md) — les procédures que suivent les agents et les étapes du travail
- [Spécifications et convergence](specs-and-convergence.md) — sur quoi se fonde le jugement « c'est terminé »
- [Où vivent les traces](where-records-live.md) — si un fichier va dans le dépôt ou dans le vault
- [Créer les consignes de votre premier projet](../getting-started/02-first-project.md) — créer vous-même un `AGENTS.md` avec l'assistant
- Toute la méthodologie que lisent les agents : [documents du cœur](../../../core/docs/fr/)
