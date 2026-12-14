---
title: "6. Consigner une décision"
sidebar: { order: 6 }
status: ready   # draft | ready — seules les pages ready sont publiées
translated_from: 9949f52d01f4
---

# 6. Consigner une décision

## Ce que vous allez faire

La spécification écrite à la leçon 5 gardait une question sans réponse : « le nouveau délai de remboursement est-il de 14
ou de 30 jours ? ». Dans cette leçon, vous y répondez au fil de la conversation, et vous regardez l'agent garder cette
réponse dans un fichier d'**[enregistrement de décision](../../glossary.md)** grâce à la skill `strata.decision`. À la fin
de la leçon, vous saurez trois choses.

- Sous quelle forme de fichier ce qui a été décidé en conversation est conservé, et où il est rangé
- Qu'on change une décision en la **remplaçant** par un nouvel enregistrement, jamais en modifiant l'ancien
- Que lorsqu'une décision crée une règle à respecter désormais, on extrait cette règle sous forme de **contrainte** (une règle de projet d'une ligne que toutes les sessions lisent) et on l'inscrit dans les consignes

## À vous de jouer

```text
> Partons sur 14 jours. La plupart des demandes sont arrivées entre le 8e et le 14e jour, et à 30 jours il devient difficile de vérifier si le produit a été téléchargé.
```

L'agent comprend « partons sur » comme un choix destiné à durer et passe à `strata.decision`. Il rassemble la décision en
une phrase, la raison et les alternatives examinées mais non retenues, puis lance la commande d'enregistrement de décision.
Les champs de la commande deviennent ceux de l'enregistrement : `--affects` désigne les fichiers touchés par cette décision,
`--nodes` le sujet (ici `refund`), et `--session` la session qui a pris la décision.

```sh
$ cd ~/workspace/shop-docs
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" decision add --slug refund-window-14-days \
    --topic "환불 신청 기한" \
    --decision "환불 신청 기한은 결제일부터 14일로 한다" \
    --reason "기한 문의의 대부분이 8~14일 사이에 들어왔고, 30일은 디지털 상품의 다운로드 여부를 확인하기 어려워진다" \
    --affects docs/refund.md --affects planning/refund-2026-12/prd.md --nodes refund \
    --alternative "30일: 문의는 거의 다 덮지만 다운로드 여부 확인 기간이 길어진다" \
    --alternative "7일 유지: 문의가 계속된다" \
    --session session-2026-12-07-refund-policy
```

Il ferme ensuite la question ouverte de la spécification et modifie le deuxième critère d'acceptation (AC2) en « la réponse
à la question sur le délai est 14 jours ».

## Ce que vous devez voir

La commande écrit un fichier d'enregistrement, puis reconstruit à partir de lui l'index et la note de lecture du vault. Les
quatre lignes donnent l'emplacement de ces quatre fichiers (« 기록 » enregistrement, « 인덱스 재생성 » index reconstruit,
« DEC 노트 » note de décision).

```text
DEC-2026-12-07-01 기록: ~/workspace/shop-docs/.strata/decisions/DEC-2026-12-07-01-refund-window-14-days.yaml
인덱스 재생성: ~/workspace/shop-docs/.strata/decisions.yaml
DEC 노트: DEC 노트 1건 생성 → ~/workspace/vault/projects/shop-docs/decisions
DEC 노트: 정적 인덱스 생성 → ~/workspace/vault/projects/shop-docs/decisions/_generated-index.md
```

Ouvrez le fichier d'enregistrement : une décision, un fichier. Vérifiez ici que la raison et les alternatives passées à la
commande y figurent toutes.

```yaml
# Decision Record — 정본 (1 결정 = 1 파일)
decision:
  id: "DEC-2026-12-07-01"
  date: "2026-12-07"
  session: "session-2026-12-07-refund-policy"
  topic: "환불 신청 기한"
  decision: |
    환불 신청 기한은 결제일부터 14일로 한다
  reason: |
    기한 문의의 대부분이 8~14일 사이에 들어왔고, 30일은 디지털 상품의 다운로드 여부를 확인하기 어려워진다
  alternatives:
    - "30일: 문의는 거의 다 덮지만 다운로드 여부 확인 기간이 길어진다"
    - "7일 유지: 문의가 계속된다"
  verification_tier: "solo"
  affects:
    - "docs/refund.md"
    - "planning/refund-2026-12/prd.md"
  nodes:
    - "refund"
```

