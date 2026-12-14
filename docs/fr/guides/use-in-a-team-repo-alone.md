---
title: Utiliser le kit seul dans un dépôt d'équipe
status: ready   # draft | ready — seules les pages ready sont publiées
translated_from: 947d613f5e92
---

# Utiliser le kit seul dans un dépôt d'équipe

## Résumé

Cette page s'adresse à vous si vous travaillez dans un dépôt partagé par l'équipe, que l'équipe n'utilise pas encore
strata-kit, mais que vous voulez l'essayer seul d'abord. À la fin, vous saurez utiliser le kit sans rien commiter dans le
dépôt, puis, si l'équipe l'adopte plus tard, déplacer les consignes dans le dépôt.

Dans un dépôt dont l'équipe n'a pas encore adopté strata-kit, utilisez le placement **detached**. Les consignes du projet
(enregistrements de décision, manifeste de placement, originaux des consignes générées) et le journal de travail
(passations, tâches) vivent tous dans le vault, et rien n'est commité dans le dépôt. Le dossier du dépôt sur la machine où
vous travaillez reçoit bien des fichiers de consignes, mais ils sont exclus localement pour que git ne les voie pas. Si
l'équipe adopte le kit plus tard, vous déplacez les consignes du vault vers le `.strata/` du dépôt et passez au placement
**embedded**.

## Prérequis

- Une machine et un vault où l'[installation](../getting-started/01-install.md) est terminée.
- Un clone local du dépôt d'équipe. **Le nom de son dossier doit être identique au nom du projet dans le vault.** Le kit
  cherche `$STRATA_VAULT/projects/<nom>/strata/profile.yaml` d'après le nom du dossier du dépôt, et en déduit que le
  projet est detached.
- Aucun fichier strata commité dans ce dépôt.

Les commandes du kit de cette page s'écrivent `"$STRATA_PYTHON" "$STRATA_KIT/…"`. Une session Claude Code avec le plugin définit les deux ; hors session, `sh <plugin>/hooks/run.sh where` les affiche ([Installation](../getting-started/01-install.md)).

## Étapes

