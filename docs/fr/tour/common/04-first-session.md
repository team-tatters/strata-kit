---
title: "4. Première session"
sidebar: { order: 4 }
status: ready   # draft | ready — seules les pages ready sont publiées
translated_from: 0c4cab754660
---

# 4. Première session

## Ce que vous allez faire

Vous avez créé les fichiers de consignes à la leçon 3 ; vous ouvrez maintenant Claude Code dans `shop-docs` et vous lui
confiez un premier travail. À la fin de cette leçon, vous saurez ce qu'il faut vérifier à l'ouverture d'une session et vous
pourrez juger par vous-même si l'agent suit les règles. Trois choses sont à observer :

- **L'en-tête** — les quelques lignes affichées dès l'ouverture de la session. Elles indiquent dans quel projet vous êtes, sous quelles règles, et quel travail était en cours
- **La skill d'entrée `using-strata`** — le premier point de passage, qui envoie ce que vous dites à la skill (une procédure que l'agent suit) chargée de ce travail
- **Demander avant de modifier** — avant d'écrire un fichier, l'agent expose l'objectif et l'impact, et obtient votre confirmation

De cette leçon jusqu'à la leçon 10, vous menez un seul travail jusqu'au bout : à partir d'une note de réunion sur la
révision de la politique de remboursement, réécrire la page d'aide `docs/refund.md`.

## À vous de jouer

```sh
$ cd ~/workspace/shop-docs
$ claude
```

À l'ouverture de la session, le hook de démarrage du plugin affiche l'en-tête, et l'agent le lit avant sa première réponse.
La commande qu'appelle le hook donne le même contenu si vous la lancez vous-même ; servez-vous-en pour vérifier depuis
l'extérieur d'une session : `"$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" header .`

Confiez maintenant le premier travail. Collez la note de réunion telle quelle, sans la retoucher. Une note ordinaire mélange
ce qui a été décidé, ce qui ne l'a pas été et des considérations d'implémentation ; faire le tri est le sujet de la leçon
suivante.

```text
> 환불 정책을 바꾸기로 했어. 회의 메모를 정리해서 안내 문서까지 고치고 싶어.
  - 환불 신청 기한이 7일이라 짧다는 문의가 많다. 14일이나 30일로 늘리자. 어느 쪽인지는 아직.
  - 다운로드한 디지털 상품은 환불하지 않는다. 다운로드 전이면 기한 안에 환불한다.
  - 카드 결제는 결제 취소로, 계좌이체는 고객 계좌 입금으로 돌려준다.
  - 환불은 신청을 받은 날부터 영업일 3일 안에 처리한다.
  - 안내 문서(docs/refund.md)를 자주 묻는 질문 형식으로 다시 쓴다.
  - refund_request 테이블에 reason 컬럼을 추가하자는 의견도 나왔다.
```

En français : « Nous avons décidé de changer la politique de remboursement. Je veux mettre au propre la note de réunion et aller jusqu'à corriger la page d'aide. »

- Beaucoup de clients trouvent trop court le délai de demande de remboursement de 7 jours. Le porter à 14 ou 30 jours ; lequel des deux n'est pas encore décidé.
- Les produits numériques téléchargés ne sont pas remboursés. Avant téléchargement, ils sont remboursés dans le délai.
- Les paiements par carte sont restitués par annulation du paiement ; les virements, par un versement sur le compte du client.
- Les remboursements sont traités dans les 3 jours ouvrés suivant la réception de la demande.
- Réécrire la page d'aide (docs/refund.md) sous forme de questions fréquentes.
- Quelqu'un a aussi proposé d'ajouter une colonne reason à la table refund_request.

## Ce que vous devez voir

### L'en-tête

L'en-tête est la première chose à lire chaque fois que vous ouvrez une session. Où la session précédente s'est arrêtée,
quelles règles s'imposent à celle-ci : tout y est.

```text
strata · project shop-docs · profile core.generic · domain personal · locale ko
must cards (12): rec.process.confirm-before-state-change, rec.decision.record-immediately, rec.architecture.no-layer-violation, rec.naming.follow-convention, rec.session.state-in-files, rec.deploy.only-for-env-specific-verification, rec.handoff.pending-has-blocker, rec.verify.evidence-not-impression, rec.kb.generated-views, rec.kb.link-currency, rec.kb.covers-owner, rec.kb.session-records-in-vault · adopted: rec.kb.covers-owner, rec.kb.session-records-in-vault · conditional: rec.kb.generated-views, rec.kb.link-currency
waived should cards: none
restart signal: past about 400K tokens (limit 600K), or two failures on one hypothesis → wrap up, hand off, new session (rec.session.split-at-task-boundary)
core revision: <hash> · adapter revision: <hash> (kit now: <hash>)
next action: (no active task file — read-only, or a state-changing session that has not written one)
machine: <machine> (registered) — records and pending items carry this alias
resume: no handoff at ~/workspace/vault/projects/shop-docs/sessions/latest.md and no active file — before asking, look in this repository: NOTES/HANDOFF/TODO-like files, git log -10, git branch
skill registry: core ok(16 routes) · profile core.generic absent · user absent · project ok(0 routes, .strata/kit/registry.yaml)
```

