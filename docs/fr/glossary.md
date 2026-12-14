---
title: Glossaire
status: ready   # draft | ready — seules les pages ready sont publiées
translated_from: 42ebb5684d8e
---

# Glossaire

## Résumé

La page à consulter quand vous rencontrez un mot inconnu en lisant la documentation. Chaque terme est défini en une ligne, par ordre alphabétique ; quand une ligne ne suffit pas, la page de droite l'explique en détail.

## Tableau

| Terme | Sens | En détail |
|---|---|---|
| Adaptateur | Un fichier généré à partir du cœur pour une application précise : le plugin Claude Code, le bundle Codex, `AGENTS.md` et `CLAUDE.md` | [Vue d'ensemble](concepts/overview.md) |
| Assistant | L'outil qui diagnostique un projet, propose des cartes et, une fois la proposition approuvée, crée les fichiers de consignes (`tools/wizard.py`) | [Créer les consignes de votre premier projet](getting-started/02-first-project.md) |
| Base de référence | La liste des problèmes qui existaient déjà au moment de l'adoption. Les problèmes qu'elle contient ne reçoivent pas de niveau ; seuls les nouveaux comptent | [Contrôles et niveaux](concepts/grades-and-checks.md) |
| Carte conditionnelle | Une carte activée en must sans poser de question lorsqu'un fait sur le projet est vrai, par exemple l'utilisation du vault | [Cartes et règles de base](concepts/cards-and-constitution.md) |
| Carte de recommandation | Un fichier qui énonce une règle sous forme d'affirmation, de force, de conditions d'application, de preuves, de contre-exemples et de vérification | [Cartes et règles de base](concepts/cards-and-constitution.md) |
| Carte optionnelle (opt-in) | Une carte dont l'assistant propose l'adoption ; une fois adoptée, elle devient must dans ce projet | [Cartes et règles de base](concepts/cards-and-constitution.md) |
| Compactage du contexte (compaction) | Le raccourcissement d'une longue conversation par l'application. Juste avant, un hook enregistre l'avancement dans un fichier | [Passation et reprise](guides/handoff-and-resume.md) |
| Convergence | Le moment où la spécification visée et la spécification de la forme réalisée deviennent identiques. C'est le sens de « terminé » dans strata-kit | [Spécifications et convergence](concepts/specs-and-convergence.md) |
| Couche | Un étage du code, découpé selon le rôle qu'il joue. Le sens dans lequel une couche peut en référencer une autre est fixé, et les vérificateurs le font respecter | [Couches et noms](concepts/layers-and-naming.md) |
| `covers` | Le champ où une spécification de la forme réalisée énumère les surfaces de code (chemins, symboles, endpoints, tables) dont elle est la source de vérité. Une surface n'a qu'un propriétaire | [Spécifications et convergence](concepts/specs-and-convergence.md) |
| Critère d'acceptation | Une condition qui doit être vraie quand le travail est terminé. La spécification visée les énumère, chacun avec sa preuve | [Écrire la spécification d'une fonctionnalité](guides/write-a-spec.md) |
| Cœur | La méthodologie elle-même, indépendante de tout outil : règles de base, cartes de recommandation, rôles, règles de couches et de nommage, skills et documents. Les adaptateurs en sont générés | [Vue d'ensemble](concepts/overview.md) |
| Dérogation | Une trace qui laisse passer pour un temps un échec de niveau default, avec une raison et une date limite. Elle perd son effet une fois la date passée | [Contrôles et niveaux](concepts/grades-and-checks.md) |
| detached | Le placement qui garde le Tier P dans le vault et ne commite rien dans le dépôt de code | [Utiliser le kit seul dans un dépôt d'équipe](guides/use-in-a-team-repo-alone.md) |
| `doc_change: none` | La déclaration d'une session qui a modifié le code sans changer la forme, et qui n'a donc pas mis à jour le document. Une raison est obligatoire | [Spécifications et convergence](concepts/specs-and-convergence.md) |
| Dossier de planification | Un dossier qui répartit une source de planification externe entre le texte d'origine, les éléments probants (liste de faits, table de correspondance) et les documents mis au propre | [Écrire la spécification d'une fonctionnalité](guides/write-a-spec.md) |
| embedded | Le placement par défaut, qui garde le Tier P dans le dossier `.strata/` du dépôt de code | [Où vivent les traces](concepts/where-records-live.md) |
| En-tête | Les quelques lignes affichées au démarrage d'une session : le projet, les cartes must, la prochaine action et la dernière passation | [Votre première session](getting-started/03-first-session.md) |
| Enregistrement de décision | Un fichier qui contient une décision d'architecture. Il ne s'écrit qu'avec la commande des enregistrements de décision ; pour le changer, on le remplace par une nouvelle décision ou on le retire | [Consigner une décision](guides/record-a-decision.md) |
| Famille de règles | Un groupe de règles qui reçoivent ensemble un niveau : `layers`, `naming`, `rules`, `coverage`, `links`, `stages`, `boundaries` | [Contrôles et niveaux](concepts/grades-and-checks.md) |
| Fichier actif | Un fichier propre à chaque machine qui tient l'état de la session en cours (`.strata/local/active/`). La prochaine action de l'en-tête en provient | [Passation et reprise](guides/handoff-and-resume.md) |
| frontmatter | Le bloc YAML en haut d'un document, qui indique sa sorte et son état. À ne pas confondre avec l'en-tête affiché à l'ouverture d'une session | [Format des documents](reference/document-format.md) |
| Harnais | Une application qui fait tourner des agents, comme Claude Code ou Codex | [Utiliser le kit dans d'autres applications](guides/other-harnesses.md) |
| Hook | Une commande qu'une application exécute d'elle-même à des moments fixés, comme le démarrage de la session, juste avant le compactage du contexte ou la modification d'un fichier | [Passation et reprise](guides/handoff-and-resume.md) |
| Jugement d'écart | Les quatre jugements parmi lesquels une personne choisit quand la planification et le code diffèrent : cohérent, document obsolète, lacune de planification, défaut d'implémentation | [Juger un écart entre planification et implémentation](guides/judge-a-divergence.md) |
| Layer map | Le fichier qui attribue une couche à chaque chemin du projet (`.strata/layer-map.yaml`). Les hooks et les vérificateurs déterminent la couche à partir de cette carte et du chemin, pas à partir des marqueurs | [Couches et noms](concepts/layers-and-naming.md) |
| ledger | Un fichier d'avancement auquel plusieurs sessions ajoutent tour à tour leurs entrées. À sa clôture, il désigne la session suivante | [Passation et reprise](guides/handoff-and-resume.md) |
| Manifeste de placement | Le fichier du Tier P, `profile.yaml`, qui indique l'id du projet, le placement et le niveau de chaque famille de règles | [Où vivent les traces](concepts/where-records-live.md) |
| Marqueur | Un commentaire qui indique la couche ou le domaine d'un fichier (`@strata:layer L2`). Pour l'instant, il sert aux personnes, pour la lecture et la recherche | [Couches et noms](concepts/layers-and-naming.md) |
| MCP | La manière standard dont une application appelle des outils extérieurs. Le moteur de base de connaissances offre les mêmes fonctions sous forme de serveur MCP | [Utiliser le kit dans d'autres applications](guides/other-harnesses.md) |
| Moteur de base de connaissances | L'outil en ligne de commande `kb`, qui lit et écrit le vault, et un serveur MCP aux mêmes fonctions. Il contient la recherche, les portes et les commandes des enregistrements de décision | [Vue d'ensemble](concepts/overview.md) |
| must · should · may | La force d'une carte. must ne se négocie pas, should peut être désactivé avec une raison, may est un conseil | [Cartes et règles de base](concepts/cards-and-constitution.md) |
| Niveau | La force avec laquelle le résultat d'un contrôle arrête le travail : advisory (signale seulement), default (bloque sauf dérogation), block (bloque toujours) | [Contrôles et niveaux](concepts/grades-and-checks.md) |
| no-go | L'état dans lequel une session ne peut pas être close comme terminée, parce que le niveau de la porte de couverture n'est pas résolu | [Spécifications et convergence](concepts/specs-and-convergence.md) |
| Note de décision | Une copie destinée aux personnes, générée à partir d'un enregistrement de décision dans le dossier `decisions/` du vault. Elle n'est jamais modifiée à la main | [Où vivent les traces](concepts/where-records-live.md) |
| Nœud | L'unité thématique de la table des matières que lisent les personnes. C'est la clé qui rassemble spécifications, décisions et comptes rendus de session sur un même écran | [Format des documents](reference/document-format.md) |
| Ordre | Un ordre de travail qui découpe une spécification approuvée en fichiers de tâche par couche et par worker | [Les skills et le déroulement du travail](concepts/skills-and-flow.md) |
| Passation | La trace laissée dans le vault à la clôture d'une session : travail terminé, travail en cours et ce qui le bloque, décisions, points d'attention | [Passation et reprise](guides/handoff-and-resume.md) |
| Placement | Le choix de garder le Tier P dans le dépôt de code (embedded) ou dans le vault (detached) | [Où vivent les traces](concepts/where-records-live.md) |
| Porte de couverture | Le contrôle qui, à la clôture d'une session, rapproche le code modifié des spécifications qui le possèdent et compte les changements qui n'ont ni spécification propriétaire ni déclaration `doc_change` | [Spécifications et convergence](concepts/specs-and-convergence.md) |
| Profil | Un ensemble propre à une stack : sélection de cartes, layer map, modèles de vérificateurs et conventions. Un profil est active ou draft | [Liste des profils](reference/profiles.md) |
| Re-vérification (recheck) | L'état d'une planification notée comme implémentée dont le code a changé depuis : il faut à nouveau confronter le plan et le code | [Juger un écart entre planification et implémentation](guides/judge-a-divergence.md) |
| Règles de base | Les huit cartes must que suit tout projet (la constitution). L'assistant ne les désactive jamais | [Cartes et règles de base](concepts/cards-and-constitution.md) |
| Réservation (claim) | Le fait d'écrire dans le fichier d'un ordre, avant de le commencer, que « cette session sur cette machine s'en occupe maintenant », pour que d'autres sessions ne fassent pas le même travail en double | [Visite : tâches et construction](tour/common/07-task-and-build.md) |
| Revue d'implémentation | La section à la fin d'un document de planification et son bloc `implementation`. Elle indique point par point comment la planification a été implémentée dans le code | [Spécifications et convergence](concepts/specs-and-convergence.md) |
| Rôle | Une unité de répartition du travail. Il y en a six : builder, worker, reviewer, supporter, operator, librarian | [Les skills et le déroulement du travail](concepts/skills-and-flow.md) |
| Scénario de pression | Un test associé à chaque skill. Sans la skill, l'agent saute des étapes ; avec elle, le test vérifie que la procédure est suivie | [Les skills et le déroulement du travail](concepts/skills-and-flow.md) |
| Skill | Une procédure que suit l'agent. Chaque étape a une preuve à laisser, et la skill ne se termine que lorsque ses points de vérification sont vrais | [Les skills et le déroulement du travail](concepts/skills-and-flow.md) |
| Skill d'entrée | `using-strata`, la skill par laquelle commence chaque session. Elle affiche l'en-tête et envoie le travail à la skill qui en a la charge | [Les skills et le déroulement du travail](concepts/skills-and-flow.md) |
| Spécification de la forme réalisée | Un document de connaissance qui décrit ce que fait réellement le code aujourd'hui (as-built). Il est corrigé sur place chaque fois que le code change | [Spécifications et convergence](concepts/specs-and-convergence.md) |
| Spécification visée | Les objectifs, le périmètre, les critères d'acceptation assortis de leurs preuves, les contraintes et la liste des différences de ce que vous voulez construire | [Spécifications et convergence](concepts/specs-and-convergence.md) |
| Tier L · P · V | Les trois emplacements où vivent les fichiers. L est l'état volatil propre à chaque machine, P les consignes du projet, V l'historique et les productions dans le vault | [Où vivent les traces](concepts/where-records-live.md) |
| vault | Un dossier Markdown ordinaire où s'accumulent comptes rendus de session, tâches, documents de connaissance et mesures. Le moteur le trouve par `STRATA_VAULT` | [Où vivent les traces](concepts/where-records-live.md) |
| Vue générée | Un document produit à partir de ses sources, comme un index, une note de décision, une page de nœud ou l'index de recherche. Il n'est jamais modifié à la main | [Où vivent les traces](concepts/where-records-live.md) |
