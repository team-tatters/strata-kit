---
title: "3. Créer les consignes"
sidebar: { order: 3 }
status: ready   # draft | ready — seules les pages ready sont publiées
translated_from: 7c980f09e6b6
---

# 3. Créer les consignes

## Ce que vous allez faire

Les leçons 1 et 2 ont préparé le kit et le vault. Vous allez maintenant créer le dépôt d'exemple `shop-docs` et y placer
les **fichiers de consignes** (`AGENTS.md`, `CLAUDE.md`) que l'agent lit à chaque session. Un fichier de consignes est le
contrat qui énonce « les règles que l'agent respecte dans ce projet ».

Les consignes sont créées par l'**assistant** (`tools/wizard.py`). L'assistant diagnostique le projet et propose, parmi les
**cartes** — chacune énonce une règle —, celles qui lui conviennent. Les cartes ont une force : must se respecte toujours,
should peut être désactivé en consignant la raison. Les fichiers ne sont créés **qu'après que vous avez lu la proposition
et l'avez approuvée**. Les consignes ne changent jamais sans approbation.

À la fin de cette leçon, vous aurez exécuté vous-même les quatre étapes de l'assistant (diagnostic → proposition →
approbation → génération et contrôle) et vous saurez lire ce que demande chaque ligne de la proposition.

## À vous de jouer

Créez d'abord le dépôt d'exemple : un petit dépôt qui ne contient qu'un README et une page d'aide sur les remboursements,
encore vide.

```sh
$ mkdir -p ~/workspace/shop-docs && cd ~/workspace/shop-docs && git init
$ printf '# shop-docs\n\n주문·결제·환불 안내 문서.\n' > README.md
$ mkdir docs && printf '# 환불 정책\n' > docs/refund.md
$ git add -A && git commit -m init
```

(Le README indique « pages d'aide sur les commandes, les paiements et les remboursements » ; `docs/refund.md` s'intitule
« Politique de remboursement ».)

D'habitude, il suffit de confier cela à l'agent ainsi :

```text
> Mets en place les consignes strata pour ce projet
```

L'agent mène pour vous les quatre étapes ci-dessous et vous interroge chaque fois qu'il y a quelque chose à décider. Dans
cette leçon, vous les exécutez vous-même pour voir ce qui se passe à chaque étape.

### Étape 1 : diagnostic

L'assistant parcourt le dépôt et renvoie, sous forme de questions, les faits dont il a besoin pour choisir les règles mais
qu'il ne connaît pas encore. Chaque question est donnée en anglais (`en:`) et en coréen (`ko:`) ; seules les lignes en
coréen sont reproduites ci-dessous (abrégé).

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" diagnose . --apply
```

```text
matched_profiles: {}
always_loaded_total: 0
budget_ok: true
open_questions:
- key: domain
  ko: 업무(회사) 프로젝트입니까, 개인 프로젝트입니까? 핸드오프와 지식이 갈 곳이 정해집니다.
- key: team_size
  ko: 이 프로젝트에 몇 명이 함께 일합니까?
- key: lifetime
  ko: 예상 수명은 몇 달, 몇 년, 아니면 일회성입니까?
- key: cross_domain_writes
  ko: 서로의 데이터를 쓰는 도메인 경계가 몇 개입니까?
- key: shared_envs
  ko: 공유 환경(dev·stage·prod)은 무엇이 있습니까?
- key: harnesses
  ko: 어떤 하네스를 씁니까(Claude Code, Codex, Quilt)?
- key: runtime
  ko: 'kit 이 모든 실행 경로에서 같은 python 으로 돌게 무엇을 쓸까요? …'

