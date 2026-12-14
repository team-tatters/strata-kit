---
title: "1. Installation"
sidebar: { order: 1 }
status: ready   # draft | ready — seules les pages ready sont publiées
translated_from: 462e6ea4e161
---

# 1. Installation

## Ce que vous allez faire

C'est la première leçon de la visite. L'objectif : que quelqu'un qui découvre strata-kit termine la préparation nécessaire
pour suivre la visite. À la fin de cette leçon, trois choses existeront sur votre machine.

- **Le plugin strata-kit pour Claude Code** — le lien qui charge le kit à chaque ouverture de session. Les outils et le moteur du kit y sont inclus
- **Le vault** (`~/workspace/vault`) — le dossier Markdown où s'accumuleront les traces de session et les documents
- **Un clone du kit** (`~/workspace/strata-kit`) — pour montrer ce qui se passe, la visite lance les commandes du kit directement dans le terminal ; vous récupérez donc une copie du dépôt du kit

Le plugin s'installe en deux commandes, le vault et le clone du kit en une ligne du script d'installation. Prérequis :
Claude Code, git et [uv](https://docs.astral.sh/uv/).

## À vous de jouer

Installez d'abord le plugin. La première commande ajoute le dépôt public de strata-kit comme place de marché d'où
télécharger le plugin ; la seconde installe le plugin depuis cette place de marché.

```sh
$ claude plugin marketplace add team-tatters/strata-kit
$ claude plugin install strata-kit@strata-kit
```

Ensuite, téléchargez le script d'installation pour créer le vault et le clone du kit. `--project shop-docs` prépare aussi
dans le vault la place du projet d'exemple de la visite, `shop-docs` ; `--dev` clone le kit et y crée un environnement
Python. Comme vous venez d'installer le plugin, `--no-plugin` empêche le script de le réinstaller. `--write-rc` ajoute les
variables d'environnement nécessaires au fichier de configuration de votre shell. La configuration du shell ne change que
si vous donnez cette option.

```sh
$ curl -fsSL https://raw.githubusercontent.com/team-tatters/strata-kit/main/install.sh | sh -s -- --project shop-docs --dev --no-plugin --write-rc
```

Si vous préférez procéder à la main, sans le script, suivez « Installation manuelle pour les contributeurs » dans
[Installation](../../getting-started/01-install.md). Le résultat est le même.

Choisissez ensuite l'**alias** de cette machine. En créant le vault, le script d'installation a tiré du nom de la machine
un alias, qu'il a enregistré dans le `env-config.yaml` du vault. Lisez cet alias et ajoutez-le à la configuration de votre
shell sous le nom `STRATA_ENV`. Les traces de session et la réservation des ordres indiquent, avec cet alias, quelle
machine les a écrites. Lancez ces commandes dans un nouveau terminal, où `STRATA_VAULT` est défini.

```sh
$ grep -A1 '^environments:' "$STRATA_VAULT/env-config.yaml"
environments:
  <machine>:
$ echo 'export STRATA_ENV=<machine>' >> ~/.zshrc   # remplacez <machine> par l'alias affiché ci-dessus ; avec bash, ~/.bashrc
```

Enfin, ouvrez une nouvelle session Claude Code dans n'importe quel dossier et lisez l'en-tête au début de la session.

## Ce que vous devez voir

Les deux commandes du plugin annoncent que la place de marché a été ajoutée et que le plugin est installé. Le script
d'installation affiche, étape par étape, chaque commande qu'il exécute : vous voyez directement à l'écran ce qui a été créé
et où. Une première exécution se déroule ainsi.

```text
==> 1. requirements
  uv 0.11.8 (<hash> <date> aarch64-apple-darwin): ok

==> 2. Claude Code plugin
  developer mode → kit clone at ~/workspace/strata-kit
  $ git clone --quiet --branch main https://github.com/team-tatters/strata-kit.git ~/workspace/strata-kit
  $ uv sync --quiet --directory ~/workspace/strata-kit
  plugin skipped (--no-plugin)

==> 3. the kit's Python environment
  the clone's .venv: ~/workspace/strata-kit/.venv

==> 4. vault → ~/workspace/vault
  $ ~/workspace/strata-kit/.venv/bin/python ~/workspace/strata-kit/kb vault-init ~/workspace/vault --project shop-docs
created  .gitignore
created  _meta/taxonomy.yaml
created  env-config.yaml
created  _index/projects.md
created  projects/
created  projects/shop-docs/overview.md
created  projects/shop-docs/_meta/taxonomy.yaml
created  projects/shop-docs/_meta/toc.yaml
created  projects/shop-docs/knowledge-base/domain/_index.md
created  projects/shop-docs/knowledge-base/architecture/_index.md
created  projects/shop-docs/knowledge-base/guides/_index.md
created  projects/shop-docs/knowledge-base/references/_index.md
created  projects/shop-docs/knowledge-base/_index.md
created  projects/shop-docs/sessions/
created  projects/shop-docs/tasks/

vault: ~/workspace/vault
next: export STRATA_VAULT=~/workspace/vault — and `git init` there if you want history and sync

==> 5. Codex skills
  skipped: codex is not on PATH

==> 6. environment
  appending to ~/.zshrc

==> done
  next: open a new Claude Code session in your project — the strata header appears at the top
  (the very first session may say the kit's Python environment is being prepared; the next one shows the header).
  then ask the agent: "set up strata guidance for this project".
  uninstall: claude plugin uninstall strata-kit@strata-kit, then rm -rf ~/.strata/runtime (and ~/.strata/codex if this script installed the Codex skills)
```

Sur une machine où `codex` est installé, l'étape 5 installe aussi les skills Codex. Ces deux lignes sont ajoutées à la
configuration de votre shell.

```sh
# strata-kit
export STRATA_KIT="~/workspace/strata-kit"
export STRATA_VAULT="~/workspace/vault"
```

L'endroit à regarder, ce sont les lignes `projects/shop-docs/…` de l'étape du vault : la place du projet d'exemple existe.

Au début de la nouvelle session apparaît une ligne commençant par `strata`. Si `STRATA_KIT` est défini dans le nouveau
terminal, le hook utilise le clone du kit et l'environnement Python qu'il contient : l'en-tête apparaît tout de suite. Si
vous n'avez installé que le plugin, sans clone, le kit crée son environnement Python dans la première session ouverte. S'il
est prêt en moins de 15 secondes (environ 7 secondes lors de notre mesure), l'en-tête apparaît dès cette session ; sinon, la
ligne ci-dessous le remplace. La préparation se poursuit en arrière-plan et l'en-tête apparaît à partir de la session
suivante.

```text
strata: preparing the kit's Python environment (first run) in ~/.strata/runtime/<id> with uv — the header appears in the next session (log: ~/.strata/runtime/<id>.log)
```

Comme ce dossier n'a pas encore de consignes, l'en-tête dit qu'aucun réglage strata n'existe ici et qu'il faut d'abord
lancer l'assistant. Le `locale en` final est la langue de la session, que vous choisirez à la leçon 3 en créant les
consignes. Si vous voyez cette ligne, le hook de démarrage de session du plugin a trouvé le kit et s'est exécuté.

```text
strata: no .strata/profile.yaml here → run strata.init-wizard first · locale en
```

Enfin, vérifiez que les variables ajoutées à la configuration de votre shell sont bien prises en compte. Ouvrez un nouveau
terminal : si vous voyez les deux chemins, celui du clone du kit et celui du vault, et que l'alias apparaît comme
`registered`, l'installation est terminée.

```sh
$ echo $STRATA_KIT $STRATA_VAULT
~/workspace/strata-kit ~/workspace/vault
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" machine show
machine: <machine> (registered) — records and pending items carry this alias
  fingerprint here: <hash> · registry: ~/workspace/vault/env-config.yaml
```

## Ce qui s'est passé

- **Le plugin** enregistre cinq choses dans Claude Code : un hook d'en-tête qui affiche l'état actuel à l'ouverture d'une
  session, un hook qui enregistre l'avancement dans un fichier juste avant le compactage de la conversation, 16 skills,
  six agents de rôle et le serveur MCP de la base de connaissances. Il n'y a qu'un plugin et il contient les six langues :
  la langue des consignes et des skills se choisit à la leçon 3, au moment de créer les consignes. Les sorties de la
  visite ont été enregistrées en coréen (`--locale ko`) ; si vous choisissez une autre langue, seule la formulation change.
- **Votre Python reste tel quel.** Le kit emprunte le uv déjà présent pour créer son propre environnement sous
  `~/.strata/runtime/`. Le Python du système, le pip global, `PATH` et la version de Python par défaut ne changent pas ;
  s'il n'y a pas de Python adapté, uv en télécharge un dans son propre dépôt. À l'ouverture d'une session, le plugin
  transmet `STRATA_KIT` et `STRATA_PYTHON` aux seules commandes Bash que Claude Code lance dans cette session, et n'écrit
  rien dans la configuration du shell. La façon de tout retirer est décrite dans « Ce qui change sur votre ordinateur » de
  [Installation](../../getting-started/01-install.md).
- **Le vault** est un dossier Markdown ordinaire. Les traces de session, les tâches, les décisions et les documents de
  connaissance s'y accumulent. Comme il est séparé du dépôt de code, les traces restent en place même si vous changez de
  dépôt ou d'agent.
- **Le clone du kit** contient la méthodologie (des cartes qui énoncent les règles, des skills qui sont les procédures que
  suit l'agent, et des rôles qui répartissent le travail), l'assistant qui crée les consignes d'un projet, et le moteur de
  base de connaissances qui lit et écrit le vault. C'est le même kit que celui du plugin ; la visite s'en sert pour lancer
  les commandes sous vos yeux. Le kit n'est pas copié dans vos projets. Un projet ne reçoit que les fichiers de consignes
  que le kit crée pour lui (leçon 3).
- **`--write-rc`** a ajouté `STRATA_KIT` et `STRATA_VAULT` à la configuration de votre shell. Le moteur ne devine jamais
  l'emplacement du vault : sans `STRATA_VAULT`, il ne peut ni lire ni écrire de traces. Lorsque `STRATA_KIT` est défini,
  les hooks du plugin utilisent eux aussi ce clone au lieu du moteur inclus dans le plugin.
- **`STRATA_ENV`** est l'alias de machine que vous avez ajouté vous-même. Le script d'installation ne fait qu'enregistrer
  l'alias dans le vault ; il ne l'écrit pas dans la configuration du shell. Sans alias, l'en-tête affiche
  `machine: (none) — WARN no machine alias`, et la réservation des ordres inscrit la machine comme `unknown`.
- **Les commandes de la visite** écrivent le Python du clone `"$STRATA_KIT/.venv/bin/python"`. Si vous n'utilisez que le
  plugin, sans clone, mettez `"$STRATA_PYTHON"` à la même place. Dans une session Claude Code, le plugin le définit ; hors
  session, `sh <plugin>/hooks/run.sh where` affiche sa valeur.

Les mots que vous ne connaissez pas sont définis en une ligne chacun dans le [Glossaire](../../glossary.md).

## En cas de blocage

| Ce que vous voyez | Ce qu'il faut faire |
|---|---|
| L'en-tête dit ne pas trouver uv | [Installez uv](https://docs.astral.sh/uv/getting-started/installation/) et ouvrez une nouvelle session |
| La session suivante dit encore que l'environnement est en préparation | Ouvrez le fichier journal indiqué sur cette ligne pour voir pourquoi uv s'est arrêté |
| L'en-tête dit avoir échoué avec `wizard header failed` | Comme la ligne le propose, recréez l'environnement avec `sh <plugin>/hooks/run.sh sync` ou définissez `STRATA_PYTHON`. `sh <plugin>/hooks/run.sh where` montre quel Python a été utilisé |
| Aucun en-tête à l'ouverture d'une session | Vérifiez que `claude plugin list` contient `strata-kit@strata-kit` |
| Le script d'installation s'arrête faute de uv ou de git | Installez ce qui manque et relancez la même commande. Les étapes déjà faites sont sautées |
| Le script d'installation s'arrête parce qu'un dossier qui n'est pas un clone git occupe la place du kit | Choisissez un autre emplacement avec `--dir` |
| `machine show` affiche `(none) — WARN no machine alias` | Vous n'avez pas ajouté `STRATA_ENV`, ou vous n'avez pas ouvert de nouveau terminal. Refaites l'étape de l'alias ci-dessus |

Le script d'installation peut être relancé sans risque. Il ne supprime ni n'écrase aucun fichier existant. Une fois les
consignes du projet créées à la leçon 3, `"$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/doctor.py" <dossier du projet>`
vérifie à tout moment si strata fonctionne correctement dans ce projet.

## Leçon suivante

[2. Tour du vault](02-vault.md) — ouvrez le vault que vous venez de créer et voyez quel dossier accueille quelles traces.
