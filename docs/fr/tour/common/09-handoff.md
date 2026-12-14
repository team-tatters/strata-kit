---
title: "9. Passation"
sidebar: { order: 9 }
status: ready   # draft | ready — seules les pages ready sont publiées
translated_from: a5244e4aacdb
---

# 9. Passation

## Ce que vous allez faire

À la leçon 8, le travail du jour a été confirmé avec ses preuves. Vous allez maintenant clore la session. Dites « handoff » et la skill `strata.handoff` écrit une **[passation](../../glossary.md)** dans le vault. La passation est la trace qui permet à la session suivante de poursuivre **sans cette conversation**, et elle contient quatre choses.

- Ce qui est terminé, et quelle en est la preuve
- Ce qui reste, pourquoi c'est bloqué, et ce qui le débloquera
- Quelles décisions ont été prises
- Ce à quoi la personne suivante doit faire attention

Enfin, elle fait pointer `sessions/latest.md` vers cette trace, pour que la session suivante sache tout de suite par où commencer sa lecture. À la fin de la leçon, vous saurez vérifier par vous-même qu'une session a été correctement close.

## À vous de jouer

```text
> handoff
```

L'agent crée d'abord le squelette de la passation. La commande crée un fichier aux sections vides et, dans le même temps, vérifie de nouveau que l'enregistrement de décision de la leçon 6 est commité, relance la porte de couverture de la leçon 8 et pré-remplit l'en-tête du fichier avec les nœuds de sujet trouvés par la porte.

```sh
$ cd ~/workspace/shop-docs
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" handoff refund-policy "환불 정책 개정 — 기획·명세·결정·안내 문서"
```

L'agent remplit les sections, passe le `status` de l'ordre de la leçon 7 à `done`, puis clôt la session en indiquant ce que la session suivante doit faire (`--next`) et pourquoi.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" ledger close "$STRATA_VAULT/projects/shop-docs/sessions/session-2026-12-07-refund-policy.md" \
    --next "기획 묶음 refund-2026-12 를 strata.review 로 새 컨텍스트에서 검사하고, 사유 칸 건을 alice 에게 묻는다" \
    --reason "진행 중 두 항목이 남음"
```

## Ce que vous devez voir

### Le squelette

Voici la sortie de la commande de squelette. De haut en bas : la vérification du commit de l'enregistrement de décision, la porte de couverture, la création du fichier de passation (« 핸드오프 생성 »), le contrôle des liens et le commit du vault. Si `✅ 핸드오프 준비 완료` (passation prête) apparaît à la fin, c'est bon. Dans le contrôle des liens, `새 위반 0건` (0 nouvelle violation) signifie que cette session n'a cassé aucun lien.

```text
clean — ~/workspace/shop-docs/.strata/decisions 미커밋 레코드 없음
커버리지 게이트 — shop-docs (since 2026-12-07)
  명세 없는 변경 코드 0 · 후보 0
  변경 파일 21 · 소유 명세 1 · 미소유 소스 0 · 유도 노드 1
  소유: [[refund-guide]] refund — 갱신됨 (updated 2026-12-07)
  WARN[advisory]: nodes 누락: refund — 세션 frontmatter nodes 에 추가
📝 핸드오프 생성: ~/workspace/vault/projects/shop-docs/sessions/session-2026-12-07-refund-policy.md
핸드오프는 vault(Tier V)에 작성됩니다 — 프로젝트 repo 커밋 불필요.
Builder가 내용을 채운 뒤 vault 동기화가 실행됩니다.
링크 검사: 전체 위반 1건 (broken 1) · 참고(생성 문서·원문 불변 문서·대체 문서 참조) 1건 · 기준선 0건 · 새 위반 0건 · 고쳐짐 0건
vault commit: session shop-docs 2026-12-07: 환불 정책 개정 — 기획·명세·결정·안내 문서 ( 13 files changed, 395 insertions(+), 2 deletions(-))
vault-git 경고: push 실패 (오프라인?) — 다음 동기화 때 재시도됨
✅ 핸드오프 준비 완료
```

### La passation remplie (abrégée)

Voici la passation remplie par l'agent. Regardez surtout la section `## 진행 중` (en cours) : chaque élément restant associe la raison de son blocage (`blocker`) à la condition qui le débloquera (`unblocked_by`). Les autres sections sont 완료 (terminé), 결정 사항 (décisions prises), 판단 과정 (cheminement du jugement) et 주의 사항 (points d'attention).

