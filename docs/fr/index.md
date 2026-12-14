---
title: Documentation de strata-kit
status: ready   # draft | ready — seules les pages ready sont publiées
translated_from: e7689c534171
---

# Documentation de strata-kit

Les agents produisent en un instant des idées, du code et des documents. Mais comprendre ce qui a été fait et pourquoi, et en répondre jusqu'au bout, reste l'affaire des personnes. **strata-kit** est un kit méthodologique qui relie par une structure et des traces tout le processus de réflexion et de fabrication mené avec des agents, pour que la maîtrise du résultat reste entre les mains des personnes.

Faites tourner la même tâche avec le même modèle, et la différence apparaît en chiffres.

- **Violations de structure : de 8–14 à 0–2** : la précision reste la même, et quel que soit le modèle (Haiku, Sonnet ou Opus), le code se répartit dans les couches et les dossiers de la convention.
- **Les 14 sessions commencent toutes par un plan** : avant de toucher au code, on s'accorde d'abord dans un fichier de plan sur ce qui va où.
- **83–88 % du travail inachevé retrouvé** : une nouvelle session qui a lu la passation retrouve d'elle-même le travail restant (24–30 % sans passation).
- **Une exécution qui continue même en changeant de compte ou d'agent** : quand un compte atteint sa limite, [Quilt](https://quilt.tatters.io) bascule vers un autre compte d'abonnement ou un autre agent, et la nouvelle session reprend à partir de la passation du kit et de l'état git.
- **Effets de bord vérifiés dès la planification** : à partir des spécifications, des décisions et de la carte du code accumulées, le kit montre avant l'implémentation ce qu'une nouvelle planification touche et avec quelles décisions elle entre en conflit.
- **Éprouvé sur 5 domaines** : le produit [Quilt](https://quilt.tatters.io), qui couvre Go, Rust, le web, iOS et Android, a été construit dès le départ avec cette méthode, en accumulant plus de 190 décisions et environ 70 comptes rendus de session.

Ce kit s'adresse à ceux qui ne veulent pas s'arrêter à recevoir des réponses d'un agent mais affûter leur propre jugement, et à ceux qui doivent gérer et expliquer des résultats transmis à d'autres sessions et à des collègues. Au-delà du développement logiciel, il relie dans les mêmes traces du [vault](glossary.md) l'**idéation**, qui fait grandir une pensée, et la **rétrospective**, qui tire les leçons des jugements passés. Pour commencer tout de suite, choisissez sous [Par où commencer](#par-où-commencer) le chemin qui correspond à votre situation ; les mots inconnus sont définis dans le [glossaire](glossary.md).

## Un cycle porté par les traces, et les pièces qui le composent

![Un cycle : une personne travaille, chaque étape est consignée dans le vault, et la session suivante lit les mêmes traces pour poursuivre le travail. Le vault contient les documents à jour, le journal de travail et l'index.](images/strata-loop.svg)

Qu'une personne travaille seule ou avec un agent, toutes les étapes — planification, spécification, décision, implémentation, vérification — restent dans le [vault](glossary.md) (un dossier Markdown). La session suivante lit ces traces et poursuit le travail sur les mêmes bases. Dans le vault, les traces se répartissent en trois sortes selon leur nature.

- **Journal de travail** (comptes rendus de session, tâches) : une fois écrit, on ne le modifie plus, on ne fait qu'y ajouter.
- **Documents à jour** : chaque sujet garde un seul document que l'on réécrit sans cesse, et chaque modification cite comme source l'entrée du journal de travail qui la justifie.
- **Index** : il est généré automatiquement à partir du journal de travail et des documents à jour, et ne se modifie jamais à la main.

![L'assistant tire de la méthodologie les consignes du projet ; Claude Code et les autres applications sans hooks lisent ces consignes, et tous lisent et écrivent le même vault par le moteur de base de connaissances.](images/strata-kit-parts.svg)

La composition est simple. La méthodologie peut s'apprendre et s'appliquer sans agent, et l'assistant en tire les consignes propres à chaque projet. Claude Code, qui prend en charge les hooks, comme les autres applications qui n'en ont pas, lisent et écrivent le même vault par le moteur de base de connaissances.

## Voir dès la planification les effets de bord et la portée d'un changement

Les documents laissés par les agents ne s'arrêtent pas à des archives. Ils deviennent la base de connaissances (KB) de la planification suivante et font apparaître effets de bord et conflits avant qu'une seule ligne de code soit écrite.

Les documents du vault sont regroupés en **nœuds thématiques**. Quand vous lancez une nouvelle planification (`strata.planning`), les sources externes — plan Notion, compte rendu de réunion, ticket, note d'idée — sont découpées en faits, et chaque fait reçoit sa destination. Ensuite, `kb planning impact` produit à partir du nœud thématique de la planification un rapport d'impact (`audit/impact.md`). Ce rapport réunit cinq choses d'un coup d'œil.

- les spécifications de ce nœud
- le code dont ces spécifications ont la charge
- le code situé à un pas de distance et ses tests
- les décisions de ce nœud
- les autres planifications du même nœud

Si la nouvelle planification contredit une décision en vigueur ou recoupe une autre planification, cela apparaît immédiatement devant une personne, avant l'implémentation. C'est la personne qui décide s'il faut changer la spécification ou remplacer la décision existante.

## Quatre choses que les traces accumulées apportent à une équipe

Les traces regroupées en nœuds thématiques ne servent pas seulement à montrer la portée d'une planification. Plus documents et historique s'accumulent, plus ils deviennent une force directe sur quatre problèmes que rencontre une équipe.

- **La dette devient visible.** Pour chaque sujet, la page de nœud rassemble automatiquement sur une seule page la forme finale · les politiques · les décisions · les planifications · le journal de travail, ainsi que la **dette**. Comme la dette restante du sujet apparaît dès qu'on lance une planification, les devoirs remis à plus tard ne sont pas oubliés et entrent dans le plan.
- **L'intégration des nouveaux membres va plus vite.** Au lieu de fouiller de longs historiques de conversation, la nouvelle personne lit la page de nœud, les documents à jour et la dernière passation, et part des mêmes bases. Si le vault est fourni comme pièce KB de [Quilt](https://quilt.tatters.io), l'agent du nouveau membre trouve et lit les mêmes documents, comme les sessions des autres pièces. Sur 12 points de passation d'un projet réel, une nouvelle session qui avait lu la passation a retrouvé 83–88 % du travail inachevé ; sans ce seul document, c'était 24–30 %.
- **Les évaluations intermédiaires accélèrent l'amélioration du produit.** Comme planification d'origine · spécifications · décisions · implémentation sont reliées, un bilan en cours de route montre aussitôt où la planification et l'implémentation ont divergé, et pourquoi telle décision a été prise. Après la rétrospective et le [jugement d'un écart](guides/judge-a-divergence.md), on choisit la prochaine amélioration sur des preuves plutôt qu'à l'intuition.
- **Quand un problème survient, on en trouve vite la cause.** Le code modifié remonte jusqu'aux spécifications, aux décisions et au journal de travail qui en ont la charge. Comme les traces disent quand et par quelle décision quoi a changé, on resserre la cause à partir des traces plutôt que par supposition.

## Garder la maîtrise même en travaillant avec des agents

Les agents finissent vite le travail, mais laissent facilement des résultats dont on peine, au retour, à comprendre ce qui a changé et pourquoi. strata-kit garde entre les mains des personnes la taille et le contexte du travail grâce à six règles.

- **La réflexion et l'apprentissage restent aux personnes.** Dans l'**idéation**, qui fait grandir une pensée encore informe, l'agent ne donne pas la réponse à votre place : il apporte des questions et une démarche, et chaque idée laisse une note. Dans la **rétrospective** non plus, il ne conclut pas à votre place : il retrouve dans les traces les raisons de l'époque, les alternatives écartées, les connaissances de fond et une meilleure voie possible. C'est la personne qui décide quoi apprendre et le garde dans une note d'apprentissage.
- **Le plan s'écrit avant le code.** Avant d'intervenir, la session écrit dans un fichier ce qui va où. La personne ne lit pas tout le code, mais ces quelques lignes, et corrige la direction.
- **La taille du travail est visible.** La session indique, avec ses raisons, si le travail est petit, moyen, grand, ou s'il faut d'abord une conception. Les grands travaux et ceux qui demandent une conception remontent là où une personne décide.
- **On peut suivre et comparer ce qui a changé.** Pour changer une décision, il faut marquer l'ancienne comme remplacée et consigner la nouvelle : une décision ne se renverse donc pas en silence au fil d'une conversation. Une spécification désigne le code qu'elle décrit : si le code change sans que la spécification suive, un contrôle signale l'écart, et les preuves de vérification restent elles aussi dans des fichiers.
- **Les jugements remontent sous forme de propositions.** Quand planification et code divergent, c'est la personne qui choisit lequel des deux a tort et ce qu'on fait ensuite. L'agent rassemble les preuves et présente les options.
- **La session suivante reprend au même endroit.** Une nouvelle session ne se souvient pas de la conversation précédente, mais au démarrage elle lit dans le vault les décisions du projet, la dernière passation et la prochaine action. Si l'agent change ou si une personne fait le travail elle-même, on poursuit avec les mêmes documents.

## L'effet et le coût en chiffres

Voici les résultats d'une même tâche (16 sessions), en cinq versions de langage, exécutée avec le même modèle.

| | Sans le kit | Avec le kit |
|---|---|---|
| Tests cachés réussis (sur 108) | 102–108 | 104–108 |
| Forme du code | concentré dans 4–17 fichiers | 65–95 fichiers répartis en couches et en dossiers |
| Coût d'une exécution | 3,5–4,2 $ | 5,5–8,8 $ |

Changer de modèle donne la même forme. Voici les résultats d'une même tâche Kotlin avec trois modèles.

| Modèle | Violations de structure (sans → avec le kit) | Tests cachés (avec le kit) | Multiplicateur de coût |
|---|---|---|---|
| Haiku | 10–13 → 0–2 | 104–106 | environ 1,8 fois |
| Sonnet | 8–9 → 0–2 | 105–108 | environ 2 fois |
| Opus | 12–14 → 0–2 | 107–108 | 1,1 à 1,7 fois |

La plus grande partie du coût supplémentaire sert à répartir le code en couches et en dossiers. La part des procédures de traçage — lignes de plan, résumés de reprise, skill de démarrage — fait en tout environ 1 $ par exécution. Ce que coûte le kit est surtout le prix de la structure elle-même, et cette structure devient la carte avec laquelle la personne suivante et la session suivante lisent le code.

Le kit convient le mieux au code que reprennent plusieurs sessions et plusieurs personnes, aux décisions dont il faudra plus tard expliquer les raisons, et aux produits où une structure qui se défait coûte cher. Il convient aussi à qui veut faire grandir non seulement le résultat mais son propre jugement : sans traces à revoir, pas de rétrospective.

## La même forme pour chaque stack : profils et conventions

Si les procédures laissent des traces, c'est la convention qui donne sa forme au code. Dans les mesures où l'on retirait le kit pièce par pièce, c'est le texte de la convention qui a déterminé la disposition du résultat. Avec lui, chaque exécution produit les mêmes couches ; sans lui, chaque exécution diffère.

Une seule phrase peut changer le résultat. Avant d'ajouter à la convention NestJS « les composants s'obtiennent du conteneur », les six exécutions avaient toutes 0 composant injectable ; après l'ajout, il y en avait 41, 46 et 52. Aujourd'hui, le profil NestJS inclut un contrôle de structure qui fait respecter cette règle : les six exécutions ont toutes produit 47 à 52 composants et se sont terminées avec 0 violation au contrôle.

Un **profil** est un ensemble qui réunit le texte de convention d'une stack et les contrôles qui le font respecter. Le même genre de code se trouve toujours au même endroit sous le même nom : même quand la session change, on sait tout de suite où regarder.

| Profil | Sans le kit | Avec le profil |
|---|---|---|
| Kotlin · Spring | pas de couches, 8–9 violations de structure | les couches de la convention, 0–2 violations de structure |
| NestJS | un seul dossier, pas de suffixe de rôle | dossiers et suffixes par rôle, 47–52 composants injectables |
| Service Go | à plat dans un seul paquet racine | paquets par couche |
| Service Go (projet qui a déjà une structure) | 8,3 violations de structure en moyenne | 0 violation de structure (les six fois) |
| Rust | `src` à plat | modules par couche |

La liste complète des profils se trouve dans [Profils](reference/profiles.md).

Les conventions s'écrivent selon quatre principes.

- **Elles s'écrivent avec des contenants présents dans tout projet.** La place d'une couche est exprimée par le chemin de paquet, le chemin de module, le dossier et le suffixe de fichier : elle s'applique telle quelle dès la première session, même dans un projet vide.
- **Les contenants forts viennent par-dessus.** S'il existe des modules de build ou le conteneur d'un framework, le compilateur et le conteneur font respecter le sens des dépendances.
- **Un seul propriétaire.** L'état stocké, les valeurs d'un écran et l'état d'une tâche donnée n'ont chacun qu'un seul propriétaire. Les éléments d'une même couche ne se référencent pas latéralement ; ce qui est partagé descend dans la couche inférieure.
- **Le code existant se traite de façon ciblée.** Suivre ou non la disposition existante se décide selon ce que le code contient déjà, et ce jugement est consigné dans un fichier pour que la session suivante n'ait pas à le refaire.

Les règles qui découpent les couches selon leur rôle et qui fixent les noms, l'ordre qui va de la planification à la spécification puis à l'implémentation, l'habitude de consigner les décisions dans des fichiers : tout cela s'applique tel quel quand une personne travaille elle-même.

## Les cinq éléments qui composent le kit

Le cœur de strata-kit se compose de cinq éléments aux règles de conduite claires.

- **Cartes de recommandation** : des documents qui écrivent une règle de travail avec son affirmation, ses preuves, ses conditions d'application et ses contre-exemples. Elles se répartissent entre ce qui doit toujours être suivi (`must`) et ce qui peut être désactivé en consignant la raison (`should`).
- **Skills** : les procédures que suit l'agent. Chacune indique quand l'utiliser, quelle preuve elle doit laisser pour se terminer, ainsi que les excuses qui viennent facilement quand on veut sauter une étape, avec la réponse à chacune.
- **Rôles** : les places qui se partagent le travail. Pour chacun sont fixés ce qu'il peut faire et ce qu'il ne fait pas.
- **Hooks** : à l'ouverture d'une session, ils affichent en en-tête le projet, les cartes à respecter et la prochaine action ; avant que le contexte soit compacté, ils enregistrent l'avancement dans un fichier.
- **Moteur de base de connaissances** : un outil en ligne de commande et un serveur MCP qui lisent et écrivent le vault.

Les consignes sont écrites dans `AGENTS.md` et les procédures dans `SKILL.md` : au-delà de Claude Code, d'autres applications comme Codex ou Gemini CLI, et les agents que vous exécutez directement par API, lisent les mêmes règles. Le kit vérifie aussi, pour chaque application, que les consignes atteignent réellement la session. Dans Gemini CLI, cette vérification a permis de corriger la transmission de l'en-tête, qui atteint désormais les 16 sessions.

## Adapter le kit au projet

Chaque projet a besoin de règles et d'une rigueur différentes. Le kit réserve des endroits pour en décider.

- **Assistant** : il diagnostique le projet et propose un profil et des cartes ; après approbation d'une personne, il crée les fichiers de consignes de ce projet. Quand les cartes changent, il régénère les consignes pour les garder à jour.
- **Niveaux de contrôle** : ils fixent la rigueur avec laquelle la qualité est tenue. On commence par de simples avertissements, puis on monte d'un cran à la fois en examinant les chiffres.
- **Carte des couches** : la disposition du code existant reste telle quelle, et seules les règles viennent par-dessus.
- **Exceptions motivées** : en consignant une raison, on peut désactiver une carte `should`, et cette raison est transmise telle quelle à la session suivante et à la personne suivante.

Les détails se trouvent dans [Personnalisation et gestion de configuration](concepts/customization.md) et [Contrôles et niveaux](concepts/grades-and-checks.md).

## Plus puissant avec Quilt

[Quilt](https://quilt.tatters.io) est un environnement de travail où une personne réunit plusieurs sessions d'agent sous un même hub pour les diriger ; il a été développé dès le départ avec strata-kit. Le hub et l'outil en ligne de commande sont écrits en Go, le socle de l'application de bureau en Rust, l'interface en frontend web, et le mobile pour iOS et Android ; les cinq domaines ont été menés avec la même méthode. En accumulant avec des agents plus de 190 décisions et environ 70 comptes rendus de session, une seule personne montre en conditions réelles qu'on peut mener jusqu'au bout un produit qui s'étend sur plusieurs langages et plateformes.

La structure et les traces accumulées par strata-kit prennent encore plus de force quand plusieurs agents travaillent ensemble sur Quilt. La plus grande différence, c'est que **le travail ne s'arrête pas**. Comme le kit laisse une passation à chaque session, même quand un compte atteint sa limite d'usage ou qu'un jeton expire, Quilt bascule vers un autre compte d'abonnement ou un autre agent et poursuit l'exécution du même travail. La session qui prend le relais lit cette passation et l'état git, et reprend au même endroit.

- **Poursuivre l'exécution en changeant de compte et d'agent** : le hub gère un pool de comptes d'abonnement et suit la limite de chaque compte séparément. Quand un compte approche de sa limite ou s'arrête, il propose une reprise ; si une personne l'approuve, ou en l'absence de réponse, HighFive décide et transmet le travail, dans l'ordre, à un autre compte d'abonnement encore disponible, puis à un autre agent de la même pièce (Codex · sLLM). La passation et l'état git accompagnent le transfert, et un historique de la bascule est conservé. Même si un compte s'arrête, le travail et les flux des autres comptes et agents continuent de tourner. À la publication d'un flux, l'écran d'approbation montre à l'avance le pool de comptes et l'ordre des agents qui prendront le relais.
- **Un accès au compte par agent** : chaque agent d'une pièce choisit son propre accès à un compte. On peut choisir entre son propre compte (connexion dans la pièce), un fichier de jeton (un fichier de ce Mac lu au démarrage de la session et transmis en variable d'environnement, `claude setup-token`) et un provider (un nom de provider du hub, ou le sLLM d'une pièce serveur de modèles locaux comme LM Studio) : dans une même pièce, Claude peut travailler avec un jeton d'abonnement et Codex avec un sLLM local. Le principe est de tout régler dans le cadre de l'abonnement, et quand une session tourne sur l'abonnement, les variables de facturation de l'API payante sont retirées de son environnement. Le jeton ne reste nulle part, ni dans les réglages, ni dans les traces, ni dans les exports, et la personne avec qui l'on partage un pack ou un flux travaille avec son propre compte.
- **Pièce KB (ensemble de documents)** : comme le vault de strata-kit, elle pointe vers un dossier d'une personne, ou le hub conserve des fichiers téléversés. Les sessions de n'importe quelle pièce trouvent et lisent les mêmes documents avec `kb_search` · `kb_read` · `kb_spec` · `kb_node`. Une personne cherche avec la même recherche depuis l'écran Documents de la console (Ask · Search · Manage · Proposals) et interroge une session dédiée aux documents. Word · PowerPoint · PDF · e-mails téléversés sont eux aussi convertis en documents, et la seule voie par laquelle une session modifie un document est la proposition approuvée par une personne.
- **Pièce d'artefacts** : quels que soient l'agent et le compte qui les ont produits, maquettes HTML · rapports · sites web statiques · images · Markdown · PDF sont publiés en un seul endroit sous le même nom, et chaque version est conservée avec son auteur. Comme ils s'ouvrent isolés à une adresse distincte de la console, les scripts de graphiques · diagrammes s'exécutent tels quels, et on les ouvre aussi bien sur mobile que sur ordinateur. Avec l'approbation d'une personne, ils sont publiés à l'extérieur vers MinIO · S3 · Cloudflare R2 · GitHub Pages.
- **Pièces** : les postes de travail que dirige le hub (dossier local · microVM · machine distante). Dans chaque pièce tournent des sessions d'agent comme Claude · Codex · Antigravity.

## Par où commencer

### Vous l'essayez pour la première fois

Suivez dans l'ordre les trois pages de démarrage : vous parcourrez d'une traite tout le chemin, de l'installation jusqu'à la clôture de votre première session.

1. [Installation](getting-started/01-install.md)
2. [Créer les consignes de votre premier projet](getting-started/02-first-project.md)
3. [Votre première session](getting-started/03-first-session.md)

Une fois ces étapes faites, lisez [Vue d'ensemble](concepts/overview.md) : vous comprendrez pourquoi ce que vous avez vu fonctionne ainsi. Si vous voulez suivre un projet d'exemple de bout en bout, de la planification jusqu'à la vérification et à la session suivante, la [visite](tour/index.md) est faite pour cela.

### Vous voulez l'adopter dans un projet d'équipe

Lisez d'abord [Vue d'ensemble](concepts/overview.md) et [Cartes et règles de base](concepts/cards-and-constitution.md) pour voir ce que le kit impose toujours et ce qu'il laisse au choix du projet. Pour savoir si les traces vivent dans le dépôt de code ou dans le vault, voyez [Où vivent les traces](concepts/where-records-live.md). Suivez ensuite [Adopter le kit dans un projet](guides/set-up-a-project.md) pour choisir un profil. Il vaut mieux commencer avec tous les contrôles au niveau le plus léger ; [Contrôles et niveaux](concepts/grades-and-checks.md) explique pourquoi.

Si vous voulez l'essayer seul dans un dépôt que l'équipe n'a pas encore adopté, lisez [Utiliser le kit seul dans un dépôt d'équipe](guides/use-in-a-team-repo-alone.md). Cette page explique comment travailler sans rien commiter dans le dépôt.

### Vous voulez seulement les conventions, sans agent

Voyez dans [Couches et noms](concepts/layers-and-naming.md) comment les couches sont découpées, puis lisez les [conventions](#référence) de votre langage. La manière de consigner la planification et les traces est décrite dans [Écrire la spécification d'une fonctionnalité](guides/write-a-spec.md) et [Consigner une décision](guides/record-a-decision.md).

### Vous voulez contribuer au kit

strata-kit est une méthode pour travailler avec des agents ; les contributions réalisées avec l'aide d'une IA sont donc les bienvenues. Le kit leur applique les mêmes exigences que celles qu'il impose aux agents : il faut une raison au changement et une preuve qui la montre, et la personne qui soumet doit pouvoir expliquer elle-même chaque modification.

Les contributions les plus appréciées sont celles que seules peuvent apporter des personnes qui ont réellement utilisé le kit : un signalement de défaut avec une procédure de reproduction, les traces de contrôle laissées par un profil utilisé sur un vrai projet, un cas où l'agent a sauté une procédure malgré la skill, une situation où une carte ne convenait pas. Pour ajouter une carte ou une skill, ou pour changer la structure, ouvrez d'abord une discussion dans une issue avant d'envoyer la modification.

La procédure détaillée se trouve dans le [guide de contribution](../../CONTRIBUTING.md). La structure du kit est présentée dans [Vue d'ensemble](concepts/overview.md) et [Les skills et le déroulement du travail](concepts/skills-and-flow.md) ; la méthodologie complète que lisent les agents se trouve dans les [documents du cœur](../../core/docs/fr/).

## Organisation de la documentation

La documentation se divise en cinq sortes selon ce qu'elle fait. Le **démarrage** est une première expérience qu'on suit jusqu'au bout ; la **visite** est un parcours qui fait découvrir pas à pas toute la méthode sur un projet d'exemple. Les **concepts** expliquent pourquoi le kit a cette forme. Les **guides** sont des procédures pour mener à bien une tâche précise, et la **référence** rassemble les listes que l'on consulte au besoin.

### Démarrage

- [Installation](getting-started/01-install.md) : installer le plugin Claude Code en deux commandes. Votre Python et la configuration de votre shell restent tels quels ; les réglages facultatifs comme le vault s'ajoutent avec le script d'installation. C'est terminé quand l'en-tête s'affiche à l'ouverture d'une session.
- [Créer les consignes de votre premier projet](getting-started/02-first-project.md) : l'assistant diagnostique le projet et propose des cartes ; vous lisez la proposition, l'approuvez, et les fichiers de consignes sont créés. La page explique aussi le rôle de chaque nouveau fichier.
- [Votre première session](getting-started/03-first-session.md) : lire l'en-tête, dire ce que vous voulez faire pour que la demande passe à une skill, consigner une décision, puis clore la session par une passation. Vous vérifiez aussi que la session suivante reprend à cet endroit.

### Visite

- [Présentation de la visite](tour/index.md) : les trois parcours et la façon de lire une leçon. Le parcours commun suit le projet de documentation `shop-docs` de l'installation à la planification → spécification → décision → implémentation → vérification → passation → session suivante ; le [parcours web](tour/web/01-profile.md) et le [parcours API](tour/api/01-profile.md) s'adressent à ceux qui ont terminé le parcours commun et y ajoutent les profils propres à chaque stack et le contrôle des couches. Chaque leçon reproduit des sorties réellement obtenues.

### Concepts

- [Vue d'ensemble](concepts/overview.md) : comment le kit se divise en trois niveaux (cœur, adaptateurs, outils), les cinq principes qu'il respecte et ce qu'il ne fait pas.
- [Cartes et règles de base](concepts/cards-and-constitution.md) : de quoi se compose une carte, en quoi must, should et may diffèrent, et quelles sont les huit règles de base que suit tout projet.
- [Les skills et le déroulement du travail](concepts/skills-and-flow.md) : une skill est une procédure que suit l'agent et qui ne se termine qu'en laissant une preuve. Ce qui est produit à chaque étape, de la planification à l'exploitation, et comment les six rôles se partagent le travail.
- [Spécifications et convergence](concepts/specs-and-convergence.md) : le lien qui mène du document de planification à la spécification visée, puis à la spécification qui consigne l'implémentation réelle. La page explique aussi comment vérifier que spécifications et code concordent.
- [Contrôles et niveaux](concepts/grades-and-checks.md) : le niveau qui décide si le résultat d'un contrôle reste un simple avertissement, bloque par défaut ou bloque toujours. La page explique aussi pourquoi on enveloppe les vérificateurs existants au lieu de les remplacer.
- [Couches et noms](concepts/layers-and-naming.md) : pourquoi les couches se définissent par le rôle du code et les noms suivent les usages du langage, et dans quel ordre les outils viennent empêcher les violations.
- [Où vivent les traces](concepts/where-records-live.md) : si les décisions, comptes rendus de session et documents de connaissance vivent dans le dépôt de code ou dans le vault, et pourquoi le dépôt n'en garde que le minimum.
- [Personnalisation et gestion de configuration](concepts/customization.md) : où adapter profils, cartes, carte des couches, niveaux de contrôle et skills à votre projet et à vos habitudes, et pourquoi ces changements se transmettent tels quels à la session suivante et à la personne suivante.

### Guides

- [Adopter le kit dans un projet](guides/set-up-a-project.md) : choisir un profil dans un projet nouveau ou existant, répondre aux cartes dont l'adoption est proposée, et démarrer les contrôles au niveau le plus léger.
- [Utiliser le kit seul dans un dépôt d'équipe](guides/use-in-a-team-repo-alone.md) : garder consignes et traces dans le vault sans rien commiter dans le dépôt de l'équipe, puis les déplacer dans le dépôt une fois que l'équipe a adopté le kit.
- [Écrire la spécification d'une fonctionnalité](guides/write-a-spec.md) : écrire la spécification visée à partir des documents de planification, fixer les critères d'acceptation et leurs preuves, puis, l'implémentation terminée, la consigner dans la spécification qui décrit l'implémentation réelle.
- [Consigner une décision](guides/record-a-decision.md) : consigner une décision avec les alternatives examinées et le contexte, puis, quand elle change, la remplacer par une nouvelle décision ou la retirer.
- [Passation et reprise](guides/handoff-and-resume.md) : ce qu'il faut laisser à la clôture d'une session, comment noter ce qui bloque chaque tâche inachevée, et comment la session suivante reprend à partir de ces traces.
- [Juger un écart entre planification et implémentation](guides/judge-a-divergence.md) : quand la planification et l'implémentation diffèrent, choisir l'un des quatre jugements et fixer, pour chacun, la prochaine action.
- [Envelopper un vérificateur existant](guides/wrap-an-existing-checker.md) : envelopper avec `kb enforce run` un vérificateur que vous utilisez déjà, pour que chaque exécution laisse une trace de son résultat.
- [Faire monter de niveau](guides/promote-a-grade.md) : enregistrer une base de référence, examiner les chiffres, puis faire monter le niveau d'un contrôle d'un cran à la fois.
- [Utiliser le kit dans d'autres applications](guides/other-harnesses.md) : jusqu'où fonctionnent consignes, skills, moteur et hooks dans Codex ou dans d'autres applications qui lisent `AGENTS.md`, et comment les hooks git et la CI prennent le relais quand il n'y a pas de hooks.

### Référence

Les listes de cartes, de skills, de commandes et de profils sont générées automatiquement à partir des fichiers sources du kit : elles correspondent toujours à son contenu actuel.

- [Cartes](reference/cards.md) · [Skills](reference/skills.md) · [Commandes](reference/cli.md) · [Profils](reference/profiles.md)
- [Format des documents](reference/document-format.md) : les champs de frontmatter des documents de connaissance, des documents de planification et des notes de décision.
- Conventions par langage : [Kotlin · Spring](reference/conventions/kotlin.md) · [Next.js · React](reference/conventions/next-web.md) · [Services Go](reference/conventions/go.md) · [Go CLI · démons](reference/conventions/cli-go.md) · [NestJS](reference/conventions/nest.md) · [Rust](reference/conventions/rust.md) · [SwiftUI](reference/conventions/swiftui.md) · [Python (proposition)](reference/conventions/python.md)

### Autres pages

- [Questions fréquentes](faq.md) : des questions réellement reçues, avec des réponses courtes.
- [Glossaire](glossary.md) : chaque terme de la documentation défini en une ligne, avec un lien vers la page qui le traite en détail.
