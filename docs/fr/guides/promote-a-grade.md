---
title: Faire monter de niveau
status: ready   # draft | ready — seules les pages ready sont publiées
translated_from: 11d4cec1db94
---

# Faire monter de niveau

## Résumé

Cette page s'adresse à vous si un contrôle qui se contentait jusqu'ici de signaler doit désormais réellement arrêter le
travail. À la fin, vous saurez mettre de côté les lacunes existantes dans une base de référence, faire monter le niveau
d'un cran en vous appuyant sur les traces d'exécution, et reporter avec une échéance les violations que vous ne pouvez pas
corriger tout de suite. Ce que sont les niveaux et les familles de règles est expliqué dans
[Contrôles et niveaux](../concepts/grades-and-checks.md).

Le niveau d'une famille de règles monte d'un cran à la fois : `advisory` (simplement consigné) → `default` (échoue sauf si
une dérogation avec une raison et une échéance le couvre) → `block` (échoue toujours). Avant de monter, deux choses sont
nécessaires. Les lacunes qui existaient avant l'adoption sont enregistrées comme **base de référence** et tenues hors du
niveau, et la décision de monter se prend au vu des **chiffres des traces d'exécution** que `kb enforce run` a accumulées
dans le vault. Après la montée, une violation que vous ne pouvez pas corriger tout de suite est reportée par une
**dérogation** qui porte une raison et une échéance. Une dérogation dont l'échéance est passée n'a aucun effet.

## Prérequis

- Une famille de règles que vous faites tourner depuis un moment, enveloppée dans `kb enforce run` comme dans
  [Envelopper un vérificateur existant](wrap-an-existing-checker.md).
- Un projet dont les consignes ont été générées. Les niveaux sont écrits dans le manifeste de placement du projet
  (`profile.yaml`) : le `.strata/profile.yaml` du dépôt dans le placement embedded, qui garde les consignes dans le dépôt
  de code, et le `projects/<p>/strata/profile.yaml` du vault dans le placement detached, qui les garde dans le vault
  ([glossaire](../glossary.md)).

Les commandes du kit de cette page s'écrivent `"$STRATA_PYTHON" "$STRATA_KIT/…"`. Une session Claude Code avec le plugin définit les deux ; hors session, `sh <plugin>/hooks/run.sh where` les affiche ([Installation](../getting-started/01-install.md)).

## Étapes

