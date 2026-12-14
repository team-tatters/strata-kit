---
title: "8. Vérification"
sidebar: { order: 8 }
status: ready   # draft | ready — seules les pages ready sont publiées
translated_from: 214c6a448fe3
---

# 8. Vérification

## Ce que vous allez faire

À la leçon 7, le contrôle est passé avec `exit=0`. Ce n'est pas pour autant une raison de dire tout de suite « c'est fini ».
Dans cette leçon, vous regardez la skill `strata.verify` répondre par des preuves à la question « c'est fini ? ». Elle
vérifie deux choses.

- **La preuve est-elle toujours valable ?** Elle garde le résultat du contrôle dans un **fichier de preuve**, puis compare pour voir si les fichiers ont changé depuis.
- **Chaque fichier modifié a-t-il une spécification propriétaire ?** Elle lance la **porte de couverture** (un contrôle qui met en regard les fichiers modifiés et les spécifications qui en sont propriétaires). Un fichier se révèle sans spécification propriétaire, et l'on écrit une spécification pour combler ce manque.

À la fin de la leçon, vous saurez lire de quelles preuves est fait le rapport « terminé » d'un agent.

## À vous de jouer

```text
> C'est fini ?
```

Avant de répondre « c'est fini », l'agent passe à `strata.verify`. Il commence par relancer le contrôle de la leçon 7 au
moyen de l'**enregistreur** (`verify_evidence.py record`). L'enregistreur exécute la commande telle quelle et consigne dans
`.strata/local/verify/<session>.yaml` le code de sortie, la fin de la sortie et les hachages de contenu des fichiers touchés
(des empreintes calculées à partir du contenu des fichiers). Ensuite, `check` vérifie que cette preuve correspond toujours
aux fichiers actuels.

```sh
$ cd ~/workspace/shop-docs
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/verify_evidence.py" record \
    --files docs/refund.md tests/check_refund_doc.py -- python3 tests/check_refund_doc.py
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/verify_evidence.py" check
```

Il vérifie ensuite que chaque fichier modifié a une spécification propriétaire. La porte lit l'index de recherche du vault ;
on reconstruit donc d'abord l'index.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" build-index --project shop-docs
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" coverage-gate --project-dir .
```

## Ce que vous devez voir

### La preuve

Voici la sortie de `record`. La première ligne donne l'emplacement du fichier de preuve et le code de sortie ; en dessous
figure la sortie du contrôle telle quelle.

```text
evidence: ~/workspace/shop-docs/.strata/local/verify/session-2026-12-07-refund-policy.yaml (exit 0)
ok   AC1 질문 제목 다섯 개 이상
…
5/5 통과
```

La sortie de `check` tient en une ligne.

```text
passed · fresh · 2026-12-07T13:46:53+00:00 · python3 tests/check_refund_doc.py
```

`passed · fresh` signifie que le contrôle est passé et que les fichiers n'ont pas changé depuis l'enregistrement. Pour
essayer, ajoutez une ligne à la fin de `docs/refund.md` et relancez `check` : la preuve est signalée comme périmée (code de
sortie 1).

```text
passed · stale: docs/refund.md · 2026-12-07T13:46:53+00:00 · python3 tests/check_refund_doc.py
```

Après `stale` s'affiche le fichier qui a changé. Supprimez la ligne ajoutée : le hachage de contenu redevient identique à
l'enregistrement, et la preuve redevient `fresh`. Si vous avez réellement modifié le fichier, relancez le contrôle avec
`record`. La péremption d'une preuve se juge sur le contenu, pas sur les commits — un simple commit ne la rend pas périmée ;
un changement de contenu, si.

### La porte de couverture — premier passage

Voici la fin de la construction de l'index (« 검증: 경고 0 / 에러 0 », contrôle : 0 avertissement / 0 erreur). Ce qui
compte, c'est 0 erreur.

```text
  검증: 경고 0 / 에러 0