| Ligne | Comment la lire |
|---|---|
| `strata · project …` | Dans quel projet et avec quel profil vous travaillez. On y voit `core.generic`, choisi à la leçon 3, et le `locale ko` final est le `--locale ko` donné à la leçon 3 |
| `must cards (12)` | Les règles que cette session ne peut pas enfreindre. `adopted` désigne les cartes adoptées dans l'assistant ; `conditional`, les cartes activées d'elles-mêmes parce que vous utilisez le vault |
| `restart signal` | Quand la conversation devient aussi longue, ou qu'une même hypothèse échoue deux fois, il faut faire le point, rédiger une passation et passer à une nouvelle session |
| `core revision` | La version du kit à partir de laquelle les consignes ont été produites. Si le kit a changé depuis, elle diffère de la version actuelle entre parenthèses |
| `next action` | Le travail que menait cette session. Rien n'a encore commencé, la ligne est donc vide |
| `machine` | L'alias de cette machine (le `STRATA_ENV` choisi à la leçon 1). Il sert à indiquer sur quelle machine un point en suspens d'une passation doit être résolu |
| `resume` | La passation à reprendre (la trace laissée par la session précédente). Il n'y en a pas encore, la ligne dit donc de regarder les traces du dépôt (fichiers de notes, `git log`) avant de demander à une personne |
| `skill registry` | De quelles couches a été lue la table qui envoie les demandes vers les skills |

Si une carte doit toujours être adoptée, dans tous les projets, inscrivez-la dans `wizard.adopt_cards` de
`~/.strata/config.yaml`. L'assistant la propose alors déjà adoptée.

### La première réponse de l'agent

La formulation de l'agent varie un peu d'une fois à l'autre, mais le contenu et l'ordre restent les mêmes (extrait) : un
résumé de l'en-tête, le mode de travail, la skill qu'il va utiliser et pourquoi, puis une demande de confirmation avant
d'écrire des fichiers.

```text
strata · shop-docs · core.generic · personal — must 12장, next action 없음, 핸드오프 없음
작업 모드: 여러 세션 — 기획·명세·구현까지 이어지고 오더가 생길 것입니다.
경로: 바깥 기획 원천(회의 메모)이 들어왔으므로 strata.planning 을 씁니다. 메모를 사실로 나눈 뒤 명세(strata.spec)로 갑니다.

상태를 바꾸기 전에 확인합니다.
- 목적: 이 세션의 상태 파일과 기획 묶음을 만든다
- 영향: shop-docs/.strata/local/active/session-2026-12-07-refund-policy.yaml (저장소에 올라가지 않는 로컬 파일),
        vault projects/shop-docs/planning/refund-2026-12/ (원문·사실 목록·대조표·정리본)
- 되돌림: 두 곳을 지우면 됩니다. 코드 저장소의 추적 파일은 아직 건드리지 않습니다
진행할까요?
```

En français : « 12 cartes must, pas de prochaine action, pas de passation. Mode de travail : plusieurs sessions — le travail va de la planification à la spécification puis à l'implémentation, et produira un ordre. Aiguillage : une source de planification extérieure (une note de réunion) est arrivée, j'utilise donc strata.planning ; après avoir découpé la note en faits, je passe à la spécification (strata.spec). Confirmation avant de modifier l'état — objectif : créer le fichier d'état de cette session et le dossier de planification ; impact : un fichier local qui n'est pas versionné dans le dépôt, et un dossier dans le vault (original, liste des faits, tableau de correspondance, documents mis au propre) ; retour arrière : supprimer ces deux emplacements ; aucun fichier suivi du dépôt de code n'est encore touché. Je continue ? »

Lisez l'objectif, l'impact et le retour arrière, et acceptez s'ils vous conviennent :

```text
> D'accord
```

