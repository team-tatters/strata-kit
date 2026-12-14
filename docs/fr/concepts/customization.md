---
title: Personnalisation et gestion de configuration
status: ready   # draft | ready — seules les pages ready sont publiées
translated_from: 4f9e49263dc6
---

# Personnalisation et gestion de configuration

> Cette page s'adresse à qui veut adapter les règles du kit à son projet, à son équipe et à ses propres habitudes. Après l'avoir lue, vous saurez ce que vous pouvez changer et où, pourquoi ce que vous avez changé se transmet tel quel à la session suivante et à la personne suivante, et distinguer ce qui se fait sans toucher au kit de ce qu'il faut ajouter au kit.

## Résumé

strata-kit n'est pas un outil qui demande d'appliquer telles quelles des règles figées. Profils, cartes, layer map, niveaux de contrôle et skills sont tous des **réglages** écrits dans des fichiers, et chacun peut les choisir, les désactiver ou les compléter selon sa situation. Ce que vous changez est consigné dans un fichier avec sa raison : l'agent de la session suivante comme la personne qui rejoint le projet plus tard partent des mêmes réglages. Cette page appelle cela la **gestion de configuration**. Pouvoir personnaliser, et que cette personnalisation dure : c'est le cœur de cette méthodologie.

Il y a trois endroits où changer les choses. La plupart des changements se règlent dans le **projet** : choisir un profil, désactiver une carte should avec sa raison, reclasser une structure de dossiers existante avec une layer map, fixer les niveaux de contrôle, extraire des décisions les contraintes propres au projet. Les habitudes personnelles qui traversent plusieurs projets vont dans la **couche utilisateur**, sous forme de skills à vous. Ce qui a du sens pour tout le monde, comme un nouveau profil de langage ou une nouvelle carte, s'ajoute au **kit**.

## Pourquoi c'est nécessaire

Les consignes d'un agent commencent généralement par un seul fichier de prompt. C'est pratique au début, mais quand le projet grandit, trois choses se décalent. Rien ne garde qui a ajouté quelle règle ni pourquoi, si bien qu'on ne peut pas juger si une règle peut être retirée ; la même règle est recopiée d'un projet à l'autre avec des phrases légèrement différentes ; et quand une règle change, les consignes déjà produites ne suivent pas. Résultat : corriger une règle en casse une autre, et réparer ce qui est cassé défait une décision précédente, encore et encore.

strata-kit traite les règles comme des données, et non comme des phrases. Une carte a une force, des conditions d'application et des contre-exemples ; un profil a la liste des cartes qu'il active par défaut ; un projet écrit dans son manifeste lesquelles il accepte et lesquelles il a désactivées, avec leur raison. L'assistant régénère les fichiers de consignes à partir de ces données. Quand une règle change, il suffit donc de régénérer les consignes, et ce que le projet a choisi reste en place. Comme les changements ne circulent que dans un seul sens, il arrive moins souvent qu'une modification en défasse une autre.

Cette structure cherche aussi à amener chacun à la même forme, quel que soit son parcours. Un développeur Kotlin et un développeur SwiftUI n'emploient pas les mêmes mots, mais tous deux travaillent dans le même cadre : « une couche se définit par son rôle, le sens des dépendances est bloqué par les outils, une exception se consigne avec sa raison ». Même avec des langages et des équipes différents, la complexité s'accumule aux mêmes endroits : un jugement acquis sur un projet se réutilise donc tel quel sur un autre.

## Comment ça fonctionne

### Ce qui se change dans le projet

Ce qui est changé dans un projet reste dans le Tier P de ce projet ([Où vivent les traces](where-records-live.md)) et passe en revue avec le code.

| Quoi | Comment | Où cela reste |
|---|---|---|
| Profil | Le choisir parmi ceux que l'assistant propose après avoir lu le dépôt, ou l'imposer avec `--profile` | `kit_profile` dans `profile.yaml` |
| Désactiver une carte should | `--waive <carte>=<raison>` | Dans le manifeste, avec la raison. L'en-tête affiche les cartes désactivées et leur raison |
| Cartes must optionnelles (opt-in) | `--adopt <carte>` ou `--decline <carte>=<raison>` | Manifeste |
| Niveau de contrôle | `--enforce <famille>=<advisory\|default\|block>` | `enforcement` dans le manifeste |
| Reclasser des dossiers existants en couches | Écrire la correspondance entre chemins et couches. Aucun fichier n'est déplacé | `layer-map.yaml` |
| Violations déjà présentes | Les figer dans une base de référence et ne bloquer que les nouvelles | Fichier de base de référence |
| Règles propres au projet | Extraire des enregistrements de décision les contraintes exécutables | `constraint-registry.yaml`. Un résumé entre dans les consignes |

Exiger une raison pour désactiver une carte n'a pas pour but de compliquer les choses. C'est cette raison qui permettra plus tard de juger « peut-on réactiver cette carte ? ». Une carte must ne peut pas être désactivée : pour changer une must, il faut une décision qui modifie la carte elle-même ([Cartes et règles de base](cards-and-constitution.md)).

