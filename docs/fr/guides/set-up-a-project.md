---
title: Adopter le kit dans un projet
status: ready   # draft | ready — seules les pages ready sont publiées
translated_from: 37c1f81224a9
---

# Adopter le kit dans un projet

## Résumé

Cette page s'adresse à vous si vous avez installé le kit et voulez maintenant faire entrer strata-kit dans votre propre
projet, qu'il soit nouveau ou qu'il ait déjà beaucoup de code. À la fin, le projet a ses fichiers de consignes et tous les
contrôles tournent en mode « consigner seulement ». Si c'est votre première fois, faites d'abord
[Créer les consignes de votre premier projet](../getting-started/02-first-project.md), qui se suit sur un dossier
d'entraînement.

Faire entrer strata-kit dans un projet, c'est parcourir une fois les quatre étapes de l'assistant (diagnostic →
proposition → approbation → génération et vérification). La procédure est la même pour un nouveau projet et pour un
projet qui a déjà beaucoup de code ; deux choses diffèrent. Pour un projet existant, l'assistant trouve le profil adapté
à partir de ses fichiers, et les lacunes qui existaient avant l'adoption doivent être enregistrées comme base de
référence ([glossaire](../glossary.md)) pour que les contrôles n'arrêtent pas le travail dès le premier jour. Dans les
deux cas,
tous les contrôles démarrent en `advisory` (consigné, jamais bloquant), et vous [faites monter le niveau](promote-a-grade.md) après avoir vu les chiffres.

## Prérequis

- Une machine où l'[installation](../getting-started/01-install.md) est terminée : `STRATA_KIT` et `STRATA_VAULT` sont
  définis et le vault existe.
- Une place pour ce projet dans le vault. S'il n'y en a pas, créez-la avec
  `"$STRATA_PYTHON" "$STRATA_KIT/kb" vault-init "$STRATA_VAULT" --project <nom>`. Les fichiers existants ne sont jamais écrasés.
