---
title: Votre première session
status: ready   # draft | ready — seules les pages ready sont publiées
translated_from: 0f85efaa472b
---

# Votre première session

## Résumé

Cette page s'adresse à ceux qui ont terminé [Créer les consignes de votre premier projet](02-first-project.md) et travaillent avec l'agent pour la première fois. Une fois arrivé au bout, vous aurez fait vous-même un tour complet : ouvrir une session et la clore.

Quand vous ouvrez une session dans un projet doté de consignes, un [en-tête](../glossary.md) s'affiche tout au début : le projet, les cartes must à respecter et la prochaine action. Dites ce que vous voulez faire avec vos mots de tous les jours, et la [skill d'entrée](../glossary.md) transmet la demande à la skill chargée de ce travail. Cette page vous accompagne pour lire l'en-tête, confier un travail, consigner une décision, clore la session par une passation, puis voir la session suivante reprendre à cet endroit.

## Prérequis

- Un projet pour lequel [Créer les consignes de votre premier projet](02-first-project.md) est terminé
- Claude Code avec le plugin strata-kit

L'exemple est un projet `shop-docs` qui rédige des guides sur les commandes, le paiement et les remboursements.

Les commandes du kit de cette page s'écrivent `"$STRATA_PYTHON" "$STRATA_KIT/…"`. Une session Claude Code avec le plugin définit les deux ; hors session, `sh <plugin>/hooks/run.sh where` les affiche ([Installation](01-install.md)).

## Étapes

### 1. Lire l'en-tête

Ouvrez Claude Code dans le dossier du projet. Le hook de démarrage de session affiche un en-tête comme celui-ci (liste de cartes et certaines lignes abrégées). Tout ce que cette session doit respecter, et l'endroit d'où elle doit reprendre, s'y trouve : lisez-le une fois avant de confier le moindre travail.

```text
strata · project shop-docs · profile core.generic · domain personal · locale fr
must cards (12): rec.process.confirm-before-state-change, rec.decision.record-immediately, … · adopted: rec.kb.covers-owner, rec.kb.session-records-in-vault · conditional: rec.kb.generated-views, rec.kb.link-currency
waived should cards: none
restart signal: past about 400K tokens (limit 600K), or two failures on one hypothesis → wrap up, hand off, new session (rec.session.split-at-task-boundary)
core revision: <hash> · adapter revision: <hash> (kit now: <hash>)
next action: (no active task file — read-only, or a state-changing session that has not written one)
resume: no handoff at ~/workspace/vault/projects/shop-docs/sessions/latest.md and no active file — before asking, look in this repository: NOTES/HANDOFF/TODO-like files, git log -10, git branch
```

| Ligne | Comment la lire |
|---|---|
| Première ligne | L'id du projet, le profil, s'il s'agit d'un projet professionnel ou personnel, et la langue de la session |
| `must cards` | Les cartes que cette session ne doit pas enfreindre. Les cartes optionnelles adoptées (`adopted`) et les cartes conditionnelles (`conditional`) sont signalées à part, à la suite |
| `waived should cards` | Les cartes should désactivées, avec leur raison |
| `restart signal` | Quand ce signal arrive, faites le point, rédigez la passation et ouvrez une nouvelle session |
| `core revision` | La révision du kit qui a servi à créer les consignes et la révision actuelle du kit. Si elles diffèrent, il est temps de recréer les consignes |
| `next action` | La prochaine action, lue dans le fichier de tâche en cours |
| `resume` ou `latest handoff` | La dernière passation. Comme c'est la première session, il n'y en a pas encore |

L'en-tête existe pour que l'agent et vous partiez des mêmes faits. C'est pour la même raison que l'agent reprend l'en-tête dans sa première réponse et annonce le mode de travail de la session (lecture seule, modification qui se termine dans cette session, ou travail étalé sur plusieurs sessions).

### 2. Confier le travail avec des mots

Inutile de retenir les noms des skills. Dites ce que vous voulez faire :

```text
> Ajoutons une section sur les remboursements partiels au guide des remboursements
```

La skill d'entrée `using-strata` trouve la skill adaptée dans la table de routage, annonce « using <skill> because <raison> » et suit la procédure de cette skill. Avant de modifier un fichier ou de committer, elle montre ce qu'elle va changer et pourquoi, ainsi que la façon de revenir en arrière, et attend votre confirmation. C'est l'une des règles de base.

### 3. Consigner une décision