```markdown
---
title: "session 2026-12-07 refund-policy"
type: session
project: shop-docs
machine: <machine>
created: 2026-12-07
topic: "환불 정책 개정 — 기획·명세·결정·안내 문서"
nodes: ["refund"]
orders: ["[[projects/shop-docs/tasks/2026.12.07/01-refund-faq/_order]]"]
kb_updates: ["[[refund-guide]]", "constraint-registry CON-shop-docs-001"]
next_session: "기획 묶음 refund-2026-12 를 strata.review 로 새 컨텍스트에서 검사하고, 사유 칸 건을 alice 에게 묻는다"
---

> 커버리지: 명세 없는 변경 코드 0 · 후보 0

## 완료
completed:
  - description: "오더 2026.12.07-01 task-01·02 — 안내 문서 검사와 자주 묻는 질문 형식의 안내 문서"
    files_created: ["tests/check_refund_doc.py"]
    files_modified: ["docs/refund.md"]
    tests_passed: true
    evidence: ".strata/local/verify/session-2026-12-07-refund-policy.yaml — passed · fresh"
  # … éléments du dossier de planification et de la spécification propriétaire

## 진행 중
in_progress:
  - description: "기획 묶음 refund-2026-12 를 새 컨텍스트에서 검사 (strata.review)"
    blocker: "묶음을 쓴 이 세션은 자기 글을 검사할 수 없다"
    unblocked_by: "새 세션이 묶음을 읽고 kb planning check 와 리뷰를 돌림"
  - description: "환불 요청에 사유 칸을 더하자는 의견 (대조표 9행, 코드 행선지)"
    blocker: "안내 문서 저장소 밖(주문 서비스)의 일이라 이 프로젝트에서 할 수 없다"
    unblocked_by: "alice 가 주문 서비스 쪽 기획으로 넘길지 정함"

## 결정 사항
decisions_made:
  - "DEC-2026-12-07-01"

## 판단 과정
judgement:
  - asked: "새 환불 기한은 14일인가 30일인가"
    answered: "alice — 14일. 문의 대부분이 8~14일에 몰렸고 30일은 다운로드 확인이 어려움"
  - reversed: "안내 문서에 '어디서 신청하나요' 질문을 넣었다가 뺌"
    why: "PRD 에 없는 내용이라 명세 밖의 추가였다"

## 주의 사항
warnings:
  - "기한을 바꾸려면 DEC-2026-12-07-01 을 먼저 대체한다 (CON-shop-docs-001). 문서와 검사를 같이 고친다"
```

Dans le vrai fichier, le contenu de chaque section se trouve dans un bloc ```` ```yaml ````. Ne renommez pas les titres de section à la main.

### La clôture

Voici la sortie de `ledger close`. Elle relance la porte juste avant de clore (« 통과 — 경고 없음 », réussi — aucun avertissement) et rappelle à la dernière ligne ce que la session suivante doit faire.

```text
커버리지 게이트 — shop-docs (since 2026-12-07)
  명세 없는 변경 코드 0 · 후보 0
  변경 파일 21 · 소유 명세 1 · 미소유 소스 0 · 유도 노드 1
  소유: [[refund-guide]] refund — 갱신됨 (updated 2026-12-07)
  통과 — 경고 없음
