---
title: Créer les consignes de votre premier projet
status: ready   # draft | ready — seules les pages ready sont publiées
translated_from: bd3916ca9d70
---

# Créer les consignes de votre premier projet

## Résumé

Cette page s'adresse à ceux qui ont terminé l'[installation](01-install.md) et veulent appliquer strata-kit à leur propre projet pour la première fois. Une fois arrivé au bout, votre projet dispose de fichiers de consignes que l'agent lit, et vous savez à quoi sert chacun.

Les consignes sont créées par l'[assistant](../glossary.md) (`tools/wizard.py`). Il diagnostique le projet, choisit les [cartes de recommandation](../glossary.md) (des fichiers qui énoncent chacun une règle de travail) adaptées à ce projet et rédige une proposition. Quand une personne a lu et approuvé la proposition, l'assistant crée les fichiers de consignes (`AGENTS.md`, `CLAUDE.md`) et les fichiers de réglages, puis contrôle le résultat. L'ordre est diagnostic → proposition → approbation → génération → contrôle, et aucune consigne n'est créée sans approbation.

## Prérequis

- Une [installation](01-install.md) terminée (le plugin est installé et `STRATA_VAULT` désigne le vault)
- Le projet pour lequel créer les consignes. Ce doit être un dépôt git
- L'emplacement du projet dans le vault. Le script d'installation le crée si vous lui donnez `--project <nom>`. Les fichiers déjà présents ne sont pas touchés

Le chemin le plus simple est d'ouvrir une session dans ce projet et de dire à l'agent « mets en place les consignes strata pour ce projet ». Le skill d'assistant du plugin parcourt les cinq étapes ci-dessous dans le même ordre et vous interroge chaque fois qu'il y a un choix à faire. C'est aussi à ce moment que se décide la langue des consignes — ajoutez « en français » et les consignes et les skills seront créés en français. Cette page écrit chaque étape sous forme de commande pour que vous voyiez ce qui se passe. Les commandes s'écrivent `"$STRATA_PYTHON" "$STRATA_KIT/…"` ; dans une session Claude Code, le plugin définit les deux valeurs, et hors session `sh <plugin>/hooks/run.sh where` les affiche (« Lancer soi-même les commandes du kit » dans [Installation](01-install.md)).

## Étapes

Les commandes ci-dessous supposent que vous êtes dans le dossier du projet et utilisent `.`. Sans `--apply`, l'assistant se contente d'afficher le résultat et n'écrit rien.

1. **Diagnostic.** L'assistant examine les fichiers pour trouver les [profils](../glossary.md) qui correspondent (des sélections de cartes et une layer map regroupées par stack), mesure la taille des consignes lues en permanence aujourd'hui et liste les questions dont il a besoin pour choisir les cartes. Vous lisez cette sortie pour savoir ce que vous aurez à choisir à l'étape suivante.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" diagnose . --apply
   ```

   Si `matched_profiles` est vide, aucun profil de stack ne correspond ; choisissez alors `core.generic`, qui n'utilise que les consignes communes. Les éléments de `open_questions` trouvent leur réponse à l'étape suivante.

2. **Proposition.** Choisissez un profil et répondez aux questions soulevées par le diagnostic : la proposition `.strata/kit/proposal.yaml` est créée. L'exemple ci-dessous suppose un projet personnel qu'une seule personne utilisera pendant des années, et laisse tous les niveaux de contrôle à `advisory`, comme il est recommandé au début.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" recommend . \
       --profile core.generic --uses-vault yes --domain personal --harness claude --locale fr \
       --answer team_size=1 --answer lifetime=years --answer cross_domain_writes=0 \
       --answer shared_envs=none --answer runtime=uv-venv \
       --enforce layers=advisory --enforce naming=advisory --enforce rules=advisory --enforce links=advisory \
       --apply
   ```

   `--locale` est la langue des consignes et des skills (`en` `ko` `ja` `zh` `es` `fr`). La sortie indique, une ligne par carte, lesquelles ont été activées ou désactivées et pourquoi. Lisez-la pour savoir ce que vous allez approuver ; le symbole en début de ligne donne le verdict :

   - `=` désigne ce qui est fixé par les faits. Par exemple, si vous répondez que vous utilisez le vault, les cartes conditionnelles liées au vault s'activent ; si vous n'utilisez pas d'orchestrateur, sa carte est écartée.
   - `?` désigne ce que vous pouvez décider : les cartes must optionnelles (opt-in), les niveaux de contrôle et les questions encore sans réponse apparaissent ici.

   Pour modifier un choix, relancez la même commande en ajoutant `--adopt <carte>`, `--decline <carte>=<raison>`, `--waive <carte should>=<raison>` ou `--enforce <famille>=<niveau>`. Quand vous désactivez ou refusez quelque chose, indiquez la raison : la personne suivante doit pouvoir comprendre pourquoi ce choix a été fait. Pour commencer, il est recommandé de laisser tous les niveaux de contrôle à `advisory`. Une famille que vous n'indiquez pas avec `--enforce` est traitée comme block (seules `coverage` et `stages` sont advisory), et la ligne `? enforcement:` de la sortie montre les niveaux actuellement fixés ([Contrôles et niveaux](../concepts/grades-and-checks.md)).