1. **Créez un projet detached dans le vault.**

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" vault-init "$STRATA_VAULT" --project shop-web --detached
   ```

   En plus de l'arborescence habituelle d'un projet (dossiers des traces de session, des tâches et des documents de connaissance), `projects/shop-web/strata/profile.yaml` est créé. Ce fichier est la déclaration
   que « les consignes de ce projet sont dans le vault ».

   ```yaml
   profile: detached
   project: shop-web
   ```

2. **Lancez l'assistant comme pour un projet professionnel.** Répondre `--domain work` fait proposer, déjà adoptée, la
   carte « le dépôt de code ne contient que ce que l'équipe exécute » (`rec.placement.minimal-strata-in-code-repo`).

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" recommend ~/workspace/shop-web \
       --profile core.generic --uses-vault yes --domain work --harness claude --locale fr --apply
   ```

   Lisez la proposition (`.strata/kit/proposal.yaml`), passez-la à `approved: true`, puis générez. Ce qu'il faut regarder
   dans la sortie, c'est ce qui a été écrit dans le vault et ce qui reste seulement dans le dossier du dépôt.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" generate ~/workspace/shop-web --apply
   ```

   ```text
   updated detached manifest $STRATA_VAULT/projects/shop-web/strata/profile.yaml: kit_profile: core.generic, domain: work
   updated .git/info/exclude (local only): AGENTS.md, CLAUDE.md, .strata/* except profile.yaml
   wrote AGENTS.md (4216 B)
   wrote canonical $STRATA_VAULT/projects/shop-web/strata/AGENTS.md
   wrote CLAUDE.md (1769 B)
   wrote canonical $STRATA_VAULT/projects/shop-web/strata/CLAUDE.md
   …
   ```

   L'assistant a fait trois choses. Il a ajouté le profil et le domaine au manifeste de placement, écrit les originaux de
   `AGENTS.md` et `CLAUDE.md` dans le vault, et inscrit les copies du dossier du dépôt et `.strata/` dans
   `.git/info/exclude`. Ce fichier est une liste d'exclusion locale qui n'est jamais commitée : vos coéquipiers n'en voient
   aucune trace.

3. **(Facultatif) Ajoutez-le aussi aux exclusions globales.** Si vous travaillez ainsi dans plusieurs dépôts, ajoutez une
   ligne `.strata/` au fichier d'exclusion global de git, `~/.config/git/ignore`, et vous aurez moins à y penser dépôt par
   dépôt. Ne modifiez pas le `.gitignore` du dépôt d'équipe : ce serait aussi un commit.

4. **Travaillez comme d'habitude.** Quand vous consignez une décision, l'enregistrement est écrit dans le
   `projects/shop-web/strata/decisions/` du vault, et les passations et les tâches dans `projects/shop-web/sessions/` et
   `tasks/`. Rien n'apparaît dans le git du dépôt. Sur une autre machine, récupérez le vault et clonez le dépôt sous le même nom :
   les décisions et les traces continuent telles quelles. Les copies des consignes dans le dossier du dépôt se recopient à
   partir des originaux du vault, ou se recréent en relançant l'assistant sur cette machine.

Voici où chaque chose se trouve.

| Quoi | Emplacement | Où c'est commité |
|---|---|---|
| Manifeste de placement `profile.yaml` | vault `projects/<p>/strata/` | vault |
| Enregistrements de décision et leur index | vault `projects/<p>/strata/decisions/` | vault |
| Originaux de `AGENTS.md` et `CLAUDE.md` | vault `projects/<p>/strata/` | vault |
| Copies de `AGENTS.md` et `CLAUDE.md`, `.strata/kit/` | dossier du dépôt | nulle part (exclusion locale) |
| Passations, tâches, documents de connaissance | vault `projects/<p>/` | vault |

### Passer en embedded quand l'équipe adopte le kit

Si l'équipe décide d'utiliser le kit, déplacez les consignes dans le dépôt pour qu'elles soient revues avec le code. Il
n'existe pas de commande dédiée à ce déplacement : faites-le à la main, dans cet ordre.

1. Consignez comme décision le fait que l'équipe a adopté le kit. L'assistant, lui aussi, avertit que « l'adoption par
   l'équipe doit être consignée comme décision » quand il voit des fichiers strata suivis par le dépôt.
2. Déplacez vers le `.strata/` du dépôt `decisions/` (sans le fichier `.lock` qu'il contient) et `decisions.yaml`, depuis
   le `projects/<p>/strata/` du vault, ainsi que `layer-map.yaml`, `constraint-registry.yaml` et `gate-overrides.yaml`
   s'ils existent.
3. Retirez le `projects/<p>/strata/profile.yaml` du vault. Tant que ce fichier reste, le kit continue de lire le projet
   comme detached.
4. Relancez l'assistant en refusant la carte de placement, avec une raison.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" recommend ~/workspace/shop-web \
       --profile core.generic --uses-vault yes --domain work --locale fr \
       --decline "rec.placement.minimal-strata-in-code-repo=l'équipe a adopté le kit" \
       --enforce layers=advisory --enforce naming=advisory --enforce rules=advisory --apply
   ```

   Sans `--enforce`, le nouveau `.strata/profile.yaml` n'a pas d'`enforcement:`, et `layers`, `naming` et `rules` passent
   tous en `block`. La raison d'inscrire toutes les familles de contrôles qu'utilise l'équipe est la même qu'à l'étape 3
   d'[Adopter le kit dans un projet](set-up-a-project.md).

   La proposition déjà approuvée reste en place, et `proposal.next.yaml` apparaît à côté. Après l'avoir lue, renommez-la
   en `proposal.yaml`, approuvez-la de nouveau, puis lancez `generate --apply`. Cette fois, `.strata/profile.yaml` est
   écrit dans le dépôt.
5. Supprimez de `.git/info/exclude` les cinq lignes écrites par l'assistant (`# strata-kit adapters stay local …`,
   `AGENTS.md`, `CLAUDE.md`, `.strata/*`, `!.strata/profile.yaml`), et si vous aviez mis `.strata/` dans les exclusions
   globales, retirez-le aussi. Dans un projet professionnel, `generate` réinscrit dans les exclusions locales les fichiers
   de consignes qui ne sont pas encore suivis : faites donc cette étape juste avant de commiter.
6. Ajoutez `.strata/local/` et `.strata/cowork/` au `.gitignore` du dépôt. C'est un état d'exécution qui varie d'une
   machine à l'autre. `.strata/kit/runtime/` contient aussi les chemins absolus de la machine : mieux vaut ne pas le
   commiter.
7. Commitez `AGENTS.md`, `CLAUDE.md` et `.strata/`, et faites-les relire par l'équipe. À partir de là, `generate` ne
   touche plus aux fichiers suivis et se contente de laisser un avertissement.

## Vérifier que c'est terminé

- Tant que vous travaillez en detached, `git status --short` n'affiche rien dans le dépôt. Cette ligne vous confirme
  qu'aucune trace n'est laissée à vos coéquipiers.
- La première ligne de `"$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" header <dépôt>` affiche le nom du projet et le profil.
  Quand vous ouvrez une session, la même ligne apparaît dans l'en-tête.
- Quand vous consignez une décision, le chemin de l'enregistrement pointe dans le `projects/<p>/strata/decisions/` du
  vault.
- Après le passage en embedded, la section « emplacement des fichiers » du `AGENTS.md` généré indique le placement
  `embedded`.

## À lire ensuite

- [Où vivent les traces](../concepts/where-records-live.md) — les trois Tier et la différence entre embedded et detached
- [Adopter le kit dans un projet](set-up-a-project.md) — les étapes de l'assistant et les cartes optionnelles
- [Passation et reprise](handoff-and-resume.md) — changer de machine et reprendre avec le seul vault
