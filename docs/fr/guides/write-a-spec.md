---
title: Écrire la spécification d'une fonctionnalité
status: ready   # draft | ready — seules les pages ready sont publiées
translated_from: 2e5e9d375632
---

# Écrire la spécification d'une fonctionnalité

## Résumé

Cette page s'adresse à vous si vous avez arrêté une fonctionnalité à construire et voulez la traduire en une
spécification qu'un agent peut implémenter. À la fin, vous saurez mettre en ordre la source de planification, écrire des
critères d'acceptation accompagnés de leurs preuves et, une fois l'implémentation terminée, laisser la spécification qui
est propriétaire du code. Pourquoi il existe trois documents distincts est expliqué dans
[Spécifications et convergence](../concepts/specs-and-convergence.md).

Une fonctionnalité passe par trois documents. Le **document de planification** met en ordre une source de planification
venue de l'extérieur ; la **spécification visée** s'écrit à l'intérieur de ce document de planification (objectifs,
périmètre, critères d'acceptation avec leurs preuves, contraintes, questions ouvertes, et liste des écarts avec l'existant) ;
la **spécification de la forme réalisée** (spécification as-built) décrit le comportement actuel une fois
l'implémentation terminée. Le bloc `implementation` du document de planification pointe vers la spécification de la forme
réalisée, et celle-ci est propriétaire, par `covers`, du code qu'elle décrit. Grâce à ce chaînage, quand du code change,
les contrôles trouvent quelle spécification et quelle planification doivent être réexaminées.

## Prérequis

- Une source de planification : notes de réunion, ticket, document exporté d'un outil de planification, note d'idée —
  n'importe laquelle.
- La place du projet dans le vault (`$STRATA_VAULT/projects/<p>/`) et la liste des nœuds de sujet
  ([glossaire](../glossary.md)) de ce projet (`_meta/toc.yaml`).
- L'emplacement des documents de forme réalisée du domaine que touche cette fonctionnalité, s'il y en a. Sinon, vous en
  écrirez un nouveau à la dernière étape.

Les commandes du kit de cette page s'écrivent `"$STRATA_PYTHON" "$STRATA_KIT/…"`. Une session Claude Code avec le plugin définit les deux ; hors session, `sh <plugin>/hooks/run.sh where` les affiche ([Installation](../getting-started/01-install.md)).

## Étapes

