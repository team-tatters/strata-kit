---
title: Spécifications et convergence
status: ready   # draft | ready — seules les pages ready sont publiées
translated_from: 85df8e7be0b4
---

# Spécifications et convergence

> Cette page s'adresse à ceux qui veulent savoir ce que signifie « le travail est terminé » dans strata-kit. Après l'avoir lue, vous saurez expliquer de quoi se chargent respectivement la planification, la spécification visée et la spécification de la forme réalisée, ce que la porte vérifie à la clôture d'une session, et qui décide quoi quand la planification et le code divergent.

## Résumé

strata-kit écrit « ce que l'on veut construire » et « ce qui est construit aujourd'hui » dans des documents distincts. En partant d'un document de planification, on écrit la **spécification visée** (exigences, critères d'acceptation, liste des différences) ; une fois le code construit, on consigne le résultat dans la **spécification de la forme réalisée** (as-built). La spécification de la forme réalisée inscrit dans son champ `covers` le code qu'elle décrit, et devient ainsi propriétaire de ce code.

Le travail est terminé quand les deux spécifications coïncident : c'est ce qu'on appelle la **convergence**. À la clôture d'une session, la porte de couverture cherche le code modifié sans document propriétaire, et quand la planification et l'implémentation ne concordent pas, une personne choisit l'un des quatre jugements. Si un résultat sur lequel la porte bloque reste non résolu, la session ne se clôt pas comme terminée ; cet état s'appelle no-go.

## Pourquoi c'est nécessaire

Quand une seule spécification contient à la fois les exigences et le comportement actuel, des fonctionnalités pas encore construites se lisent comme si elles existaient déjà, et les comportements modifiés après coup ne sont jamais reportés dans la spécification. Au bout de quelques mois, plus personne ne fait confiance à cette spécification.

Séparer les deux documents clarifie le rôle de chacun. La spécification visée parle de l'avenir et a rempli son office une fois l'implémentation terminée ; la spécification de la forme réalisée parle du présent et est mise à jour sur place chaque fois que le code change. Et comme la spécification de la forme réalisée possède le code, un outil peut détecter l'écart quand le code change sans que la spécification suive.

## Comment ça fonctionne

### La chaîne des trois documents

De la planification à l'implémentation, trois documents s'enchaînent. La dernière colonne du tableau indique quand et comment chacun est modifié.

| Document | Contenu | Emplacement | Mode de modification |
|---|---|---|---|
| Document de planification | Le texte de planification venu de l'extérieur (PRD, politique, ticket) | `planning/` dans le vault | Le texte source n'est jamais modifié ; seule la section finale « revue d'implémentation » est mise à jour |
| Spécification visée | Objectifs, périmètre, critères d'acceptation assortis de preuves, contraintes, liste des différences entre ce qui est voulu et ce qui existe | Le document de planification (les documents mis au propre du dossier de planification) | Modifiée quand les exigences changent |
| Spécification de la forme réalisée | Ce que le code fait réellement aujourd'hui | `knowledge-base/` dans le vault, type de document `specification` | Mise à jour sur place à chaque changement de code, en citant comme source la session d'où vient le changement |

Les documents pointent les uns vers les autres. Le champ `sources` de la spécification de la forme réalisée pointe vers le document de planification, et le champ `implementation.spec` du document de planification pointe vers la spécification de la forme réalisée.

### Posséder le code avec covers

La spécification de la forme réalisée inscrit dans `covers` les surfaces de code dont elle est la référence. Il y a quatre clés.

```yaml
covers:
  paths: ["service/order-api/src/main/kotlin/com/example/order/refund/"]   # chemin relatif au dépôt, correspondance partielle
  symbols: ["RefundCalculationService"]                                  # noms de classes et de fonctions
  endpoints: ["POST /v1/orders/{id}/refunds"]                            # méthode et préfixe de chemin
  tables: ["refund_items"]                                               # noms de tables
```

Une surface désigne ici une unité de code reconnaissable de l'extérieur (un chemin, un symbole, un endpoint, une table). Une surface est possédée par exactement un document. Un document qui se contente de la mentionner l'inscrit dans `related`, pas dans `covers`. Si cette distinction se brouille, un même fichier finit possédé par plusieurs documents, la porte devient du bruit et on l'ignore.

Une session qui modifie du code possédé met à jour le document correspondant ou, si la forme n'a pas changé, inscrit dans la trace de session `doc_change: none` avec une raison. Sans l'un ni l'autre, le changement reste comme dette documentaire.

### La revue d'implémentation

La revue d'implémentation consiste à noter, du côté du document de planification, dans quelle mesure la planification a été implémentée dans le code. Une session qui écrit ou modifie une spécification remplit, avant de se clore, le bloc `implementation` des documents de planification concernés. `status` reçoit le résultat de la revue sous la forme de l'une des valeurs ci-dessous.

| Valeur | Sens |
|---|---|
| `unreviewed` | Pas encore revu |
| `implemented` | Implémenté conformément à la planification |
| `partial` | Implémenté en partie seulement |
| `diverged` | L'implémentation diffère de la planification |
| `not-implemented` | Non implémenté |
| `superseded` | Remplacé par une autre planification |

Avec `partial` ou `diverged`, le tableau « revue d'implémentation » du document de planification doit comporter une ligne de différence par élément. Le `status` du document de planification (l'état de la planification elle-même : demandée, en cours, déployée…) et `implementation.status` sont deux axes distincts. Une planification déjà déployée peut différer du code, et c'est cela, `diverged`.

### Les quatre jugements d'écart

