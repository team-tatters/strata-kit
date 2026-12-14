---
title: "10. Reprendre dans la session suivante"
sidebar: { order: 10 }
status: ready   # draft | ready — seules les pages ready sont publiées
translated_from: 9fcea7e51437
---

# 10. Reprendre dans la session suivante

## Ce que vous allez faire

À la leçon 9, vous avez clos la session par une passation. Dans cette leçon, vous ouvrez une nouvelle session le lendemain. L'agent ne se souvient de rien de la conversation de la veille, et pourtant il repart de l'endroit où vous vous étiez arrêté, uniquement à partir de l'**[en-tête](../../glossary.md)** affiché au démarrage de la session et de la passation de la veille.

La reprise se présente dans deux cas. Le premier consiste, comme ici, à faire le lien d'une session à l'autre. Le second consiste à ne pas perdre le travail en cours au sein d'une même session lorsque l'application raccourcit une longue conversation — le **[compactage](../../glossary.md)**. À la fin de la leçon, vous saurez ce que l'agent lit pour revenir dans les deux cas, et le parcours commun sera terminé.

## À vous de jouer

```sh
$ cd ~/workspace/shop-docs
$ claude
```

```text
> Reprenons là où on s'était arrêtés
```

L'agent lit l'en-tête, ouvre la passation vers laquelle pointe `latest.md`, vérifie les éléments en cours, puis écrit un nouveau **fichier actif** pour cette session. Le fichier actif est un fichier d'état propre à cette machine, qui consigne ce qu'une session est en train de faire (`.strata/local/active/`).

