---
title: Envelopper un vérificateur existant
status: ready   # draft | ready — seules les pages ready sont publiées
translated_from: 83e7fde33b14
---

# Envelopper un vérificateur existant

## Résumé

Cette page s'adresse à vous si votre projet a déjà un vérificateur et que vous voulez rattacher ses résultats aux niveaux
et aux traces de strata-kit. À la fin, vous saurez faire tourner le vérificateur enveloppé sans le modifier, consigner
séparément les violations, les exécutions propres et les échecs du vérificateur, et corriger une trace laissée par erreur.

Un vérificateur que vous utilisez déjà (tests de couches, dependency-cruiser, linter, script de contrôle du projet) n'est
pas modifié : on l'enveloppe dans `kb enforce run`. Le vérificateur enveloppé tourne comme avant, mais chaque exécution
ajoute une ligne dans un fichier de traces du vault (`projects/<p>/measurements/violations.yaml`), et c'est le niveau
fixé par le projet qui décide si une violation arrête le travail. Les exécutions propres sont consignées elles aussi : on
peut donc distinguer « il a tourné et n'a rien trouvé » de « il n'a pas tourné », et ces chiffres serviront plus tard de
base pour [faire monter le niveau](promote-a-grade.md).

## Prérequis

- Un projet dont les consignes ont été générées, et `STRATA_VAULT`. Les traces sont écrites dans le vault.
- La commande du vérificateur à envelopper. Vous devez savoir quel code de sortie il renvoie et ce qu'il affiche quand
  il y a des violations.
- Le nom de la famille de règles ([glossaire](../glossary.md)) à laquelle appartient le vérificateur. En général l'une de `layers` (dépendances entre couches), `naming` (noms),
  `rules` (autres règles de lint), `boundaries` (frontières de données) et `stages` (contrôles d'étapes comme la
  planification et le design).

Les commandes du kit de cette page s'écrivent `"$STRATA_PYTHON" "$STRATA_KIT/…"`. Une session Claude Code avec le plugin définit les deux ; hors session, `sh <plugin>/hooks/run.sh where` les affiche ([Installation](../getting-started/01-install.md)).

## Étapes

1. **Faites-le tourner enveloppé.** Écrivez la commande d'origine telle quelle après `--`. Avec `--count-regex`, le
   nombre de violations est lu dans la sortie : le premier groupe entre parenthèses donne le nombre, et sans groupe, ce
   sont les lignes correspondantes qui sont comptées.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family layers --count-regex '(\d+) violations' -- ./lint.sh
   ```

   Au niveau `advisory`, la commande se termine par 0 même s'il y a des violations, et le résultat est consigné. La
   première ligne est le résumé ajouté par l'enveloppe (famille, code de sortie, nombre de violations, emplacement de la
   trace) ; en dessous, la sortie du vérificateur d'origine apparaît telle quelle.

   ```text
   note   enforce layers — layers 위반 (exit 1, 2건) — 기록: $STRATA_VAULT/projects/shop-api/measurements/violations.yaml
   src/order/RefundController.kt -> order/infra: forbidden
   src/order/OrderView.kt -> order/infra: forbidden
   2 violations
   ```

   Au niveau `block`, ou pour une famille non déclarée, le même résultat donne une ligne `BLOCK` et le code de sortie 2.
   En `default`, il donne une ligne `FAIL` et 2, et ne passe que si une dérogation avec une raison et une échéance le
   couvre.

2. **Indiquez ce qui compte comme violation.** Un vérificateur n'échoue pas seulement à cause de violations. Il peut ne
   pas démarrer, être mal configuré ou planter en cours de route. C'est pourquoi `kb enforce run` ne compte une
   exécution comme violation que si le code de sortie figure dans `--violation-exit` (par défaut `1`). Vous pouvez donner
   une plage comme `1-255` ou une liste comme `1,3`. Avec `--violation-pattern`, la sortie doit en plus correspondre à
   cette expression régulière pour compter comme violation. Tout autre échec est consigné comme « 검사 실패 » (échec du
   vérificateur) et se termine en échec, quel que soit le niveau. `advisory` ne fait pas passer en douce un vérificateur
   cassé pour une réussite.

3. **Attrapez les vérificateurs en mode avertissement avec un motif.** Pour un vérificateur qui affiche des violations
   mais se termine quand même par 0 (comme ArchUnit lancé en mode avertissement), donnez `--violation-exit 0` avec
   `--violation-pattern`. Une exécution terminée par 0 est une violation si sa sortie correspond au motif, et une
   exécution propre sinon. `0` sans motif compterait toute exécution propre comme une violation : la commande le refuse.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family layers \
       --violation-exit 0 --violation-pattern 'WARNING:' --count-regex 'WARNING:' -- ./gradlew archCheck
   ```