L'enregistrement se trouve dans le dépôt de code : il faut donc le committer pour qu'il soit lisible depuis d'autres
machines. À la clôture d'une session, seul le vault est commité automatiquement ; ce contrôle vous signale donc un
enregistrement resté non commité (l'avertissement indique que deux fichiers ne sont pas commités et que les autres machines
ne peuvent pas lire l'original tant que le dépôt n'est pas commité).

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" decision check-uncommitted --project-dir .
경고: shop-docs — repo .strata/decisions* 에 미커밋 레코드/인덱스 2건. 세션 종료 채널은 vault만 커밋하므로 프로젝트 repo 커밋 전까지 다른 머신에서 정본을 읽을 수 없다 (DEC 노트 미러는 vault로 전달되지만 정본은 아님):
  ?? .strata/decisions.yaml
  ?? .strata/decisions/DEC-2026-12-07-01-refund-window-14-days.yaml
(경고 2건 — 차단 아님. 커밋: git add ~/workspace/shop-docs/.strata/decisions ~/workspace/shop-docs/.strata/decisions.yaml)
```

La dernière ligne donne les chemins à committer (« 2 avertissements — non bloquant. Commit : … »). Ce n'est qu'un
avertissement, qui n'arrête pas le travail (code de sortie 0).

L'agent montre les fichiers qu'il va committer et la façon d'annuler, obtient votre confirmation, puis fait le commit.

Vérification : c'est bon si la réponse de l'agent contient un id de décision, si un fichier d'enregistrement est apparu dans
`.strata/decisions/` et une note portant le même id dans le dossier `decisions/` du vault.

## Ce qui s'est passé

- **L'original est le fichier d'enregistrement du dépôt ; la note du vault en est une copie.** En cas de divergence,
  `.strata/decisions/DEC-…yaml` fait foi (c'est l'original). `.strata/decisions.yaml` (l'index) et
  `decisions/DEC-2026-12-07-01.md` dans le vault (la note de lecture) sont des [vues générées](../../glossary.md) que la
  commande a reconstruites à partir de cet original ; on ne les modifie donc pas à la main — toute modification serait
  écrasée à la génération suivante.
- **Pourquoi garder les alternatives et la raison.** Dans quelques mois, quand quelqu'un demandera « pourquoi pas 30 jours ? »,
  la conversation n'existera plus. Ce qui n'a pas été retenu, et pourquoi, doit figurer dans l'enregistrement pour qu'on
  puisse en rediscuter à ce moment-là.
- **Une décision ne peut qu'être remplacée.** Si le délai change de nouveau, on ne modifie pas l'enregistrement ; on en
  écrit un nouveau qui désigne l'ancien avec `--supersedes`. Voici une exécution réelle sur une copie du même projet (les
  leçons suivantes de la visite gardent 14 jours). Regardez la première ligne de `decision list` — l'ancienne décision
  indique maintenant ce qui l'a remplacée. La ligne `⚠` avertit qu'aucune alternative n'a été donnée.

  Si vous suivez à la main, une précaution : la copie porte elle aussi le nom de projet `shop-docs`, si bien que la note de
  la nouvelle décision apparaît telle quelle dans `projects/shop-docs/decisions/` de votre vault. Une fois l'exemple vu,
  revenez dans le dépôt d'origine et lancez `decision regen-index` pour reconstruire les notes du vault d'après les
  enregistrements d'origine (la note créée depuis la copie est supprimée).

  ```sh
  $ cp -R ~/workspace/shop-docs /tmp/shop-docs-copy && cd /tmp/shop-docs-copy
  $ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" decision add --slug refund-window-30-days --topic "환불 신청 기한" \
      --decision "환불 신청 기한은 결제일부터 30일로 한다" --reason "14일 뒤에도 기한 문의가 줄지 않았다" \
      --affects docs/refund.md --nodes refund --supersedes DEC-2026-12-07-01 \
      --date 2027-01-15   # une date est donnée pour simuler un mois plus tard ; d'ordinaire, omettez-la et c'est aujourd'hui
  ⚠ 검토한 대안이 없음 — 있었다면 --alternative '대안: 진 이유' 로 남기세요 (<DEC-id>)
  DEC-2027-01-15-01 기록: …
  $ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" decision list --project-dir .
  DEC-2026-12-07-01  환불 신청 기한  [superseded → DEC-2027-01-15-01]
  DEC-2027-01-15-01  환불 신청 기한
  $ cd ~/workspace/shop-docs   # revenez dans le dépôt d'origine et rétablissez les notes du vault
  $ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" decision regen-index
  인덱스 재생성 완료: 1건 → ~/workspace/shop-docs/.strata/decisions.yaml
  DEC 노트: DEC 노트 1건 생성 → ~/workspace/vault/projects/shop-docs/decisions
  DEC 노트: 정적 인덱스 생성 → ~/workspace/vault/projects/shop-docs/decisions/_generated-index.md
  ```

  L'ancien fichier d'enregistrement ne change pas d'un caractère. La mention « remplacée » est ajoutée par l'index et la
  note, en remontant depuis le nouvel enregistrement. Ainsi, l'historique ne se perd pas, et l'erreur consistant à citer
  comme actuelle une règle déjà remplacée se voit dans l'index. Pour retirer une décision sans en prendre une nouvelle,
  utilisez `decision withdraw`.
- **Quand une décision crée une règle, on l'extrait sous forme de contrainte.** « Le délai est de 14 jours » est aussi une
  règle que la page d'aide devra respecter désormais. Si elle ne vit que dans l'enregistrement de décision, le prochain
  worker ne la verra pas. Dans la même session, l'agent ajoute donc une ligne de règle à la liste des contraintes du projet
  (`.strata/constraint-registry.yaml`), avec l'id de la décision comme source et une commande de contrôle comme moyen de
  vérifier qu'elle est respectée (ce contrôle est construit à la leçon 7).

  ```yaml
  constraints:
    - id: "CON-shop-docs-001"
      source_adr: "DEC-2026-12-07-01"
      severity: "blocking"
      scope: "docs"
      rule: "안내 문서의 환불 기한은 결정 레코드가 정한 일수(지금 14일)와 같다. 일수를 바꾸려면 결정을 먼저 대체한다"
      verification: "python3 tests/check_refund_doc.py 가 exit 0"
      status: "active"
  ```

  Si vous régénérez les consignes (`wizard.py generate . --apply`, l'assistant de la leçon 3), cette contrainte apparaît
  dans `AGENTS.md` sous « 프로젝트 제약 » (contraintes du projet). Désormais, chaque session ouverte dans ce projet lit
  cette règle au démarrage.

  ```text
  ## 프로젝트 제약

  `.strata/constraint-registry.yaml` 요약 (1건 active). 범위·근거는 파일에서 읽는다.
  - **CON-shop-docs-001** (blocking) 안내 문서의 환불 기한은 결정 레코드가 정한 일수(지금 14일)와 같다. 일수를 바꾸려면 결정을 먼저 대체한다
  ```

## En cas de blocage

| Ce que vous voyez | Que faire |
|---|---|
| `⚠ 검토한 대안이 없음` (aucune alternative examinée) | C'est un avertissement. Si vous avez examiné des alternatives, consignez-les avec `--alternative '대안: 진 이유'` (alternative : pourquoi elle a été écartée) |
| `미커밋 레코드/인덱스 N건` (N enregistrements/index non commités) | Committez l'enregistrement et l'index dans le dépôt de code. La synchronisation du vault ne committe pas le dépôt de code |
| L'agent laisse la décision dans la conversation et passe à autre chose | Dites « consigne ce qu'on vient de décider ». Une session peut s'arrêter brusquement : une décision se consigne sur le moment |
| Vous ne savez pas si c'est une décision | Si le choix sera difficile à défaire plus tard, ou s'il engage d'autres travaux, c'est une décision. Les choix d'implémentation locaux, comme un nom de fonction, ne sont pas consignés |

## Leçon suivante

[7. Tâches et construction](07-task-and-build.md) — découper la spécification, qui intègre désormais la décision, en
travaux concrets, et les terminer un par un avec des preuves. Vous verrez aussi comment la contrainte que vous venez de
créer accompagne ce travail.