En travaillant, vous faites des choix qui engagent la suite. Laissé dans la seule conversation, un tel choix échappe à l'agent de la session suivante ; consignez-le donc au moment même où il est fait.

```text
> Calculons les remboursements partiels par article de la commande. Le prestataire de paiement ne permet d'annuler que par article, et une répartition au prorata du montant crée des écarts d'arrondi qui faussent le rapprochement
```

Les formulations comme « on part sur » mènent à `strata.decision`. L'agent présente la décision, sa raison et les alternatives envisagées puis écartées, obtient votre confirmation, puis lance la commande d'enregistrement de décision :

```sh
"$STRATA_PYTHON" "$STRATA_KIT/kb" decision add --slug refund-partial --topic "calcul des remboursements" \
    --decision "Les remboursements partiels sont calculés par article de la commande" \
    --reason "Le prestataire de paiement ne permet d'annuler que par article" \
    --alternative "Répartir au prorata du montant : les écarts d'arrondi faussent le rapprochement"
```

La raison donnée dans la conversation va dans `--reason`, l'alternative écartée et sa raison dans `--alternative`. Chaque décision occupe un fichier dans `.strata/decisions/`, et la liste des décisions comme les notes de décision du vault sont régénérées automatiquement à partir de ces enregistrements. Les détails se trouvent dans [Consigner une décision](../guides/record-a-decision.md).

### 4. Clore par une passation

Quand il est temps de s'arrêter, dites-le ainsi. L'agent de la session suivante ne se souviendra pas de cette conversation : ce dont il a besoin pour reprendre est donc écrit dans un fichier dès maintenant.

```text
> passation
```

`strata.handoff` crée un fichier de passation dans `projects/shop-docs/sessions/` du vault et le remplit : le travail terminé et ses preuves, le travail en cours, les décisions de la session, le cheminement du raisonnement, et les points d'attention que la session suivante doit connaître. Pour chaque travail inachevé, il indique à la fois ce qui le bloque et ce qui le débloquera.

```yaml
in_progress:
  - description: "Rédiger la section sur les remboursements partiels du guide des remboursements"
    blocker: "La règle de remboursement des frais de livraison n'est pas encore décidée"
    unblocked_by: "alice, responsable des paiements, confirme la règle"
```

Avant de clore, la skill exécute la porte de couverture (un contrôle qui vérifie que le code modifié a une spécification qui en est propriétaire) et le contrôle des liens, puis inscrit leurs résultats dans la passation. `sessions/latest.md` pointe désormais vers la passation qui vient d'être écrite. Enfin, la skill remplit `next_session`, en tête de la passation, avec le nom du fichier de la session suivante ou `none` : elle ne clôt jamais en le laissant vide.

Les traces de décision se trouvent dans `.strata/decisions/` du dépôt du projet ; la passation avertit donc s'il reste des traces de décision non commitées. Le vault est synchronisé à la clôture de la session, mais pas le dépôt du projet : commitez les traces de décision pour qu'elles soient lisibles depuis vos autres machines.

### 5. Reprendre à la session suivante

Ouvrez une nouvelle session : la ligne `resume:` de l'en-tête est remplacée par une ligne `latest handoff next:`. Cette ligne apparaît quand le `next_session` de la passation est rempli ; si elle pointe vers la passation que vous venez d'écrire, la trace a bien atteint la session suivante.

```text
latest handoff next: none [sessions/session-2026-12-09-refund-guide.md]
```

L'agent lit cette passation, affiche avec l'en-tête le travail en cours et ce qui le bloque, puis reprend. Il ne se souvient pas de la conversation précédente, mais il part de la même trace et revient donc au même endroit.

## Vérifier que c'est terminé

- Le dossier `.strata/decisions/` du projet contient un fichier de décision, et `"$STRATA_PYTHON" "$STRATA_KIT/kb" decision list` affiche cette décision.
- Dans le vault, `projects/shop-docs/sessions/latest.md` pointe vers la passation de cette session.
- L'en-tête d'une nouvelle session affiche cette passation.

## À lire ensuite

- [Vue d'ensemble](../concepts/overview.md) — explique pourquoi ce que vous venez de voir fonctionne ainsi.
- [Passation et reprise](../guides/handoff-and-resume.md) — chaque section d'une passation, et ce qui se passe lors du compactage du contexte.
- Pour suivre le même fil à travers la planification, la spécification, l'implémentation et la vérification, consultez [la visite](../tour/index.md).