3. **Approbation.** Ouvrez et lisez `.strata/kit/proposal.yaml`, puis remplacez `approved: false`, tout en bas, par `approved: true`. Cette seule ligne est la trace qu'une personne a décidé de ce qui entre dans les consignes. Si vous tentez de générer avant d'approuver, l'assistant refuse.

4. **Génération.** L'assistant écrit les fichiers de consignes et de réglages conformément à la proposition approuvée. Les fichiers créés sont récapitulés dans le tableau ci-dessous.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" generate . --apply
   ```

5. **Contrôle.** Vérifie que les consignes créées tiennent dans leur budget et mènent correctement aux skills. Cette commande ne fait que lire.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" verify .
   ```

La sortie complète et la signification de chaque ligne sont présentées sur un exemple réel dans [la leçon de la visite consacrée aux consignes](../tour/common/03-guidance.md).

### Les nouveaux fichiers

| Fichier | Ce qu'il fait |
|---|---|
| `AGENTS.md` | Le contrat. Il contient le résumé en une ligne de chaque carte must approuvée, la liste des cartes should, les couches et les niveaux de contrôle, et l'emplacement des traces ; Claude Code, Codex et les autres agents lisent tous ce fichier |
| `CLAUDE.md` | Un index pour Claude Code. Il ne contient que « lire d'abord `AGENTS.md` », l'emplacement de la base de connaissances et de la dernière passation, et le tableau des hooks installés |
| `.strata/profile.yaml` | Le manifeste de placement : l'id du projet, le placement (embedded ou detached), le profil, la distinction professionnel ou personnel, et les niveaux de contrôle fixés avec `--enforce` |
| `.strata/kit/diagnosis.yaml` | Le résultat du diagnostic, écrit par `diagnose --apply` |
| `.strata/kit/proposal.yaml` | La proposition que vous avez approuvée. Si vous relancez `recommend` plus tard, celle-ci reste telle quelle et `proposal.next.yaml` est créé à côté |
| `.strata/kit/registry.yaml` | La couche de routage des skills propre à ce projet. Elle ajoute les routes du projet à celles du kit et du profil, ou les remplace |
| `.strata/kit/runtime/` | Des extraits à coller dans votre shell, dans Claude Code et dans le serveur MCP, qui indiquent le Python et les variables d'environnement que le kit utilise dans ce projet. L'assistant ne modifie jamais lui-même les fichiers de votre répertoire personnel. Pour l'instant, si vous choisissez `runtime=uv-venv`, le `STRATA_PYTHON` de l'extrait pointe vers le `.venv` du dossier du kit ; or, si vous avez installé le kit comme plugin, ce dossier n'existe pas et l'environnement du kit se trouve dans `~/.strata/runtime/<id>`. Tant que vous utilisez le plugin, la session transmet les deux valeurs : vous n'avez pas besoin de coller cet extrait |
| `.gitignore` | Une ligne y est ajoutée pour que l'état de session propre à chaque machine (`.strata/local/`) ne soit pas commité |

Les fichiers commençant par `quilt-` sont destinés à l'orchestrateur Quilt, un adaptateur optionnel. Si vous ne l'utilisez pas, ignorez-les.

`AGENTS.md` et `CLAUDE.md` sont des fichiers générés. Ne les modifiez pas à la main ; pour les changer, relancez `recommend`, approuvez, puis lancez `generate`.

## Vérifier que c'est terminé

Dans la sortie de `verify`, regardez trois choses :

```text
budget: ok
approved_musts: 12
trigger_samples: 8/8
```

- `budget: ok` — les deux fichiers lus en permanence tiennent ensemble dans le budget (12 Ko).
- `approved_musts` — le nombre de cartes must que vous avez approuvées. Il dépend de vos réponses.
- `trigger_samples` — les phrases d'exemple comme « passation » ou « c'est fini ? » ont toutes mené à la bonne skill.

Et quand vous ouvrez Claude Code dans ce projet, l'invitation à lancer d'abord l'assistant, vue à l'installation, est remplacée par un en-tête qui contient le nom du projet et ses cartes must.

## À lire ensuite

- [Votre première session](03-first-session.md) — lire l'en-tête, confier un travail et clore par une passation.
- Pour un dépôt d'équipe, lisez d'abord [Utiliser le kit seul dans un dépôt d'équipe](../guides/use-in-a-team-repo-alone.md).
- Le choix d'un profil et les cartes optionnelles sont traités plus en détail dans [Adopter le kit dans un projet](../guides/set-up-a-project.md).
