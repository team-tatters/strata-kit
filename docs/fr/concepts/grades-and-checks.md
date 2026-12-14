---
title: Contrôles et niveaux
status: ready   # draft | ready — seules les pages ready sont publiées
translated_from: f67ad6130260
---

# Contrôles et niveaux

> Pour ceux qui s'apprêtent à activer des contrôles de règles dans un projet déjà en marche. Après l'avoir lue, vous saurez juger quand un résultat de contrôle arrête le travail, comment traiter les violations antérieures à l'adoption, et dans quel ordre faire monter les niveaux.

## Résumé

Dans strata-kit, chaque résultat de contrôle porte un niveau. **advisory** se contente de signaler et n'arrête jamais le travail. **default** bloque par défaut, mais laisse passer quand une dérogation (override) indiquant une raison et une date d'échéance le couvre. **block** bloque toujours et n'accepte aucune dérogation.

Le projet fixe le niveau pour chaque famille de règles (un groupe de règles comme les couches, le nommage ou la couverture). Les lacunes présentes avant l'adoption sont placées dans une **base de référence** (baseline) et exclues de la notation : seuls les nouveaux problèmes comptent. Les vérificateurs que vous utilisez déjà ne sont pas modifiés : `kb enforce run` les enveloppe, leur attribue un niveau et consigne chaque exécution. Le niveau ne décide que si l'outil arrête le travail ; les règles que l'agent doit respecter sont les mêmes à tous les niveaux.

## Pourquoi c'est nécessaire

Quand on active pour la première fois un contrôle de règles dans un projet déjà en marche, des centaines de violations surgissent en général. Si on l'active comme contrôle bloquant, plus personne ne peut travailler dès ce jour-là, et on finit par désactiver le contrôle. À l'inverse, un contrôle qui ne fait qu'avertir n'est lu par personne, et nul ne remarque que les violations augmentent.

Les niveaux placent des paliers entre les deux. Vous commencez en advisory pour accumuler une trace du nombre réel de violations, vous regardez les chiffres, puis vous passez à default, et plus tard à block. Chaque montée est consignée comme une décision, si bien que l'on sait encore plus tard pourquoi la force est celle-ci.

## Comment ça fonctionne

### Les trois niveaux

