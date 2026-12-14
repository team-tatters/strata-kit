---
title: Consigner une décision
status: ready   # draft | ready — seules les pages ready sont publiées
translated_from: 073b36a8bf18
---

# Consigner une décision

## Résumé

Cette page s'adresse à ceux qui, en travaillant avec un agent, viennent de trancher : « désormais, on fait comme ça ». À la
fin, vous saurez consigner la décision, remplacer ou retirer plus tard une décision qui a changé, et vérifier que la trace a
bien été conservée.

Une décision qui lie le code à venir (placement dans les couches, contrat, emplacement des données, politique, choix d'outil)
se consigne avec `kb decision add` dans la session même où elle est prise. Une décision devient un fichier, et les
alternatives examinées mais non retenues ainsi que le contexte consulté y sont conservés avec elle. Une décision consignée
n'est jamais modifiée. Si elle change, une nouvelle décision **remplace** l'ancienne ; si on la retire sans décision pour la
remplacer, on la **retire**. La liste des décisions et les notes de décision du vault sont régénérées automatiquement à
partir des enregistrements ; on ne les modifie donc pas à la main.

## Prérequis

- Un projet dont les consignes ont été créées ([Adopter le kit dans un projet](set-up-a-project.md)). Lancez les
  commandes depuis le dossier du projet, ou ajoutez `--project-dir <project>`.
- La variable d'environnement `STRATA_VAULT` doit pointer vers le vault, car la note de décision destinée aux personnes y est
  créée en même temps.
- Une décision que vous pouvez énoncer en une phrase, sa raison et les alternatives examinées.

Les commandes du kit de cette page s'écrivent `"$STRATA_PYTHON" "$STRATA_KIT/…"`. Une session Claude Code avec le plugin définit les deux ; hors session, `sh <plugin>/hooks/run.sh where` les affiche ([Installation](../getting-started/01-install.md)).

## Étapes

Quand, en travaillant avec un agent, une phrase comme « on part là-dessus » ou « désormais, on fait comme ça » apparaît, la
skill `strata.decision` déroule les étapes ci-dessous. C'est la même chose si vous consignez vous-même.

1. **Consigner la décision.** Donnez chaque alternative avec `--alternative 'alternative : raison de son rejet'` et les
   concepts ou documents consultés avec `--background`. Lors d'une rétrospective, ce qui n'a pas été choisi compte autant que
   ce qui l'a été.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" decision add --slug refund-partial --topic "calcul du remboursement" \
       --decision "Un remboursement partiel se calcule par ligne de commande" \
       --reason "Le prestataire de paiement ne permet d'annuler que ligne par ligne" \
       --alternative "Répartir au prorata du montant : les écarts d'arrondi ne concordent pas avec le règlement" \
       --background "Documentation du prestataire de paiement sur l'annulation partielle" \
       --tier solo
   ```

   Si vous omettez les alternatives, la commande avertit « 검토한 대안이 없음 » (aucune alternative examinée). L'exécution
   crée ou régénère les quatre éléments ci-dessous. La référence est l'unique enregistrement de la première ligne ; les trois
   autres sont des copies produites à partir de lui.

   | Élément | Emplacement |
   |---|---|
   | Enregistrement de décision (référence) | `.strata/decisions/DEC-<date>-<numéro>-<slug>.yaml` |
   | Index des décisions (généré) | `.strata/decisions.yaml` |
   | Note de décision (générée, copie destinée aux personnes) | `$STRATA_VAULT/projects/<p>/decisions/` |
   | Liste des notes (générée) | `$STRATA_VAULT/projects/<p>/decisions/_generated-index.md` |

   Avec le placement detached ([glossaire](../glossary.md)), qui ne commite rien dans le dépôt de code, l'enregistrement et
   l'index sont écrits sous `projects/<p>/strata/` dans le vault plutôt que dans le dépôt. Vous pouvez en outre indiquer le
   code ou le domaine concerné avec `--affects`, et les nœuds thématiques liés avec `--nodes`.

2. **Si la décision change, la remplacer.** Consignez la nouvelle décision en ajoutant `--supersedes <id de l'ancienne décision>`.
   L'ancien fichier d'enregistrement n'est pas touché ; dans la liste et les notes, l'ancienne décision apparaît comme
   `superseded`. Vérifiez avec `decision list` que le remplacement a bien été pris en compte : si une flèche pointant vers
   la nouvelle décision figure à côté de l'ancienne, c'est bon.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" decision add --slug refund-partial-v2 --topic "calcul du remboursement" \
       --decision "Un remboursement partiel se calcule par ligne de commande, et les frais de livraison sont rattachés à la dernière ligne" \
       --reason "La règle de remboursement des frais de livraison manquait" \
       --supersedes <id de l'ancienne décision>
   "$STRATA_PYTHON" "$STRATA_KIT/kb" decision list
   ```

   ```text
   DEC-…-01  calcul du remboursement  [superseded → DEC-…-02]
   DEC-…-02  calcul du remboursement
   ```

   **Dans la décision qui remplace, réécrivez ce qui reste valable dans l'ancienne.** Une décision remplacée n'est plus en
   vigueur : dans l'exemple ci-dessus, si « se calcule par ligne de commande » n'avait pas été réécrit dans la nouvelle
   décision, cette règle disparaîtrait des traces en vigueur. Pour ajouter après coup une relation de remplacement entre deux
   décisions déjà consignées, utilisez
   `"$STRATA_PYTHON" "$STRATA_KIT/kb" decision supersede --id <nouvelle décision> --target <ancienne décision>`.

3. **Pour retirer une décision sans la remplacer, la retirer.**

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" decision withdraw --id <id de la décision> --reason "la règle des frais de livraison est reportée au trimestre prochain"
   ```

   Dans la liste, la décision porte alors `[withdrawn]`. Retirer une décision qui en remplaçait une autre défait aussi la
   relation de remplacement, et l'ancienne décision remplacée apparaît de nouveau comme en vigueur. Écrire simplement
   « remplacée » ou « retirée » dans le corps d'une décision ne change pas son état : passez toujours par les commandes.

4. **Fixer le niveau de vérification.** `--tier` indique qui a vérifié cette décision.

   | Valeur | Sens |
   |---|---|
   | `solo` | Celui qui a pris la décision l'a vérifiée lui-même |
   | `self_verified` | Un relecteur indépendant, au sein du même outil, l'a vérifiée |
   | `cross_verified` | Un relecteur d'un autre outil ou d'une autre famille de modèles l'a vérifiée |

   Les décisions difficiles à défaire ou qui touchent de nombreux endroits passent par une revue croisée. Si vous dites
   « fais une revue croisée », la skill `strata.review` constitue un paquet de revue ne contenant que la décision, les preuves
   et ce que vous voulez demander, l'envoie à un relecteur dans une nouvelle session qui ne connaît pas cette conversation, et
   consigne la façon dont la réponse a été traitée.

5. **La reporter dans la trace de session.** Inscrivez les ids des décisions consignées dans les décisions prises de la
   passation (`decisions_made`). Avec le placement embedded (le placement par défaut, qui garde les enregistrements dans le
   `.strata/` du dépôt de code), les enregistrements sont des fichiers du dépôt : il faut les commiter pour que les autres
   machines puissent lire la référence. S'il reste des enregistrements non commités, la passation émet un avertissement.

## Vérifier que c'est terminé

- `"$STRATA_PYTHON" "$STRATA_KIT/kb" decision list` affiche la décision, et les marques de remplacement et de retrait sont celles attendues.
- Le dossier `projects/<p>/decisions/` du vault contient une note pour la même décision.
- L'index (`.strata/decisions.yaml`) et les notes ne portent aucune trace de modification manuelle. Si une copie diffère des
  enregistrements, régénérez-la avec `"$STRATA_PYTHON" "$STRATA_KIT/kb" decision regen-index` ; si c'est le contenu même de la
  décision qui est faux, remplacez-la ou retirez-la.

## À lire ensuite

- [Cartes et règles de base](../concepts/cards-and-constitution.md) — pourquoi « consigner immédiatement les décisions
  d'architecture » est une règle de base
- [Où vivent les traces](../concepts/where-records-live.md) — pourquoi les enregistrements sont dans le dépôt et les notes
  dans le vault
- [Passation et reprise](handoff-and-resume.md) — rattacher les décisions consignées à la trace de session et clore la
  session
