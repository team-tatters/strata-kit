---
title: "Visite"
status: ready   # draft | ready — seules les pages ready sont publiées
translated_from: f92103af7ef6
---

# Visite

La visite est un parcours destiné à qui utilise strata-kit pour la première fois : vous menez un projet d'exemple du début
à la fin et vous apprenez la méthodologie en la pratiquant. Chaque leçon traite une seule idée, vous donne une commande à
exécuter ou une phrase à dire à l'agent, et montre, par une sortie réellement obtenue, ce que vous devez voir quand cela a
marché. À la fin du parcours commun, vous aurez fait vous-même un tour complet : une note de réunion passe par la
spécification, la décision, l'implémentation et la vérification, puis se prolonge dans la session suivante.

Si vous préférez lire d'abord les idées, commencez par [Vue d'ensemble](../concepts/overview.md) ; pour appliquer tout de
suite strata-kit à votre propre projet, voyez d'abord [Premiers pas](../getting-started/01-install.md). La visite couvre le
même contenu, mais sous forme d'un projet d'exemple que vous suivez pas à pas.

## Parcours

| Parcours | Projet d'exemple | Ce que vous apprenez | Prérequis |
|---|---|---|---|
| [Parcours commun](common/01-install.md) | `shop-docs` — pages d'aide sur les commandes, les paiements et les remboursements | Toute la méthodologie, de l'installation à planification → spécification → décision → implémentation → vérification → passation → session suivante | Claude Code, git, uv |
| [Parcours web](web/01-profile.md) | `shop-web` — un écran de commande Next.js | Choisir un profil, les couches frontend, le vérificateur de couches, le contrat de design | Parcours commun + Node.js |
| [Parcours API](api/01-profile.md) | `shop-api` — un service de commandes Kotlin · Spring | Les couches CQRS, les contrôles ArchUnit, les règles optionnelles comme la suppression logique | Parcours commun + JDK, Gradle |

Si vous débutez, commencez par le parcours commun. Les parcours web et API supposent que vous l'avez terminé et ne
traitent que ce qui change selon la stack.

## Sommaire du parcours commun

1. [Installation](common/01-install.md) — le plugin en deux commandes, le vault et le clone du kit avec le script d'installation
2. [Tour du vault](common/02-vault.md) — où s'accumulent les traces, et leurs trois sortes
3. [Créer les consignes](common/03-guidance.md) — les quatre étapes de l'assistant et l'approbation humaine
4. [Première session](common/04-first-session.md) — lire l'en-tête, confier le travail à la skill d'entrée
5. [De la planification à la spécification](common/05-plan-to-spec.md) — découper la source en faits, puis écrire la spécification
6. [Consigner une décision](common/06-decision.md) — transformer ce qui a été tranché en conversation en enregistrement de décision
7. [Tâches et construction](common/07-task-and-build.md) — découper la spécification en travail et le terminer avec des preuves
8. [Vérification](common/08-verify.md) — des preuves au lieu de « ça devrait marcher »
9. [Passation](common/09-handoff.md) — comment clore une session
10. [Reprendre dans la session suivante](common/10-resume.md) — comment un agent sans mémoire revient au même point

## Sommaire du parcours web

1. [Choisir un profil](web/01-profile.md) — les consignes adaptées à un dépôt Next.js et ce que le profil ajoute
2. [Couches frontend](web/02-layers.md) — découper un écran en couches et écrire la layer map
3. [Vérificateur de couches](web/03-layer-check.md) — attraper les violations de couches avec dependency-cruiser
4. [Contrat de design](web/04-design-contract.md) — les valeurs de design viennent des tokens, les exceptions ont une échéance

## Sommaire du parcours API

1. [Choisir un profil](api/01-profile.md) — les consignes adaptées à un dépôt Kotlin · Spring et ce que le profil ajoute
2. [Couches CQRS](api/02-cqrs-layers.md) — séparer commandes et requêtes en couches et en packages
3. [Contrôles ArchUnit](api/03-archunit.md) — lier le sens des couches à des tests JUnit
4. [Règle optionnelle : la suppression logique](api/04-soft-delete.md) — une règle dont on choisit l'adoption, et comment vérifier une règle sans vérificateur

## Comment lire une leçon

- Chaque leçon suit le même ordre : Ce que vous allez faire → À vous de jouer → Ce que vous devez voir → Ce qui s'est
  passé → En cas de blocage → Leçon suivante.
- Dans **À vous de jouer**, les lignes qui commencent par `$` se tapent dans le terminal, celles qui commencent par `>`
  s'adressent à l'agent.
- Les sorties de **Ce que vous devez voir** ont été réellement obtenues. Les chemins, les noms de machine et les hachages
  de version seront différents sur votre machine, et les réponses de l'agent varient un peu dans la formulation, mais leur
  contenu reste le même.
- La visite a été exécutée et enregistrée avec des skills et des consignes en coréen (`--locale ko`). Les sorties restent
  donc en coréen dans toutes les éditions, et le texte autour de chaque sortie en donne le sens.
- Les mots que vous ne connaissez pas se trouvent dans le [Glossaire](../glossary.md).
- À la fin d'une leçon, suivez le lien vers la suivante. Vous pouvez vous arrêter n'importe où : vous ramener exactement
  là où vous vous êtes arrêté, c'est précisément le problème que strata-kit veut résoudre, et les leçons 9 et 10 vous
  montrent comment.
