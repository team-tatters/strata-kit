---
title: Les skills et le déroulement du travail
status: ready   # draft | ready — seules les pages ready sont publiées
translated_from: f97f0594d2ca
---

# Les skills et le déroulement du travail

> Cette page s'adresse à ceux qui veulent savoir ce qui se passe, et dans quel ordre, quand on confie un travail à un agent. Après l'avoir lue, vous saurez expliquer ce qu'est une skill et pourquoi elle exige une preuve à chaque étape, quels documents chaque étape du travail laisse derrière elle, et ce dont se charge chacun des six rôles.

## Résumé

Une skill est une **procédure que l'agent suit**. Ce n'est pas un document de référence que l'on parcourt : chaque étape numérotée précise la preuve à laisser, et la skill ne se termine que lorsque tous les points de vérification sont vrais. Le kit compte 16 skills de base, plus des packs optionnels (idéation, design) que seuls ceux qui le souhaitent activent.

Le travail va de la planification à la spécification, à l'ordre, à l'implémentation, à la vérification, à la revue, au déploiement et à l'exploitation, et chaque étape a des documents définis qu'elle laisse derrière elle. Six rôles se partagent le travail. Le kit n'impose toutefois pas cet ordre. Quand une skill se termine, elle se contente de proposer ce qui peut suivre, et c'est la personne qui choisit. Faire mûrir une idée et revenir sur le travail passé ne sont pas des étapes de ce déroulement : la personne y fait appel quand elle juge que c'est nécessaire.

## Pourquoi c'est nécessaire

Par défaut, un agent prend des raccourcis. Des jugements comme « c'est un petit changement, sautons la spécification » ou « les tests vont sûrement passer » semblent raisonnables au milieu d'une conversation, mais ensuite plus personne ne peut dire sur quelle base le travail a été déclaré terminé. Écrire les règles en prose ne suffit pas à empêcher cette habitude.