| Niveau | Quand le contrôle trouve quelque chose | Dérogation |
|---|---|---|
| advisory | Affiche le résultat et laisse passer | Inutile |
| default | Échoue (code de sortie 2 — la CI ou le hook s'arrête) | Laisse passer si une dérogation avec une raison et une date d'échéance le couvre |
| block | Échoue | Non acceptée |

### Où le projet fixe ses niveaux

Les niveaux s'écrivent par famille dans le champ `enforcement` du manifeste de placement du projet (`profile.yaml`, voir [Où vivent les traces](where-records-live.md)). Passer `--enforce famille=niveau` à la commande `recommend` de l'assistant remplit ce champ.

```yaml
enforcement:
  layers: advisory     # consigne seulement, n'arrête jamais le travail
  naming: default      # échoue sauf si une dérogation le couvre
  rules: block         # échoue
```

Les familles que connaît l'assistant sont `layers`, `naming`, `rules`, `coverage`, `links` et `stages`, et il existe aussi `boundaries` pour les trois contrôles de frontière. Une famille non mentionnée est traitée comme block : un vérificateur qui existait déjà continue d'arrêter le travail comme aujourd'hui, jusqu'à ce que le projet en décide autrement. Les exceptions sont `coverage`, `stages` et `boundaries`, qui sont advisory quand elles ne sont pas mentionnées. La porte de couverture (le contrôle qui compte le code modifié sans document propriétaire, voir [Spécifications et convergence](specs-and-convergence.md)) compte toutes les lacunes antérieures à l'adoption ; bloquer dès le premier jour rendrait le travail impossible.

### Dérogations

Pour laisser passer un temps un échec de niveau default, écrivez une dérogation dans le fichier `gate-overrides.yaml` du Tier P. Elle ne prend effet qu'avec à la fois une raison (`reason`) et une date d'échéance (`until`) ; passé cette date, elle perd son effet et apparaît comme « dérogation échue ».

```yaml
overrides:
- {check: enforce, key: naming, reason: nettoyage de la base de référence en cours, until: 2026-12-31, by: alice}
```

### Bases de référence

Une base de référence est la liste des « problèmes déjà présents le jour de l'adoption ». Les problèmes qu'elle contient ne reçoivent pas de niveau ; seuls les nouveaux problèmes, hors de la base, sont comptés. `kb coverage-gate --write-baseline` écrit la base de référence de couverture dans le fichier `coverage-baseline.yaml` du Tier P, et `kb link-check --write-baseline` écrit celle des liens dans `.kb/link-baseline.json` du vault. La base de référence rétrécit chaque fois qu'une lacune est corrigée.

### Envelopper les vérificateurs existants

Le kit ne crée pas ses propres vérificateurs de couches ; il utilise les outils qui existent déjà pour chaque langage (ArchUnit, dependency-cruiser, depguard, etc.). `kb enforce run` enveloppe un tel vérificateur sans le modifier, l'exécute, fixe le code de sortie selon le niveau et ajoute à chaque exécution une ligne au fichier `projects/<projet>/measurements/violations.yaml` du vault. Les exécutions sans violation sont consignées elles aussi, ce qui permet de distinguer « il a tourné et n'a rien trouvé » de « il n'a pas tourné ».

L'enveloppe distingue un vérificateur qui a trouvé des violations d'un vérificateur en panne. Seule une sortie avec le code convenu (1 par défaut) compte comme violation. Un vérificateur qui n'a pas pu démarrer ou qui a échoué à cause d'une configuration cassée échoue à tous les niveaux : advisory ne masque donc jamais un vérificateur en panne. Une exécution qui n'a rien contrôlé n'est pas non plus considérée comme propre ; elle est traitée selon le niveau, comme une violation. Le mode d'emploi détaillé se trouve dans [Envelopper un vérificateur existant](../guides/wrap-an-existing-checker.md).

### Les niveaux ne lient que les outils

Ce que décide un niveau, c'est si l'outil de contrôle arrête le travail. Les cartes que suit l'agent sont les mêmes quel que soit le niveau. Par exemple, même si le contrôle des couches est en advisory, l'agent ne doit pas écrire de nouvelle violation, et s'il en écrit une, il doit la signaler. advisory ne signifie pas « on peut respecter ou non » mais « la machine ne bloque pas encore ».

## Exemple

Voyons comment une même violation aboutit à des résultats différents selon le niveau. Supposons que le projet `shop-docs` ait mis `layers` en advisory et n'ait pas mentionné `naming`. On enveloppe, sous les deux familles, un faux vérificateur qui signale des violations et se termine avec le code de sortie 1. `echo $?` sert à voir le code de sortie renvoyé par la commande enveloppée, autrement dit si la CI s'arrêterait.

```text
$ "$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family layers --count-regex '(\d+) violations' -- sh -c 'echo "2 violations: order -> payment"; exit 1'
note   enforce layers — layers 위반 (exit 1, 2건) — 기록: ~/workspace/vault/projects/shop-docs/measurements/violations.yaml
2 violations: order -> payment
$ echo $?
0

$ "$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family naming -- sh -c 'echo "1 violations"; exit 1'
BLOCK  enforce naming — naming 위반 (exit 1) — 기록: ~/workspace/vault/projects/shop-docs/measurements/violations.yaml
1 violations
$ echo $?
2
```

`layers` étant en advisory, il a consigné deux violations et laissé passer ; `naming` n'étant pas mentionné, il a été traité comme block et bloqué. (Certains messages de l'outil sont encore en coréen : « 위반 » signifie violation et « 기록 » signifie consigné dans.) Les deux exécutions figurent dans la trace : quelques semaines plus tard, vous pourrez regarder les chiffres avec `kb enforce show` et `tools/doctor.py` et décider s'il faut faire monter le niveau ([Faire monter de niveau](../guides/promote-a-grade.md)).

Les commandes du kit de cette page s'écrivent `"$STRATA_PYTHON" "$STRATA_KIT/…"`. Une session Claude Code avec le plugin définit les deux ; hors session, `sh <plugin>/hooks/run.sh where` les affiche ([Installation](../getting-started/01-install.md)).

## Idées reçues

- **« Une dérogation permet d'autoriser une violation pour toujours. »** Une dérogation doit avoir une date d'échéance, et une fois celle-ci passée, l'échec revient. Si quelque chose doit être autorisé durablement, il faut changer la règle par une décision, pas par une dérogation.
- **« Si le vérificateur échoue, c'est qu'il y a des violations. »** Une exécution ne compte comme violation que si elle correspond au code de sortie et au motif de sortie convenus. Les autres échecs sont consignés à part, comme erreurs du vérificateur.
- **« Les règles ne sont respectées que si l'on commence en block. »** Bloquer sans connaître les chiffres mène facilement à désactiver le contrôle. Il est conseillé aux nouvelles équipes de démarrer tous les contrôles en advisory, puis de les faire monter d'un cran à la fois après avoir vu les chiffres.

## Documents liés

Ce qu'exige une carte est décrit dans [Cartes et règles de base](cards-and-constitution.md) ; les règles de couches elles-mêmes, qui reçoivent des niveaux, dans [Couches et noms](layers-and-naming.md). Pour essayer par vous-même, suivez dans l'ordre les guides ci-dessous.

- [Envelopper un vérificateur existant](../guides/wrap-an-existing-checker.md) — ajouter un niveau et une trace à un vérificateur que vous utilisez déjà
- [Faire monter de niveau](../guides/promote-a-grade.md) — d'après les traces accumulées, passer d'advisory à default, puis à block
