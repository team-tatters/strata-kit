# design.system

## Aperçu

Un outil dans lequel on travaille des heures se juge à sa justesse — vis-à-vis de son propre système et de sa plateforme —, pas à sa nouveauté. Cette skill tient cette justesse en quatre couches. Les valeurs du produit (trois ou quatre sensations, chacune avec ce contre quoi elle tire) et ses gestes (tokens, échelles, et la règle pour choisir une valeur) appartiennent au produit et vivent dans le projet : `design/system.md` pour les personnes, `design/checks.yaml` pour les scripts. Entre les deux se trouvent les questions de `data/principles.md` — principes de design, principes de système, et ce qu'ajoute un outil d'agents — et les conventions de plateforme de `data/platform.md`. Le pack ne porte que ces deux fichiers ; jamais les valeurs ni les tokens d'un produit.

Regarder passe avant juger. L'écran est rendu dans ses états, un script décide ce qu'un script peut décider, et le lecteur compare les captures à une référence et ne rapporte qu'une différence qui enfreint un principe ou un geste nommé (`data/protocol.md`).

## Quand l'utiliser

Avant de construire ou de modifier un écran d'application de bureau, d'application native ou d'outil d'agents ; quand un changement, une pull request ou une version demande que ses écrans soient vérifiés ; quand il faut écrire les valeurs, les gestes ou les états du produit. Pas pour une page d'atterrissage ou de marketing, ni pour choisir une allure — une nouvelle direction part de design.brief et du goût de la personne (design.taste). Lire et vérifier restent en lecture seule ; écrire `system.md` ou `checks.yaml` fait passer la session en session unique.

## Procédure

1. **Trouver le système.** Ouvrez `design/system.md` et `design/checks.yaml` du projet. S'ils manquent, dites-le et proposez un brouillon : des gestes mesurés sur le code tel qu'il est, des valeurs laissées à la personne. Preuve : les deux chemins, ou ce qui manque.
2. **Lire les couches.** Les valeurs et les gestes de `system.md`, puis `data/principles.md`, puis la section de `data/platform.md` pour chaque plateforme où l'écran est livré. Preuve : les plateformes nommées.
3. **En construisant — nommer avant le code.** Dites quel écran et quels états changent, le travail auquel sert l'écran, et les gestes que prend le changement (tokens et paliers de l'échelle par leur nom, les règles de révélation à l'intention et d'état). Une valeur absente de l'échelle ne se tape pas à la main : prenez le palier le plus proche, ou proposez un nouveau palier à la personne. Preuve : cette liste, dans la tâche ou la réponse.
4. **Capturer.** Lancez la commande de capture de `checks.yaml` pour les états que touche le changement (tous pour une version). Ce que ce chemin ne voit pas — la fenêtre native, la barre des menus — se regarde dans l'application en marche ou se demande à la personne. Preuve : les chemins des captures.
5. **Lancer le script.** `"$STRATA_PYTHON" <cette skill>/scripts/lint_tokens.py <projet>/.strata/design/checks.yaml`. Ses lignes entrent telles quelles dans le rapport. Preuve : sa dernière ligne et son code de sortie.
6. **Juger.** Chaque capture face à sa référence : la sensation d'abord, puis l'écran et l'état, le principe enfreint, le geste qui corrige, la valeur en dernier. La gravité est blocking, misleading, inconsistent ou polish (`data/protocol.md`). Un conflit entre principes est soumis à la personne comme exception. Preuve : le tableau du rapport.
7. **Réécrire, avec la personne.** Une valeur, un nouveau palier, une exception ou un état qui mérite une capture n'entre dans `system.md` ou `checks.yaml` qu'après que la personne en a accepté la formulation. Preuve : les lignes ajoutées.
8. **Suite.** `"$STRATA_PYTHON" "$STRATA_KIT/kb" skills next design.system` : strata.order quand les constats deviennent du travail, design.brief quand l'écran demande une direction et non une correction, strata.review, ou rien.

## Rationalisations

| Pensée | Réponse |
|---|---|
| « Le diff est petit ; je vois ce que ça donne. » | Un diff montre des valeurs, pas la hiérarchie ni le bruit. Rendez l'état et regardez. |
| « Ce serait mieux en plus audacieux. » | La question n'est pas le mieux, mais la justesse. Une nouvelle direction appartient à la personne, dans un brief. |
| « 13px, c'est assez près de l'échelle. » | Une valeur hors échelle, c'est ainsi qu'un système dérive. Prenez le palier, ou proposez-en un nouveau. |
| « Les états de l'agent se lisent à la couleur. » | La couleur seule échoue en thème clair, en contraste accru et pour bien des yeux. Icône, couleur et mots ensemble. |
| « Pas de référence, je juge l'écran sur ses mérites. » | Alors dites qu'il n'y a pas de référence et ne jugez que selon des principes et des gestes nommés. |
| « Le produit n'a pas de valeurs écrites ; j'en prends de raisonnables. » | Les valeurs sont celles de la personne. Rédigez, signalez que c'est le vôtre, et demandez. |

## Signaux d'alerte

- Un constat sans capture ni ligne de script derrière lui.
- Un rapport qui propose une palette, une police ou un concept de mise en page.
- Une vérification écrite à partir du code alors que l'application pouvait être rendue.
- Une couleur brute ou une taille hors échelle dans un changement censé suivre le système.
- Des valeurs ou des exceptions dans `system.md` que la personne n'a jamais vues.

## Vérification

- Le rapport (ou la note avant construction) nomme les écrans et les états, et chaque ligne a sa preuve.
- `scripts/lint_tokens.py` a été lancé ; sa ligne de résumé et son code de sortie sont cités.
- Ce qui n'a pas été capturé est listé.
- Tout ce qui est écrit dans `system.md` ou `checks.yaml` a d'abord été accepté par la personne.
