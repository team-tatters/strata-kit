---
title: "5. De la planification à la spécification"
sidebar: { order: 5 }
status: ready   # draft | ready — seules les pages ready sont publiées
translated_from: b2572cd71648
---

# 5. De la planification à la spécification

## Ce que vous allez faire

À la leçon 4, vous avez collé la note de réunion et répondu « d'accord ». Dans cette leçon, vous suivez cette note à travers
deux étapes jusqu'à ce qu'elle devienne une **spécification**, c'est-à-dire le document qui dit « ce qui doit être vrai
quand ce travail sera terminé ». À la fin, vous saurez ce qui est écarté et ce qui reste quand vous donnez une note brute à
l'agent, et à quels endroits c'est à vous de juger.

- **Étape 1, la planification (`strata.planning`)** — découper la note à raison d'**un fait par ligne** et donner une destination à chaque ligne.
- **Étape 2, la spécification (`strata.spec`)** — écrire les conditions qui doivent être vraies une fois le travail terminé (les **critères d'acceptation**), la preuve qui vérifie chacune d'elles, et l'écart avec l'état actuel.

Le résultat est un **dossier de planification** dans le vault : un dossier qui range une source de planification venue de
l'extérieur en trois parts, l'original, les justificatifs et les documents mis au propre.

```text
projects/shop-docs/planning/refund-2026-12/
├── source/2026-12-07-refund-memo.md   원문 — 손대지 않음
├── audit/facts.md                     사실 목록
├── audit/coverage.md                  대조표: 사실마다 갈 곳
├── audit/defects.md                   빈 곳과 모순
├── audit/impact.md                    영향 (생성)
├── prd.md                             정리본: 고객이 관찰하는 규칙
└── spec.md                            바라는 명세: 인수 기준과 차이
```

Dans l'ordre : l'original (laissé intact), la liste des faits, le tableau de correspondance (une destination pour chaque
fait), les lacunes et contradictions, l'impact (généré), le document mis au propre (les règles que le client observe) et la
spécification visée (critères d'acceptation et écarts). Le PRD de `prd.md` est un document d'exigences produit (Product
Requirements Document) ; ici, il ne rassemble que les règles que les clients vont rencontrer.

Une autre chose change, hors du dossier. L'agent ajoute un premier sujet, `refund`, à la table des sujets du projet,
`projects/shop-docs/_meta/toc.yaml`. Le document mis au propre et la spécification indiquent dans leur en-tête, avec
`nodes: [refund]`, qu'ils appartiennent à ce sujet ; les décisions, spécifications et passations des leçons suivantes se
regroupent aussi sous ce même sujet.

```yaml
nodes:
  refund:
    label: "환불"
    order: 1
```

(`환불` signifie « remboursement ».)

## À vous de jouer

L'essentiel du travail de cette leçon est fait par l'agent. Votre rôle est de répondre à ses deux questions. Voici ce
déroulement, ainsi que les commandes qui vérifient, à la fin de chaque étape, que le dossier est correct.

### 1. Découper l'original en faits

L'agent conserve la note telle quelle dans `source/` et la découpe ligne par ligne en faits. Les six lignes de la note
deviennent neuf lignes de faits (`audit/facts.md`, extrait), car une ligne qui contient deux faits devient deux lignes —
observez comment la première ligne se scinde en un fait de contexte (« beaucoup de clients s'en plaignent ») et une règle
(« allonger le délai »).

```text
| # | 원천 위치 | 유형 | 내용 | 역할 | 축 | 하위 주제 |
|---|---|---|---|---|---|---|
| 1 | 첫째 줄 | 배경 | 환불 신청 기한이 7일이라 짧다는 문의가 많다 | 배경 | 해당 없음 | 기한 |
| 2 | 첫째 줄 | 규칙 | 환불 신청 기한을 14일 또는 30일로 늘린다(어느 쪽인지 미정) | 기획 | 시간 | 기한 |
| 3 | 둘째 줄 | 예외 | 다운로드한 디지털 상품은 환불하지 않는다 | 기획 | 소멸 | 예외 |
…
| 8 | 다섯째 줄 | 화면 | 안내 문서를 자주 묻는 질문 형식으로 다시 쓴다 | 명세 | 해당 없음 | 안내 |
| 9 | 여섯째 줄 | 데이터 | 환불 요청 기록에 사유 칸을 더하자는 의견 | 코드 | 해당 없음 | 처리 |
```

Les colonnes sont : ligne, emplacement dans la source, type, contenu, rôle, axe, sous-thème. La colonne `축` (axe) indique
sous quel angle une règle est examinée (temps, extinction, etc.) ; les cinq axes sont tous expliqués dans le tableau
« En cas de blocage » plus bas.

Avant d'écrire le document mis au propre, l'agent pose deux questions : l'ordre des sous-thèmes, et la façon de traiter ce
que la note ne tranche pas.

```text
하위 주제를 다섯으로 묶었습니다: 기한 · 예외 · 돌려주는 방법 · 처리 · 안내. 이 차례로 PRD 를 써도 될까요?
메모끼리 정해지지 않은 것이 하나 있습니다 — 새 기한이 14일인지 30일인지. 결함으로 적어 두고 결정으로 정하겠습니다.
9행(사유 칸)은 테이블·컬럼 이야기라 기획에 넣지 않고 '코드' 행선지로 보냅니다.
```

En français : « J'ai regroupé les sous-thèmes en cinq : délai · exceptions · mode de restitution · traitement · page d'aide. Puis-je écrire le PRD dans cet ordre ? Un point n'est pas tranché par la note — le nouveau délai est-il de 14 ou de 30 jours ? Je le consigne comme défaut et je le réglerai par une décision. La ligne 9 (le champ motif) parle de tables et de colonnes : au lieu de l'inclure dans la planification, je l'envoie vers la destination « code ». »

Vous répondez :

```text
> Écris-le dans cet ordre. Je déciderai du délai un peu plus tard.
```

### 2. Donner les destinations et contrôler

Dans `audit/coverage.md`, l'agent attribue une destination à chacune des neuf lignes : un numéro de règle du PRD (`prd R1` à
`R7`), `배경` (contexte) ou `코드` (code). Après avoir écrit le PRD, il contrôle le dossier. Les trois commandes regardent
chacune autre chose :

- `planning check` — chaque fait a-t-il exactement une destination, et des noms d'implémentation se sont-ils glissés dans les documents mis au propre ?
- `planning impact` — quelles spécifications, quel code et quelles décisions existants cette planification touche-t-elle ?
- `skills next` — les skills que vous pouvez choisir après l'étape en cours

```sh
$ cd "$STRATA_VAULT"
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" planning check projects/shop-docs/planning/refund-2026-12
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" planning impact projects/shop-docs/planning/refund-2026-12
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" skills next strata.planning
```

### 3. Écrire la spécification

Quand vous choisissez `strata.spec` parmi les candidats, l'agent écrit `spec.md` : l'objectif, le périmètre (inclus et
exclu), les critères d'acceptation avec la preuve de chacun, les contraintes, les questions ouvertes avec la personne qui y
répondra, et l'écart avec l'état actuel. Une fois la rédaction terminée, il relance le même `planning check`.

## Ce que vous devez voir

`planning check` affiche « 문제 없음 » (aucun problème) quand aucune ligne n'est sans destination et qu'aucune n'est comptée
deux fois. La ligne « 답하지 않은 축 » (axes sans réponse) est donnée à titre indicatif et ne compte pas comme un problème.

```text
refund-2026-12: 사실 9행 · 대조표 9행
  묶음 전체에서 답하지 않은 축: 동일성, 충돌 (참고)
  문제 없음
```

`planning impact` compte les spécifications, le code et les décisions que touche cette planification. `주제 노드 1` (un nœud de
sujet) est le `refund` ajouté à `toc.yaml`. Pour le reste, c'est un sujet neuf, sans rien d'existant, donc tout est à 0. Si la planification avait modifié une fonctionnalité existante, les spécifications
et le code à toucher apparaîtraient ici.

```text
씀: projects/shop-docs/planning/refund-2026-12/audit/impact.md
주제 노드 1 · 명세 0 · 맡은 코드 0 · 기대는 코드 0(깊이 1) · 시험 0 · 현행 결정 0 · 같은 노드의 다른 기획 0
```

(La commande a écrit `audit/impact.md` et indique : 1 nœud de sujet, 0 spécification, 0 code possédé, 0 code dont on
dépend, 0 test, 0 décision en vigueur, 0 autre planification sur le même nœud.)

`skills next` se contente de montrer les candidats et la raison de choisir chacun ; il ne choisit pas. C'est vous qui
choisissez.

```text
strata.planning 다음 후보 (고르는 것은 사용자, 안건마다 자리를 바꿔 고를 수 있다)
  1. strata.spec — 정리본 검사가 끝났다 — 인수 기준과 차이 목록을 쓴다 [planning: decides]
  2. strata.decision — 사실 목록에서 올린 질문의 답이 앞으로의 일을 묶는 제약이 됐다 [architecture: decides]
  3. strata.review — 누가 그 위에 쌓기 전에 새 컨텍스트에서 묶음을 검사한다
  4. 아무것도 안 함 — 지금은 여기서 멈춘다
```

(Candidats après strata.planning, choisis par l'utilisateur : 1. strata.spec — le contrôle des documents mis au propre est
terminé ; écrire les critères d'acceptation et la liste des écarts. 2. strata.decision — la réponse à une question soulevée
depuis la liste des faits est devenue une contrainte pour le travail à venir. 3. strata.review — contrôler le dossier dans
un contexte neuf avant que quelqu'un ne construise dessus. 4. Ne rien faire — s'arrêter là pour l'instant.)

Le contrôle lancé après la rédaction de la spécification a d'abord relevé une ligne, parce que la colonne preuve d'un
critère d'acceptation nommait directement le script de contrôle. Nous la reproduisons telle quelle, car elle montre comment
le contrôle repère concrètement ce cas.

```text
refund-2026-12: 사실 9행 · 대조표 9행
  묶음 전체에서 답하지 않은 축: 동일성, 충돌 (참고)
  코드 표현 spec.md:31 [테이블·컬럼·스키마] | AC1 | 문서에 질문 제목(`## Q.`)이 다섯 개 이상 있다 | `python3 tests/check_refund_doc.py` 통과 |
```

(`코드 표현` signifie « expression de code » : la ligne 31 de `spec.md` nomme un détail d'implémentation.)

L'agent a remplacé la preuve par « passe le contrôle de la page d'aide (sa construction est laissée à l'ordre) », a relancé
le contrôle et obtenu « aucun problème ». Voici l'essentiel de la spécification achevée (`spec.md`, extrait). Remarquez que
chaque critère d'acceptation porte la règle du PRD dont il vient (R1, etc.).

```text
## 인수 기준
| AC1 | 문서에 질문 제목(`## Q.`)이 다섯 개 이상 있다 | 안내 문서 검사(만드는 법은 오더가 정함) 통과 |
| AC2 | 기한 질문의 답에 결정된 일수가 적혀 있다(R1)   | 같은 검사 |
| AC3 | 다운로드 전후의 디지털 상품을 구분해 답한다(R2·R3) | 같은 검사 |
| AC4 | 카드는 결제 취소, 계좌이체는 계좌 입금이라고 답한다(R4·R5) | 같은 검사 |
| AC5 | 처리 기간이 영업일 3일이라고 답한다(R6)        | 같은 검사 |

## 미결 질문
| 새 환불 기한은 14일인가 30일인가 | alice |

## 바라는 형상과 지금의 차이
- docs/refund.md 는 제목 한 줄뿐이다 — 질문과 답이 하나도 없다.
- 문서 내용을 확인하는 검사가 없다.
- docs/refund.md 를 맡은 명세 없음.
```

En français — critères d'acceptation : AC1, la page contient au moins cinq titres de question (`## Q.`), preuve « passe le contrôle de la page d'aide » ; AC2, la réponse à la question sur le délai indique le nombre de jours décidé (R1) ; AC3, elle distingue les produits numériques avant et après téléchargement (R2, R3) ; AC4, elle indique que les cartes sont restituées par annulation du paiement et les virements par versement sur le compte (R4, R5) ; AC5, elle indique un traitement en 3 jours ouvrés (R6) ; AC2 à AC5 utilisent le même contrôle. Question ouverte : le nouveau délai de remboursement est-il de 14 ou de 30 jours — alice. Écarts avec l'état actuel : `docs/refund.md` ne contient qu'une ligne de titre, sans aucune question ni réponse ; aucun contrôle ne vérifie le contenu de la page ; aucune spécification ne possède `docs/refund.md`.

Vérification : c'est bon si `planning check` affiche « aucun problème », si chaque critère d'acceptation de la spécification a
sa colonne preuve remplie, et si chaque question ouverte nomme la personne qui y répondra.

## Ce qui s'est passé

- **La planification est une étape de tri.** Une note de réunion mélange ce qui a été décidé, ce qui ne l'a pas été et des
  considérations d'implémentation. Si on la résume telle quelle, on ne voit pas ce qui a été laissé de côté. La liste des
  faits garde même ce qui est écarté, une ligne à la fois, avec une destination. La remarque sur le champ motif n'est pas
  effacée : elle va dans une ligne `코드` (code), et le délai non décidé va dans `audit/defects.md` comme défaut.
- **Les documents mis au propre n'emploient pas de noms d'implémentation.** Le PRD et la spécification ne contiennent que
  des règles qu'une personne peut observer. Si des noms de tables, de colonnes ou de fichiers de script y entrent, le
  contrôle les relève comme « expressions de code ». La manière d'implémenter est fixée à l'étape suivante, l'ordre
  (leçon 7).
- **C'est une personne qui fixe l'ordre et le traitement des défauts.** C'est pourquoi l'agent a demandé l'ordre des
  sous-thèmes avant d'écrire le document mis au propre.
- **La spécification consigne la forme visée en même temps que l'écart avec l'état actuel.** Avec une liste d'écarts, vous
  pourrez plus tard vérifier « est-ce fini ? » point par point. Sa dernière ligne, « aucune spécification ne possède
  `docs/refund.md` », compte. Dans strata-kit, chaque morceau de code ou de document modifié doit avoir une **spécification
  propriétaire**, et une spécification déclare les chemins dont elle est propriétaire dans le champ `covers` de son
  en-tête. Pour l'instant, l'absence d'une telle spécification est consignée comme écart ; à la leçon 8, la porte de
  couverture (le contrôle qui vérifie que chaque fichier modifié a une spécification propriétaire) détecte ce manque et le
  comble.
- Le bloc `implementation` (`status`, `reviewed`, `spec`) dans l'en-tête de la spécification consigne jusqu'où la
  planification a été implémentée. Il vaut `not-implemented` pour l'instant ; une fois l'implémentation terminée, on le
  modifie pour qu'il pointe vers la spécification propriétaire.

La rencontre entre la spécification visée et la spécification de la forme réalisée est décrite dans
[Spécifications et convergence](../../concepts/specs-and-convergence.md), et la procédure pour faire la même chose en dehors
de la visite dans [Écrire la spécification d'une fonctionnalité](../../guides/write-a-spec.md).

## En cas de blocage

| Ce que vous voyez | Que faire |
|---|---|
| `코드 표현 … [테이블·컬럼·스키마]` | Un nom d'implémentation est entré dans un document mis au propre (PRD ou spécification). Reformulez-le en termes qu'une personne peut observer, et envoyez la matière d'implémentation vers une ligne `코드` du tableau de correspondance. L'original et `audit/` peuvent contenir n'importe quoi |
| Une ligne sans destination, ou une ligne comptée deux fois | Donnez exactement une destination à cette ligne du tableau de correspondance |
| `planning impact` affiche `주제 노드 0` et `impact.md` contient `refund — toc.yaml 에 없는 노드` (nœud absent de `toc.yaml`) | Le sujet n'a pas été ajouté à `_meta/toc.yaml`. Ajoutez l'entrée `refund` ci-dessus et relancez |
| `답하지 않은 축` (axes sans réponse) | À titre indicatif. C'est un signal pour examiner, règle par règle, comment reconnaître une même chose (identité), quand la règle s'applique (temps), de quoi elle découle (dérivation), quand elle cesse (extinction), et que faire si elle entre en conflit avec une autre règle (conflit) |
| L'agent écrit le document mis au propre sans demander l'ordre | Dites « montre-moi d'abord l'arborescence ». Le document mis au propre s'écrit après qu'une personne a confirmé l'ordre des sous-thèmes |

La skill demande un contrôle supplémentaire du dossier (`strata.review`) dans un contexte neuf, distinct de la session qui
l'a écrit. Dans cette visite, ce contrôle est laissé comme point en cours dans la passation de la leçon 9, et la nouvelle
session de la leçon 10 le reprend.

## Leçon suivante

[6. Consigner une décision](06-decision.md) — répondre à la question ouverte « 14 ou 30 jours ? » et garder cette réponse
sous forme d'enregistrement de décision.