wrote ~/workspace/shop-docs/.strata/kit/diagnosis.yaml
```

- `matched_profiles: {}` — un **profil** est un choix de cartes et un réglage des contrôles préparés d'avance pour une
  stack (Next.js, Kotlin · Spring, etc.). Ce dépôt ne contient que du Markdown : aucun profil de stack ne correspond. Dans
  ce cas, on choisit `core.generic`, qui n'utilise que les consignes communes.
- `always_loaded_total: 0` — la taille (en octets) des consignes lues à chaque session. Il n'y a pas encore de consignes,
  d'où 0.
- `open_questions` — les faits nécessaires pour choisir les règles. Les questions (en coréen, à cause de `--locale ko`)
  demandent : s'agit-il d'un projet professionnel ou personnel, combien de personnes y travaillent, quelle durée de vie
  est prévue, combien de frontières de domaine écrivent les données les unes des autres, quels environnements partagés
  existent, quels harnais vous utilisez, et comment le kit doit exécuter Python. Le harnais désigne l'application qui fait
  tourner l'agent (Claude Code, Codex, etc.). Vous répondez à ces questions à l'étape suivante.

### Étape 2 : proposition

En répondant aux questions, vous produisez la proposition. La plupart des réponses passent par `--answer clé=valeur`, et
quelques faits courants ont leur propre option (`--uses-vault`, `--domain`, `--harness`). Ici, les réponses disent : un
projet personnel mené seul, qui utilise le vault, travaillé dans Claude Code, des documents destinés à durer des années.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" recommend . \
    --profile core.generic --uses-vault yes --domain personal --harness claude --locale ko \
    --answer team_size=1 --answer lifetime=years --answer shared_envs=none --answer runtime=uv-venv \
    --apply
```

```text
proposal: 19 cards (12 must), 0 waived, 0 problems → ~/workspace/shop-docs/.strata/kit/proposal.yaml
  facts: uses_vault True, uses_quilt False, domain_work False
  = rec.decision.orchestrator-decisions-flow-to-records: not loaded (condition uses_quilt)
  = rec.kb.generated-views: loaded (condition uses_vault)
  = rec.kb.link-currency: loaded (condition uses_vault)
  ? rec.data.soft-delete-only: not adopted — “삭제는 소프트 삭제만” 카드를 이 프로젝트의 must 로 채택합니까? …
  ? rec.kb.covers-owner: adopted (default from fact:uses_vault) — “바뀐 코드에는 소유 문서가 있다” …
  ? rec.kb.session-records-in-vault: adopted (default from fact:uses_vault) — “세션 기록은 코드 저장소가 아니라 vault 에 둔다” …
  ? rec.placement.minimal-strata-in-code-repo: not adopted — “코드 저장소에는 팀이 실행하는 것만 둔다” …
  ? rec.workflow.worktree-only-with-consent: not adopted — “작업 트리는 사용자 동의가 있을 때만” …
  ? enforcement: none declared — undeclared families are block (coverage, stages: advisory) …
  = answer team_size: 1 (no reason given: --because)
  …
  ? cross_domain_writes: not answered (--answer cross_domain_writes=…)
```

La première ligne est le résumé : 19 cartes proposées, dont 12 must, et la proposition enregistrée dans
`.strata/kit/proposal.yaml`. Les lignes suivantes se lisent d'après le symbole en tête. (Les phrases coréennes entre
guillemets sont les affirmations des cartes : « les suppressions sont uniquement logiques », « le code modifié a un
document propriétaire », « les traces de session vont dans le vault, pas dans le dépôt de code », « le dépôt de code ne
contient que ce que l'équipe exécute », « les arbres de travail seulement avec le consentement de l'utilisateur ».)

| Symbole | Signification | Dans cet exemple |
|---|---|---|
| `=` | Déjà tranché par vos réponses ou par les faits | Vous avez répondu que vous utilisez le vault, donc deux cartes liées au vault sont activées ; vous n'utilisez pas Quilt, donc la carte de l'orchestrateur est écartée |
| `?` | Ce que vous pouvez changer | Cinq cartes must dont vous choisissez l'adoption, la déclaration des niveaux de contrôle, et une question encore sans réponse |

Pour changer une adoption, ajoutez `--adopt rec.data.soft-delete-only` ou `--decline rec.kb.covers-owner=raison` à la
même commande et relancez-la. Un refus porte toujours sa raison, pour que la personne suivante sache pourquoi on a décidé
ainsi. Les réponses peuvent aussi porter une raison, avec `--because team_size=raison` ; sans raison, vous voyez
`no reason given`, comme ci-dessus.

### Étape 3 : approbation

Ouvrez `.strata/kit/proposal.yaml`, lisez-le, puis remplacez `approved: false`, tout en bas, par `approved: true`. Cette
seule ligne est la marque qu'« une personne l'a lu et accepté ». Si vous tentez de créer les fichiers avant d'approuver,
l'assistant refuse.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" generate . --apply
proposal.yaml is not approved (set approved: true after the user reviews it); use --out <dir> for a review copy
```

### Étape 4 : génération et contrôle

Une fois la proposition approuvée, créez les fichiers de consignes (`generate`), puis contrôlez que les consignes
produites respectent les critères (`verify`).

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" generate . --apply
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" verify .
```

## Ce que vous devez voir

