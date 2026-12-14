---
title: Installation
status: ready   # draft | ready — seules les pages ready sont publiées
translated_from: 62ef9af06303
---

# Installation

## Résumé

strata-kit s'installe comme plugin Claude Code. Deux commandes suffisent ; l'installation est faite lorsqu'une nouvelle session affiche à son début un en-tête commençant par `strata`. Le plugin ne modifie ni votre Python ni la configuration de votre shell. L'environnement qu'utilise le kit est créé à un seul endroit de votre dossier personnel, `~/.strata/runtime/`, et pour tout retirer il suffit de supprimer ce dossier et le plugin. Le [vault](../glossary.md) où s'accumulent vos traces et les skills pour Codex s'ajoutent avec le script d'installation. Les chapitres suivants ont besoin du vault : si vous comptez les suivre, créez aussi le vault avec le script d'installation. Une fois l'installation terminée, la suite est [Créer les consignes de votre premier projet](02-first-project.md).

## Prérequis

- Claude Code. L'utilisation dans d'autres applications est décrite dans [Utiliser le kit dans d'autres applications](../guides/other-harnesses.md)
- [uv](https://docs.astral.sh/uv/) — le kit l'emprunte pour créer son propre environnement Python. Sans lui, le plugin s'installe quand même et l'en-tête vous indique quoi faire (voir « Ce qui change sur votre ordinateur » plus bas)

## Étapes

1. Ajoutez la place de marché strata-kit à Claude Code. Une place de marché est l'endroit d'où l'on télécharge des plugins ; le dépôt public de strata-kit est cette place de marché.

   ```sh
   claude plugin marketplace add team-tatters/strata-kit
   ```

2. Installez le plugin.

   ```sh
   claude plugin install strata-kit@strata-kit
   ```

   Le plugin enregistre le hook qui affiche l'en-tête au démarrage de la session, le hook qui consigne l'avancement juste avant le compactage du contexte, 16 skills, six agents de rôle et le serveur MCP de la base de connaissances. Les outils et le moteur du kit sont inclus dans le plugin : il n'y a rien d'autre à télécharger.

3. Ouvrez une nouvelle session et lisez l'en-tête. Lorsque vous lancez Claude Code dans n'importe quel dossier, une ligne commençant par `strata` apparaît au début de la session. Dans la première session ouverte, le kit crée son environnement Python. S'il est prêt en moins de 15 secondes (quelques secondes suffisent en général), l'en-tête apparaît dès cette session. Dans un dossier qui n'a pas encore de consignes, l'en-tête ressemble à ceci :

   ```text
   strata: no .strata/profile.yaml here → run strata.init-wizard first · locale en
   ```

   Cela signifie qu'aucun réglage strata n'existe dans ce dossier et qu'il faut d'abord lancer l'assistant (`strata.init-wizard`) ; le `locale en` final est la langue dans laquelle les consignes et les skills sont lus (voir « Choisir la langue » plus bas). Si la préparation de l'environnement dépasse 15 secondes, la ligne ci-dessous remplace l'en-tête et la préparation se poursuit en arrière-plan. L'en-tête apparaît à partir de la session suivante.

   ```text
   strata: preparing the kit's Python environment (first run) in ~/.strata/runtime/<id> with uv — the header appears in the next session (log: ~/.strata/runtime/<id>.log)
   ```

   Sans uv, rien n'est installé, et une ligne vous invite à installer uv ou à désigner dans `STRATA_PYTHON` le Python à utiliser.

   ```text
   strata: the kit needs Python 3.11+ and uv is not installed — install uv (https://docs.astral.sh/uv/getting-started/installation/) and open a new session; or set STRATA_PYTHON to a Python 3.11+ that has PyYAML, numpy and mcp
   ```

Pour mettre le kit à jour, lancez `claude plugin marketplace update strata-kit` puis `claude plugin update strata-kit@strata-kit`.

### Ce qui change sur votre ordinateur

Le principe de cette installation est de laisser tels quels le Python et le uv que vous utilisez déjà.

- Le Python du système, le pip global, `PATH`, les fichiers de configuration du shell (comme `~/.zshrc`) et la version de Python par défaut ne sont pas touchés.
- Le plugin lui-même se trouve dans le cache de plugins de Claude Code (`~/.claude/plugins/cache/strata-kit/`), et c'est Claude Code qui l'installe, le met à jour et le retire. Le moteur du kit est inclus dedans.
- Le kit emprunte le `uv` déjà installé pour créer son propre environnement dans `~/.strata/runtime/<id>/` et consigne la création dans `~/.strata/runtime/<id>.log`. `<id>` est dérivé de la liste des dépendances du kit : si une mise à jour change ces dépendances, un nouveau dossier est créé. Les outils et les hooks du kit ne tournent que dans cet environnement.
- S'il n'y a pas de Python de la bonne version, uv en télécharge un dans son propre dépôt (`~/.local/share/uv/python`). Ce Python n'est pas enregistré comme votre `python` par défaut.
- À l'ouverture d'une session, le plugin transmet `STRATA_KIT` (l'emplacement du moteur du kit) et `STRATA_PYTHON` (le Python de l'environnement du kit) aux seules commandes Bash que Claude Code lance dans cette session. L'agent peut ainsi lancer telles quelles les commandes du kit écrites dans les skills, et rien n'apparaît dans votre terminal ni dans la configuration de votre shell. Si vous avez déjà défini ces deux valeurs, elles sont utilisées telles quelles.
- Sans uv, rien n'est installé. L'en-tête vous indique comment installer uv, ou comment faire pointer la variable d'environnement `STRATA_PYTHON` vers un Python de votre choix. Ce Python doit être en version 3.11 ou plus récente et disposer de PyYAML, numpy et mcp.

Le script d'exécution du dossier du plugin indique quel moteur et quel Python le kit utilise. Ci-dessous, `<plugin>` est le dossier du plugin dans le cache de plugins (`~/.claude/plugins/cache/strata-kit/strata-kit/<version>/`) ; dans une session Claude Code, `"$STRATA_KIT"` désigne le même endroit (quand vous n'utilisez pas de clone de développement).

```sh
sh <plugin>/hooks/run.sh where   # emplacement du moteur, Python, et d'où vient ce Python
sh <plugin>/hooks/run.sh sync    # crée l'environnement du kit maintenant (sans attendre la session suivante)
```

Pour tout retirer, désinstallez le plugin et supprimez le dossier d'environnement du kit.

```sh
claude plugin uninstall strata-kit@strata-kit
rm -rf ~/.strata/runtime
```

Si vous avez installé les skills Codex avec le script d'installation, lancez aussi `rm -rf ~/.strata/codex`, et supprimez les dossiers de skills du kit copiés dans `~/.codex/skills` (ceux dont le nom commence par `strata.`, ainsi que `using-strata`). Pour retirer aussi la place de marché, ajoutez `claude plugin marketplace remove strata-kit`. Le Python téléchargé par uv appartient à uv : gérez-le à part avec `uv python uninstall`. Votre vault et les fichiers de consignes créés dans vos projets sont vos traces : ces commandes ne les suppriment pas.

### Lancer soi-même les commandes du kit

Les commandes du kit dans cette documentation s'écrivent comme `"$STRATA_PYTHON" "$STRATA_KIT/kb" …`. Dans une session Claude Code, le plugin définit les deux valeurs : confiées à l'agent, elles tournent telles quelles. Pour les lancer vous-même dans un terminal hors session, donnez à `STRATA_KIT` et `STRATA_PYTHON` l'emplacement du moteur et le Python qu'affiche `sh <plugin>/hooks/run.sh where`. Avec un clone de développement, vous pouvez aussi utiliser `"$STRATA_KIT/.venv/bin/python"` du clone au lieu de `STRATA_PYTHON`.

### Choisir la langue

Il n'y a qu'un plugin, et il contient les six langues (`en` `ko` `ja` `zh` `es` `fr`). La langue des consignes et des skills ne se choisit pas à l'installation mais par un réglage (seuls les skills Codex posés par le script d'installation reçoivent leur langue à l'installation, avec le `--locale` du script). Lorsque vous créez les consignes d'un projet, donnez la langue à l'assistant, par exemple `--locale fr`, ou dites « en français » quand vous confiez la tâche à l'agent. La valeur par défaut pour toute la machine se place dans le fichier de réglages utilisateur `~/.strata/config.yaml`, par exemple `locale: fr`.

La langue de la session se lit à la fin de la première ligne de l'en-tête, par exemple `· locale fr`. Elle est choisie dans cet ordre : la variable d'environnement `STRATA_LOCALE` si elle existe, sinon le `--locale` donné à l'assistant lors de la création des consignes du projet, sinon `locale:` dans `~/.strata/config.yaml`, et à défaut `en`.

### Réglages facultatifs : le script d'installation

Ce qu'il faut en dehors du plugin, c'est le script d'installation `install.sh` qui s'en charge. Il n'est pas nécessaire au départ ; ajoutez-le quand le besoin se présente. Le script fait aussi l'installation du plugin que font les deux commandes ci-dessus (ou sa mise à jour s'il est déjà là) et la création de l'environnement du kit : vous pouvez donc aussi commencer par le script seul au lieu des deux commandes.

- **Créer le vault.** Le vault est un simple dossier Markdown où s'accumulent les passations, les tâches, les documents de connaissance et les mesures. La session suivante et vos autres machines reprennent le travail en lisant ce dossier ; il est donc recommandé d'en faire un dépôt git. Le moteur ne devine jamais où se trouve le vault : la variable d'environnement `STRATA_VAULT` doit le désigner. Le serveur MCP de la base de connaissances du plugin a lui aussi besoin de cette valeur pour lire le vault. Le plugin ne définit pas `STRATA_VAULT` à votre place : inscrivez-la vous-même dans la configuration de votre shell, ou donnez `--write-rc` au script.
- **Skills Codex.** Si `codex` est présent, les mêmes skills sont aussi installés pour Codex ([Utiliser le kit dans d'autres applications](../guides/other-harnesses.md)).
- **Clone de développement.** Pour ceux qui modifient le kit ou veulent lancer eux-mêmes dans le terminal les commandes de cette documentation, le script récupère le dépôt du kit (`--dev`).

La commande à lancer en une ligne se trouve dans le README du dépôt. Les options les plus courantes :

| Option | Ce qu'elle fait |
|---|---|
| `--project nom` | Crée en même temps l'emplacement d'un projet dans le vault |
| `--detached` | Range les réglages de ce projet dans le vault plutôt que dans son dépôt de code (avec `--project`) |
| `--write-rc` | Ajoute les variables d'environnement nécessaires au fichier de configuration de votre shell (`~/.zshrc` pour zsh, `~/.bashrc` pour bash, `~/.profile` sinon). La configuration du shell ne change que si vous donnez cette option |
| `--dev` | Clone le kit dans `~/workspace/strata-kit` (modifiable avec `--dir`) et installe le plugin construit à partir de ce clone |
| `--no-plugin` | Saute l'installation du plugin |
| `--dry-run` | Affiche les commandes sans les exécuter |

Le script affiche chaque commande qu'il lance et ne supprime ni n'écrase jamais un fichier déjà présent. Toutes les options sont listées par `--help`.

### Installation manuelle pour les contributeurs

Ceux qui modifient le kit lui-même construisent le plugin à partir d'un clone plutôt que de la place de marché. Lorsque `STRATA_KIT` est défini, les hooks et le serveur MCP utilisent ce clone au lieu du moteur inclus dans le plugin. L'option `--dev` du script d'installation fait les étapes ci-dessous à votre place ; elles sont décrites ici pour qui veut faire la même chose à la main.

1. Récupérez le kit et créez son environnement Python. Avec un clone, la session Claude Code transmet le Python de cet environnement (`"$STRATA_KIT/.venv/bin/python"`) dans `STRATA_PYTHON` ; hors session, comme dans les étapes ci-dessous, on l'appelle directement par ce chemin. Le `python3` du système n'a souvent pas PyYAML, dont le kit a besoin, et les commandes lancées avec lui s'arrêtent faute de trouver le module `yaml`.

   ```sh
   git clone https://github.com/team-tatters/strata-kit.git ~/workspace/strata-kit
   export STRATA_KIT=~/workspace/strata-kit
   cd "$STRATA_KIT" && uv sync
   ```

2. Créez le vault. La commande liste les fichiers qu'elle a créés et ceux qu'elle a laissés tels quels parce qu'ils existaient déjà. Pour ne rien committer du tout dans un dépôt d'équipe, ajoutez `--detached` ([Utiliser le kit seul dans un dépôt d'équipe](../guides/use-in-a-team-repo-alone.md)).

   ```sh
   "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" vault-init ~/workspace/vault --project my-app
   export STRATA_VAULT=~/workspace/vault
   ```

3. Construisez le plugin à partir du clone et installez-le. Si le plugin téléchargé depuis la place de marché est déjà installé, désinstallez-le d'abord.

   ```sh
   "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/gen_claude_plugin.py"
   claude plugin marketplace add "$STRATA_KIT/dist/claude"
   claude plugin install strata-kit@strata-kit
   ```

4. Inscrivez `STRATA_KIT` et `STRATA_VAULT` dans le fichier de configuration de votre shell. Les hooks et le serveur MCP que lance Claude Code doivent eux aussi lire ces valeurs ; avec zsh, `~/.zshenv`, que lisent aussi les shells non interactifs, est un bon endroit. Le `--write-rc` du script d'installation écrit dans `~/.zshrc` ; pour le développement, déplacez ces lignes à la main dans `~/.zshenv`.

## Vérifier que c'est terminé

Si un en-tête commençant par `strata` apparaît au début d'une nouvelle session, le hook de démarrage de session du plugin a exécuté le kit. Dans un dossier sans consignes, il vous invite à lancer d'abord l'assistant ; dans un projet qui a des consignes, le même emplacement affiche le projet, ses cartes must et la prochaine action. Dans les deux cas, la fin de la première ligne indique la langue de la session (comme `· locale en`).

Si vous voyez autre chose, il y a quelque chose à corriger :

| Ce que vous voyez | Ce qu'il faut faire |
|---|---|
| L'en-tête dit ne pas trouver uv | [Installez uv](https://docs.astral.sh/uv/getting-started/installation/) et ouvrez une nouvelle session. Pour ne pas utiliser uv, faites pointer `STRATA_PYTHON` vers un Python 3.11 ou plus récent disposant de PyYAML, numpy et mcp |
| L'en-tête dit que l'environnement est en préparation | C'est normal la première fois. Ouvrez une nouvelle session un peu plus tard. Si la session suivante dit la même chose, consultez le fichier journal indiqué sur cette ligne, ou créez l'environnement maintenant avec `sh <plugin>/hooks/run.sh sync` pour voir ce qui bloque |
| L'en-tête dit avoir échoué avec `wizard header failed` | La fin de la ligne indique le Python utilisé, d'où il vient, et `run: sh <plugin>/hooks/run.sh sync, or set STRATA_PYTHON`. S'il s'agit de l'environnement du kit, recréez-le avec `sync`. Si vous avez désigné vous-même `STRATA_PYTHON`, ce Python n'a le plus souvent pas les dépendances du kit : retirez ce réglage pour que le kit utilise son propre environnement |
| Vous ne savez pas quel Python est utilisé | `sh <plugin>/hooks/run.sh where` affiche sur une ligne l'emplacement du moteur, le Python et d'où vient ce Python |
| Aucune ligne | Vérifiez que `claude plugin list` contient `strata-kit@strata-kit` |

## À lire ensuite

- [Créer les consignes de votre premier projet](02-first-project.md) — lancez l'assistant dans un projet pour créer ses fichiers de consignes.
- Si un mot de cette page vous est inconnu, consultez le [glossaire](../glossary.md).
