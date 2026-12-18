# strata.order

## Aperçu

Transforme une spécification approuvée en un ordre et en tâches autonomes qu'un worker peut exécuter sans la conversation : une couche chacune, des fichiers explicites, les contraintes du registre, et la commande qui prouve l'achèvement.

## Quand l'utiliser

Après strata.spec, lorsque le travail doit être découpé. Aussi lorsque l'utilisateur demande un plan. Les petits ordres (deux ou trois tâches, une seule préoccupation) utilisent le mode inline : l'ordre est écrit, et le cérémonial des tâches se réduit à une liste de contrôle dans le même fichier.

## Procédure

1. Lisez la spécification et la layer-map. Preuve : les chemins.
2. Rédigez l'ordre : objectif, critères d'acceptation copiés de la spécification, liste des tâches avec dépendances. Preuve : _order.yaml. Quand des ordres tournent en parallèle, listez sous `shared_files` les fichiers que plusieurs d'entre eux modifieront (dictionnaires de langue, listes d'actions, blocs d'import) et l'ordre dans lequel leurs branches fusionnent. Décidez ensuite du travail en parallèle. Quand au moins deux tâches peuvent tourner en parallèle (aucune ne dépend d'une autre, chacune a une spécification complète et une commande de vérification, et aucun fichier n'est modifié par deux d'entre elles sauf si `shared_files` donne l'ordre de fusion), lancez `"$STRATA_PYTHON" "$STRATA_KIT/kb" worktree plan --order <_order.yaml>` et écrivez dans l'ordre une proposition de worktrees — le nombre qu'il donne, un nom de branche par tâche et le plan de nettoyage (`kb worktree cleanup` une fois chaque pull request fusionnée) — puis montrez-la à la personne comme un seul élément. Quand le travail ne peut pas tourner en parallèle, écrivez `parallel_note:` avec la raison en une ligne (DEC-2026-12-17-01).
3. Rédigez chaque tâche : couche, fichiers à toucher, contraintes filtrées du registre par périmètre, commande de vérification, critères d'achèvement. Preuve : les fichiers de tâche. Une tâche qui ajoute un prérequis de publication — une clé de signature, une version de toolchain, un identifiant — écrit aussi, dans le même ordre, l'étape qui le crée et la vérification qui le prouve avant publication ; un ordre qui se termine par une publication commence par une tâche de pré-vérification qui exécute ces vérifications (le profil les nomme, comme le document de publication de cli.go).
4. Indiquez d'où chaque changement est atteint. Pour une tâche dont le résultat s'utilise par un point d'entrée — un socket ou un gestionnaire d'API, une commande CLI, un écran — mettez « atteint depuis <point d'entrée> » dans ses critères d'acceptation. Quand la couche de la tâche ne contient pas ce point d'entrée, rédigez une tâche de câblage distincte dans la couche qui le contient, dépendante de la première ; ne laissez pas la connexion au jugement du worker (DEC-2026-12-16-02). Preuve : le point d'entrée de chaque tâche et les tâches de câblage.
5. Choisissez le mode inline si l'ordre est petit et dites pourquoi. Preuve : la note dans l'ordre.
6. Vérifiez l'absence de cycles, de tâches couvrant deux couches et de changements qu'aucune tâche ne relie à leur point d'entrée. Preuve : le résultat de la vérification.

## Rationalisations

| Pensée | Réponse |
|---|---|
| « Le worker trouvera les fichiers. » | Un plan s'écrit pour un lecteur sans contexte. Nommez les fichiers. |
| « Les contraintes sont de toute façon dans le registre. » | Filtrez-les dans la tâche. Les workers lisent la tâche, pas le registre. |
| « Petit changement, sautons l'ordre. » | Utilisez le mode inline. Sauter l'ordre fait perdre les critères d'acceptation. |
| « Le câblage est évident ; le worker s'en chargera. » | Le worker reste dans sa couche : le câblage tombe entre les tâches et tous les tests passent quand même. Rédigez la tâche de câblage. |

## Signaux d'alerte

- Une tâche qui ne nomme aucune commande de vérification.
- Une tâche touchant deux couches.
- Un ordre sans critères d'acceptation.
- Une tâche qui ajoute un comportement utilisé depuis un socket, une CLI ou un écran, sans point d'entrée dans ses critères d'acceptation ni tâche de câblage.
- Un changement qui ajoute un prérequis de publication sans étape qui le crée ni pré-vérification.
- Un ordre aux tâches parallélisables sans proposition de worktrees ni `parallel_note`.

## Vérification

- Chaque tâche a couche, fichiers, contraintes, vérification.
- Aucun cycle de dépendances.
- Le mode inline, s'il est utilisé, est énoncé avec sa raison.
- Chaque changement utilisé par un point d'entrée le nomme, et une tâche de câblage couvre chacun de ceux que sa propre couche n'atteint pas.