Quand la planification et le code diffèrent, c'est une personne qui décide quel côté a tort. L'agent se contente de rassembler les preuves et de déposer une demande de jugement avec `kb divergence add`. La personne choisit l'un des quatre jugements, et chacun a une suite définie.

| Jugement | Sens | Étape suivante |
|---|---|---|
| Cohérent | Le fichier a changé, mais le comportement décrit par la planification est le même | Aucune |
| Document obsolète | C'est le code qui a raison | Aligner la planification ou la spécification de la forme réalisée sur le code |
| Lacune de planification | La planification a omis quelque chose | Demander au propriétaire du document de planification (à défaut, à l'utilisateur) de la compléter |
| Défaut d'implémentation | C'est le code qui a tort | Ouvrir une tâche de correction de bogue |

Consigner le jugement fait passer le champ `implementation.reviewed` du document de planification à la date du jour ; le code modifié avant cette date ne déclenche donc plus de demandes de re-vérification de la même planification. La procédure se trouve dans [Juger un écart entre planification et implémentation](../guides/judge-a-divergence.md).

### Vérifier la convergence, et no-go

À la clôture d'une session, la passation exécute la porte de couverture (`kb coverage-gate`). La porte relie le code modifié pendant la session aux spécifications qui le possèdent et compte les changements qui n'ont ni propriétaire ni déclaration `doc_change`. Sa ligne de résultat (« 명세 없는 변경 코드 N · 후보 M », c'est-à-dire code modifié sans spécification N · candidats M) est reprise telle quelle dans la passation.

Si le niveau de la famille de règles de couverture est default ou block et qu'il reste des lignes non résolues (FAIL, BLOCK), une ligne no-go est placée en tête de la passation et la session ne se clôt pas comme terminée. Il faut soit écrire la spécification, soit laisser une dérogation avec une raison et une échéance, et indiquer dans la passation laquelle des deux vous avez choisie. Dans un projet qui n'a pas fixé de niveaux, la couverture est advisory et ne fait que signaler.

## Exemple

Voyons comment du code sans document propriétaire est repéré, et comment l'écriture d'une spécification règle le problème. Dans un projet où le niveau de couverture est default, si l'on ajoute du nouveau code de calcul de remboursement dans un dossier `refund` puis qu'on lance la porte, on obtient ceci (abrégé ; les messages de l'outil sont aujourd'hui en coréen). La ligne `등급 FAIL` est celle qui met la session en no-go.

```text
$ "$STRATA_PYTHON" "$STRATA_KIT/kb" coverage-gate --project-dir . --enforce
커버리지 게이트 — shop-api (since 2026-12-07)
  명세 없는 변경 코드 1 · 후보 0 · 새 명세 필요 1
  …
  새 명세 필요 — src/refund 1
  등급 FAIL   coverage new_spec:src/refund — 소유 명세 없는 변경 1개 — 명세를 쓰거나 사유·기한을 남긴다 (default: 사유·기한으로 덮어쓸 수 있음)
  …
```

La ligne `FAIL` indique que `src/refund` contient un changement sans spécification propriétaire, et qu'il faut écrire une spécification ou laisser une raison et une échéance. Après avoir écrit, dans un vault qui a le nœud de sujet `refund`, une spécification de la forme réalisée « 환불 계산 » (calcul du remboursement) avec `covers: {paths: ["src/refund/"]}` et reconstruit l'index, la même commande trouve un propriétaire et la ligne d'échec disparaît.

```text
  명세 없는 변경 코드 0 · 후보 0
  변경 파일 3 · 소유 명세 1 · 미소유 소스 0 · 유도 노드 1
  소유: [[refund]] refund — 갱신됨 (updated 2026-12-07)
```

Les commandes du kit de cette page s'écrivent `"$STRATA_PYTHON" "$STRATA_KIT/…"`. Une session Claude Code avec le plugin définit les deux ; hors session, `sh <plugin>/hooks/run.sh where` les affiche ([Installation](../getting-started/01-install.md)).

## Idées reçues

- **« Si l'on écrit la spécification, le code en est généré. »** Certains outils régénèrent le code à partir d'une spécification, mais strata-kit met à jour sur place la spécification de la forme réalisée sur une base de code existante. C'est pourquoi il ne suppose pas la convergence : il la vérifie avec la porte.
- **« On note aussi le travail à venir dans la spécification de la forme réalisée. »** Les exigences futures vont dans la spécification visée. Écrire l'avenir dans la spécification de la forme réalisée fait passer pour existantes des fonctionnalités qui n'existent pas encore.
- **« Tous les documents liés vont dans covers. »** covers exprime la propriété, et une surface n'a qu'un propriétaire. Les mentions vont dans `related`.
- **« L'agent peut juger l'écart et corriger lui-même. »** C'est une personne qui juge quel côté a tort. Si l'agent choisit, l'intention de la planification risque de se plier en silence au code.
- **« Un refactoring oblige aussi à modifier la spécification. »** Si le comportement n'a pas changé, `doc_change: none` avec une raison suffit.

## Documents liés

Cette page développe le quatrième principe de [Vue d'ensemble](overview.md). La façon dont se fixe le niveau de la porte de couverture est décrite dans [Contrôles et niveaux](grades-and-checks.md). Pour essayer par vous-même, passez aux documents ci-dessous.

- [Écrire la spécification d'une fonctionnalité](../guides/write-a-spec.md) — la procédure pour écrire une spécification visée à partir d'une planification
- [Juger un écart entre planification et implémentation](../guides/judge-a-divergence.md) — la procédure à suivre quand une demande de jugement vous parvient
- [Format des documents](../reference/document-format.md) — le format des champs de métadonnées comme `covers` et `implementation`