Les skills placent des points de contrôle exactement là où ces raccourcis apparaissent. Chaque étape a une preuve définie à laisser (un fichier, la sortie d'une commande, l'id d'une trace), et à côté figurent les excuses qu'un agent invoque volontiers quand il veut sauter l'étape, chacune avec sa réfutation. Ainsi, « terminé » renvoie toujours au même critère.

## Comment ça fonctionne

### La forme d'une skill

Une skill tient dans un seul fichier, `skills/<nom>/SKILL.md`. La description en tête du fichier commence par « Use when » et n'indique que quand l'utiliser, car c'est d'après cette description que l'application choisit la skill. Le corps comprend six sections.

| Section | Contenu |
|---|---|
| Vue d'ensemble | Ce que produit cette skill |
| Quand l'utiliser | Les situations où l'utiliser, et celles où ne pas l'utiliser |
| Étapes | Des étapes numérotées, chacune avec la preuve à laisser |
| Rationalisations | Les excuses avancées pour sauter une étape, chacune avec sa réfutation |
| Signaux d'alerte | Les signes visibles que la skill est en train d'être contournée |
| Vérification | Ce qui doit être vrai avant d'annoncer la fin, et la preuve correspondante |

Chaque skill a des scénarios de pression dans `evals/`. Un scénario de pression est une situation qui pousse l'agent à prendre un raccourci, comme le manque de temps ou un utilisateur qui le presse. On y garde la trace qui montre que, sans la skill, l'agent saute des étapes et qu'avec la skill, il passe le scénario.

### La skill d'entrée et le routage

Toute session commence par `using-strata`. Cette skill fait deux choses seulement. Elle affiche un en-tête avec le projet, les cartes à respecter et la prochaine action, puis elle envoie le travail à la skill qui en est chargée. Le choix de la skill est fixé par la table de routage de `skills/registry.yaml`, et les profils comme les projets peuvent ajouter ou remplacer des routes. Vous n'avez donc pas à retenir les noms des skills : il suffit de dire ce que vous voulez faire, comme « passation » ou « c'est terminé ? ».

### Les étapes et ce qu'elles laissent

Le tableau ci-dessous montre, pour chaque étape du travail, ce qui reste sous forme de document et quelle skill et quel rôle prennent l'étape en charge. Lu de haut en bas, c'est le chemin que suit un travail, de la planification jusqu'à l'exploitation.

| Étape | Ce qui reste | Skill | Rôle |
|---|---|---|---|
| Planification | Un dossier de planification : le texte source, les éléments de preuve (liste de faits, table de correspondance), les documents mis au propre | `strata.planning` | builder |
| Spécification | La spécification visée : objectifs, périmètre, critères d'acceptation assortis de preuves, contraintes, liste des différences | `strata.spec` | builder |
| Design | Un brief de design et son résultat | `design.brief` et autres (pack design) | builder |
| Ordre | Un ordre et un fichier de tâche par couche et par worker | `strata.order` | builder |
| Implémentation | Code, tests, preuves | `strata.build-task` | worker |
| Vérification | La preuve jointe à une annonce de fin | `strata.verify` | tout le monde |
| Revue | La réponse du relecteur et ce qui a été fait en conséquence | `strata.review` | reviewer |
| Déploiement | Une note avant déploiement qui consigne les faits, les hypothèses et le retour arrière | Pas de skill — une carte et le rôle operator | operator |
| Exploitation | Des indicateurs ; pour chaque indicateur qui se dégrade, une note de signal et la destination choisie par une personne | `strata.signal` | librarian, builder |

Deux choses ne sont pas des étapes du déroulement. `ideation.shape` (pack idéation), qui fait mûrir une idée, laisse une note d'idée, et `strata.retro`, qui revient sur le travail passé, laisse la note d'apprentissage de la personne. Le kit n'exige ni l'une ni l'autre comme étape de l'ordre : on les utilise quand la personne le demande et le juge utile. Ce n'est pas qu'elles comptent moins. Faire mûrir une réflexion et revenir sur ce qui a été fait appartiennent à la personne, et le kit ne décide donc pas du moment.

Certaines skills s'utilisent à n'importe quelle étape : `strata.decision` pour consigner les décisions, `strata.kb-update` pour mettre à jour les documents de connaissance après un changement de code, `strata.handoff` pour clore une session, `strata.distill` pour faire passer dans la connaissance personnelle un jugement valable aussi dans d'autres projets, `strata.translate` pour produire les versions d'un document dans d'autres langues, et `strata.init-wizard` pour créer les consignes d'un projet. Avec `strata.security`, qui traite la note de sécurité, cela fait 16 skills de base.

Le déploiement n'a pas de skill de base parce que les procédures de déploiement diffèrent trop d'un projet à l'autre. À la place, la règle de base « ne déployer que pour vérifier ce qui ne se reproduit que dans cet environnement » et le rôle operator fixent les limites à respecter.

### Les six rôles

Un rôle regroupe ce qu'il peut faire et ce qu'il ne fait pas. La colonne « ce qu'il ne fait pas », en particulier, est la limite qui empêche les rôles d'empiéter sur le travail les uns des autres.

| Rôle | Ce qu'il fait | Ce qu'il ne fait pas |
|---|---|---|
| builder | Dialogue avec la personne, découpe le travail et le confie, et indique ce qui est terminé et ce qui attend la personne | Ne clôt pas une session sans passation |
| worker | Reçoit une spécification complète, implémente une tâche dans une seule couche et rend compte avec preuves | N'écrit pas de code sans spécification et ne sort pas de la couche qui lui est confiée |
| reviewer | Reçoit une demande de revue dans un contexte neuf et examine d'abord la conformité à la spécification, ensuite la qualité du code | Ne modifie pas le code qu'il relit |
| supporter | Cherche dans la base de connaissances et les règles, répond en citant ses sources et laisse sous forme de proposition ce qui devrait changer | Ne modifie pas directement le code ni les spécifications |
| operator | Ne déploie et ne modifie un environnement qu'après un rapport préalable, et mesure en conditions réelles les parcours utilisateur touchés par le changement | Ne déploie pas sans rapport préalable |
| librarian | Une fois par jour, aligne les documents sur les mesures et les changements fusionnés, collecte les indicateurs et consigne ceux qui se dégradent dans des notes de signal | Ne choisit pas la destination d'un signal et ne modifie ni le code, ni les tests, ni la configuration |

Le plugin Claude Code enregistre ces six rôles comme agents de rôle. Quand une personne travaille seule dans une session, le builder fait l'essentiel du travail ; quand le travail grossit, on répartit les rôles.

### L'ordre est une proposition

Ce qui peut suivre chaque skill est listé comme candidats dans `skills/next.yaml`, et `kb skills next <skill>` les affiche. La liste se termine toujours par « ne rien faire ». Un projet peut décider, domaine par domaine, si le kit tranche directement ou se contente de proposer, mais cela ne change que l'ordre et la formulation des propositions, pas ce qui est permis.

## Exemple

Que l'ordre ne soit qu'une proposition se voit dans la sortie réelle. Si vous demandez ce qui peut suivre une fois la spécification écrite, vous obtenez ceci (la commande affiche aujourd'hui son texte en coréen). Les crochets indiquent le domaine auquel appartient le candidat et si le projet laisse le kit trancher dans ce domaine (decides) ou seulement proposer (proposes) ; un domaine non réglé vaut decides.

```text
$ "$STRATA_PYTHON" "$STRATA_KIT/kb" skills next strata.spec
strata.spec 다음 후보 (고르는 것은 사용자, 안건마다 자리를 바꿔 고를 수 있다)
  1. strata.order — 명세가 승인됐다 — 오더와 태스크로 나눈다 [planning: decides]
  2. design.brief — 명세에 화면이 있거나 출시에 문서·이미지·포스트가 필요하다 — 디자인을 브리프에서 시작한다(design 팩) [planning: decides]
  3. strata.review — 만들기 전에 기준을 독립적으로 확인한다
  4. strata.decision — 명세를 쓰다가 앞으로의 일을 묶는 제약이 정해졌다 [architecture: decides]
  5. 아무것도 안 함 — 지금은 여기서 멈춘다
```

En français, les candidats se lisent ainsi : 1. `strata.order` — la spécification est approuvée, la découper en un ordre et des tâches ; 2. `design.brief` — la spécification comporte des écrans, ou sa sortie demande un document, une image ou un post, donc commencer le design par un brief (pack design) ; 3. `strata.review` — vérifier les critères de façon indépendante avant de construire ; 4. `strata.decision` — l'écriture de la spécification a fixé une contrainte qui lie le travail à venir ; 5. ne rien faire — s'arrêter ici pour l'instant.

Si la personne choisit 3, le travail passe en revue ; si elle choisit 5, il s'arrête là. Le choix est consigné dans le fichier de progression et dans la section sur le cheminement du jugement de la passation.

Les commandes du kit de cette page s'écrivent `"$STRATA_PYTHON" "$STRATA_KIT/…"`. Une session Claude Code avec le plugin définit les deux ; hors session, `sh <plugin>/hooks/run.sh where` les affiche ([Installation](../getting-started/01-install.md)).

## Idées reçues

- **« Une skill est un document que l'agent consulte. »** Une skill est une procédure à suivre. Les points de contrôle et les preuves sont dans le corps : agir d'après la seule description, c'est ne pas suivre la skill.
- **« Tout travail doit passer par toutes les étapes, de la planification à l'exploitation. »** Les étapes ne sont qu'une carte. Corriger un fichier peut se faire sans spécification ni ordre. En revanche, consigner les décisions et confirmer avant de changer un état ne sont jamais omis, quel que soit le travail.
- **« Pour utiliser les six rôles, il faut six agents. »** Un rôle est un ensemble de ce qu'il peut et ne peut pas faire. Une même session peut endosser plusieurs rôles tour à tour.
- **« Avec les skills, il est garanti que l'agent ne saute jamais d'étape. »** Les scénarios de pression vérifient seulement que la procédure est suivie ; il n'existe pas encore de mesure montrant que c'est plus productif que d'autres façons de travailler.

## Documents liés

Cette page développe le troisième principe de [Vue d'ensemble](overview.md). Le critère selon lequel une skill déclare un travail terminé se poursuit dans la page suivante.

- [Spécifications et convergence](specs-and-convergence.md) — l'étape de spécification et ce que veut dire « terminé »
- [Votre première session](../getting-started/03-first-session.md) — voir par vous-même la skill d'entrée et l'en-tête
- [Liste des skills](../reference/skills.md) — quand utiliser chaque skill
- Source de l'ensemble des étapes : [Déroulement du travail](../../../core/docs/en/methodology/work-flow.md) (en anglais)
