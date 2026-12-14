---
title: Juger un écart entre planification et implémentation
status: ready   # draft | ready — seules les pages ready sont publiées
translated_from: 1ad371225b15
---

# Juger un écart entre planification et implémentation

## Résumé

Cette page s'adresse à ceux qui doivent décider à quel côté se fier quand un document de planification et le code ne disent
pas la même chose. À la fin, vous saurez déposer une demande de jugement, trancher entre les quatre jugements possibles et
ouvrir le travail qui découle du jugement.

Quand un document de planification et le code diffèrent, c'est une personne qui décide quel côté a tort. L'agent se
contente de rassembler les preuves et de déposer des demandes de jugement. Les demandes s'accumulent dans un seul fichier
par projet (`$STRATA_VAULT/projects/<p>/_meta/divergence-inbox.yaml`), et la personne choisit l'un des quatre jugements.
Consigner un jugement fait passer la date de revue de cette planification à aujourd'hui ; un changement déjà jugé ne
déclenche donc pas de nouvelle demande de re-vérification.

## Prérequis

- Le chemin, dans le vault, du document de planification (`type: planning`) qui diverge. Par exemple
  `projects/shop-api/planning/refund/partial-refund.md`.
- Des preuves de l'écart : emplacement dans le code, résultat de test, écran.
- La personne qui juge. Pour une lacune de planification, c'est le `owner` indiqué dans le frontmatter du document de
  planification ; à défaut, c'est vous.

Les commandes du kit de cette page s'écrivent `"$STRATA_PYTHON" "$STRATA_KIT/…"`. Une session Claude Code avec le plugin définit les deux ; hors session, `sh <plugin>/hooks/run.sh where` les affiche ([Installation](../getting-started/01-install.md)).

## Étapes

