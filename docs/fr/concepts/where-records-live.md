---
title: Où vivent les traces
status: ready   # draft | ready — seules les pages ready sont publiées
translated_from: e98fb4ce9082
---

# Où vivent les traces

> Cette page s'adresse à ceux qui, avant d'introduire le kit dans un projet, veulent savoir où s'accumulent les fichiers qu'il crée et ce qui entre dans git. Après l'avoir lue, vous saurez dire ce qui sera commité dans votre dépôt et quel placement choisir dans un dépôt d'équipe.

## Résumé

Les fichiers que laisse strata-kit se répartissent en trois emplacements selon leur nature, et chaque emplacement s'appelle un Tier. Ce qui diffère d'une machine à l'autre et peut être recréé à tout moment va dans le **Tier L** (le `.strata/local/` du projet, exclu de git). Ce qui doit être relu avec le code, comme les décisions et les règles propres au projet, va dans le **Tier P**. L'historique du travail et les productions partagées, comme les traces de session, les tâches et les documents de connaissance, vont dans le **Tier V** (le vault).

Le Tier P se trouve à l'un de deux endroits. Le mode **embedded**, dans le `.strata/` du dépôt de code, est le mode par défaut ; là où commiter `.strata` n'est pas permis, comme dans un dépôt d'équipe, on utilise le mode **detached**, qui le place dans le vault. Dans les deux cas, le dépôt de code ne garde que le strict minimum.

## Pourquoi c'est nécessaire

Aux débuts du kit, les passations et les tâches étaient commitées dans le dépôt de code pour que les sessions puissent se les transmettre. Cela a posé trois problèmes. Les traces qui changent à chaque session ont fait exploser le nombre de commits, le même contenu se retrouvait à deux endroits (le dépôt et le vault), et des outils différents en venaient à considérer des emplacements différents comme l'original.

La solution a été de sortir l'historique du travail du dépôt de code pour le placer dans le vault, et de ne laisser dans le dépôt que les consignes propres au projet. L'historique se partage par la synchronisation du vault, et le dépôt de code n'est commité que lorsque le code ou les consignes changent.

## Comment ça fonctionne

### Les trois emplacements

Le tableau ci-dessous indique, pour chaque emplacement, où se trouvent les fichiers, s'ils entrent dans git et ce qu'ils contiennent. Les termes nouveaux (manifeste de placement, layer map, dérogation, base de référence) sont définis en une ligne chacun dans le [glossaire](../glossary.md).

| Emplacement | Chemin | git | Contenu |
|---|---|---|---|
| Tier L | `<projet>/.strata/local/` | Exclu | L'état de la tâche en cours, l'instantané pris avant compactage, le journal de session — ce qui est lié à la machine et peut être recréé |
| Tier P | embedded : `<projet>/.strata/` · detached : `$STRATA_VAULT/projects/<projet>/strata/` | Suivi | Le manifeste de placement (`profile.yaml`), les enregistrements de décision et leur index, la liste des contraintes, la layer map, les dérogations et les bases de référence |
| Tier V | `$STRATA_VAULT/projects/<projet>/` | Le git du vault | Passations et traces de session, tâches et ordres, documents de connaissance, planification, notes de décision et pages de nœud (générées), traces de mesure |

En une ligne : ce qui peut être recréé à tout moment va dans L, les consignes liées au projet dans P, l'historique du travail et les productions partagées dans V.

### Le vault

Le vault est un simple dossier Markdown, qu'il est recommandé de garder comme dépôt git. Vous pouvez aussi l'ouvrir dans Obsidian. Plusieurs projets partagent un même vault, et chaque projet a sous `projects/<nom>/` des dossiers comme `knowledge-base/`, `sessions/` et `tasks/`. Le moteur ne trouve le vault que par la variable d'environnement `STRATA_VAULT` et ne devine jamais son emplacement.

L'original d'une décision est l'enregistrement du Tier P. Les notes de décision du dossier `decisions/` du vault sont des copies générées à partir des enregistrements pour que les personnes puissent les lire et y faire des liens ; on ne les modifie donc jamais à la main.

### embedded et detached

L'endroit où se trouve le Tier P s'appelle le **placement**. La différence entre les deux placements tient à ce qui reste dans le dépôt de code.

| Placement | Emplacement du Tier P | Ce qui reste dans le dépôt de code | Cas adapté |
|---|---|---|---|
| embedded (par défaut) | `<projet>/.strata/` | Les fichiers du Tier P dans `.strata/`, et une ligne qui exclut `.strata/local/` | Un dépôt personnel, ou un dépôt dont l'équipe a adopté le kit — le Tier P est relu dans la même PR que le code |
| detached | `$STRATA_VAULT/projects/<projet>/strata/` | Aucun commit. Seulement `.strata/local/`, que git ignore | Les endroits où commiter `.strata` n'est pas permis, comme un dépôt d'équipe |

