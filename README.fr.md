<div align="center">
    <img src="./media/strata-kit-symbol.svg" alt="strata-kit symbol: layers stitched across a fault" width="160" height="160"/>
    <h1>strata-kit</h1>
    <h3><em>Work in layers. Keep the thread.</em></h3>
    <p align="center">Travailler par couches. Ne pas perdre le fil.</p>
</div>

<p align="center">
    <a href="https://github.com/team-tatters/strata-kit/stargazers"><img src="https://img.shields.io/github/stars/team-tatters/strata-kit?style=social" alt="GitHub stars"/></a>
    <a href="https://github.com/team-tatters/strata-kit/blob/main/LICENSE"><img src="https://img.shields.io/github/license/team-tatters/strata-kit" alt="License: MIT"/></a>
    <img src="https://img.shields.io/badge/python-3.11%2B-3776AB" alt="Python 3.11+"/>
    <img src="https://img.shields.io/badge/agents-Claude_Code_%C2%B7_Codex_%C2%B7_AGENTS.md-263D3A" alt="Agents: Claude Code, Codex, AGENTS.md"/>
    <img src="https://img.shields.io/badge/locales-6-C86646" alt="6 locales"/>
</p>

<p align="center">
    <a href="./README.md">English</a> ·
    <a href="./README.ko.md">한국어</a> ·
    <a href="./README.ja.md">日本語</a> ·
    <a href="./README.zh-CN.md">简体中文</a> ·
    <a href="./README.es.md">Español</a> ·
    <strong>Français</strong>
</p>

strata-kit est une méthodologie de travail avec des agents de programmation IA, présentée sous forme de kit. Son centre
est la trace écrite : chaque étape du travail est consignée dans un simple dossier Markdown (le vault), chaque sujet
garde un seul document mis à jour sur place, et chaque nouvelle session, chaque agent ou chaque personne part de ces
mêmes documents. C'est ce qui garde le travail cohérent et lui permet de se poursuivre d'une session à l'autre, au lieu
de repartir de zéro à chaque conversation.

Il fonctionne d'abord avec Claude Code, et aussi avec Codex et tout autre agent qui lit `AGENTS.md` et `SKILL.md`, y
compris les agents que vous exécutez vous-même avec une clé d'API.

Auteur : n0roo · Licence : [MIT](LICENSE)

## Par où commencer

Le démarrage rapide installe la version complète. Si vous l’utilisez déjà, ignorez cette étape. Pour un usage manuel, choisissez **Strata Workflows**. Cette version utilise les mêmes documents sans hooks, serveur MCP local ni Python. Commencez par `/strata-workflows:planning`. Après avoir ajouté la place de marché, installez uniquement la version souhaitée.

```sh
claude plugin marketplace add team-tatters/strata-kit
claude plugin install strata-workflows@strata-kit
```

