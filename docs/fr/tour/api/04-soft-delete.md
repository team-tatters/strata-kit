---
title: "4. Règle optionnelle : suppression logique"
sidebar: { order: 4 }
status: ready   # draft | ready — seules les pages ready sont publiées
translated_from: edda84c5230c
---

# 4. Règle optionnelle : suppression logique

## Ce que vous allez faire

Les deux leçons précédentes portaient sur une règle que garantit un vérificateur (les couches). Celle-ci traite d'une
règle dont le projet choisit l'adoption. La **suppression logique (soft delete)** consiste à ne pas effacer une ligne,
mais à y laisser une marque « supprimé » et à l'exclure des requêtes par défaut. À la fin, vous saurez consigner votre
propre réponse par-dessus la valeur par défaut fixée par un profil, et vérifier avant la revue une règle qui n'a pas de
vérificateur dédié.

Vous commencez par **répondre explicitement** à la carte « suppression logique uniquement », que le profil a adoptée
par défaut à la leçon 1. Ensuite, en construisant l'annulation de remboursement, vous voyez comment repérer le code qui
efface des lignes et comment le transformer en code qui laisse une marque de suppression et exclut la ligne des requêtes
par défaut.

## À vous de jouer

### Répondre à la carte

Cette carte est une **carte optionnelle (opt-in)**, c'est-à-dire une carte qui devient must dès que le projet l'adopte
([glossaire](../../glossary.md)). Elle ne convient pas à tous les projets (un service qui ne fait que du cache, une CLI
sans base de données) : c'est donc le projet qui choisit — mais une fois choisie, elle ne peut pas être désactivée, comme
tout autre must. `shop-api` stocke lui-même les commandes et les remboursements : répondez donc que vous l'adoptez.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" recommend . \
    --profile backend.kotlin-spring-cqrs --uses-vault yes --domain personal --harness claude --locale ko \
    --adopt rec.data.soft-delete-only --apply
```

```text
proposal: 21 cards (13 must), 0 waived, 0 problems → .strata/kit/proposal.next.yaml — .strata/kit/proposal.yaml is approved and kept; review proposal.next.yaml, then replace it and set approved: true
…
  ? rec.data.soft-delete-only: adopted — “삭제는 소프트 삭제만” 카드를 이 프로젝트의 must 로 채택합니까? 도메인 데이터는 물리 삭제하지 않고 삭제 표시로 남겨 기본 조회에서 뺀다.
…
```

La proposition déjà approuvée reste intacte et un `proposal.next.yaml` est apparu. Regardez ce qui a changé.

```sh
$ diff .strata/kit/proposal.yaml .strata/kit/proposal.next.yaml
```

```text
275c275
<   answered: false
---
>   answered: true
```

(La différence sur `approved`, tout en bas, a été coupée.) Le nombre de cartes ne change pas — seul `answered` change :
c'est la trace que le choix est passé de « valeur par défaut fixée par le profil » à « choix de ce projet ». Quand la
personne suivante lira la proposition, elle saura qui a décidé. Mettez le fichier à la place de l'ancien, approuvez-le
et relancez la génération.

```sh
$ mv .strata/kit/proposal.next.yaml .strata/kit/proposal.yaml   # puis approved: true
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" generate . --apply
```

### Une annulation de remboursement qui efface la ligne

L'annulation d'un remboursement est un cas d'utilisation : placez-la donc dans L3, et, comme pour la création de commande
de la leçon 2, laissez L3 ouvrir la transaction avec `TransactionPort`.

```kotlin
// composite/refund/RefundCommandCompositeService.kt — 환불 취소
@Service
class RefundCommandCompositeService(
    private val tx: TransactionPort,
    private val refunds: RefundCommandService,
) {
    fun cancel(refundId: Long) = tx.inTransaction { refunds.cancel(refundId) }
}
```

(Le commentaire signifie « annulation de remboursement ».) Ajoutez à L2 la commande qui s'exécute dans cette
transaction. Écrivez-la d'abord de la manière la plus simple.

```kotlin
// data/refund/RefundCommandService.kt (package·import 줄은 줄임)
@Service
class RefundCommandService(private val repository: RefundRepository) {
    @Transactional(propagation = Propagation.MANDATORY)
    fun cancel(refundId: Long) = repository.deleteById(refundId)
}
```

(`package·import 줄은 줄임` signifie « lignes package et import omises ».) Cette carte n'a pas de vérificateur dédié. La méthode de vérification inscrite sur la carte est « aucune suppression de
table d'entité dans les repositories ni dans les migrations » : c'est un point de la checklist de revue. Avant la revue,
vous pouvez rechercher en une ligne les appels qui effacent des lignes.

```sh
$ grep -rnE "\.delete(ById|All|AllInBatch)?\(|DELETE FROM|@Modifying" src/main || echo "(없음)"
```

```text
src/main/kotlin/com/example/shop/data/refund/RefundCommandService.kt:10:    fun cancel(refundId: Long) = repository.deleteById(refundId)
```

Le `deleteById` que vous venez d'écrire est détecté. Transformez ce code pour qu'il laisse une marque de suppression.

### Passer à une marque de suppression

Toutes les entités partagent la marque de suppression : placez-la donc dans `BaseEntity` de LM1, là où se trouve le
parent commun des entités.

```kotlin
// inherite/BaseEntity.kt
@MappedSuperclass
abstract class BaseEntity {
    @Column(nullable = false, updatable = false)
    var createdAt: Instant = Instant.now()

