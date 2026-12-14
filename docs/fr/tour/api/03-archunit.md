---
title: "3. Contrôle ArchUnit"
sidebar: { order: 3 }
status: ready   # draft | ready — seules les pages ready sont publiées
translated_from: 1fbb0ca89e45
---

# 3. Contrôle ArchUnit

## Ce que vous allez faire

Le sens des couches fixé à la leçon 2 n'est pour l'instant qu'une recommandation : l'enfreindre n'arrête rien. Dans
cette leçon, vous liez ce sens à des **tests**. ArchUnit est une bibliothèque qui contrôle les dépendances entre classes
sous forme de tests JUnit. Une fois copié le modèle ArchUnit du profil (`StrataLayerRulesTest`), `./gradlew test`
vérifie le sens des couches, l'isolement des domaines, et même le détour qui consiste à chercher des beans par leur nom
pour échapper aux contrôles. À la fin, vous saurez ce qui détecte les violations de couches dans cette stack (et ce qui
ne les détecte pas), et vous pourrez fixer le **niveau** du contrôle (à quel point une violation arrête le travail).

Vous créez volontairement une violation où le contrôleur appelle L2 directement, puis vous fixez le niveau de la même
façon que dans le parcours web.

> **Les tests de cette leçon n'ont pas pu être exécutés dans l'environnement où cette visite a été écrite.** Cet
> environnement avait un JDK mais pas Gradle, et Gradle n'a pas été téléchargé séparément. La sortie de `./gradlew test`
> n'est donc pas reproduite. Toutes les sorties ci-dessous proviennent de commandes du kit réellement exécutées (copie de
> fichiers, hook d'édition, doctor, assistant). Les étapes de test sont décrites seulement comme « ce qu'il faut vérifier
> en l'exécutant ».

## À vous de jouer

### Installer les modèles

Copiez les deux modèles dans les sources de test en remplaçant l'espace réservé `{{BASE_PACKAGE}}` par le package
racine de ce projet. Le `grep` final compte les espaces réservés qui n'auraient pas été remplacés.

```sh
$ E="$STRATA_KIT/profiles/backend.kotlin-spring-cqrs/enforcement"
$ D=src/test/kotlin/com/example/shop/architecture
$ mkdir -p $D
$ for f in StrataRules StrataLayerRulesTest; do
    sed 's/{{BASE_PACKAGE}}/com.example.shop/g' "$E/$f.kt.template" > "$D/$f.kt"; done
$ grep -c "{{" $D/*.kt
```

```text
src/test/kotlin/com/example/shop/architecture/StrataRules.kt:0
src/test/kotlin/com/example/shop/architecture/StrataLayerRulesTest.kt:0
```

Vous devez obtenir 0 pour les deux fichiers, c'est-à-dire aucun espace réservé restant. S'il en reste, les tests ne
trouvent aucune classe. Ajoutez ensuite les dépendances de test à `build.gradle.kts` (exactement le
`build.gradle.kts.snippet` du profil ; JUnit 5 est fourni par le starter-test de Spring Boot).

```kotlin
dependencies {
    testImplementation("com.tngtech.archunit:archunit:1.4.1")
    testImplementation("org.yaml:snakeyaml:2.2")
}
```

### Ce qu'il faut vérifier en l'exécutant

```sh
$ ./gradlew test --tests '*StrataLayerRulesTest'
```