```

```text
커버리지 게이트 — shop-docs (since 2026-12-07)
  명세 없는 변경 코드 1 · 후보 0 · 새 명세 필요 1
  새 명세 필요 — tests/check_refund_doc.py 1
  변경 파일 21 · 소유 명세 0 · 미소유 소스 1 · 유도 노드 0
  WARN[advisory]: 미소유 표면 1건 (소유 명세 없음): tests/check_refund_doc.py — 명세 생성 또는 covers 확장
```

C'est le premier résultat de la porte. Regardez la ligne « 새 명세 필요 » (nouvelle spécification nécessaire) : parmi les
sources modifiées aujourd'hui, `tests/check_refund_doc.py` n'a pas de spécification propriétaire. Le point « aucune
spécification propriétaire » noté dans la liste des écarts de la leçon 5 refait surface ici. `WARN[advisory]` est un niveau
qui se contente d'informer, sans bloquer le travail ([Contrôles et niveaux](../../concepts/grades-and-checks.md)).

### Écrire la spécification propriétaire

Avec la skill `strata.kb-update`, l'agent écrit dans le vault une **[spécification de la forme réalisée](../../glossary.md)**
(un document de connaissance qui décrit ce qui a effectivement été construit). Le champ `covers` de son en-tête indique les
chemins dont cette spécification est propriétaire. `tests/` doit y figurer pour que la porte trouve le propriétaire du
fichier ci-dessus.

```yaml
---
title: "환불 안내 문서"
type: specification
project: shop-docs
status: active
nodes: ["refund"]
created: 2026-12-07
sources:
  - "planning/refund-2026-12/spec.md (바라는 명세)"
  - "[[DEC-2026-12-07-01]]"
  - "오더 2026.12.07-01 (tasks/2026.12.07/01-refund-faq/)"
covers:
  paths: ["docs/", "tests/"]
---
```

Le fichier se trouve à `projects/shop-docs/knowledge-base/domain/refund-guide.md`, et son corps présente dans un tableau la
réponse à chaque question et son fondement (la décision et les règles du PRD). Côté planification, le bloc `implementation`
de `prd.md` et de `spec.md` est modifié en `status: implemented`, `spec: knowledge-base/domain/refund-guide.md`, pour
indiquer que la planification a été implémentée au travers de cette spécification. On reconstruit ensuite l'index et on
relance la porte. Cette fois, elle doit afficher « 명세 없는 변경 코드 0 » (0 code modifié sans spécification).

```text
커버리지 게이트 — shop-docs (since 2026-12-07)
  명세 없는 변경 코드 0 · 후보 0
  변경 파일 21 · 소유 명세 1 · 미소유 소스 0 · 유도 노드 1
  소유: [[refund-guide]] refund — 갱신됨 (updated 2026-12-07)
  WARN[advisory]: nodes 누락: refund — 세션 frontmatter nodes 에 추가
```

L'avertissement restant signifie « inscrivez le nœud de sujet `refund` dans la passation de cette session » ; la passation
s'en charge à la leçon 9. Vous pouvez aussi demander directement qui est propriétaire de chaque fichier. Les deux fichiers
appartiennent à la spécification qui vient d'être écrite.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" coverage resolve docs/refund.md tests/check_refund_doc.py
docs/refund.md
  refund                               projects/shop-docs/knowledge-base/domain/refund-guide.md  [paths:docs/]  updated=2026-12-07
tests/check_refund_doc.py
  refund                               projects/shop-docs/knowledge-base/domain/refund-guide.md  [paths:tests/]  updated=2026-12-07
```

### La réponse de l'agent

Pour chaque point vérifié, l'agent présente dans un tableau la commande et le résultat qui servent de fondement, et termine
sa réponse par un verdict sur la possibilité de continuer (go). Le tableau se lit ainsi : critères d'acceptation vérifiés
par le contrôle de preuve, spécification propriétaire vérifiée par la porte, commits des enregistrements de décision
vérifiés ; le point restant — un contrôle du dossier de planification dans un contexte neuf — est laissé en cours dans la
passation.

