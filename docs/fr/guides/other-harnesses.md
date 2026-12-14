---
title: Utiliser le kit dans d'autres applications
status: ready   # draft | ready — seules les pages ready sont publiées
translated_from: e0c3c0aaaf84
---

# Utiliser le kit dans d'autres applications

## Résumé

Cette page s'adresse à vous si vous voulez utiliser strata-kit dans une application d'agent autre que Claude Code (Codex,
ou une autre application qui lit `AGENTS.md`). À la fin, vous saurez brancher les skills et le moteur dans cette
application, et remplacer ce que font les hooks, à la main ou avec des hooks git et la CI.

strata-kit atteint une application d'agent par quatre parties : les **consignes** (`AGENTS.md`), les **skills**
(`SKILL.md`), le **moteur** qui lit et écrit le vault (un outil en ligne de commande et un serveur MCP — la manière standard dont une application appelle des outils externes), et les **hooks**, qui s'exécutent automatiquement à des moments précis de l'application. Les trois premières sont de simples fichiers et commandes : elles fonctionnent dans toute application capable de les lire ou de les exécuter. Seuls les hooks dépendent de l'application, et aujourd'hui Claude Code est le seul endroit où le kit installe des hooks.
Dans une application sans hooks, vous affichez l'en-tête de début de session à la main et vous déplacez les contrôles
déterministes vers des hooks git et la CI.

