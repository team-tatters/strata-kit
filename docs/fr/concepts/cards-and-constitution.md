---
title: Cartes et règles de base
status: ready   # draft | ready — seules les pages ready sont publiées
translated_from: 15e0b3720cb8
---

# Cartes et règles de base

> Pour ceux qui veulent savoir comment sont écrites les règles que suit l'agent et quelle est leur force. Après l'avoir lue, vous comprendrez quelles cartes vous pouvez désactiver quand l'assistant les propose et lesquelles vous ne pouvez pas, et pourquoi les consignes générées n'en portent qu'un résumé d'une ligne.

## Résumé

Les règles de strata-kit ne sont pas écrites en prose mais sous forme de **cartes de recommandation**. Une carte contient une affirmation, une force, les cas où elle s'applique et ceux où elle ne s'applique pas, des preuves, des contre-exemples et une méthode de vérification. Il existe trois forces. **must** ne se négocie pas, **should** est activé par défaut mais peut être désactivé en consignant une raison, et **may** est un conseil.

Huit des cartes must sont les **règles de base** (la constitution) que suivent tous les projets. Les autres cartes must sont soit **optionnelles** (opt-in), choisies par le projet, soit **conditionnelles**, activées automatiquement quand une condition est remplie. Les consignes que chaque session lit en permanence ne portent qu'un résumé d'une ligne par carte must ; le texte complet est lu dans le fichier de la carte quand on en a besoin.

## Pourquoi c'est nécessaire

Si un fichier de consignes dit « toujours consigner les décisions », l'agent ne peut savoir ni quelle est la force de cette phrase, ni quand elle souffre une exception, ni pourquoi. Quand le travail presse, il la saute (« cette fois, c'est une petite décision »), et les personnes n'ont aucun élément pour juger si la règle tient toujours.

La carte comble ces vides par des champs fixes. Comme la force est écrite, on distingue les règles négociables de celles qui ne le sont pas ; comme les conditions d'application et les contre-exemples sont là, on voit jusqu'où vont les exceptions ; comme il y a des preuves et une méthode de vérification, on peut contrôler que la règle est réellement respectée. L'assistant ne propose aucune carte dépourvue de preuves.

## Comment ça fonctionne

### De quoi se compose une carte

Les cartes se trouvent sous `core/cards/`, un fichier par carte, et il y en a 26 aujourd'hui. Les champs destinés aux personnes sont écrits en six langues. Une carte comporte les champs suivants :

| Champ | Ce qu'il contient |
|---|---|
| Affirmation | La règle elle-même. Les cartes must ont en plus un résumé d'une ligne destiné aux consignes |
| Force | must · should · may |
| Conditions d'application et d'exclusion | Les situations auxquelles la règle convient et celles auxquelles elle ne convient pas |
| Preuves | Au moins une référence, un enregistrement de décision ou une mesure. Une carte sans preuves n'est pas proposée |
| Contre-exemples | D'autres points de vue qui entrent en conflit avec la règle. Les objections que les utilisateurs formulent dans l'assistant s'y rassemblent |
| Vérification | Ce qui montre que le projet respecte la règle (une commande, un contrôle, une étape de revue) |

### must · should · may

- **must** n'est jamais désactivé par l'assistant. Si vous tentez de désactiver une carte must, l'assistant consigne la demande comme un problème et conserve votre objection comme candidate au contre-exemple de la carte, qui servira plus tard d'argument pour la corriger. Il y a aujourd'hui 16 cartes must.
- **should** est activé par défaut. S'il ne convient pas au projet, vous pouvez le désactiver avec `--waive carte=raison`, et la raison figure à la fois dans la proposition et dans l'en-tête de session. Il y a aujourd'hui 10 cartes should.
- **may** est un conseil. Le cœur ne contient aujourd'hui aucune carte may.

### Les huit règles de base

`core/constitution/constitution.yaml` fixe la liste des règles de base et sa version. Elles s'appliquent à tous les projets, et l'assistant ne les désactive jamais.

1. Avant de modifier l'état (fichiers, commits, déploiements, suppressions, appels externes), montrer le but, l'impact et la façon de revenir en arrière, et obtenir une confirmation. La lecture est exemptée.
2. Consigner les décisions d'architecture dans la même session avec la commande d'enregistrement de décision. Ne jamais modifier l'index à la main.
3. Ne dépendre que dans le sens des couches déclaré, et ne jamais contourner un blocage du vérificateur.
4. Les noms suivent les règles de nommage du profil ; quand ils s'en écartent, écrire pourquoi.
5. Une session qui modifie l'état garde son avancement et sa passation dans des fichiers, pas dans la conversation.
6. Ne déployer que pour vérifier ce qui ne se reproduit que dans cet environnement. Avant de déployer, rendre compte du but, des faits et des suppositions, et de la façon de revenir en arrière.
7. Chaque élément en attente d'une passation indique à la fois ce qui le bloque et ce qui le débloquera.
8. Ne déclarer un travail terminé qu'avec une preuve (sortie de test, code de sortie, chemin), et dire explicitement ce qui n'a pas pu être vérifié.

Modifier les règles de base est aussi une décision. Cela exige un enregistrement de décision qui ajoute, remplace ou retire une carte et fait monter la version, accompagné d'une raison, de l'approbation de l'utilisateur et d'une note de migration pour les projets concernés.

### Optionnelles et conditionnelles