```text
| 항목 | 증거 | 상태 |
| AC1–AC5 | verify_evidence check: passed · fresh · python3 tests/check_refund_doc.py | 검증됨 |
| 바뀐 파일의 소유 명세 | coverage-gate: 명세 없는 변경 코드 0 | 검증됨 |
| 결정 레코드 커밋 | decision check-uncommitted: 미커밋 없음 | 검증됨 |
진행 가능(go). 남은 것: 기획 묶음의 새 컨텍스트 검사 — 핸드오프에 진행 중으로 남깁니다.
```

Vérification : c'est bon si `check` affiche `passed · fresh`, si la porte affiche « 명세 없는 변경 코드 0 », et si la
réponse de l'agent se termine par un tableau de preuves et un verdict sur la possibilité de continuer.

## Ce qui s'est passé

- **La preuve est consignée au moment où l'on lance le contrôle, et comparée au moment où l'on affirme.** « C'est passé tout
  à l'heure » devient faux si des fichiers ont changé depuis. `check` détecte ce changement grâce aux hachages de contenu.
  Le fichier de preuve est lu par la même session après un [compactage](../../glossary.md) (quand l'application raccourcit
  une longue conversation), comme par la session suivante.
- **Une preuve doit être un test commité.** Une commande lancée une fois puis oubliée n'est qu'une vérification manuelle.
  C'est pourquoi la leçon 7 a fait du script de contrôle une tâche et l'a placé dans le dépôt. Un point qui ne repose que
  sur une vérification ponctuelle est « non vérifié », et le verdict est de ne pas continuer.
- **Tout code modifié doit avoir un document qui en est propriétaire.** C'est ce qu'impose la carte must (une règle que ce
  projet respecte toujours) `rec.kb.covers-owner`. Ce n'est que si une spécification est propriétaire d'un chemin via
  `covers` que la porte pourra signaler « cette spécification doit être mise à jour » quand ce chemin changera plus tard.
  Sans spécification propriétaire, le code modifié s'éloigne de sa documentation sans que personne ne s'en aperçoive.
- **Planification, spécification et code sont désormais reliés.** Le `implementation.spec` du PRD pointe vers la
  spécification, et le `covers` de la spécification pointe vers les fichiers. Ainsi, en partant d'un fichier modifié, vous
  pouvez remonter cette chaîne jusqu'à la planification.
- Si votre question ne porte pas sur une tâche mais sur « strata fonctionne-t-il correctement dans ce projet ? », utilisez
  `"$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/doctor.py" .`. C'est un contrôle en lecture seule qui range ses constats en trois groupes : ce
  qui bloque, ce qui demande une justification, et ce qui est donné à titre indicatif.

## En cas de blocage

| Ce que vous voyez | Que faire |
|---|---|
| `stale: <fichier>` | Ce fichier a changé après l'enregistrement. Relancez le contrôle avec `record` |
| `failed` ou absence de preuve (exit 2) | Tant qu'un point échoue, on ne peut pas continuer. Corrigez, puis relancez avec `record` |
| `covers.paths 파일 단위 금지: '…'` (chemins au niveau fichier interdits) | Indiquez des dossiers, pas des fichiers, dans `covers.paths` (`tests/`). Pour ne confier qu'un seul fichier, indiquez le dossier qui le contient ou utilisez `symbols` |
| `W …: type 'planning' 에 '…' 필드 필수` (champ obligatoire pour le type planning) ou `E …: status '…' 는 허용 집합 밖` (statut hors de l'ensemble autorisé) lors de la construction de l'index | Un champ requis manque dans l'en-tête d'un document de planification, ou la valeur du statut est fausse. Le statut d'un document de planification est l'un de `requested`, `planned`, `in-progress`, `on-hold`, `realized` et `archived` |
| `명세 없는 변경 코드 N` (code modifié sans spécification) ne descend pas à 0 | Écrivez une spécification propriétaire de ces chemins (`strata.kb-update`), ou élargissez le `covers` d'une spécification existante |

## Leçon suivante

[9. Passation](09-handoff.md) — la vérification étant faite, consigner le travail du jour et ce qui reste sous une forme que
la session suivante pourra lire, puis clore la session.
