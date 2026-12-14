---
title: Passation et reprise
status: ready   # draft | ready — seules les pages ready sont publiées
translated_from: d01c864bfe87
---

# Passation et reprise

## Résumé

Cette page s'adresse à vous si vous clôturez une session avec un agent, ou si vous voulez reprendre le lendemain une
session close. À la fin, vous saurez laisser une passation à partir de laquelle la session suivante peut continuer telle
quelle, et vérifier que la nouvelle session est bien revenue au même point.

Quand vous clôturez une session, laissez une passation dans le vault. Une passation est écrite pour que la session
suivante, qui ne connaît pas cette conversation, puisse continuer telle quelle : ce qui a été fait et ses preuves, ce qui
reste inachevé et ce qui le bloque, les décisions consignées, et ce à quoi faire attention ensuite. Chaque élément
inachevé porte toujours **ce qui le bloque** et **ce qui le débloquera**. Au démarrage, la session suivante lit dans
l'en-tête la dernière passation et la prochaine action, et repart de là. Quand la conversation s'allonge et que
l'application la raccourcit par compactage, un hook a écrit l'état d'avancement dans un fichier juste avant, si bien que
la session revient de la même manière.

## Prérequis

- Un projet dont les consignes ont été générées, et `STRATA_VAULT`.
- Les preuves de ce qui a été fait pendant cette session (sortie des tests, fichiers modifiés) et les id des décisions
  consignées.

Les commandes du kit de cette page s'écrivent `"$STRATA_PYTHON" "$STRATA_KIT/…"`. Une session Claude Code avec le plugin définit les deux ; hors session, `sh <plugin>/hooks/run.sh where` les affiche ([Installation](../getting-started/01-install.md)).

## Étapes

1. **Demandez une passation.** Dites « passation » ou « clôture la session » à l'agent, et la skill `strata.handoff` s'en
   charge. La skill crée d'abord le squelette de la passation (un fichier vide qui ne contient que les titres de section)
   et lance en même temps les contrôles de fin de session. Vous pouvez aussi faire la même chose directement avec la
   commande.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" handoff refund-partial "calcul du remboursement partiel"
   ```

   ```text
   clean — ~/workspace/shop-api/.strata/decisions 미커밋 레코드 없음
   커버리지 게이트 — shop-api (since 2026-12-07)
     명세 없는 변경 코드 0 · 후보 0
     …
   📝 핸드오프 생성: $STRATA_VAULT/projects/shop-api/sessions/session-2026-12-07-refund-partial.md
   핸드오프는 vault(Tier V)에 작성됩니다 — 프로젝트 repo 커밋 불필요.
   Builder가 내용을 채운 뒤 vault 동기화가 실행됩니다.
   링크 검사: 전체 위반 0건 (없음) · … · 새 위반 0건 · 고쳐짐 0건
   ✅ 핸드오프 준비 완료
   ```

   Le premier argument est un nom en kebab-case, le second le sujet. La première ligne dit s'il reste des enregistrements de décision non commités (`clean` : aucun) ; ensuite, trois choses sont à lire dans la sortie. La ligne de
   la porte de couverture vous dit si du code a changé sans spécification, la ligne de création où le squelette a été
   écrit, et la ligne de contrôle des liens si cette session a cassé des liens entre documents. « Tier V » désigne une
   trace côté vault, d'où la précision qu'aucun commit n'est nécessaire dans le dépôt de code
   ([glossaire](../glossary.md)). Le squelette est écrit dans `sessions/`, et `sessions/latest.md` pointe vers lui.

2. **Remplissez les sections.** Le squelette compte sept sections, chacune étant un bloc YAML.

   | Section | Ce qu'on y écrit |
   |---|---|
   | Terminé | Le travail achevé, les fichiers créés et modifiés, si les tests passent |
   | En cours | Pour chaque élément inachevé, `blocker` (ce qui le bloque) et `unblocked_by` (ce qui le débloquera), et les prochaines étapes |
   | Décisions | Uniquement les id des décisions consignées pendant cette session. Le contenu fait foi dans les enregistrements |
   | Raisonnement | Ce qui a été demandé à la personne et sa réponse, les jugements renversés et pourquoi |
   | Faits et hypothèses | Les faits confirmés (et ce qui les a confirmés), les suppositions non confirmées, les hypothèses écartées et pourquoi |
   | Points d'attention | Les avertissements dont la session suivante a besoin. Si du code a changé sans que sa spécification soit mise à jour, la raison aussi |
   | next_session | Le nom du fichier de la session suivante, ou `none` avec la raison. On ne clôture jamais en le laissant vide |

   N'écrivez pas d'élément en suspens qui dit seulement « en attente ». Si vous ne savez pas ce qu'il attend, l'élément ne
   fait que passer d'une session à l'autre.

   ```yaml
   in_progress:
     - description: "règle de remboursement des frais de port"
       blocker: "on ne sait pas si le prestataire de paiement accepte l'annulation partielle des frais de port"
       unblocked_by: "quand alice rapporte la réponse du prestataire"
       next_steps: ["consigner une décision selon la réponse", "ajouter des tests du calcul de remboursement"]
   ```

   Quand vous terminez la session parce que la conversation a dépassé le seuil d'alerte de tokens, ou parce que la même
   hypothèse a bloqué deux fois, la section des faits et hypothèses doit être remplie. C'est ce qui évite à la session
   suivante de reprendre une hypothèse déjà écartée.

3. **Traitez les contrôles de fin de session.** Si le contrôle de couverture signale du code modifié sans spécification,
   mettez à jour la spécification à laquelle appartient ce code, ou écrivez `doc_change: none` et `doc_change_reason`
   dans le frontmatter de la passation pour déclarer que la forme n'a pas changé et qu'aucun document n'a donc été mis à
   jour. Si le niveau du contrôle est `default` ou `block` et qu'une ligne d'échec apparaît, un « no-go » est placé en
   tête de la passation et la session ne se clôt pas comme terminée. Écrivez alors la spécification, ou laissez une
   dérogation avec une raison et une échéance, puis indiquez dans la passation lequel des deux vous avez choisi. Les
   niveaux et les dérogations sont traités dans [Faire monter de niveau](promote-a-grade.md).

4. **Publiez.** La skill ne commite dans le vault que les chemins écrits par cette session, et indique fidèlement si le
   push a réussi. Dans un projet embedded, les enregistrements de décision doivent être commités à part, côté dépôt.

5. **(Si plusieurs sessions partagent une trace) clôturez le ledger.** Quand plusieurs sessions se partagent un ordre,
   l'avancement va dans un ledger de session partagé (un fichier d'avancement auquel plusieurs sessions ajoutent tour à
   tour). Quand vous le clôturez, désignez toujours la session suivante, et vérifiez avec `validate` qu'aucun champ ne
   manque.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" ledger close <fichier ledger> --next <fichier de la session suivante|none> --reason "<raison>"
   "$STRATA_PYTHON" "$STRATA_KIT/kb" ledger validate <fichier ledger>
   ```

