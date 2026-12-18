# Publier une CLI Go — les prérequis voyagent avec le changement

> Canonique : strata-kit `profiles/cli.go/docs/en/release.md` (2026-12-16, ordre 2026.12.16-01 task-05)

## Résumé

- Un changement qui ajoute un prérequis de publication — une clé de signature, une version de toolchain, un identifiant, un fichier que lit l'étape de publication — apporte, dans le même ordre, l'étape qui le crée et la vérification qui le prouve. Sans elles, le jour de la publication est la première fois que quelqu'un découvre qu'il manque.
- Un ordre qui se termine par une publication commence par une tâche de pré-vérification qui exécute les vérifications ci-dessous. Une vérification en échec arrête la publication et devient une tâche à part ; on ne la corrige pas à la main le jour de la publication.

## Pré-vérifications

| Vérification | Commande | Réussit quand |
|---|---|---|
| La toolchain correspond à go.mod | `go env GOVERSION GOROOT` et `go mod edit -json` (ses `Go` et `Toolchain`) | la version est au moins celle que demande go.mod et GOROOT est l'installation voulue — un gestionnaire de versions comme asdf peut figer GOROOT dans le shell |
| Les dépendances compilent avec cette toolchain | `go build ./...` et `go vet ./...` avec ce `go` | les deux sortent avec 0 — un Go plus récent peut échouer sur une dépendance que l'ancien compilait |
| Le compte GitHub | `gh auth status` et `gh api user -q .login` | le login est le compte qui peut publier le dépôt ; placer une autre installation en tête du PATH peut choisir un `gh` connecté à un autre compte |
| La clé de signature | le fichier de clé privée existe, n'est pas vide et a le mode 0600 ; la clé publique du dépôt n'est pas vide | les trois tiennent |
| Prérequis ajoutés par des changements antérieurs | la liste des prérequis de l'ordre de publication, chacun avec sa vérification | toutes les vérifications de la liste ont réussi |

## D'où cela vient

La publication de Quilt 1.0.0-beta.19 (2026-12-16) a été bloquée trois fois. Une pull request avait fait d'un lot de pièces signé un prérequis de publication sans étape qui crée la clé : le fichier de clé publique était vide et la clé a été créée pour la première fois le jour de la publication. main demandait go 1.26 alors que la version par défaut d'asdf sur la machine était 1.25.6, avec GOROOT figé par le shell. Le go 1.27.5 de Homebrew n'a pas pu compiler une dépendance, et placer Homebrew en tête du PATH a choisi un `gh` connecté à un autre compte.