    /** 삭제 표시. null 이면 살아 있는 행이다 — 행을 지우지 않는다(rec.data.soft-delete-only) */
    var deletedAt: Instant? = null

    fun markDeleted(at: Instant = Instant.now()) {
        if (deletedAt == null) deletedAt = at
    }
}
```

(Le commentaire de documentation signifie « marque de suppression ; null signifie une ligne vivante — on n'efface pas
de lignes ».) Exclure les lignes marquées des requêtes par défaut est le travail de l'entité. Le `@SQLRestriction`
d'Hibernate ajoute la condition à toutes les requêtes qui lisent cette entité.

```kotlin
// data/refund/Refund.kt
@Entity
@SQLRestriction("deleted_at IS NULL")   // 기본 조회에서 삭제 표시된 행을 뺀다
class Refund(
    var orderId: Long,
    var amount: Long,
    @Id @GeneratedValue var id: Long? = null,
) : BaseEntity()
```

L'annulation se contente de poser la marque. L'entité lue dans la transaction ouverte par L3 a été modifiée :
l'enregistrement a donc lieu au commit de la transaction de L3. Rien n'est à changer côté L3.

```kotlin
// data/refund/RefundCommandService.kt
@Service
class RefundCommandService(private val repository: RefundRepository) {
    /** 환불 취소 — 행을 지우지 않고 삭제 표시만 남긴다 */
    @Transactional(propagation = Propagation.MANDATORY)
    fun cancel(refundId: Long) {
        val refund = repository.findById(refundId).orElseThrow { NoSuchElementException("환불 없음: $refundId") }
        refund.markDeleted()
    }
}
```

Après la correction, relancez la même recherche.

```sh
$ grep -rnE "\.delete(ById|All|AllInBatch)?\(|DELETE FROM|@Modifying" src/main || echo "(없음)"
```

## Ce que vous devez voir

```text
(없음)
```

(`없음` signifie « aucun ».) Le hook de nommage et le hook d'édition ne disent rien non plus sur les quatre fichiers
modifiés.

> L'environnement dans lequel cette visite a été écrite n'avait pas Gradle : ce code n'a été ni construit ni testé. Dans
> votre environnement, confirmez-le par un test de repository : créez un remboursement et annulez-le avec `RefundCommandCompositeService.cancel` (si vous
> appelez L2 directement, `MANDATORY` lève une exception faute de transaction ouverte) ;
> `RefundRepository.findByOrderId` ne doit pas renvoyer ce remboursement, et la base de données doit toujours contenir
> la ligne, avec `deleted_at` renseigné.

## Ce qui s'est passé

- **Les requêtes suivent d'elles-mêmes.** `RefundQueryService.refundedAmount`, vu à la leçon 2, additionne les
  remboursements via `findByOrderId`. Grâce à `@SQLRestriction`, les remboursements annulés sortent du total, et la
  valeur `refunded` de la consultation de commande (`OrderQueryCompositeService`) devient juste sans aucune
  modification. Si chaque appelant devait exclure lui-même les lignes marquées, un endroit au moins l'oublierait à coup
  sûr.
- **Pourquoi ne pas effacer** : le fait qu'un remboursement ait été annulé est lui aussi une trace, pour la
  comptabilité comme pour le service client. Une ligne effacée ne se récupère pas, et l'on perd aussi qui l'a annulée et
  quand. Cette trace vaut plus que l'espace de stockage.
- **must et should** : la carte de couches (should) peut être désactivée en consignant une raison, mais un must adopté ne
  le peut pas. Pour le changer, il faut revenir sur l'adoption de la carte elle-même (voir ci-dessous).
- Les autres entités (`Order`) reçoivent `@SQLRestriction` de la même façon. Si un écran d'administration doit
  aussi voir les lignes supprimées, donnez à cette requête un chemin à part.

## En cas de blocage

| Ce que vous voyez | Que faire |
|---|---|
| La carte ne convient pas à ce service | Refusez-la en donnant une raison. Un refus est aussi une trace — voir la sortie ci-dessous |
| Certaines données doivent vraiment être effacées, comme les données personnelles | L'effacement légal n'est pas un chemin ordinaire du code applicatif. Faites-en une procédure distincte et consignez-la comme décision |
| Une clé unique entre en conflit avec des lignes supprimées | Incluez `deleted_at` dans la contrainte d'unicité, ou utilisez un index partiel qui ne porte que sur les lignes vivantes |

Voici à quoi ressemble un refus. Pour ne pas toucher à la proposition actuelle, une copie de revue a été écrite dans un
autre dossier avec `--out` (la raison signifie « la source de vérité des données de commande est le système de paiement
externe ; ce service n'en garde qu'une copie »).

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" recommend . \
    --profile backend.kotlin-spring-cqrs --uses-vault yes --domain personal --harness claude --locale ko \
    --decline "rec.data.soft-delete-only=주문 데이터는 외부 결제 시스템이 정본이고 이 서비스는 사본만 둔다" \
    --out /tmp/review
```