vault commit: session shop-docs 2026-12-07: 환불 정책 개정 — 기획·명세·결정·안내 문서 ( 2 files changed, 40 insertions(+), 32 deletions(-))
vault-git 경고: push 실패 (오프라인?) — 다음 동기화 때 재시도됨
closed → next=기획 묶음 refund-2026-12 를 strata.review 로 새 컨텍스트에서 검사하고, 사유 칸 건을 alice 에게 묻는다
```

Après la clôture, le dossier `sessions` montre `latest.md` qui pointe vers la passation du jour. La session suivante retrouve la trace du jour par ce lien.

```sh
$ ls "$STRATA_VAULT/projects/shop-docs/sessions"
latest.md
session-2026-12-07-refund-policy.md
$ readlink "$STRATA_VAULT/projects/shop-docs/sessions/latest.md"
session-2026-12-07-refund-policy.md
```

Vérification : c'est bon si la porte affiche « 통과 — 경고 없음 », si chaque élément en cours a un `blocker` et un `unblocked_by`, et si `latest.md` pointe vers la passation du jour.

## Ce qui s'est passé

- **La passation est destinée à la session suivante.** L'agent de la session suivante ne connaît pas la conversation d'aujourd'hui. Il ne lit que ce fichier et les liens qu'il contient (l'ordre, la spécification, la décision). C'est pourquoi « terminé » liste les fichiers modifiés et la preuve, et « décisions prises » ne liste que les id de décision — le contenu de la décision fait foi dans le fichier d'enregistrement de la leçon 6, il n'est donc pas recopié ici.
- **Le travail restant s'accompagne de la raison de son blocage et de la condition qui le débloque.** C'est ce qu'impose la carte must `rec.handoff.pending-has-blocker`. Une simple ligne « en attente de l'utilisateur » ne dit à personne ce qu'on attend, et de tels éléments ne font que passer d'une session à l'autre. Si un élément ne peut être débloqué que sur une machine précise, inscrivez l'alias de cette machine dans `machine:`.
- **Le « cheminement du jugement » est matière à rétrospective.** Quelques lignes consignent ce qui a été demandé à la personne et sa réponse, ainsi que les jugements revus et leur raison. Quand vous vous demanderez plus tard « pourquoi en est-on arrivé là ? », les jugements trop petits pour devenir des enregistrements de décision se trouvent ici.
- **La clôture relance la porte.** L'avertissement « nodes 누락 » (nodes manquants) du squelette est devenu « réussi » à la clôture, parce que `nodes: ["refund"]` a été ajouté à l'en-tête de la passation. Si la porte rend un niveau qui bloque le travail, la session n'est pas close comme terminée : vous écrivez la spécification, ou vous laissez une raison et une échéance, puis vous clôturez.
- **Seul ce que cette session a écrit est commité.** Les deux commandes ne commitent que `projects/shop-docs/` dans le vault (hors pages de nœud générées automatiquement). Elles n'embarquent pas les fichiers écrits par d'autres sessions et ne touchent pas au dépôt de code.
- Si cette session avait noté son avancement dans la mémoire de l'agent, celui-ci proposerait de le transférer dans la passation (`kb hygiene --memory`). Cette session n'a pas utilisé la mémoire.

## En cas de blocage

| Ce que vous voyez | Que faire |
|---|---|
| `오류: 이미 존재 — …` (erreur : existe déjà) | Une passation du même nom existe déjà pour le même jour. Utilisez un autre nom (slug) |
| `vault-git 경고: push 실패 (오프라인?)` (échec du push) | S'affiche toujours quand le vault n'a pas de dépôt distant. Le commit a bien été fait en local |
| La clôture se termine avec exit 4 | Une nouvelle violation de lien hors de la base de référence. Examinez-la avec `kb link-check --project shop-docs`, corrigez le lien et clôturez de nouveau (vous pouvez clore une seconde fois) |
| Vous vous apprêtez à clore avec `next_session: null` | Indiquez la prochaine action ou, s'il n'y en a vraiment aucune, clôturez avec `--next none --reason "<raison>"` |
| Avertissement `미커밋 레코드/인덱스` (enregistrements/index non commités) | Comme à la leçon 6, commitez l'enregistrement de décision dans le dépôt de code |

## Leçon suivante

[10. Reprendre dans la session suivante](10-resume.md) — ouvrez une nouvelle session le lendemain et regardez un agent qui ne se souvient de rien d'aujourd'hui revenir là où vous vous étiez arrêté, à partir de cette seule passation.