| Partie | Claude Code | Codex | Autres applications qui lisent `AGENTS.md` |
|---|---|---|---|
| Consignes | `AGENTS.md` + `CLAUDE.md` (générés par l'assistant) | `AGENTS.md` + une section pour Codex | `AGENTS.md` |
| Skills | Enregistrées par le plugin | Installées dans `.codex/skills/`, appelées par `$<skill>` | Leur faire lire directement les fichiers `SKILL.md` |
| Moteur | Le plugin enregistre le serveur MCP ; ligne de commande | Ligne de commande ; si l'application prend en charge MCP, enregistrer le serveur vous-même | Ligne de commande ; si l'application prend en charge MCP, enregistrer le serveur vous-même |
| Hooks | En-tête de début de session, instantané avant compactage | Aucun — hooks git et CI | Aucun — hooks git et CI |

## Prérequis

- Une machine où l'[installation](../getting-started/01-install.md) est terminée, et un projet dont les consignes ont été
  générées par l'assistant ([Créer les consignes de votre premier projet](../getting-started/02-first-project.md)).
- Savoir si l'application que vous voulez utiliser lit `AGENTS.md` à la racine du dépôt et si elle peut enregistrer un
  serveur MCP. Vérifiez-le dans la documentation de l'application.

Les commandes du kit de cette page s'écrivent `"$STRATA_PYTHON" "$STRATA_KIT/…"`. Une session Claude Code avec le plugin définit les deux ; hors session, `sh <plugin>/hooks/run.sh where` les affiche ([Installation](../getting-started/01-install.md)).

## Étapes

### Codex

1. **Construisez et installez le paquet de skills.** Le script d'installation fait cette étape à votre place quand
   `codex` est dans le PATH.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/gen_codex_bundle.py" --locale fr --out ~/.strata/codex/strata-kit
   mkdir -p ~/.codex/skills
   cp -R ~/.strata/codex/strata-kit/.codex/skills/. ~/.codex/skills/
   ```

   Pour réserver les skills à un seul projet, copiez-les dans le `.codex/skills/` de ce projet.

2. **Ajoutez la section Codex aux consignes.** Ajoutez le contenu de
   `~/.strata/codex/strata-kit/AGENTS.snippet.md` à la fin du `AGENTS.md` à la racine du projet. Cette section
   indique que les skills s'appellent par leur nom, comme `$using-strata` ou `$strata.spec`, que chaque fil de discussion
   commence par `$using-strata`, et qu'on ne compte pas sur les hooks : les vérificateurs tournent dans la CI et dans le
   pre-commit git. Quand l'assistant régénère `AGENTS.md`, ajoutez de nouveau cette section.

3. **Commencez chaque fil de discussion par `$using-strata`.** Comme il n'y a pas de hook d'en-tête, la skill d'entrée lit
   elle-même le manifeste du projet, les registres et la dernière passation pour construire l'en-tête.

### Autres applications qui lisent `AGENTS.md`

1. **Utilisez les consignes telles quelles.** Le `AGENTS.md` généré par l'assistant est le contrat : il contient le résumé
   des cartes must, l'emplacement des fichiers et le nom de la skill d'entrée.
2. **Désignez les skills par leurs fichiers.** Si l'application n'a pas de fonction de skills, demandez-lui au début de la
   session de lire et de suivre `$STRATA_KIT/skills/using-strata/SKILL.md`. La skill d'entrée indique la skill suivante
   adaptée au travail (`$STRATA_KIT/skills/<skill>/SKILL.md`). Le corps en français de chaque skill se trouve dans son
   `i18n/fr.md`.
3. **Branchez le moteur.** Si l'application prend en charge MCP, reportez la définition de serveur de
   `.strata/kit/runtime/mcp.json`, générée par l'assistant, dans les réglages MCP de l'application. Le serveur s'appelle
   `knowledge-base`, il tourne sur l'entrée et la sortie standard, et il reçoit `STRATA_KIT` et `STRATA_VAULT` par son
   environnement.

   ```json
   {"mcpServers": {"knowledge-base": {"type": "stdio", "command": "uv",
     "args": ["run", "--directory", "~/workspace/strata-kit", "strata-kb-mcp"],
     "env": {"STRATA_KIT": "~/workspace/strata-kit", "STRATA_VAULT": "~/workspace/vault"}}}}
   ```

   Le vrai `mcp.json` contient les chemins absolus de cette machine. Même sans MCP, la ligne de commande
   (`"$STRATA_PYTHON" "$STRATA_KIT/kb" search …`, `decision add`, `handoff`, etc.) est la même dans toute application capable
   d'exécuter un shell.

### Remplacer les hooks absents

Le plugin Claude Code installe deux hooks : celui qui affiche l'en-tête au début de la session, et celui qui écrit l'état
d'avancement dans `.strata/local/` juste avant le compactage, quand l'application raccourcit une conversation devenue
longue ([Passation et reprise](handoff-and-resume.md)). Dans d'autres applications, on les remplace ainsi.

- **En-tête** : affichez-le vous-même au début de la session, ou faites-le exécuter par l'agent. L'en-tête, ce sont les
  quelques lignes qui indiquent d'emblée à l'agent ce qu'il doit respecter dans ce projet et d'où il doit reprendre.
  Voici celui d'un nouveau projet qui n'a pas encore de passation : le projet et le profil, les cartes must activées, la
  prochaine action et l'emplacement de la passation à reprendre, une ligne chacun.

  ```sh
  "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" header <project>
  ```

  ```text
  strata · project shop-api · profile core.generic · domain personal · locale fr
  must cards (12): rec.process.confirm-before-state-change, …
  …
  next action: (no active task file — read-only, or a state-changing session that has not written one)
  …
  resume: no handoff at …/projects/shop-api/sessions/latest.md and no active file — …
  …
  ```

- **Instantané avant compactage** : il n'existe pas de hook pour le remplacer. La règle qui veut que l'état d'avancement
  soit toujours dans des fichiers (le fichier actif et la passation) comble ce manque. Quand la conversation s'allonge,
  faites une [passation](handoff-and-resume.md) à une frontière de tâche et ouvrez une nouvelle session.
- **Contrôles de couches et de noms** : le plugin Claude Code n'installe pas non plus de hook pour ces contrôles
  (`kb check-layer` et `kb validate-naming` sont des hooks que vous enregistrez vous-même si vous le souhaitez). Le
  contrôle qui fait foi est le vérificateur propre au langage qui tourne dans la CI. Dans d'autres applications, faites
  tourner ce même vérificateur enveloppé dans `kb enforce run`, dans un hook git pre-commit et dans une étape de CI. Par
  exemple, pour lancer avant chaque commit le contrôle dependency-cruiser du profil Next.js, écrivez ceci dans
  `.git/hooks/pre-commit`.

  ```sh
  #!/bin/sh
  exec "$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family layers -- pnpm run depcruise:layers
  ```

  Sans `STRATA_VAULT` dans la CI, `kb enforce run` renvoie bien le code de sortie que demande le niveau, mais ne laisse
  pas de trace (« STRATA_VAULT 없음, 기록 안 함 »). Si vous avez besoin de traces, ce sont les exécutions du hook local qui
  s'accumulent dans le vault. La façon d'envelopper un vérificateur est décrite dans
  [Envelopper un vérificateur existant](wrap-an-existing-checker.md).
- **Fin de session** : même sans hooks, dire « passation » fait lancer les mêmes contrôles par la skill `strata.handoff`,
  qui écrit la passation.

## Vérifier que c'est terminé

- Dans une nouvelle session, la première réponse de l'agent commence par l'en-tête (projet, profil, cartes must,
  prochaine action).
- Dire « passation » crée une passation dans le `sessions/` du vault.
- Si vous avez branché MCP, l'application affiche les outils du serveur `knowledge-base`, comme `search_docs`.
- Si vous avez ajouté le hook git, chaque commit ajoute une ligne de trace d'exécution dans le
  `measurements/violations.yaml` du vault.

## À lire ensuite

- [Vue d'ensemble](../concepts/overview.md) — les trois couches : cœur, adaptateurs et outils
- [Les skills et le déroulement du travail](../concepts/skills-and-flow.md) — comment la skill d'entrée oriente le travail vers les autres skills
- [Contrôles et niveaux](../concepts/grades-and-checks.md) — le niveau que reçoivent les contrôles déplacés vers les hooks git et la CI