1. **Déposer la demande.** Quand une différence apparaît pendant l'écriture de la spécification (la revue d'implémentation
   de [Écrire la spécification d'une fonctionnalité](write-a-spec.md)), l'agent dépose une demande. Vous pouvez aussi la
   déposer vous-même.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" divergence add --project shop-api \
       --planning projects/shop-api/planning/refund/partial-refund.md \
       --diff "Les frais de livraison ne sont jamais remboursés" \
       --evidence "RefundCalculationService ne traite pas les frais de livraison"
   ```

   ```text
   추가: DV-1
   ```

   Le `DV-1` de la sortie est le numéro de cette demande ; c'est lui que vous utiliserez pour juger. S'il existe une
   spécification de ce que fait ce code aujourd'hui (spécification as-built, la « spécification de la forme réalisée » du
   [glossaire](../glossary.md)), ajoutez `--spec <chemin>`.

   Des demandes naissent aussi du contrôle de couverture en fin de session. Quand le code relevant d'une planification déjà
   implémentée change, le contrôle émet une ligne « à re-vérifier », et si on le lance avec `kb coverage-gate --divergence-inbox`,
   cette ligne est déposée comme demande de jugement dans le même fichier.

2. **Consulter les demandes en attente.**

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" divergence list --project shop-api
   ```

   ```text
   DV-1 [pending] projects/shop-api/planning/refund/partial-refund.md ↔ -: Les frais de livraison ne sont jamais remboursés
   대기 1 · 전체 1 — $STRATA_VAULT/projects/shop-api/_meta/divergence-inbox.yaml
   ```

   Une ligne correspond à une demande. À gauche de `↔` figure le document de planification, à droite la spécification
   associée ; `-` signifie qu'aucune spécification n'a été jointe. Le nombre en attente de la dernière ligne est le nombre
   de demandes pas encore jugées. `--all` affiche aussi les demandes déjà jugées, et `"$STRATA_PYTHON" "$STRATA_KIT/kb" divergence count --project shop-api`
   n'affiche que le nombre en attente.

3. **Juger.** Choisissez l'un des quatre jugements et indiquez qui a jugé.

   | Jugement | Sens | Étape suivante |
   |---|---|---|
   | `consistent` cohérent | Le fichier a changé, mais le comportement décrit par la planification est le même | Aucune. Seule la date de revue change |
   | `doc_stale` document obsolète | C'est le code qui a raison | Aligner le document de planification ou la spécification as-built sur le code (`strata.kb-update`, `strata.spec`) |
   | `plan_gap` lacune de planification | La planification a omis ce cas | Demander au propriétaire de la planification de la compléter, puis, une fois la réponse reçue, corriger la planification avec `strata.spec` |
   | `impl_defect` défaut d'implémentation | C'est le code qui a tort | Ouvrir une tâche de correction de bogue qui aligne l'implémentation sur la planification (`strata.order`) |

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" divergence judge --project shop-api DV-1 \
       --as impl_defect --by alice --note "à traiter dans une tâche de bogue sur le remboursement des frais de livraison"
   ```

   ```text
   DV-1 판정: 구현 결함 (alice, 2026-12-07) — 다음: 구현을 기획에 맞추는 버그 태스크를 연다 — strata.order
   ```

   Le « 다음 » (suite) en fin de sortie correspond à la dernière colonne du tableau ci-dessus. Le jugement seul ne termine
   pas le travail : ouvrez ensuite ce qui y est indiqué.

4. **Corriger l'état d'implémentation du document de planification.** Le jugement ne fait que passer le champ
   `implementation.reviewed` du document de planification à la date du jour. `implementation.status` (implémenté,
   implémenté en partie, différent de la planification, etc.) est corrigé par l'agent en fonction du jugement, à l'étape de
   revue d'implémentation de `strata.spec`. Dans l'exemple ci-dessus, `diverged` reste la bonne valeur tant que le défaut
   d'implémentation n'est pas corrigé.

### Comment un jugement lève la demande de re-vérification

Si un seul jugement suffit pour que la même question ne revienne pas, c'est grâce à la date de revue.

- Pour une planification marquée comme implémentée (`implementation.status: implemented`), si le code que possède sa
  spécification change pendant la période du contrôle (par défaut, depuis le jour où la session a commencé), le contrôle
  de couverture émet une ligne « 구현됨인데 코드가 바뀜 — 재대조 » (implémenté, mais le code a changé — re-vérifier).
- En revanche, une planification dont la date de revue (`implementation.reviewed`) est égale ou postérieure au début de
  cette période est considérée comme déjà comparée à ces changements, et elle est écartée. Comme le jugement avance cette
  date à aujourd'hui, la session suivante ne pose de questions que sur les nouveaux changements survenus après.
- Les lignes de re-vérification suivent le niveau `coverage` du projet. Si ce niveau est `default` ou `block`, une
  re-vérification non jugée empêche la clôture de la session.
- Les jugements restent tels quels dans le fichier des demandes. Quand le contrôle ajoute de nouvelles demandes au même
  fichier, il n'efface jamais un jugement écrit par une personne.

## Vérifier que c'est terminé

- `kb divergence count --project <p>` vaut 0, ou chaque demande restante a une personne désignée pour la juger.
- Le champ `implementation.reviewed` du document de planification jugé porte la date du jugement, et son
  `implementation.status` concorde avec le jugement.
- Pour un défaut d'implémentation, une tâche de bogue existe ; pour une lacune de planification, une demande a été envoyée
  au propriétaire ; pour un document obsolète, le document a été corrigé.

## À lire ensuite

- [Spécifications et convergence](../concepts/specs-and-convergence.md) — comment la planification, la spécification visée et
  la spécification as-built finissent par coïncider
- [Écrire la spécification d'une fonctionnalité](write-a-spec.md) — l'étape de revue d'implémentation, où l'on découvre les
  écarts pour la première fois
- [Faire monter de niveau](promote-a-grade.md) — décider si les demandes non jugées doivent empêcher la clôture de la session
