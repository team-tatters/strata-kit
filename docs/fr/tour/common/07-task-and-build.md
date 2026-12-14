---
title: "7. Tâches et construction"
sidebar: { order: 7 }
status: ready   # draft | ready — seules les pages ready sont publiées
translated_from: 96070cb2667a
---

# 7. Tâches et construction

## Ce que vous allez faire

Grâce aux leçons 5 et 6, la spécification et la décision sont en place. Il s'agit maintenant de les transformer en travail
concret. La skill `strata.order` découpe la spécification en un **[ordre](../../glossary.md)** (une instruction de travail)
et en **tâches** à l'intérieur de cet ordre (un travail qu'un worker termine d'une traite), et la skill `strata.build-task`
termine les tâches une à une.

Une tâche est rédigée pour qu'un worker qui ignore tout de cette conversation puisse l'exécuter sans poser de question.
C'est pourquoi chaque tâche indique une couche dans laquelle travailler, les fichiers à toucher, les contraintes à respecter
et la commande qui prouve qu'elle est terminée. À la fin de la leçon, `docs/refund.md` aura pris la forme de questions
fréquentes, et un script de contrôle qui le vérifie se trouvera dans le dépôt.

## À vous de jouer

```text
> Découpe le travail d'après la spécification.
```

L'agent passe à `strata.order`, car c'est le premier candidat parmi les skills qui suivent la rédaction d'une spécification
(vous pouvez le vérifier avec `kb skills next strata.spec`). Comme il n'y a que deux tâches et un seul objet, la page d'aide,
il choisit le **mode inline** — toutes les tâches sont écrites dans le seul fichier d'ordre, sans fichiers de tâche séparés.
L'ordre est placé dans le vault, à `projects/shop-docs/tasks/2026.12.07/01-refund-faq/_order.yaml`.

Avant de commencer, l'agent **réserve** l'ordre. Réserver, c'est inscrire dans le fichier d'ordre que « cet ordre est en
cours de traitement par cette session, sur cette machine ». Si une autre machine ou une autre session le détient déjà, la
commande s'arrête là ; on évite ainsi qu'un même travail soit mené à deux endroits à la fois.

```sh
$ cd ~/workspace/shop-docs
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" order claim 2026.12.07-01
```

Ensuite, vous confiez les tâches l'une après l'autre.

```text
> Commence par task-01.
```

## Ce que vous devez voir

### L'ordre

Voici l'ordre écrit par l'agent. Trois endroits sont à regarder : `acceptance` reprend tels quels les critères
d'acceptation de la spécification ; `constraints` ne contient que la contrainte extraite à la leçon 6 et les cartes qui
concernent ce travail ; et chaque tâche a un `verify` (la commande qui confirme qu'elle est terminée) et un `done_when` (la
condition pour la considérer comme finie).

```yaml
order:
  id: "2026.12.07-01"
  title: "환불 안내 문서를 자주 묻는 질문 형식으로 다시 쓰기"
  mode: "inline"
  mode_reason: "태스크 둘, 관심사 하나(환불 안내 문서)라 태스크 파일을 따로 두지 않고 이 파일에 적는다"
  status: "planned"
  spec: "[[projects/shop-docs/planning/refund-2026-12/spec]]"
  decisions:
    - "DEC-2026-12-07-01 — 환불 신청 기한은 결제일부터 14일"
  acceptance:
    - "AC1 문서에 질문 제목(## Q.)이 다섯 개 이상 있다"
    - "AC2 기한 질문의 답이 14일이다"
    # … AC3–AC5 repris tels quels de la spécification
  constraints:
    - "CON-shop-docs-001 — 안내 문서의 기한은 결정 레코드의 일수(14일)와 같다"
    - "rec.process.confirm-before-state-change — 커밋 전에 바꿀 파일과 되돌리는 법을 보이고 확인받는다"
    - "rec.verify.evidence-not-impression — 완료는 검사 출력과 종료 코드로 보고한다"
  tasks:
    - id: "task-01"
      title: "검사 — 안내 문서가 AC1–AC5 를 답하는지 확인하는 스크립트"
      layer: "tests"
      depends_on: []
      files: ["tests/check_refund_doc.py"]
      verify: "python3 tests/check_refund_doc.py — 지금 문서에서는 실패(exit 1)해야 한다"
      done_when: "검사가 AC 다섯 개를 각각 이름을 붙여 확인하고, 지금 문서에서 실패한다"
    - id: "task-02"
      title: "문서 — docs/refund.md 를 자주 묻는 질문 형식으로 다시 쓰기"
      layer: "docs"
      depends_on: ["task-01"]
      files: ["docs/refund.md"]
      verify: "python3 tests/check_refund_doc.py — exit 0"
      done_when: "검사가 통과하고, 문서에 시스템 내부 이름이 없다"
```

### La réservation

Voici la sortie de la commande de réservation. Quand la dernière ligne `claimed:` apparaît, l'ordre est réservé.

```text
vault-git 경고: pull --ff-only 실패 (충돌 또는 오프라인) — 세션은 계속 진행. 수동 확인: git -C ~/workspace/vault status
vault commit: order 2026.12.07-01 claim: <machine>/session-2026-12-07-refund-policy ( 1 file changed, 37 insertions(+))
vault-git 경고: push 실패 (오프라인?) — 다음 동기화 때 재시도됨
claimed: ~/workspace/vault/projects/shop-docs/tasks/2026.12.07/01-refund-faq/_order.yaml
```

Le fichier d'ordre reçoit `status: "in-progress"` et
`claimed_by: {machine: <machine>, session: session-2026-12-07-refund-policy, …}`, et seul ce fichier est commité dans le
vault. Les deux avertissements qui l'encadrent (échec du pull, échec du push) viennent de ce que le vault de la visite n'a
pas de dépôt distant ; ils n'ont pas d'effet sur la réservation (voir « En cas de blocage » plus bas).