- Une réponse à la question : a-t-on le droit de commiter des fichiers strata dans ce dépôt ? S'il s'agit d'un dépôt
  partagé dont l'équipe n'a pas encore adopté le kit, suivez [Utiliser le kit seul dans un dépôt d'équipe](use-in-a-team-repo-alone.md)
  au lieu de cette page.

Les commandes du kit de cette page s'écrivent `"$STRATA_PYTHON" "$STRATA_KIT/…"`. Une session Claude Code avec le plugin définit les deux ; hors session, `sh <plugin>/hooks/run.sh where` les affiche ([Installation](../getting-started/01-install.md)).

## Étapes

Dites à l'agent « mets en place les consignes strata pour ce projet » : la skill `strata.init-wizard` déroule les étapes
ci-dessous à votre place et vous interroge chaque fois qu'il y a quelque chose à décider. Les lancer vous-même donne le
même résultat.

1. **Lancez le diagnostic.** L'assistant trouve les profils à partir des fichiers du dépôt, mesure la taille des consignes
   que l'agent lit à chaque session, et pose les questions nécessaires pour choisir les règles.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" diagnose <project> --apply
   ```

   Pour un dépôt Next.js existant, cela donne ceci. `matched_profiles` liste les profils qui correspondent et la raison.
   Ici, `package.json` contient `next`, donc `frontend.next-web` correspond. Les deux lignes du bas donnent la taille des
   consignes toujours chargées à l'heure actuelle, et si elle reste dans la limite.

   ```text
   matched_profiles:
     frontend.next-web:
     - content:package.json~"next"
   always_loaded_total: 0
   budget_ok: true
   open_questions:
   # … suite omise
   ```

2. **Choisissez un profil.** Un nouveau projet ou un dépôt qui ne contient que des documents affiche
   `matched_profiles: {}`. Choisissez alors `core.generic`, qui n'utilise que les consignes communes, ou le profil de la
   stack que vous allez utiliser. Si plusieurs profils correspondent, choisissez celui de la stack principale. Un profil
   apporte avec lui un ensemble de cartes, des règles de couches et des
   modèles de vérificateurs. Les profils existants et leur statut (`active`, dont le vérificateur a tourné sur un vrai
   projet, et `draft`, pas encore) sont listés dans [Profils](../reference/profiles.md).

3. **Construisez la proposition et répondez aux questions.** Au début, inscrivez toutes les familles de règles que vous
   utilisez en `advisory`. Les noms de familles qu'accepte l'assistant sont `layers`, `naming`, `rules`, `coverage`,
   `links` et `stages`.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" recommend <project> \
       --profile frontend.next-web --uses-vault yes --domain personal --harness claude --locale fr \
       --answer team_size=1 --answer lifetime=years --answer shared_envs=none --answer runtime=uv-venv \
       --enforce layers=advisory --enforce naming=advisory --enforce rules=advisory \
       --apply
   ```

   Une famille que vous ne déclarez pas est en `block`. Seules `coverage`, `stages` et `boundaries` sont en `advisory` sans
   déclaration. Dans un projet existant, inscrivez toutes les familles que vous utilisez, pour qu'un vérificateur qui
   tournait déjà n'arrête pas le travail le jour de l'adoption. Les autres options (`--uses-vault`, `--domain`,
   `--answer`, etc.) sont vos réponses aux questions soulevées par le diagnostic.

4. **Répondez aux cartes optionnelles.** Les lignes de la sortie de proposition qui commencent par `?` sont à vous de
   trancher. Parmi elles, les cartes qui demandent « l'adopter comme must pour ce projet ? » sont les cartes optionnelles
   (opt-in), qui deviennent must pour ce projet une fois adoptées ; il y en a cinq aujourd'hui.

   | Carte | Ce qu'elle demande | Valeur proposée au départ |
   |---|---|---|
   | `rec.data.soft-delete-only` | Les données du domaine sont-elles seulement marquées comme supprimées, sans suppression physique ? | Adoptée avec un profil backend (Kotlin · Spring, service Go, NestJS) |
   | `rec.kb.covers-owner` | Chaque morceau de code modifié a-t-il un document qui en est propriétaire ? | Adoptée si le vault est utilisé |
   | `rec.kb.session-records-in-vault` | Les traces de session sont-elles gardées dans le vault plutôt que dans le dépôt de code ? | Adoptée si le vault est utilisé |
   | `rec.placement.minimal-strata-in-code-repo` | Le dépôt de code ne contient-il que ce que la CI exécute ? | Adoptée pour un projet professionnel (`--domain work`) |
   | `rec.workflow.worktree-only-with-consent` | Les arbres de travail ne sont-ils créés qu'avec consentement ? | Non adoptée |

   Pour changer un choix, relancez la même commande en ajoutant `--adopt <carte>` ou `--decline <carte>=<raison>`. Quand
   vous refusez, donnez la raison, pour que la personne suivante sache pourquoi on a décidé ainsi. Les cartes que vous
   voulez adopter dans tous vos projets peuvent être listées sous `wizard.adopt_cards` dans `~/.strata/config.yaml` :
   elles sont alors proposées déjà adoptées. Les huit règles de base ne font l'objet d'aucune question et sont toujours
   actives ; pour désactiver une carte should active, utilisez `--waive <carte>=<raison>`.

5. **Approuvez.** Ouvrez `.strata/kit/proposal.yaml`, lisez-le, et remplacez `approved: false` tout en bas par
   `approved: true`. Tant que ce n'est pas approuvé, `generate` refuse.

6. **Générez et vérifiez.**

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" generate <project> --apply
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" verify <project>
   ```

   `generate` écrit `AGENTS.md`, `CLAUDE.md`, `.strata/profile.yaml`, ainsi que le registre et les fragments
   d'environnement d'exécution sous `.strata/kit/`. Pour un projet personnel (`--domain personal`), il ajoute aussi une
   ligne `.strata/local/` au `.gitignore` du dépôt pour que l'état de session ne soit pas commité
   (`updated .gitignore: .strata/local/`). `verify` relit les consignes générées et vérifie que leur taille
   reste dans la limite et que les requêtes d'exemple vont vers les bonnes skills. Si un `AGENTS.md` ou un `CLAUDE.md` écrit à la main existe déjà, il est laissé en place, pas écrasé. Le rôle de
   chaque fichier est expliqué dans [Créer les consignes de votre premier projet](../getting-started/02-first-project.md).

7. **Pour un projet existant, enregistrez la base de référence.** Si vous enregistrez comme base de référence les fichiers
   source qui n'ont aujourd'hui aucune spécification propriétaire, ils ne reçoivent pas de niveau et sont seulement
   comptés comme « base de référence » jusqu'à ce qu'une spécification les prenne en charge.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" coverage-gate --project-dir <project> --write-baseline
   ```

   ```text
   기준선 저장: <project>/.strata/coverage-baseline.yaml — 소유 명세 없는 소스 1개
   ```

   Le nombre affiché est le nombre de fichiers entrés dans la base de référence. Si les violations de liens du vault ont elles aussi besoin d'une base de référence, lancez aussi `"$STRATA_PYTHON" "$STRATA_KIT/kb" link-check --write-baseline`.
   Les bases de référence sont détaillées dans [Faire monter de niveau](promote-a-grade.md).

8. **Si le profil a des vérificateurs, installez-les.** Le dossier `enforcement/` du profil contient des modèles de
   vérificateurs et des notes d'installation : dependency-cruiser pour Next.js, ArchUnit pour Kotlin · Spring. Faites
   tourner le vérificateur enveloppé dans `kb enforce run` comme dans
   [Envelopper un vérificateur existant](wrap-an-existing-checker.md), et chaque exécution laisse une trace.

## Vérifier que c'est terminé

- La sortie de `verify` affiche `budget: ok` et le nombre de cartes must approuvées (`approved_musts`), et chaque ligne
  `sample:` va vers la skill attendue.
- L'`enforcement:` de `.strata/profile.yaml` liste en `advisory` toutes les familles de règles que vous utilisez.
- Quand vous ouvrez une nouvelle session dans le projet, la première ligne de l'en-tête affiche le nom du projet et le
  profil.
- Vous pouvez voir l'installation et les traces des contrôles à tout moment avec
  `"$STRATA_PYTHON" "$STRATA_KIT/tools/doctor.py" <project>`. Cette commande ne fait que lire.

## À lire ensuite

- [Contrôles et niveaux](../concepts/grades-and-checks.md) — pourquoi on démarre en `advisory`
- [Cartes et règles de base](../concepts/cards-and-constitution.md) — must, should et cartes optionnelles
- [Faire monter de niveau](promote-a-grade.md) — la procédure pour monter d'un cran à la fois au vu des chiffres