`generate` affiche une ligne par fichier écrit : `AGENTS.md` et `CLAUDE.md` à la racine du dépôt, et des fichiers de
configuration sous `.strata/`. La première ligne signifie que le dossier d'état local de la session (`.strata/local/`) a
été ajouté au `.gitignore`. La taille des fichiers sous `runtime/` varie un peu d'une machine à l'autre, car ils
contiennent des chemins.

```text
updated .gitignore: .strata/local/ (session state stays untracked)
wrote AGENTS.md (3718 B)
wrote CLAUDE.md (1664 B)
wrote .strata/profile.yaml (136 B)
wrote .strata/kit/registry.yaml (1139 B)
wrote .strata/kit/quilt-charter.ko.md (1279 B)
wrote .strata/kit/quilt-piece.ko.md (863 B)
wrote .strata/kit/runtime/env.sh (608 B)
wrote .strata/kit/runtime/claude-settings.json (768 B)
wrote .strata/kit/runtime/mcp.json (686 B)
wrote .strata/kit/runtime/launchd-environment.plist.xml (950 B)
wrote .strata/kit/runtime/README.ko.md (964 B)
```

`verify` contrôle que les consignes sont réellement utilisables. Voici l'essentiel (abrégé).

```text
always_loaded_total: 5382
budget_bytes: 12288
budget: ok
…
approved_musts: 12
sample:set up guidance for this project: strata.init-wizard (expected strata.init-wizard)
sample:write the acceptance criteria: strata.spec (expected strata.spec)
sample:handoff: strata.handoff (expected strata.handoff)
sample:is it done? verify: strata.verify (expected strata.verify)
```

C'est réussi si vous voyez `budget: ok` et `approved_musts: 12`, et si, sur chaque ligne `sample:`, la skill de gauche est
la même que la skill attendue entre parenthèses.

## Ce qui s'est passé

- **`AGENTS.md` est le contrat.** Il contient les 12 cartes must approuvées, les cartes should et les faits du projet, et
  tout agent — Claude Code, Codex ou un autre — lit ce fichier. **`CLAUDE.md`** est un court index pour Claude Code : il
  ne contient que « lisez d'abord `AGENTS.md` », l'emplacement de la base de connaissances et la liste des hooks.
- **Il y a un budget de taille.** Les deux fichiers sont lus à chaque session ; ils sont donc produits de façon à ne pas
  dépasser 12 Ko à eux deux (`budget_bytes: 12288`). Les textes de règles longs restent derrière des liens et ne sont lus
  qu'au besoin. Cet exemple pèse 5382 octets.
- **Les lignes `sample:` testent que les phrases mènent à la bonne skill.** Elles vérifient que des formulations comme
  « passation » ou « c'est fini ? » sont bien dirigées vers la skill chargée de ce travail. À la leçon suivante, vous
  confierez un vrai travail par ce chemin.
- **`.strata/kit/runtime/`** contient le Python et les variables d'environnement que le kit utilise dans ce projet. Ces
  réglages ont été produits d'après `--answer runtime=uv-venv` à l'étape 2.
- **Une proposition approuvée n'est jamais écrasée.** Si les cartes du kit changent plus tard et que vous relancez
  `recommend`, le `proposal.yaml` approuvé reste tel quel et la nouvelle proposition est écrite à côté, dans
  `proposal.next.yaml`. Comparez les deux, reportez ce que vous voulez, puis approuvez à nouveau.

Les cartes et leur force sont expliquées en détail dans [Cartes et règles de base](../../concepts/cards-and-constitution.md).

## En cas de blocage

| Ce que vous voyez | Ce qu'il faut faire |
|---|---|
| `proposal.yaml is not approved` | Revenez à l'étape 3, lisez la proposition et passez-la à `approved: true` |
| `budget: FAIL` (`AGENTS.md+CLAUDE.md … B > 12,288 B`) | Les consignes dépassent 12 Ko. Désactivez avec `--waive carte=raison` les cartes should dont ce projet n'a pas besoin, puis relancez la proposition |
| Une question indiquant que plusieurs profils correspondent | Choisissez avec `--profile` la stack que vous utilisez principalement |
| Vous voulez seulement examiner, sans encore écrire dans le dépôt | Utilisez `--out /tmp/review` au lieu de `--apply` pour créer les fichiers dans un autre dossier |

## Leçon suivante

[4. Première session](04-first-session.md) — ouvrez Claude Code dans `shop-docs`, lisez l'en-tête et confiez un premier
travail.