1. **Si la source est brute, mettez-la en ordre dans un dossier de planification.** Dites à l'agent « organise ceci en
   document de planification » : la skill `strata.planning` s'en charge. Le résultat est un dossier unique,
   `planning/<dossier>/`.

   | Emplacement | Contenu |
   |---|---|
   | `source/` | Le texte source. Il n'est jamais modifié |
   | `audit/facts.md` | La source découpée en un fait par ligne |
   | `audit/coverage.md` | La destination de chaque fait (telle règle d'un document mis au propre, un défaut, le code, le contexte, un doublon, hors périmètre, etc.) |
   | `*.md` directement dans le dossier | Les documents mis au propre (PRD, spécification technique). Ce sont les seuls que l'agent lit |

   Les documents mis au propre ne contiennent pas d'expressions de code comme des tables, des classes ou des chemins
   d'API. Ces faits-là sont envoyés vers `code` dans la table de correspondance. Une fois l'écriture finie, lancez le
   contrôle pour vérifier qu'aucun fait n'est resté sans destination ni n'a été compté deux fois.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" planning check "$STRATA_VAULT/projects/shop-api/planning/refund-v2"
   ```

   ```text
   refund-v2: 사실 2행 · 대조표 2행
     묶음 전체에서 답하지 않은 축: 동일성, 소멸, 충돌 (참고)
     문제 없음
   ```

   Une dernière ligne « 문제 없음 » (aucun problème) signifie que le contrôle est passé. Les axes de la ligne du milieu
   sont ceux des cinq questions auxquelles une règle doit répondre (identité, temps, dérivation, extinction, conflit)
   auxquels aucun fait du dossier ne répond ; ils sont signalés pour information seulement et ne font pas échouer le
   contrôle.

   `"$STRATA_PYTHON" "$STRATA_KIT/kb" planning impact <dossier>` écrit dans `audit/impact.md` les spécifications, le code, les
   décisions et les autres planifications rattachés aux mêmes nœuds de sujet, pour montrer si cette planification entre
   en collision avec du travail existant. Si la source est déjà un unique document de planification mis en ordre, sautez
   cette étape.

2. **Écrivez la spécification visée.** Dites « écris les critères d'acceptation » : la skill `strata.spec` lit le document
   de planification et les documents de forme réalisée liés, et inscrit dans le document de planification :

   - les objectifs et le périmètre (ce qui est inclus et ce qui est exclu) ;
   - les critères d'acceptation. Chaque critère indique ce qui le prouve (un nom de test, la sortie d'une commande, un
     écran). Un critère dont vous ne pouvez pas nommer la preuve n'est pas encore un critère ;
   - les contraintes issues des cartes et du registre de contraintes ;
   - les questions ouvertes, et qui doit répondre à chacune.

3. **Écrivez les écarts avec l'existant.** Écrivez une ligne pour chaque point où ce que vous voulez diffère du
   comportement actuel. Gardez la liste même s'il n'y a aucun écart, en écrivant « aucun ». Un critère qui ne peut être
   tranché que par une nouvelle décision d'architecture n'est pas tranché ici : marquez-le et passez-le à
   [Consigner une décision](record-a-decision.md).

4. **Remplissez le bloc de revue d'implémentation.** Pour chaque document de planification écrit ou modifié pendant
   cette session, remplissez `implementation` dans son frontmatter.

   ```yaml
   implementation:
     status: partial              # implemented · partial · diverged · not-implemented · superseded
     reviewed: 2026-12-07         # date de la revue
     spec: "[[kb-shop-api-refund]]"   # la spécification de la forme réalisée, propriétaire du code de cette fonctionnalité
   ```

   Ne laissez jamais `status` à `unreviewed`. Si aucune spécification n'est encore propriétaire du code, ne laissez pas
   `spec` vide en silence : écrivez dans la liste des écarts une ligne disant « aucune spécification n'est propriétaire de
   ce code ». Le contrôle de couverture remonte `spec` à partir du code modifié pour trouver la planification ; une
   planification sans `spec` est donc invisible pour le contrôle. Dans le tableau `## 구현 검토` (revue d'implémentation)
   en fin de corps, écrivez pour chaque élément ce que disait la planification, ce que fait l'implémentation, l'écart
   (aucun, différent, non implémenté) et la preuve.

5. **Implémentez.** Une fois la spécification visée approuvée, `strata.order` la découpe en tâches et
   `strata.build-task` les implémente une par une. Les preuves inscrites dans les critères d'acceptation deviennent telles
   quelles les preuves de l'achèvement.

6. **Écrivez la spécification de la forme réalisée.** Une fois l'implémentation terminée, décrivez le comportement actuel
   dans un document de connaissance. N'écrivez pas des exigences futures comme si elles étaient implémentées. Ce document
   est un document `type: specification` sous `knowledge-base/`, et il déclare par `covers` les surfaces de code dont il
   fait foi.

   ```yaml
   ---
   title: "Remboursement partiel"
   id: kb-shop-api-refund
   type: specification
   project: shop-api
   status: active
   nodes: ["orders.refund"]
   sources: ["[[session-2026-12-07-refund-partial]]"]
   covers:
     paths: ["src/main/kotlin/com/example/order/refund/"]
     symbols: ["RefundCalculationService"]
     endpoints: ["POST /v1/orders/{id}/refunds"]
     tables: ["refund_items"]
   created: 2026-12-07
   ---
   ```

   Les quatre clés de `covers` sont des préfixes de chemin, des noms de classes et de fonctions, des préfixes
   `METHOD chemin`, et des noms de tables. Indiquez des unités qui restent stables quand on les déplace, comme des paquets
   et des modules, et non des fichiers un par un ; une surface n'a qu'un seul document propriétaire. Un document qui se
   contente de mentionner le code utilise `related` au lieu de `covers`. Quand ce code change plus tard,
   `strata.kb-update` met ce document à jour sur place ou, si la forme n'a pas changé, laisse `doc_change: none` et une
   raison dans la trace de session.

## Vérifier que c'est terminé

- Chaque critère d'acceptation de la spécification visée a sa preuve, et il y a une liste des écarts et des questions
  ouvertes (avec qui doit y répondre).
- Le `implementation.status` du document de planification n'est pas `unreviewed`, et `spec` pointe vers la
  spécification de la forme réalisée, ou la liste des écarts contient une ligne disant qu'aucune spécification n'est
  propriétaire du code.
- Si vous avez écrit un dossier de planification, `kb planning check` renvoie « 문제 없음 » (aucun problème).
- À la clôture de la session, la ligne de résumé du contrôle de couverture (`kb coverage-gate`, que la passation lance
  aussi) indique « 명세 없는 변경 코드 0 » (code modifié sans spécification : 0).

## À lire ensuite

- [Spécifications et convergence](../concepts/specs-and-convergence.md) — pourquoi les trois documents sont distincts et comment ils finissent par concorder
- [Juger un écart entre planification et implémentation](judge-a-divergence.md) — quand la revue d'implémentation fait apparaître un écart
- [Format des documents](../reference/document-format.md) — tous les champs du frontmatter