```text
proposal: 20 cards (12 must), 0 waived, 0 problems → /tmp/review/proposal.yaml
  ? rec.data.soft-delete-only: not adopted — “삭제는 소프트 삭제만” 카드를 이 프로젝트의 must 로 채택합니까? 도메인 데이터는 물리 삭제하지 않고 삭제 표시로 남겨 기본 조회에서 뺀다.
```

La proposition conserve `adopted: false` et `answered: true`, ainsi que la raison que vous avez donnée dans
`declined_reason`.

## Leçon suivante

Le parcours API s'arrête ici. Vous avez parcouru une fois tout le déroulement : choisir un profil, répartir commandes et
requêtes dans six couches, lier le sens des couches à des tests, puis répondre à une règle optionnelle et la respecter.

- Si vous construisez aussi des écrans, passez au [parcours web](../web/01-profile.md). Il suit le même déroulement dans
  un dépôt Next.js.
- La force des cartes (must, should, may) et la raison d'être des cartes optionnelles sont expliquées dans
  [Cartes et règles de base](../../concepts/cards-and-constitution.md) ; la procédure pour faire monter de niveau un
  contrôle dans un vrai projet se trouve dans [Faire monter de niveau](../../guides/promote-a-grade.md).
- Pour consigner un jugement comme celui de cette leçon, « l'effacement légal relève d'une procédure distincte », voir
  [Consigner une décision](../../guides/record-a-decision.md).