Si Claude Code effectue un compactage pendant la session, le hook du plugin (une commande que l'application exécute automatiquement à un moment donné) laisse un instantané juste avant, et l'en-tête affiché de nouveau après le compactage pointe vers le fichier actif de cette session. La commande appelée par le hook est `"$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" pre-compact`. Vous n'avez pas besoin de la lancer vous-même.

## Ce que vous devez voir

### L'en-tête de la nouvelle session

Par rapport à l'en-tête vu pour la première fois à la leçon 4, seules les lignes qui ont changé sont reprises (abrégé). Regardez la dernière ligne.

```text
strata · project shop-docs · profile core.generic · domain personal · locale ko
…
next action: 환불 정책 개정 메모를 기획 묶음으로 나눈다 (strata.planning) [active/session-2026-12-07-refund-policy.yaml] · mode multi-session
machine: <machine> (registered) — records and pending items carry this alias
latest handoff next: 기획 묶음 refund-2026-12 를 strata.review 로 새 컨텍스트에서 검사하고, 사유 칸 건을 alice 에게 묻는다 [sessions/session-2026-12-07-refund-policy.md]
```

- La ligne `resume: no handoff …` de la leçon 4 est devenue **`latest handoff next:`**. Le `next_session` écrit lors de la clôture à la leçon 9 y apparaît tel quel.
- Comme cette session n'a pas encore de fichier actif, `next action` affiche le fichier actif le plus récent (celui de la session de la veille), avec son nom. C'est la prochaine action que la session de la veille avait écrite au départ, restée telle quelle : elle est périmée. Clore une passation ne modifie pas le fichier actif ; pour savoir où reprendre d'une session à l'autre, lisez donc `latest handoff next` et non `next action`. Une fois le fichier actif de cette session écrit, `next action` passe lui aussi au travail du jour.

### La première réponse de l'agent (abrégée)

L'agent reprend tels quels les deux éléments en cours de la veille et distingue ce qui peut se faire maintenant de ce qui attend la réponse d'une personne : la revue du dossier de planification dans un contexte neuf peut se faire tout de suite, puisque cette session est justement ce contexte neuf ; la suggestion du champ de motif attend alice. Il demande ensuite s'il doit créer le fichier d'état de cette session et commencer.

```text
strata · shop-docs · core.generic · personal — 핸드오프 session-2026-12-07-refund-policy 에서 이어 갑니다.
진행 중 두 항목:
  1. 기획 묶음 refund-2026-12 를 새 컨텍스트에서 검사 — 이 세션이 그 새 컨텍스트입니다. 지금 할 수 있습니다.
  2. 사유 칸 의견 — alice 가 주문 서비스 쪽으로 넘길지 정해야 풀립니다. 정하셨나요?
작업 모드: 단일 세션. 경로: strata.review (묶음 검사만 요청)
이 세션의 상태 파일 .strata/local/active/session-2026-12-08-refund-review.yaml 을 만들고 시작할까요?
```

Une fois votre accord donné, l'agent écrit le fichier actif. `resumed_from` indique la passation de la veille comme source, et `harness_session_id` contient l'identifiant qui reconnaît cette session.

```yaml
harness_session_id: "<session-id>"
session:
  date: "2026-12-08"
  mode: "single-session"
  declared_scope: "기획 묶음 refund-2026-12 를 새 컨텍스트에서 검사"
  resumed_from: "sessions/session-2026-12-07-refund-policy.md"
next_action: "기획 묶음 refund-2026-12 를 strata.review 로 검사한다"
```

### L'instantané avant compactage

Quand un compactage survient pendant la session, le hook laisse des lignes comme celles-ci (« Compaction 스냅샷 저장 », instantané de compactage enregistré ; à la restauration, lire le fichier actif).

```text
📸 Strata: Compaction 스냅샷 저장 — <시각>
   복원 시 .strata/local/active/session-2026-12-08-refund-review.yaml 참조
```

L'instantané (`.strata/local/last-compaction.yaml`) liste les fichiers que l'agent relit après le compactage, et dans quel ordre.

```yaml
compaction:
  occurred_at: "<시각>"
  warning: |
    Compaction이 발생했습니다.
    대화 내역이 요약되었을 수 있습니다.
    다음 파일을 참조하여 컨텍스트를 복원하세요:
    - .strata/local/active/session-2026-12-08-refund-review.yaml
    - .strata/local/session-plan.yaml
    - ~/workspace/shop-docs/.strata/decisions.yaml

recovery_steps:
  - ".strata/local/active/session-2026-12-08-refund-review.yaml 에서 현재 진행 중인 태스크 확인"
  - "session-plan.yaml 에서 세션 실행 계획 확인"
  - "decisions.yaml 에서 이번 세션의 결정 사항 확인"
  - "필요한 참조 파일만 최소한으로 다시 로드"
```

Après le compactage, l'en-tête ne retient que le fichier actif **de cette session**. Le fichier de la veille est seulement compté, sous la forme `1 other`.

```text
next action: 기획 묶음 refund-2026-12 를 strata.review 로 검사한다 [active/session-2026-12-08-refund-review.yaml, 1 other] · mode single-session
latest handoff next: 기획 묶음 refund-2026-12 를 strata.review 로 새 컨텍스트에서 검사하고, 사유 칸 건을 alice 에게 묻는다 [sessions/session-2026-12-07-refund-policy.md]
```

Si une autre session qui n'a pas écrit de fichier actif subit un compactage, elle ne s'approprie pas le fichier actif d'une autre : elle dit seulement qu'elle n'a pas le sien.

```text
next action: (no active file for this session, 2 other session file(s) not used)
```

Vérification : c'est bon si la première réponse de la nouvelle session reprend tels quels les éléments en cours de la passation, et si, après le compactage, le `next action` de l'en-tête pointe vers le fichier actif de cette session.

## Ce qui s'est passé

- **La mémoire est dans les fichiers, pas dans la conversation.** C'est ce qu'impose la carte must `rec.session.state-in-files`. Ce que l'agent a lu dans cette leçon — l'en-tête, `latest.md`, l'ordre, l'enregistrement de décision, la spécification — a été entièrement laissé sous forme de fichiers aux leçons 1 à 9. C'est pourquoi, même ouvert par un autre agent ou sur une autre machine, le travail repart du même endroit.
- **La reprise prend deux formes.** D'une session à l'autre, c'est la passation (`latest handoff next`) qui s'en charge ; au sein d'une session, le compactage est couvert par le fichier actif et l'instantané. Le fichier actif reconnaît sa propre session grâce à `harness_session_id` : même si plusieurs sessions tournent en même temps dans le même dépôt, aucune ne reprend le travail d'une autre après un compactage.
- **Quand il n'y a pas de passation.** La ligne `resume:` de l'en-tête indique où elle a cherché, et invite à consulter les fichiers de notes du dépôt et le `git log` avant d'interroger la personne (leçon 4).
- **Pour voir un sujet d'un coup d'œil, ouvrez sa page de nœud.** Une fois l'index construit, `projects/shop-docs/nodes/refund.md` dans le vault rassemble sur une seule page la spécification, les décisions, la planification et le journal de travail du sujet `refund` (sections 최종형상 forme finale, 결정 décisions, 작업이력 journal de travail). C'est une page générée : vous ne faites que la lire.

  ```text
  ## 최종형상
  - **[[refund-guide]]** (specification, active, updated 2026-12-07) — paths 2
  ## 결정
  - **[[DEC-2026-12-07-01]] (현행)** 2026-12-07 — 환불 신청 기한
  ## 작업이력
  - 2026-12-07 [[session-2026-12-07-refund-policy]] — doc_change 선언 없음
  ```

## En cas de blocage

| Ce que vous voyez | Que faire |
|---|---|
| Pas de ligne `latest handoff next:` | Vérifiez que `STRATA_VAULT` est défini et que `sessions/latest.md` existe. Si le `next_session` de la passation est vide, la ligne n'apparaît pas |
| `next action` pointe vers le travail de la veille | Cette session n'a pas encore de fichier actif. L'agent en écrit un avant de commencer un travail qui modifie des fichiers |
| `no active file for this session` après un compactage | Le fichier actif de cette session n'a pas de `harness_session_id`, ou en a un différent. Faites inscrire par l'agent l'identifiant de session du harnais |
| `latest handoff pending for other machines: …` | Éléments restants de la passation de la veille qui ne peuvent être débloqués que sur d'autres machines. Ce n'est pas le travail de cette machine |

## Leçon suivante

Le parcours commun s'arrête ici. Vous avez fait un tour complet : installation, planification, spécification, décision, implémentation, vérification, passation et session suivante.

- Pour passer à un projet avec du code, rendez-vous au [parcours web](../web/01-profile.md) (Next.js) ou au [parcours API](../api/01-profile.md) (Kotlin et Spring). Ces deux parcours supposent que vous avez terminé celui-ci et ne traitent que ce qui change selon la stack, comme le choix d'un profil et le contrôle des couches.
- Pour l'appliquer tout de suite à votre propre projet, commencez par [Adopter le kit dans un projet](../../guides/set-up-a-project.md). Chacune des étapes essayées dans ce parcours est détaillée dans des guides pratiques comme [Consigner une décision](../../guides/record-a-decision.md) et [Passation et reprise](../../guides/handoff-and-resume.md).
- Si vous vous demandez pourquoi les choses sont faites ainsi, commencez par [Vue d'ensemble](../../concepts/overview.md).