Cette commande n'a pas pu être exécutée dans cet environnement. Quand vous l'exécutez dans le vôtre, vous devez voir les
trois tests ci-dessous réussir. Le code de la leçon 2 a été écrit pour la façon dont le premier test examine le code
(appels et accès aux champs entre couches autorisés d'après le tableau `can_reference`) — L3 ne manipule que les DTO de
L2 au lieu des entités, et ouvre les transactions avec le port de L1. Cela n'a toutefois pas été confirmé par un test
dans cet environnement.

| Test | Ce qu'il vérifie |
|---|---|
| `layer dependency direction - no can_reference violations` | Que chaque couche n'utilise que les couches listées dans son `can_reference` |
| `domain slice isolation - no cross-domain references in cross_reference false layers` | Qu'il n'y a dans L2, LM2 et L3 aucune référence entre domaines, comme `data.order` qui appellerait `data.refund` |
| `no bean lookup by string name - blocks bypassing static layer checks` | Qu'il n'existe aucun moyen de contourner les contrôles statiques en cherchant des beans sans référence de type, comme `BeanFactory.getBean("…")` |

### Créer une violation

Ajoutez un import pour que le contrôleur utilise directement le service de requête (L2). Comme vous l'avez vu à la
leçon 2, le contrôleur doit passer par le cas d'utilisation (L3).

```kotlin
// controller/OrderController.kt
import com.example.shop.data.order.OrderQueryService   // Route → L2: 금지
```

(Le commentaire signifie « Route → L2 : interdit ».) Route ne peut utiliser que L3 et L1 : le premier test devrait donc
détecter cette dépendance et échouer (non confirmé dans cet environnement).
Le **hook d'édition**, qui s'exécute juste après qu'un agent a modifié un fichier, examine lui aussi la même violation.
`check-layer` est la commande qui lance ce hook à la main.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" check-layer src/main/kotlin/com/example/shop/controller/OrderController.kt; echo "exit $?"
```

```text
❌ Strata 레이어 위반 — 쓴 뒤 감지 — src/main/kotlin/com/example/shop/controller/OrderController.kt
   현재 레이어: Route_Controller
   참조 가능: ['L3_Composite', 'L1_Component']

   ⚠ [dependency_direction] Route_Controller에서 L2_DataLayer 참조 불가. 허용: ['L3_Composite', 'L1_Component'] — src/main/kotlin/com/example/shop/data/order/OrderQueryService.kt
     import: com.example.shop.data.order.OrderQueryService

exit 2
```

La sortie est en coréen : « violation de couche Strata — détectée après écriture », « couche actuelle », « peut
référencer », puis « Route_Controller ne peut pas référencer L2_DataLayer. Autorisé : … ». Le hook d'édition fait
correspondre le package de la ligne d'import à une couche grâce à la layer map, et signale la violation avec la liste des
couches que la couche actuelle peut utiliser. Dans Claude Code, ce message revient directement à l'agent, qui corrige de
lui-même. Le hook ne regarde toutefois que les lignes d'import. Il ne voit ni les références au sein d'un même package,
ni les dépendances qui passent sans import (par exemple un type écrit par son nom complet, package compris, sans import) : dans
cette stack, le verdict qui fait foi est donc le test ArchUnit qui tourne en CI. Une fois ce constat fait, supprimez
l'import.

### Vérifier l'installation

`doctor` est un outil qui rassemble en une seule vue plusieurs contrôles indiquant si strata fonctionne réellement dans
ce projet. Ici, vous le lancez pour voir, parmi ces contrôles, si le vérificateur est installé et si une trace de son
exécution existe dans le vault.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/doctor.py" .
```

```text
## 참고 (4)
…
- [enforcement] 검사기 설치됨
    근거: 프로필 backend.kotlin-spring-cqrs 템플릿 2개 중 2개를 Tier P enforcement/ 또는 저장소에서 찾음 (택일 묶음은 하나로 셈)
    고칠 방법: strata-kit/profiles/backend.kotlin-spring-cqrs/enforcement/README.md 대로 설치, 또는 프로젝트의 검사기를 kb enforce run 으로 감싼다
- [enforcement] 검사기 실행 증거 없음 — 직접 돌린 실행(run.sh 등)은 기록되지 않습니다
    근거: projects/shop-api/measurements/violations.yaml 없음
    고칠 방법: python3 -m kb enforce run --family <묶음> -- <검사기 명령> 으로 감싼다 (…)
…
```

La sortie est en coréen. Le premier élément dit « vérificateur installé » (2 des 2 modèles du profil ont été trouvés, un
groupe à choix unique comptant pour un) ; le second dit « aucune preuve d'exécution du
vérificateur — les exécutions lancées directement (run.sh, etc.) ne sont pas enregistrées » (il n'y a pas de
`violations.yaml`), et propose d'envelopper le vérificateur avec `kb enforce run`.

- Si la sortie indique que 2 des 2 modèles ont été trouvés, l'installation est faite. `StrataLayerRulesTest`, pour les
  nouveaux projets, et `StrataLayerMapTest`, pour les projets existants, forment un groupe dont on n'utilise qu'un seul :
  ils comptent pour un. doctor juge l'installation d'après les fichiers commités ; lancez-le donc après avoir commité les
  modèles copiés.
- La ligne sur l'absence de preuve d'exécution disparaît dès que vous lancez le contrôle enveloppé, à la section suivante.

### Fixer le niveau

La méthode est la même que dans la leçon [3. Vérificateur de couches](../web/03-layer-check.md) du parcours web. Si
aucun niveau n'est fixé, le contrôle est traité comme `block` (une violation arrête le travail). Si les violations
existantes sont trop nombreuses pour être corrigées tout de suite, commencez par `advisory` (enregistrement seulement).
Le niveau fait lui aussi partie des consignes : il est donc inscrit dans la proposition de l'assistant et passe par
l'approbation.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" recommend . \
    --profile backend.kotlin-spring-cqrs --uses-vault yes --domain personal --harness claude --locale ko \
    --enforce layers=advisory --apply
```

```text
…
  ? enforcement: layers advisory — undeclared families are block (coverage, stages: advisory); --enforce family=advisory|default|block (layers, naming, rules, coverage, links, stages)
```

L'assistant écrit `proposal.next.yaml` à côté de la proposition déjà approuvée. Lisez-la ; si vous l'acceptez,
mettez-la à la place de l'ancienne, approuvez-la et relancez la génération : le niveau prend alors effet. Quand vous
lancez les tests enveloppés par `kb enforce run`, le résultat est enregistré dans le vault et le niveau décide s'il faut
s'arrêter (non exécuté dans cet environnement).

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" enforce run --family layers -- ./gradlew test --tests '*StrataLayerRulesTest'
```

## Ce que vous devez voir

Confirmé dans cet environnement :

- `grep -c "{{"` donne 0 pour les deux fichiers — les modèles sont installés pour le bon package.
- doctor dit `검사기 설치됨 — 템플릿 2개 중 2개` (« vérificateur installé — 2 modèles sur 2 »).
- Avec l'import interdit, le hook d'édition signale `Route_Controller에서 L2_DataLayer 참조 불가` (code de sortie 2).

À confirmer dans votre environnement :

- `./gradlew test --tests '*StrataLayerRulesTest'` fait réussir les trois tests.
- Avec l'import interdit ci-dessus, le test `layer dependency direction` échoue ; supprimez-le et il réussit de nouveau.
- Après une exécution enveloppée, l'exécution figure dans le fichier de trace qu'affiche
  `"$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" enforce show`.

## Ce qui s'est passé

- **Les tests ne contiennent pas les règles.** À l'exécution, `StrataRules.kt` lit `layer-rules.yaml` et en déduit les
  couches et les sens autorisés. Il cherche, dans l'ordre, `-Dstrata.layerRules=<chemin>`, le `.strata/layer-rules.yaml`
  du dépôt, puis `$STRATA_KIT/core/rules/`. La CI n'a pas forcément `STRATA_KIT` : utilisez l'une des deux premières
  options.
- **Les couches se reconnaissent à un segment de package.** Un package qui contient `..data..` est L2. Ainsi, un nouveau
  projet comme `shop-api` est contrôlé sans map, du moment que ses packages sont bien nommés. Un projet qui ne peut pas
  changer sa structure de packages existante utilise `StrataLayerMapTest` et une layer map.
- **Une règle vide n'est pas un résultat propre.** Si `{{BASE_PACKAGE}}` est mal remplacé et qu'aucune classe n'est
  prise en compte, ArchUnit échoue avec « failed to check any classes ». N'ajoutez pas le réglage qui désactive cet échec
  (`archRule.failOnEmptyShould=false`).
- **Les niveaux** sont les mêmes que dans le parcours web : `advisory` ne fait qu'enregistrer, `default` échoue sauf
  dérogation assortie d'une raison et d'une échéance, `block` échoue. Les exécutions enveloppées, y compris les
  exécutions propres, sont enregistrées dans le vault : c'est d'après les chiffres que vous décidez quand faire monter
  le niveau.

## En cas de blocage

| Ce que vous voyez | Que faire |
|---|---|
| `failed to check any classes` | Vérifiez que vous avez remplacé `{{BASE_PACKAGE}}` par le vrai package racine |
| layer-rules.yaml est introuvable | En CI, passez `-Dstrata.layerRules=<chemin>` ou copiez le fichier dans `.strata/layer-rules.yaml` |
| Des centaines de violations existantes | Utilisez le mode avertissement décrit dans le README du profil (`-Dstrata.warningMode=true`). Il écrit les violations dans un fichier et n'échoue que lorsqu'elles dépassent une base de référence figée |
| Aucune sortie Gradle n'apparaît et l'exécution enveloppée reste « jugement impossible » | Retirez `-q`. Si la sortie des tests est masquée, l'enveloppe n'a rien à évaluer |

## Leçon suivante

[4. Règle optionnelle : suppression logique](04-soft-delete.md) — non plus une règle dotée d'un vérificateur comme les
couches, mais une règle que le projet choisit : vous y répondez et vous la respectez, en remplaçant la suppression de
ligne par une marque de suppression lors de l'annulation d'un remboursement.