1. **Enregistrez la base de référence.** La base de référence est la liste des « lacunes qui existaient déjà le jour de
   l'adoption ». Ses éléments ne reçoivent pas de niveau et sont comptés à part. Chaque contrôle a sa propre base de
   référence.

   | Contrôle | Commande qui l'enregistre | Emplacement |
   |---|---|---|
   | Couverture (sources sans spécification propriétaire) | `"$STRATA_PYTHON" "$STRATA_KIT/kb" coverage-gate --project-dir <project> --write-baseline` | `coverage-baseline.yaml` dans le dossier de consignes du projet |
   | Liens (liens cassés, liens vers des documents remplacés) | `"$STRATA_PYTHON" "$STRATA_KIT/kb" link-check --write-baseline` | `$STRATA_VAULT/.kb/link-baseline.json` |

   Chacune des deux commandes indique en une ligne où elle a enregistré et combien d'éléments. Ce nombre est la taille des
   « anciennes lacunes qui ne recevront toujours pas de niveau après la montée ».

   ```text
   기준선 저장: <project>/.strata/coverage-baseline.yaml — 소유 명세 없는 소스 1개
   기준선 기록: 0건 → $STRATA_VAULT/.kb/link-baseline.json
   ```

   Quand un fichier de la base de référence de couverture reçoit une spécification, il sort de la liste au prochain
   enregistrement. La base de référence des liens est unique pour tout le vault, et non une par projet (elle ne peut pas
   s'utiliser avec `--project`) ; les éléments corrigés s'en retirent avec `link-check --shrink-baseline`. Les outils
   externes comme les vérificateurs de couches gardent le mécanisme de base de référence de l'outil lui-même (par exemple
   le nombre de violations tolérées d'ArchUnit).

2. **Lisez les chiffres.** `kb enforce run` laisse une ligne par exécution dans le
   `projects/<p>/measurements/violations.yaml` du vault. Chaque ligne contient l'heure, la famille, le type de résultat
   (`violation`, `clean`, `checker_error`), le niveau à ce moment-là, le code de sortie, le nombre de violations et la
   révision du kit. Les deux lignes ci-dessous sont deux exécutions de la même famille : la première avec deux violations,
   la seconde propre.

   ```text
   - {"at": "2026-12-07T13:49:24+00:00", "family": "layers", "kind": "violation", "grade": "advisory", "kit_revision": "<hash>", "command": "./lint.sh", "exit_code": 1, "count": 2, …}
   - {"at": "2026-12-07T13:49:24+00:00", "family": "layers", "kind": "clean", "grade": "advisory", "kit_revision": "<hash>", "command": "true", "exit_code": 0}
   ```

   Pour décider de monter, trois choses comptent : des exécutions récentes et régulières (un contrôle qui ne tourne pas ne
   bloque rien, même monté), un nombre de violations à 0 ou en baisse, et l'absence d'échecs du vérificateur ou
   d'exécutions impossibles à juger. `"$STRATA_PYTHON" "$STRATA_KIT/kb" enforce show` affiche les niveaux actuels et
   l'emplacement des traces, et `"$STRATA_PYTHON" "$STRATA_KIT/tools/doctor.py" <project>` la dernière exécution et le nombre de
   traces.

3. **Montez d'un cran.** Refaites la proposition avec l'option `--enforce famille=niveau` de l'assistant.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" recommend <project> --profile <id> --uses-vault yes \
       --enforce layers=default --apply
   ```

   La proposition déjà approuvée reste en place, et la nouvelle apparaît à côté sous le nom
   `.strata/kit/proposal.next.yaml`. Après l'avoir lue, renommez-la en `proposal.yaml`, approuvez-la avec
   `approved: true`, puis lancez `generate --apply` : l'`enforcement:` du manifeste change. Ce déroulement de l'assistant
   (proposer, approuver, générer) est le même que dans [Adopter le kit dans un projet](set-up-a-project.md).

   ```yaml
   enforcement:   # per rule family: advisory | default | block; undeclared = block
     layers: default
     naming: advisory
   ```

   Faire monter un niveau change la manière de travailler de l'équipe : [consignez-le comme décision](record-a-decision.md).
   Ne passez à `block` qu'après être resté un moment en `default` sans dérogation.

4. **Utilisez les dérogations.** En `default`, une violation que vous ne pouvez pas corriger tout de suite est inscrite
   dans le `gate-overrides.yaml` du dossier de consignes du projet (`.strata/gate-overrides.yaml` en embedded). `check`
   et `key` désignent la cible, et `reason` et `until` sont obligatoires. La dérogation d'un vérificateur enveloppé
   s'écrit `check: enforce`, `key: <famille>`.

   ```yaml
   overrides:
   - {check: enforce, key: naming, reason: "renommage des anciens paquets en cours", until: 2026-12-31, by: alice}
   ```

   Quand la dérogation prend effet, la sortie du contrôle affiche cette famille en `pass` avec la raison et l'échéance au
   lieu d'un échec, comme ceci.

   ```text
   pass   enforce naming — 덮어씀: renommage des anciens paquets en cours (~2026-12-31)
   ```

   Une fois l'échéance passée, la dérogation perd son effet, l'échec réapparaît, et la sortie la marque comme
   « 기한 지난 덮어쓰기 » (dérogation expirée). Une dérogation sans raison ou sans échéance n'a aucun effet dès le départ et
   est marquée « 무효 덮어쓰기(사유·기한 필수) » (dérogation invalide : raison et échéance obligatoires). `key` accepte aussi
   des motifs comme `*`. Les dérogations ne s'appliquent pas au niveau `block`.

## Vérifier que c'est terminé

- L'`enforcement:` du manifeste porte le niveau monté, et `kb enforce show` affiche le même niveau.
- La première trace d'exécution après la montée porte le nouveau niveau (`"grade": "default"`, etc.).
- Chaque dérogation en vigueur a une raison et une échéance, et celles qui ont expiré ont été supprimées ou réécrites
  avec une nouvelle échéance et une nouvelle raison.
- Dans la section « 사유와 기한이 필요한 것(default) » (ce qui demande une raison et une échéance) de doctor, il ne reste
  aucun élément sans dérogation.

## À lire ensuite

- [Contrôles et niveaux](../concepts/grades-and-checks.md) — les trois niveaux et pourquoi une base de référence est nécessaire
- [Envelopper un vérificateur existant](wrap-an-existing-checker.md) — l'étape qui précède la montée : envelopper le vérificateur et accumuler des traces
- [Consigner une décision](record-a-decision.md) — consigner la décision de faire monter un niveau
- [Passation et reprise](handoff-and-resume.md) — quand le niveau de couverture empêche de clore la session
