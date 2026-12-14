---
title: Format des documents
status: ready   # draft | ready — seules les pages ready sont publiées
translated_from: 288878ad74a2
---

# Format des documents

## Résumé

Cette page est à consulter quand vous écrivez vous-même des documents dans le vault, ou quand vous vérifiez que le frontmatter d'un document écrit par un agent est correct. Tout document Markdown du vault commence par un bloc YAML appelé frontmatter. Ce n'est pas l'[en-tête](../glossary.md) affiché au démarrage d'une session : c'est l'endroit où le document indique son type et son état. Trois champs sont nécessaires dans tous les documents, `title`, `type` et `created` ; les autres champs obligatoires dépendent de `type`. Cette page récapitule le frontmatter des trois types les plus utilisés.

- Les **documents de connaissance** (spécifications `specification`, concepts `concept`, etc.) décrivent l'état actuel des choses et sont mis à jour sur place. Les spécifications et les concepts désignent avec `covers` le code dont ils sont la référence.
- Les **documents de planification** (`planning`) sont des textes de planification importés de l'extérieur. Le texte source n'est jamais modifié ; seuls la section finale `## 구현 검토` (revue d'implémentation) et le bloc `implementation` du frontmatter sont mis à jour.
- Les **notes de décision** (`decision`) sont des copies lisibles par les personnes, générées à partir des enregistrements de décision. On ne les écrit pas à la main. La référence d'une décision est l'enregistrement YAML qu'écrit `decision add`.

Les champs obligatoires sont fixés par `_meta/taxonomy.yaml`, et le format de leurs valeurs par la [source du format des documents](../../../core/docs/fr/knowledge-base/document-format.md) du kit.

## Tableau

**Champs communs à tous les documents**

| Champ | Obligatoire | Sens |
|---|---|---|
| `title` | tous les documents | Titre du document |
| `type` | tous les documents | Type de document. Il détermine les champs obligatoires et la structure du corps |
| `created` | tous les documents | Date de création, `YYYY-MM-DD` |
| `id` | recommandé | Id du document, qui ne change pas en cas de déplacement ou de renommage |
| `project` | documents de projet | Nom du projet |
| `status` | selon le type | État du document. Le cycle par défaut est `draft → active → review-needed → superseded → archived` |
| `nodes` | spécifications, concepts, décisions, sessions, etc. | Liste des ids des [nœuds](../glossary.md) thématiques auxquels appartient ce document |
| `sources` | lors de la mise à jour d'un document de connaissance | Liens vers les sessions et tâches qui en sont la preuve |
| `updated` | facultatif | Date de la dernière modification. Si vous avez installé le hook `kb stamp`, c'est lui qui la renseigne (le plugin n'installe pas ce hook) |
| `superseded_by` | quand `status: superseded` | Le document qui a remplacé celui-ci |
| `related` | facultatif | Liens de mention. La propriété s'exprime avec `covers` |
| `tags` | facultatif | Format `namespace/value` recommandé (`project/shop-api`, `domain/refund`) |

**Champs obligatoires supplémentaires selon le type**

| `type` | Champs obligatoires supplémentaires |
|---|---|
| `specification` | `status`, `nodes` |
| `concept` | `nodes` |
| `planning` | `project`, `status`, `nodes`, `source`, `implementation` |
| `decision` | `project`, `status`, `nodes` |
| `session` | `project`, `machine`, `nodes` |

**Les quatre clés de `covers`** — utilisées seulement par les spécifications et les concepts.

| Clé | Contenu | Exemple |
|---|---|---|
| `paths` | Chemins relatifs au dépôt, comparés comme sous-chaînes | `service/order-api/src/main/kotlin/com/example/order/refund/` |
| `symbols` | Noms de classes et de fonctions | `RefundCalculationService` |
| `endpoints` | Méthode HTTP et préfixe de chemin | `POST /v1/orders/{id}/refunds` |
| `tables` | Noms de tables | `refund_items` |

**Le bloc `implementation` d'un document de planification**

| Clé | Sens |
|---|---|
| `status` | Résultat de la revue d'implémentation. L'une des valeurs `unreviewed`, `implemented`, `partial`, `diverged`, `not-implemented`, `superseded` |
| `reviewed` | Date de la dernière revue. Omis si `unreviewed` |
| `spec` | Lien vers le document de connaissance (la spécification de la forme réalisée) qui reflète cette planification. Seulement s'il existe |