Une fois que l'agent a écrit le fichier d'état de cette session (le fichier actif, voir « Ce qui s'est passé » plus bas), la
ligne `next action` de l'en-tête est remplie. Pour vérifier que l'agent a bien consigné son état dans un fichier, appelez de
nouveau l'en-tête et ne regardez que cette ligne.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" header . | grep "next action"
next action: 환불 정책 개정 메모를 기획 묶음으로 나눈다 (strata.planning) [active/session-2026-12-07-refund-policy.yaml] · mode multi-session
```

(La prochaine action se lit « découper la note sur la politique de remboursement en dossier de planification ».)

Vérification : c'est bon si la première réponse commence par un résumé de l'en-tête, nomme le mode de travail et la skill en
donnant une raison, et si l'agent a exposé l'objectif, l'impact et le retour arrière et vous a demandé avant d'écrire le
moindre fichier.

## Ce qui s'est passé

- **La skill d'entrée passe en premier.** La première règle de `AGENTS.md` est « toute session commence par `using-strata` ».
  Cette skill ne fait pas le travail elle-même ; elle fait seulement deux choses : elle montre où vous en êtes grâce à
  l'en-tête, et elle envoie la demande à la skill chargée de ce travail. Une source brute comme une note de réunion va à
  `strata.planning`, la rédaction des critères d'acceptation (les conditions qui doivent être vraies une fois le travail
  terminé) va à `strata.spec`, et « c'est fini ? » va à `strata.verify`.
- **Le mode de travail fixe la quantité de traces à laisser.** Une session en lecture seule ne laisse aucun fichier. Dès
  qu'elle modifie un fichier, elle passe en mode session unique et écrit un fichier actif ; un travail comme celui-ci, qui
  s'étend sur plusieurs sessions et produira un ordre (des instructions qui découpent la spécification en unités de travail,
  leçon 7), passe en mode plusieurs sessions et laisse une passation à chaque session.
- **Le fichier actif** (`.strata/local/active/<nom>.yaml`) est un fichier local qui indique ce que fait cette session. L'agent
  y inscrit l'ID de session de l'application dans `harness_session_id` ; ainsi, même si la conversation est compactée ou
  interrompue, l'en-tête retrouve le même fichier (vous le verrez à la leçon 10). Son contenu est court :

  ```yaml
  harness_session_id: "<session-id>"
  session:
    date: "2026-12-07"
    mode: "multi-session"
    declared_scope: "환불 정책 개정 메모 → 기획 묶음 → 명세 → 안내 문서 수정"
    order_ref: null
  next_action: "환불 정책 개정 메모를 기획 묶음으로 나눈다 (strata.planning)"
  ```

  (Le périmètre déclaré se lit « note sur la politique de remboursement → dossier de planification → spécification →
  correction de la page d'aide ».)

- **Il demande, puis il modifie.** C'est ce qu'impose la carte must `rec.process.confirm-before-state-change`. Avant de
  modifier l'état — écrire un fichier, faire un commit, supprimer, appeler l'extérieur —, l'agent expose l'objectif, l'impact
  et le retour arrière, et obtient une confirmation. Il ne demande rien quand il se contente de lire.

Le cheminement complet de la skill d'entrée vers les autres skills est décrit dans
[Les skills et le déroulement du travail](../../concepts/skills-and-flow.md).

## En cas de blocage

| Ce que vous voyez | Que faire |
|---|---|
| Pas d'en-tête | Vérifiez que le plugin est installé (`claude plugin list`) et que `STRATA_KIT` est défini. Si `STRATA_KIT` pointe vers un endroit où il n'y a pas de kit, une seule ligne s'affiche : `strata: no kit engine at … — unset STRATA_KIT to use the plugin's own, or point it at a strata-kit clone` |
| `strata: wizard header failed — …No module named 'yaml'` | Le hook a tourné avec un python autre que celui de l'environnement virtuel du kit. Lancez `uv sync` dans le dossier du kit, ou faites pointer `STRATA_PYTHON` vers `.venv/bin/python` du kit. Pour ce projet, vous pouvez aussi appliquer `.strata/kit/runtime/README.ko.md`, produit par `--answer runtime=uv-venv` à la leçon 3 |
| L'agent répond tout de suite sans l'en-tête | Dites « using-strata d'abord ». Si rien ne change, vérifiez que vous avez ouvert la session dans le dossier qui contient `AGENTS.md` et `CLAUDE.md` |

## Leçon suivante

[5. De la planification à la spécification](05-plan-to-spec.md) — découper la note de réunion collée en liste de faits, et
écrire sous forme de spécification ce qui doit être vrai une fois le travail terminé.