C'est le manifeste `profile.yaml` qui détermine le placement. Ce fichier se trouve dans le `.strata/profile.yaml` du dépôt en mode embedded, et dans le `projects/<projet>/strata/profile.yaml` du vault en mode detached. Ainsi, un projet detached retrouve sa configuration sur une nouvelle machine simplement en récupérant le vault. Pour ne laisser absolument aucune trace dans le dépôt en mode detached, ajoutez `.strata/` à votre gitignore global personnel (`~/.config/git/ignore`) plutôt qu'au `.gitignore` du dépôt d'équipe.

### Le strict minimum dans le dépôt de code

Dans un dépôt où d'autres personnes commitent aussi, le kit y laisse au plus deux choses : la configuration des contrôles et les tests que la CI exécute, et le `.strata/profile.yaml` qui indique l'id du projet et le placement. Les consignes pour agents (`AGENTS.md`, `CLAUDE.md`), les hooks, les skills, les enregistrements de décision et les passations restent hors du dépôt tant que toute l'équipe n'a pas adopté le kit et consigné cette décision. Le but est que les consignes d'une seule personne ne se glissent pas dans les PR des autres.

Cette règle est une carte must optionnelle (une carte dont l'assistant vous demande si vous l'adoptez ; voir [Cartes et règles de base](cards-and-constitution.md)), et elle est proposée déjà activée quand vous indiquez à l'assistant qu'il s'agit d'un projet professionnel (d'entreprise). Dans un dépôt que vous utilisez seul, vous pouvez rester en embedded et commiter les fichiers générés.

## Exemple

Si l'on crée le même `shop-api` dans les deux placements, les fichiers se répartissent ainsi. En comparant la gauche et la droite, on voit qu'en mode detached rien du tout n'est commité dans le dépôt de code.

```text
embedded (domaine personnel)               detached
~/workspace/shop-api/                      ~/workspace/shop-api/
  .strata/profile.yaml        (commité)       .strata/local/            (ignoré par git)
  .strata/decisions/…         (commité)
  .strata/local/              (ignoré)     ~/workspace/vault/projects/shop-api/
~/workspace/vault/projects/shop-api/          strata/profile.yaml
  sessions/  tasks/  knowledge-base/          strata/decisions/…
  decisions/  (notes de décision, générées)   sessions/  tasks/  knowledge-base/
                                              decisions/  (notes de décision, générées)
```

La partie gauche montre le domaine personnel (`--domain personal`). Dans le domaine professionnel (la valeur par défaut), l'assistant écrit un `.gitignore` pour que seul `.strata/profile.yaml` soit commité dans le dépôt de code. Voir « Le strict minimum dans le dépôt de code » plus haut.

Pour démarrer un projet detached, il faut d'abord créer l'emplacement du Tier P dans le vault. Passer `--detached` à `kb vault-init` crée cet emplacement et son manifeste.

```text
$ "$STRATA_PYTHON" "$STRATA_KIT/kb" vault-init ~/workspace/vault --project shop-web --detached
…
created  projects/shop-web/strata/profile.yaml
```

Les commandes du kit de cette page s'écrivent `"$STRATA_PYTHON" "$STRATA_KIT/…"`. Une session Claude Code avec le plugin définit les deux ; hors session, `sh <plugin>/hooks/run.sh where` les affiche ([Installation](../getting-started/01-install.md)).

## Idées reçues

- **« Le vault est l'original des décisions. »** L'original est toujours l'enregistrement du Tier P. Dans un projet detached, ce Tier P se trouve simplement à l'intérieur du vault ; les notes de décision de `decisions/` sont des copies générées, quel que soit le placement.
- **« Dans un projet embedded, une décision consignée est aussitôt visible sur les autres machines. »** L'enregistrement est dans le dépôt de code : il n'est lisible sur une autre machine qu'une fois commité et poussé. Pour combler cet intervalle, une note de décision est aussi créée dans le vault, et la clôture de session avertit s'il reste des enregistrements non commités.
- **« En mode detached, on ne peut rien partager avec l'équipe. »** Les décisions que l'équipe doit connaître peuvent être reportées dans les documents du dépôt, indépendamment du vault. La configuration des contrôles exécutés par la CI peut aussi résider dans le dépôt.
- **« Il faut commiter les passations dans le dépôt pour reprendre sur une autre machine. »** Les passations s'écrivent dans le vault et voyagent par la synchronisation du vault. Il n'est pas nécessaire de les commiter dans le dépôt de code.

## Documents liés

Si vous avez d'abord lu [Vue d'ensemble](overview.md), la place de cette page s'éclaire. Une fois le placement choisi, passez aux guides ci-dessous.

- [Utiliser le kit seul dans un dépôt d'équipe](../guides/use-in-a-team-repo-alone.md) — l'introduire dans un dépôt d'équipe sans laisser de trace, avec le placement detached
- [Passation et reprise](../guides/handoff-and-resume.md) — reprendre dans une autre session ou sur une autre machine à partir des traces laissées dans le vault
- [Adopter le kit dans un projet](../guides/set-up-a-project.md) — toute la procédure pour choisir un placement et configurer un projet
- Source des règles de placement : [Frontières du placement des données](../../../core/docs/fr/environment/data-placement.md)