### Comment la session suivante reprend

Quand vous ouvrez une nouvelle session, l'en-tête s'affiche en premier. Deux de ses lignes concernent la reprise.

- `next action:` — la prochaine action, lue dans le fichier actif de cette session (`.strata/local/active/`). S'il n'y a
  pas de fichier actif, la ligne le dit.
- `resume:` — l'emplacement de la dernière passation (`sessions/latest.md`). S'il n'y a ni passation ni fichier actif,
  elle indique de consulter les fichiers de notes du dépôt, `git log` et les branches avant de poser des questions.

La skill d'entrée (`using-strata`) affiche cet en-tête tel quel et oriente le travail suivant vers la skill adéquate. Il
vous suffit de dire « continue ».

### Quand un compactage a lieu

Juste avant que le harnais (une application d'agent comme Claude Code) raccourcisse une conversation devenue longue, le hook de pré-compactage du plugin (`kb pre-compact`) écrit
l'emplacement du fichier actif courant et l'index des décisions dans `.strata/local/last-compaction.yaml`. Ce hook ne
bloque jamais le compactage. Une fois le compactage terminé, l'en-tête revient sous la forme d'une courte note de
restauration (« restored after compaction » et la prochaine action), et l'agent retrouve l'état d'avancement dans ce
fichier. C'est pourquoi l'état doit vivre dans des fichiers, pas dans la conversation. Si la session est devenue assez
longue pour que les compactages se répètent, mieux vaut faire une passation à une frontière de tâche et ouvrir une
nouvelle session.

## Vérifier que c'est terminé

- `$STRATA_VAULT/projects/<p>/sessions/latest.md` pointe vers cette passation.
- Chaque élément en cours a `blocker` et `unblocked_by`, et `next_session` n'est pas vide.
  `"$STRATA_PYTHON" "$STRATA_KIT/kb" ledger validate <fichier de passation>` affiche `✅ valid 핸드오프`. Si un élément en cours
  n'a pas ces deux champs, la commande affiche `❌ invalid 핸드오프` et désigne cet élément.
- La section des décisions contient les id de toutes les décisions consignées pendant cette session.
- Quand vous ouvrez une nouvelle session, la ligne `resume:` de l'en-tête pointe vers cette passation.

## À lire ensuite

- [Votre première session](../getting-started/03-first-session.md) — comment lire l'en-tête
- [Où vivent les traces](../concepts/where-records-live.md) — pourquoi le fichier actif est local et la passation dans le vault
- [Consigner une décision](record-a-decision.md) — comment obtenir les id à inscrire dans les décisions de la passation
- [Faire monter de niveau](promote-a-grade.md) — quand le contrôle de fin de session donne un no-go