### Ce qui se change dans la couche utilisateur

Les habitudes personnelles qui traversent plusieurs projets vont dans `~/.strata/skills`. `local/` reçoit les skills que vous écrivez vous-même, et `packs/` les packs optionnels fournis par le kit (idéation, design). La couche utilisateur ne fait **qu'ajouter** des skills. Un skill qui porte le même nom qu'un skill du cœur est refusé ; seulement quand vous voulez remplacer un skill du cœur, vous le déclarez explicitement avec `overrides: <skill>`. L'en-tête de session affiche alors toujours ce remplacement : vous ne travaillez jamais sous d'autres règles sans le savoir.

### Ce qui s'ajoute au kit

Le profil d'un nouveau langage ou d'une nouvelle stack, ou une nouvelle carte qui a du sens pour tous les projets, s'ajoute au kit. Un profil est un dossier `profiles/<famille>.<nom>/` ; `profile.yaml` y décrit les règles de détection qui reconnaissent le dépôt, l'explication des couches, les outils de contrôle et les cartes activées par défaut. L'expression propre au langage va dans le document du profil, et les modèles de vérificateur dans `enforcement/`. Un nouveau profil commence en `draft` et devient `active` une fois que son vérificateur a été exécuté sur un projet réel et en a laissé une trace. Pour l'instant, la couche utilisateur n'a pas d'emplacement pour les profils : un profil à vous s'ajoute en forkant le kit ou en y contribuant.

### Comment les changements se transmettent

Tout ce qui est changé est un fichier, et les consignes sont produites à partir de ces fichiers. Trois choses sont donc garanties.

- **La session suivante part des mêmes réglages.** L'en-tête de session affiche à chaque fois le profil, les cartes must en vigueur, les cartes désactivées et leur raison.
- **Les choix du projet survivent à une mise à jour du kit.** Quand le cœur change, l'assistant régénère les consignes, mais ce que le projet a choisi et désactivé se trouve dans le manifeste et s'applique donc tel quel.
- **On peut retrouver pourquoi on a décidé ainsi.** Une désactivation a sa raison, une contrainte sa décision d'origine, une décision ses alternatives et ses justifications.

## Exemple

Voici, avec seulement les noms changés, un cas réel d'application SwiftUI adaptée au kit.

Avant d'adopter le kit, cette application utilisait déjà des dossiers comme `Data/`, `Health/` et `Shared/`. Au lieu de déplacer les dossiers selon les couches du kit, on les a reclassés par rôle dans la layer map : « les fichiers de ce chemin sont des propriétaires d'état, donc DataState ; ce chemin contient des fragments d'écran, donc Feature Block ». Aucun fichier n'a été déplacé.

À la première exécution du vérificateur, les violations de couches déjà présentes ont été figées dans un fichier de base de référence, et seules les nouvelles violations sont bloquées. La règle propre à l'application, qui interdit d'écrire dans les vues des valeurs de couleur ne passant pas par les tokens de design, a été consignée comme décision, puis transposée en règle de style de la layer map et en contrainte du projet, pour que le vérificateur la bloque. Le jugement « le modèle d'observation s'unifie sur une seule manière, et la nouvelle manière n'entre qu'avec la décision de relever l'OS cible du déploiement » a lui aussi été consigné comme contrainte, pour que l'agent de la session suivante ne repose pas la même question.

Tout ce qui a été changé ainsi se trouve dans le `.strata/` du dépôt de cette application et y est entré après une revue de code. Le profil SwiftUI du kit, lui, n'a pas changé.

## Idées reçues

**« Si je personnalise, je devrai tout réajuster à chaque mise à jour du kit. »** Les choix du projet ne sont pas dans le kit, mais dans le manifeste du projet. Mettre à jour le kit ne fait que régénérer les consignes ; les choix s'appliquent tels quels.

**« Désactiver une carte should, c'est enfreindre les règles. »** should est une force conçue pour pouvoir être désactivée quand il y a une raison. Désactiver en consignant la raison, c'est justement suivre les règles.

**« Pour suivre la structure en couches, il faut réorganiser les dossiers. »** Une couche se définit par son rôle. En reclassant les chemins existants avec une layer map, on passe les mêmes contrôles sans déplacer de fichiers.

**« Pour créer mon propre profil, il me faut l'accord des autres. »** Vous pouvez ajouter un profil à un fork du kit et l'utiliser seul. S'il a du sens pour d'autres, vous contribuerez à ce moment-là.

## Documents liés

- [Cartes et règles de base](cards-and-constitution.md) — la différence entre must et should, et comment changer une carte
- [Couches et noms](layers-and-naming.md) — pourquoi une couche se définit par son rôle
- [Contrôles et niveaux](grades-and-checks.md) — advisory, default, block
- [Où vivent les traces](where-records-live.md) — là où restent les changements
- [Adopter le kit dans un projet](../guides/set-up-a-project.md) — la procédure pour choisir un profil et des cartes avec l'assistant
