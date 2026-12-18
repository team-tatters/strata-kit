# strata.build-task

## Aperçu

Exécute une tâche : lit la spécification que la tâche porte, ne modifie que les fichiers nommés au sein d'une seule couche, exécute la commande de vérification, et rapporte l'achèvement avec les preuves et la conformité contrainte par contrainte.

## Quand l'utiliser

Un fichier de tâche issu de strata.order est assigné, ou l'utilisateur demande d'implémenter un changement planifié. Pas sans tâche : une tâche incomplète est rejetée avec la liste des éléments manquants.

## Procédure

1. Lisez la tâche et vérifiez qu'elle est complète (couche, fichiers, contraintes, vérification). Preuve : la liste de contrôle. Rejetez si elle est incomplète, mais lisez d'abord les fichiers nommés et les documents qu'ils désignent, et listez les décisions manquantes comme des choix concrets avec options et recommandation ; lire n'est pas deviner, implémenter l'est. Ensuite, réservez l'ordre (`"$STRATA_PYTHON" "$STRATA_KIT/kb" order claim <order-id>`) ; si une autre machine ou session le détient, arrêtez-vous et demandez à la personne. Preuve : la sortie de la réservation. Quand la proposition de worktrees de l'ordre a été acceptée, créez le worktree de cette tâche avec la branche qu'elle nomme, enregistrez-le aussitôt avec `"$STRATA_PYTHON" "$STRATA_KIT/kb" worktree track <path> --order <id> --task <id>` (relancez-le avec `--pr <numéro>` à l'ouverture de la pull request) et travaillez-y ; sans proposition acceptée, travaillez dans le checkout de la personne (DEC-2026-12-17-01).
2. Lisez les fichiers nommés et un exemple existant du même motif. Preuve : les chemins.
3. Écrivez d'abord le test qui échoue lorsque la tâche ajoute un comportement, puis le code minimal, puis refactorisez. Preuve : la sortie des tests avant et après.
4. Exécutez la commande de vérification de la tâche et le vérificateur de couches. Preuve : les sorties et les codes de sortie.
5. Avant de rapporter, écrivez le résultat dans l'ordre. Sur l'entrée de la tâche (la section d'achèvement de son fichier de tâche, ou sa ligne dans `_order.yaml` quand l'ordre n'a pas de fichiers de tâche), notez le statut, la date, le commit et ce qui s'est révélé différent de la tâche telle qu'elle était écrite : une ou deux phrases dont la tâche suivante a besoin, ou « rien » si rien n'a changé. Publiez ce seul fichier dans le vault maintenant, à la frontière de la tâche, et non à la fin de la session. Preuve : l'entrée modifiée. Avant ce commit, lisez les règles de commit du projet comme le fait l'étape 7 de strata.handoff — listez la racine du projet et lisez AGENTS.md, CLAUDE.md et tout fichier de règles ou de notes qui s'y trouve (README, CONTRIBUTING, fichiers nommés comme *NOTES* ou *RULES*), ainsi que la mémoire du projet — et lorsqu'une règle du projet ou de l'utilisateur diffère d'un réglage par défaut du harnais, comme une ligne d'attribution, suivez la règle du projet ou de l'utilisateur.
6. Traitez avec soin les branches partagées. Avant de faire un rebase ou un reset de la branche d'une pull request, vérifiez que la pull request est encore ouverte (`gh pr view <branch> --json state`) ; laissez une branche déjà fusionnée telle quelle et commencez le nouveau travail depuis main. Là où le force push est interdit, faites entrer main avec `git merge origin/main`, pas avec un rebase. Quand l'ordre liste des `shared_files` (fichiers que des ordres parallèles modifient ensemble, comme des dictionnaires de langue ou des listes d'actions), fusionnez dans l'ordre qu'il indique et gardez les deux côtés dans ces fichiers. Preuve : l'état de la pull request et la commande de fusion. Une fois la pull request fusionnée, lancez `"$STRATA_PYTHON" "$STRATA_KIT/kb" worktree cleanup` : il supprime les worktrees fusionnés et propres avec leurs branches locales, et ses lignes de suppression et de conservation vont dans le compte rendu.
7. Rapportez : fichiers modifiés, tableau de conformité aux contraintes, preuves, si le changement est atteint depuis le point d'entrée que nomme la tâche (et, sinon, quel câblage manque et dans quelle couche — ne le câblez pas vous-même en traversant la couche ; DEC-2026-12-16-02), tout ce qui n'a pas été vérifié, et ce que vous avez décidé sans instruction ou fait autrement que la tâche — chaque point avec ce que disait la tâche et pourquoi vous en avez jugé ainsi, ou « aucun » (constitution 1.3.0).

## Rationalisations

| Pensée | Réponse |
|---|---|
| « La tâche est presque complète, je peux déduire le reste. » | La déduction est la façon dont les couches se font traverser. Rejetez et demandez les éléments manquants. |
| « Écrire les tests après le code, c'est très bien. » | Le test qui échoue prouve que le test teste quelque chose. |
| « L'avertissement du vérificateur est un faux positif. » | Rapportez-le comme avertissement avec votre raisonnement ; ne le faites pas taire. |
| « Je vais rebaser la branche pour la ranger. » | Si sa pull request est déjà fusionnée, le rebase perd des commits qui n'existent que sur cette branche. Vérifiez d'abord l'état. |

## Signaux d'alerte

- Des modifications de fichiers non nommés dans la tâche.
- Un rapport sans sortie de commande.
- Une contrainte marquée respectée sans raison.
- Une tâche terminée dont l'entrée dans l'ordre indique encore planned.
- Un compte rendu qui tait une connexion manquante vers le point d'entrée parce qu'elle est hors de la couche.
- Un rebase ou un reset d'une branche dont la pull request est déjà fusionnée.
- Un worktree créé sans proposition acceptée, ou non enregistré avec `kb worktree track`.

## Vérification

- La sortie de la commande de vérification figure dans le rapport.
- Seuls des fichiers de la couche ont changé.
- Le tableau de conformité aux contraintes est complet.
- L'ordre montre le résultat de la tâche et ce qui a différé.
- Le commit a suivi les règles de commit du projet, lues avant de committer.