| Vous voulez | Commencez par | Vous obtenez |
|---|---|---|
| L'essayer sur un projet | [Démarrage rapide](#démarrage-rapide) | un vault, le plugin, des consignes générées et une première session |
| Comprendre l'idée | [Ce qu'il apporte](#ce-quil-apporte) | traces, spécifications, cartes, skills et contrôles sur une seule page |
| Choisir les règles pour votre stack | [Profils](#profils) | les profils éprouvés sur un projet réel et ceux qui sont encore des brouillons |
| Consulter une référence | [Documentation](#documentation) | les tables générées des cartes, skills, commandes et profils |
| Connaître l'état actuel | [État actuel](#état-actuel) | ce qui a été mesuré et comment, l'état des profils |

## À qui il s'adresse

Surtout aux développeurs qui travaillent avec un agent de programmation, et en premier lieu aux ingénieurs qui mènent
seuls un projet du plan jusqu'à la production. Les personnes qui planifient, conçoivent ou exploitent y participent par
les mêmes traces : documents de planification et spécifications, décisions et signaux d'exploitation. Le kit n'a pas
encore de flux de travail complet propre à ces rôles, et il n'a pas encore été utilisé par toute une équipe.

## Ce qu'il apporte

- **Des traces qui restent à jour.** Le vault tient trois sortes de traces. Le journal de travail (sessions, tâches,
  preuves de test) ne fait que s'allonger. Les documents vivants décrivent l'état actuel des choses, un par sujet, sont
  mis à jour sur place et citent le journal de travail dont ils proviennent. L'index (listes de décisions, pages de
  sujet) est généré à partir des deux autres et n'est jamais modifié à la main. Les décisions sont écrites par une CLI,
  un fichier chacune, et ne changent que par un enregistrement qui les remplace. Chaque session se termine par une
  passation qui indique ce qui reste ouvert et ce qui le bloque.
- **Des spécifications qui convergent.** Les documents de planification renvoient aux spécifications de la forme
  réalisée ; les spécifications possèdent le code via `covers` ; une porte de couverture signale le code modifié sans
  propriétaire et les plans implémentés dont le code a bougé, avec un niveau par projet (`advisory` · `default` ·
  `block`) et une base de référence pour les écarts antérieurs à l'adoption.
- **Une méthode qui s'apprend sans agent.** Les conventions (couches selon le rôle et noms selon le langage, le plan
  avant la spécification et la spécification avant le code, décisions et passations dans des fichiers) sont écrites pour
  les agents, mais les personnes peuvent les apprendre et les appliquer de la même façon.
- **Des cartes de recommandation, pas des règles en prose.** Chaque carte comporte une affirmation, une force (`must` ·
  `should` · `may`), les cas où elle s'applique et ceux où elle ne s'applique pas, des preuves, des contre-exemples et
  la manière de la vérifier. `must` ne se négocie pas ; `should` peut être désactivé en consignant la raison. Huit
  règles de base s'appliquent à tous les projets.
- **Des skills qui se terminent par une preuve.** 16 skills de base (entrée et routage, assistant de guidage,
  planification, spécification, ordre, tâche de construction, vérification, revue, décision, mise à jour des
  connaissances, passation, distillation, traduction, rétrospective, signal d'exploitation, sécurité), en six langues,
  plus des packs optionnels (idéation, design). Chaque skill dit quand l'utiliser, quelle preuve la clôt et les excuses
  qu'un agent invoque quand il veut sauter une étape, avec la réponse à chacune. Six rôles (builder, worker, reviewer,
  supporter, operator, librarian) ont chacun ce qu'ils peuvent et ne peuvent pas faire.
- **Des hooks là où l'application en a, de simples fichiers ailleurs.** Dans Claude Code, les hooks et les cartes
  guident le déroulement : un en-tête au démarrage de la session montre le projet, ses cartes `must` et la prochaine
  action lue dans les fichiers, et un hook enregistre l'état avant que le contexte soit compacté. Là où il n'y a pas de
  hooks, les mêmes consignes et skills sont de simples fichiers `AGENTS.md` et `SKILL.md`, et le moteur de base de
  connaissances est un outil en ligne de commande et un serveur MCP.
- **Des contrôles gradués autour des vérificateurs que vous avez déjà.** `kb enforce run` enveloppe un vérificateur
  existant (un test de couches, dependency-cruiser, un lint) et enregistre chaque exécution, de sorte qu'une famille de
  règles peut monter de niveau une fois ses chiffres connus.

## Documentation

Tables de référence générées à partir des sources : [cartes](docs/reference/cards.md) ·
[skills](docs/reference/skills.md) · [commandes](docs/reference/cli.md) · [profils](docs/reference/profiles.md)
(coréen : `docs/ko/reference/`). Les guides et les pages de concepts sont en cours de rédaction. La référence complète
de la méthodologie pour les agents se trouve dans `core/docs/en/`.

## Organisation

```text
core/       règles de base (constitution/), cartes de recommandation, rôles, schémas, règles de couches et de nommage, docs (six langues)
profiles/   ensembles par stack : sélection de cartes, modèles de layer-map et de vérificateurs, conventions
skills/     procédures SKILL.md et registry.yaml (la table de routage que lit la skill d'entrée) ; packs/
kb/         moteur de base de connaissances : stockage, recherche, portes, CLI de décisions, serveur MCP
tools/      assistant, générateurs de plugin et de bundle, validateurs, doctor, métriques, exécuteur d'evals
adapters/   entrées du plugin Claude Code et du bundle Codex
i18n/       glossaire et marqueurs de traduction en attente
```

## Profils

| Profil | État |
|---|---|
| `core.generic` | active |
| `frontend.next-web` (Next.js / React) | active |
| `backend.kotlin-spring-cqrs` | active |
| `frontend.swiftui` | active |
| `cli.go` | active |
| `backend.go-service`, `backend.typescript-nest`, `service.rust` | draft |

*active* signifie que le profil est utilisé sur un projet réel et qu'un vérificateur de ses règles de couches y a été
exécuté et a laissé une trace. Un profil draft a ses documents et ses règles, mais ses vérificateurs n'ont pas encore
été éprouvés sur un projet.

## Démarrage rapide

Prérequis : Claude Code, et [uv](https://docs.astral.sh/uv/), que le kit emprunte pour créer son propre environnement
Python.

1. Installez le plugin. Le dépôt public de strata-kit est la place de marché du plugin.

   ```sh
   claude plugin marketplace add team-tatters/strata-kit
   claude plugin install strata-kit@strata-kit
   ```

   Il enregistre le hook d'en-tête de début de session, un hook d'instantané avant compactage, les skills, six agents de
   rôle et le serveur MCP de la base de connaissances ; les outils et le moteur du kit sont inclus dans le plugin. Il n'y
   a qu'un plugin et il contient les six langues ; la langue des consignes et des skills se choisit au moment de créer
   les consignes.

2. Ouvrez une nouvelle session et lisez l'en-tête. Dans la première session ouverte, le kit crée son environnement
   Python ; s'il est prêt en moins de 15 secondes, l'en-tête apparaît dès cette session. Sinon, une ligne indique que
   l'environnement est en préparation, et l'en-tête apparaît à partir de la session suivante. Dans un dossier qui n'a pas
   encore de consignes, l'en-tête vous invite à lancer d'abord l'assistant.

   ```text
   strata: no .strata/profile.yaml here → run strata.init-wizard first · locale en
   ```

   L'installation ne change presque rien sur votre ordinateur. Le Python du système, le pip global, `PATH` et les
   fichiers de configuration du shell restent tels quels ; le kit utilise le uv déjà présent pour créer son propre
   environnement sous `~/.strata/runtime/`. Sans uv, rien n'est installé, et l'en-tête vous invite à installer uv ou à
   désigner dans `STRATA_PYTHON` le Python à utiliser. Pour tout retirer, lancez
   `claude plugin uninstall strata-kit@strata-kit` et supprimez `~/.strata/runtime` (et `~/.strata/codex` si le script
   d'installation a installé les skills Codex). `sh <plugin>/hooks/run.sh where` montre quel moteur et quel Python sont
   utilisés.

3. Si besoin, ajoutez des réglages facultatifs avec le script d'installation : un vault (un simple dossier Markdown où
   vivent les passations, les tâches, les documents de connaissance et les mesures ; un dépôt git est recommandé), les
   skills Codex et un clone de développement du kit (`--dev`), et installe aussi le plugin. Il n'écrase jamais un fichier existant et n'ajoute de variables
   d'environnement à la configuration du shell que si vous donnez `--write-rc`. Le moteur ne devine jamais
   l'emplacement du vault : `STRATA_VAULT` doit le désigner.

   ```sh
   curl -fsSL https://raw.githubusercontent.com/team-tatters/strata-kit/main/install.sh | sh -s -- --project my-app --write-rc
   ```

4. Ouvrez une session dans le projet et dites à l'agent « configure les consignes strata pour ce projet, en
   français ». La skill d'assistant parcourt diagnostic → proposition → approbation → génération → vérification et vous
   interroge à chaque choix. Vous pouvez aussi lancer ces étapes vous-même en commandes. Une session Claude Code définit
   `STRATA_KIT` et `STRATA_PYTHON` ; hors session, `sh <plugin>/hooks/run.sh where` affiche les deux valeurs.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" diagnose  <project>
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" recommend <project> --profile <id> --uses-vault yes --locale fr
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" generate  <project> --apply
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" verify    <project>
   ```

5. À partir de la session suivante, l'en-tête montre le projet, ses cartes must et la prochaine action lue dans les
   fichiers ; dites ce que vous voulez faire et la skill d'entrée l'oriente. Dites « handoff » pour clore.

Un projet peut tenir strata entièrement à l'écart d'un dépôt partagé (`detached`, l'option `--detached` du script
d'installation) : les consignes et les traces vivent alors dans le vault, et le dépôt ne reçoit que ce que sa CI exécute.
L'installation pour les contributeurs du kit se trouve dans la page d'installation de la documentation, sous
« Installation manuelle pour les contributeurs ».

## État actuel

- Chaque skill de base a des scénarios de pression qui échouent sans la skill et réussissent avec elle
  (`skills/*/evals/`).
- Les effets ont été mesurés en faisant tourner une tâche de 16 sessions, portée en Kotlin · NestJS · Go · Rust, avec
  Claude Haiku · Sonnet · Opus et Gemini, sans le kit et avec le kit, dans les mêmes conditions. Les violations de
  structure sont passées de 8–14 à 0–2 avec les trois modèles Claude, et la réussite aux tests cachés est restée la
  même. Une nouvelle session qui a lu la passation a retrouvé 83–88 % du travail inachevé (24–30 % sans elle).
- Les trois profils draft (service Go, NestJS, Rust) ont eux aussi un contrôle de structure qui fait respecter les couches.
- L'arborescence de documentation sous `core/docs/en/` ainsi que les fichiers de règles, les modèles et les README des
  vérificateurs sont en anglais. Beaucoup de commentaires du code de `kb` et certains messages en ligne de commande sont
  encore en coréen.
- Utilisé avec [Quilt](https://quilt.tatters.io), l'environnement de travail construit avec le kit, même quand un compte
  atteint sa limite d'usage, le travail bascule vers un autre compte d'abonnement ou un autre agent et se poursuit à partir
  de la passation du kit. Le vault est fourni comme pièce KB aux sessions de toutes les pièces, et les maquettes et rapports
  que produisent les agents s'accumulent version par version dans la pièce d'artefacts. Aucune partie du kit ne dépend de Quilt.
- Les nouvelles équipes devraient commencer avec tous les contrôles en `advisory` et ne promouvoir une famille de règles
  qu'après avoir regardé les chiffres.

## Contribuer

Les issues et les pull requests sont les bienvenues — voir [CONTRIBUTING.md](CONTRIBUTING.md). Signalez les problèmes
de sécurité comme indiqué dans [SECURITY.md](SECURITY.md).

Les éléments tiers sont listés dans les fichiers `NOTICE.md` placés à côté d'eux (`skills/packs/*/`).