**Champs d'un enregistrement de décision** — les champs situés sous `decision:` dans le YAML qu'écrit `decision add`.

| Champ | Option qui le remplit | Sens |
|---|---|---|
| `id`, `date` | automatique | `DEC-<date>-<numéro>` et la date de l'enregistrement |
| `topic` | `--topic` | Sujet |
| `decision` | `--decision` | Ce qui a été décidé |
| `reason` | `--reason` | Raison |
| `alternatives` | `--alternative` (répétable) | Alternatives examinées mais non retenues, et pourquoi elles ont été écartées |
| `background` | `--background` (répétable) | Concepts et documents consultés |
| `affects` | `--affects` (répétable) | Ce que la décision touche |
| `session`, `summary` | `--session`, `--summary` | La session où la décision a été prise, et son résumé en une ligne |
| `nodes` | `--nodes` | Ids des nœuds thématiques |
| `supersedes` | `--supersedes` | Décisions antérieures que celle-ci remplace |
| `verification_tier` | `--tier` | Niveau de vérification : `solo`, `self_verified`, `cross_verified` |
| `status`, `withdrawn_reason` | `decision withdraw` | Seulement en cas de retrait : `withdrawn` et la raison |

## Compléments

**`covers` exprime une propriété, pas une mention.** Une surface de code est possédée par exactement un document ; en cas de chevauchement, la validation émet un avertissement. On y inscrit des unités stables face aux déplacements, comme des modules, des packages ou des préfixes de route, et non des fichiers un par un. Une simple mention va dans `related`. Si cette distinction se brouille, un même fichier finit possédé par plusieurs documents, et le contrôle qui cherche le document propriétaire du code modifié devient du bruit. On y inscrit des chemins de code : le code lui-même n'est pas copié dans le vault.

**Quand le code a changé sans que le document soit modifié.** Inscrivez `doc_change: none` accompagné de `doc_change_reason` dans le document de session ou de tâche. Un `none` sans raison n'est pas accepté. Sans l'un ni l'autre, et si le document propriétaire n'est pas mis à jour non plus, le contrôle de clôture de session l'enregistre comme dette sur ce nœud.

**Les deux états d'un document de planification.** Le `status` du frontmatter est l'état de la planification elle-même (`requested`, `planned`, `in-progress`, `realized`, `on-hold`, `archived`), tandis que `implementation.status` est le résultat de la comparaison avec le code. Ce sont deux axes distincts. Une planification déjà déployée (`realized`) peut différer du code, et c'est cela, `diverged`. Avec `diverged` ou `partial`, le tableau `## 구현 검토` doit comporter des lignes de différence. Ses colonnes sont `항목 | 기획 | 구현 | 차이 | 근거` (élément, planification, implémentation, différence, preuve). La façon de juger une différence est décrite dans [Juger un écart entre planification et implémentation](../guides/judge-a-divergence.md).

**Les notes de décision sont générées.** `decision add`, `supersede` et `withdraw` régénèrent les notes dans le dossier `projects/<projet>/decisions/` du vault, au cours de l'exécution même qui écrit l'enregistrement. Le frontmatter d'une note contient `title`, `id`, `type: decision`, `project`, `status`, `created`, `aliases` et `source_record`. Le `status: superseded` d'une décision remplacée n'est pas stocké dans son enregistrement : il est déduit du champ `supersedes` d'un autre enregistrement. Toute modification manuelle d'une note disparaît à la génération suivante. Si une note diffère de son enregistrement, régénérez-la avec `decision regen-index` ; si c'est le contenu de la décision qui est faux, remplacez-la par une nouvelle décision ou retirez-la. La procédure pour consigner une décision se trouve dans [Consigner une décision](../guides/record-a-decision.md).

**Règles du corps.** Les titres du corps commencent à `##`, car `#` ferait doublon avec le `title` du frontmatter. Les noms des sections du corps propres à chaque type sont fixés par le `body_sections` de la taxonomie, et les générateurs, comme le squelette de passation, y prennent leurs titres.