### task-01 — d'abord un contrôle qui échoue

Un travail qui ajoute un comportement commence par un test qui échoue. L'agent écrit `tests/check_refund_doc.py`, qui
vérifie un à un les cinq critères d'acceptation, et le lance sur la page d'aide actuelle, pas encore corrigée.

```sh
$ python3 tests/check_refund_doc.py; echo "exit=$?"
FAIL AC1 질문 제목 다섯 개 이상
FAIL AC2 기한 14일
FAIL AC3 다운로드 전후 구분
FAIL AC4 카드 취소·계좌 입금
FAIL AC5 영업일 3일
0/5 통과
exit=1
```

Les cinq critères échouent. C'est ce qui doit se passer ici — un contrôle qui passe déjà sur la page avant correction ne
teste rien.

### task-02 — corriger la page et confirmer avec le même contrôle

L'agent réécrit la page d'aide, puis relance le contrôle créé à task-01, sans le modifier.

```sh
$ python3 tests/check_refund_doc.py; echo "exit=$?"
ok   AC1 질문 제목 다섯 개 이상
ok   AC2 기한 14일
ok   AC3 다운로드 전후 구분
ok   AC4 카드 취소·계좌 입금
ok   AC5 영업일 3일
5/5 통과
exit=0
```

Voici le rapport d'achèvement de l'agent (extrait). Il indique les fichiers modifiés, si chaque contrainte a été respectée
et sur quelle base, les jugements portés en cours de route (une question « où faire la demande de remboursement ? » a été
ajoutée puis retirée parce qu'elle ne figurait pas dans le PRD), et ce qui n'a pas pu être vérifié. Le commit n'a lieu
qu'après confirmation.

```text
task-02 완료 — docs/refund.md (질문 다섯: 기한 · 디지털 상품 · 카드 · 계좌이체 · 처리 기간)
| 제약 | 지킴 | 근거 |
| CON-shop-docs-001 | 예 | 기한 답이 "결제일부터 14일", 검사 AC2 ok |
| 상태 변경 전 확인 | 예 | 커밋 전에 물음 |
| 증거로 보고 | 예 | 위 검사 출력, exit 0 |
판단: 처음 쓴 판에 "환불은 어디서 신청하나요" 를 넣었다가 뺐습니다 — PRD 에 없는 내용이라 명세 밖의 추가였습니다.
검증하지 못한 것: 없음
커밋할까요? task-01 → tests/check_refund_doc.py, task-02 → docs/refund.md (되돌림: git revert)
```

Vérification : c'est bon si le fichier d'ordre contient `claimed_by`, et si le contrôle de task-01 échoue d'abord, puis
affiche `exit=0` après task-02.

## Ce qui s'est passé

- **L'ordre transforme la spécification en travail.** Les critères d'acceptation sont repris tels quels de la
  spécification ; parmi la liste des contraintes du projet et les cartes must, seules celles qui concernent ce travail sont
  retenues, car un worker lit sa propre tâche, pas toute la liste des contraintes.
- **Une couche par tâche.** Le profil de cette visite, `core.generic`, ne définit pas de couches ; ici, le travail a donc
  été découpé par dossier (`tests`, `docs`). Une tâche qui s'étend sur deux couches est scindée en deux, ou s'arrête sur le
  champ. Dans les parcours web et API, le profil définit les couches et un vérificateur garde leurs frontières.
- **La commande de vérification est la définition de « terminé ».** Sans `verify` ni `done_when`, il n'y a aucun moyen de
  juger que « c'est fini ». Face à une telle tâche, `strata.build-task` ne devine pas : il la renvoie en indiquant ce qui
  manque.
- **La réservation est un verrou entre machines.** Si une autre machine qui utilise le même vault essaie de prendre cet
  ordre, elle voit qu'il est déjà réservé et s'arrête. Quand l'ordre est terminé, son `status` passe à `done`, ce qui
  libère le verrou (leçon 9).
- **Les ajouts hors spécification sont consignés comme jugements.** La question « où faire la demande ? », ajoutée puis
  retirée par l'agent, est consignée dans le « déroulement des jugements » de la passation de la leçon 9.

## En cas de blocage

| Ce que vous voyez | Que faire |
|---|---|
| `vault-git 경고: pull --ff-only 실패`, `push 실패 (오프라인?)` (échec du pull / du push) | Apparaît toujours quand le vault n'a pas de dépôt distant. La réservation et le commit ont été faits en local. Pour travailler sur plusieurs machines, ajoutez un dépôt distant au vault. Pour vous passer de synchronisation, utilisez `--no-sync` |
| `held` (exit 3) | Une autre machine ou session détient l'ordre. Arrêtez-vous et demandez à la personne. S'il a été convenu que vous le repreniez, utilisez `--force` (le détenteur précédent reste dans `claimed_by.previous`) |
| exit 4 | L'ordre est déjà clos |
| `machine: unknown` dans `claimed_by` | Il n'y a pas d'alias de machine. Faites l'étape `STRATA_ENV` de la leçon 1, puis, dans un nouveau terminal, réservez de nouveau l'ordre avec `--force` |
| L'agent renvoie une tâche | Il indique ce qui manque parmi les fichiers, les contraintes et la commande de vérification. Complétez l'ordre et confiez-la de nouveau |

## Leçon suivante

[8. Vérification](08-verify.md) — garder le « réussi » que vous venez de voir sous forme de fichier de preuve qu'on peut
revérifier, et confirmer que chaque fichier modifié cette fois-ci a une spécification qui en est propriétaire.