4. **Écartez les exécutions qui n'ont rien contrôlé.** Quand une option comme `-q` masque la sortie, un vérificateur
   peut se terminer par 0 sans avoir rien évalué. Donnez en `--expect-pattern` la ligne de résumé que le vérificateur
   affiche à la fin de chaque exécution : une exécution sans cette ligne est alors consignée non pas comme propre, mais
   comme « 판정 불가 » (impossible à juger).

   ```text
   note   enforce layers — layers 판정 불가 — 선언이 코드와 맞지 않음 (깨끗함이 아님): 출력에 기대한 표식 'archCheck:' 이 없음 …
   ```

   Une exécution impossible à juger suit le niveau comme une violation : `advisory` passe avec un avertissement,
   `default` et `block` échouent.

5. **Placez-le tel quel dans les hooks, la CI et les scripts.** Là où le vérificateur est appelé aujourd'hui (hook git,
   étape de CI, script d'exécution du projet), il suffit de placer `"$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family <famille> … --`
   devant la commande d'origine. Le `enforcement/README.md` du profil donne des exemples de commandes qui enveloppent les
   vérificateurs de ce profil.

6. **Corrigez une trace laissée par erreur.** Le fichier de traces ne fait que s'allonger. Une trace erronée, comme une
   exécution d'essai, n'est ni modifiée ni supprimée : vous ajoutez une correction qui désigne cette trace par son heure
   et sa famille. Pour l'heure, reprenez telle quelle la valeur `at` du fichier de traces.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" enforce correct --family layers --at 2026-12-07T13:49:24+00:00 \
       --as void --reason "essai avec un faux vérificateur"
   ```

   `--as` prend l'une des valeurs `violation` (avec alors le nombre dans `--count`), `clean` et `void`, et `--reason` est
   obligatoire. Ceux qui lisent les traces voient les valeurs avec les corrections appliquées.

7. **Consultez les résultats.** Pour voir si le vérificateur enveloppé tourne au niveau voulu, utilisez
   `"$STRATA_PYTHON" "$STRATA_KIT/kb" enforce show`. La commande affiche les niveaux déclarés pour ce projet et l'emplacement du
   fichier de traces.

   ```text
   enforcement: layers advisory · undeclared families: block (coverage: advisory)
   ledger: $STRATA_VAULT/projects/shop-api/measurements/violations.yaml
   ```

   Pour voir si le vérificateur tourne réellement, utilisez `"$STRATA_PYTHON" "$STRATA_KIT/tools/doctor.py" <project>`. La
   commande affiche la dernière exécution du vérificateur et son résultat, le nombre de traces et si le vérificateur est
   installé, avec ses autres points de contrôle.

   ```text
   - [enforcement] 마지막 검사기 실행 2026-12-07 — violation (layers)
       근거: projects/shop-api/measurements/violations.yaml 기록 7건, kit <hash>
   ```

## Vérifier que c'est terminé

- Après une exécution du vérificateur, `violations.yaml` contient une ligne pour cette exécution. Pour une exécution
  propre, son `kind` vaut `clean`.
- Envelopper une commande volontairement cassée (un chemin qui n'existe pas, par exemple) se termine par un échec du
  vérificateur, quel que soit le niveau.
- L'élément enforcement de doctor affiche la date de la dernière exécution.

## À lire ensuite

- [Contrôles et niveaux](../concepts/grades-and-checks.md) — pourquoi on enveloppe les vérificateurs au lieu de les modifier
- [Faire monter de niveau](promote-a-grade.md) — l'étape suivante : faire monter le niveau avec les chiffres accumulés
- [Commandes](../reference/cli.md) — toutes les options de `kb enforce`