Sur les 16 cartes must, les huit qui ne sont pas des règles de base entrent dans un projet de l'une de deux façons.

- **Optionnelles (opt-in)** : l'assistant demande s'il faut adopter la carte ; une fois adoptée, elle devient un must dans ce projet. Elle est proposée déjà activée quand elle figure dans la liste d'adoption par défaut de l'utilisateur ou parmi les cartes par défaut du profil, ou quand un fait établi est vrai (par exemple, le projet utilise le vault). La refuser oblige à consigner une raison. Il y en a cinq aujourd'hui : n'utiliser que la suppression logique (soft delete) ; le code modifié a un document propriétaire ; les traces de session sont rangées dans le vault ; le dépôt de code ne contient que ce que l'équipe exécute ; les arbres de travail ne sont créés qu'avec consentement.
- **Conditionnelles** : activées comme must sans poser de question quand leur condition est remplie. Les conditions sont des faits sur le projet, comme l'utilisation du vault ou d'un orchestrateur. Il y en a trois aujourd'hui : avec le vault, ne pas modifier les vues générées à la main et faire pointer les liens vers les documents à jour ; avec un orchestrateur, consigner aussi les décisions prises dans celui-ci.

### Pourquoi les consignes n'en portent qu'une ligne

Toutes les sessions lisent `AGENTS.md` et `CLAUDE.md` avant de commencer à travailler. Y mettre le texte complet de chaque carte gonflerait les consignes. L'agent passerait à côté des règles qui comptent vraiment, et le contexte disponible pour travailler (la quantité de conversation et de fichiers qu'un agent retient à la fois) diminuerait. C'est pourquoi une carte should impose que l'ensemble lu en permanence reste sous 12 Ko, et la commande `verify` de l'assistant mesure cette taille.

Pour tenir dans ce budget, seules figurent dans les consignes un résumé d'une ligne pour chaque carte must et l'id de chaque carte should. Le texte complet se trouve dans `$STRATA_KIT/core/cards/`, et une skill ouvre les cartes dont elle a besoin au moment où elle en a besoin.

## Exemple

Les règles que l'agent lit réellement à chaque session sont cette partie du `AGENTS.md` généré. On y voit les cartes must sous forme de résumés d'une ligne et les cartes should réduites à leur id (extrait abrégé).

```text
## Must cards (never waived; full text in `$STRATA_KIT/core/cards/`)

- **rec.process.confirm-before-state-change** — Avant tout changement d'état (fichiers, commits, déploiements, suppressions, appels externes), montrer le but, l'impact et le retour arrière et obtenir une confirmation ; les lectures sont exemptées.
- **rec.handoff.pending-has-blocker** — Chaque élément en attente de la passation porte blocker et unblocked_by.
…

## Should cards (on by default; full text in `$STRATA_KIT/core/cards/`)

`rec.context.entry-view-budget` · `rec.decision.extract-constraint` · `rec.kb.document-roles` · …
```

Pour voir le texte complet derrière un résumé d'une ligne, ouvrez le fichier de la carte. La carte `rec.handoff.pending-has-blocker` contient ceci (le champ de vérification et les autres langues sont omis) :

| Champ | Contenu |
|---|---|
| Affirmation | Un élément en attente d'une passation indique à la fois la raison du blocage et la condition qui le lève. Écrire seulement « en attente » est interdit : si la session suivante ne sait pas ce qu'elle attend, l'élément ne fait qu'être reporté |
| Force | must (règle de base) |
| Conditions d'application | Chaque passation et chaque clôture de trace de session |
| Preuves | Une référence externe selon laquelle un plan s'écrit pour un lecteur sans contexte, et l'enregistrement de décision qui a établi cette règle |

## Idées reçues

- **« Une carte must peut aussi être désactivée si l'on écrit une raison. »** Seules les cartes should peuvent être désactivées. Une demande de désactivation d'une carte must n'est pas acceptée ; seule l'objection est conservée, comme candidate au contre-exemple.
- **« Les huit règles de base, c'est tout. »** Les règles de base sont les huit cartes qui s'appliquent à tous les projets ; selon le projet, des cartes must optionnelles et conditionnelles s'y ajoutent. C'est pourquoi le nombre de cartes must varie d'un projet à l'autre.
- **« Comme les consignes ne contiennent que des résumés, l'agent ignore le texte complet des cartes. »** Le résumé est la partie toujours visible au démarrage de la session ; les skills lisent le texte complet des cartes dont elles ont besoin au moment voulu. Le choix a été fait d'un résumé court mais toujours visible en entier.
- **« Si le contrôle est au niveau advisory, la carte n'a pas à être respectée. »** Le niveau ne décide que si l'outil de contrôle arrête le travail. Ce qu'une carte exige de l'agent est le même quel que soit le niveau ([Contrôles et niveaux](grades-and-checks.md)).

## Documents liés

Cette page détaille le deuxième principe de la [Vue d'ensemble](overview.md). La façon dont les cartes se traduisent en contrôles réels est décrite dans la page suivante.

- [Contrôles et niveaux](grades-and-checks.md) — avec quelle fermeté les outils bloquent le travail pour une carte
- [Adopter le kit dans un projet](../guides/set-up-a-project.md) — la démarche pour choisir et désactiver des cartes avec l'assistant
- [Liste des cartes](../reference/cards.md) — toutes les cartes existantes
- Source des règles de base : [constitution.yaml](../../../core/constitution/constitution.yaml)
