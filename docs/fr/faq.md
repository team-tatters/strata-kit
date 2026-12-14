---
title: Questions fréquentes
status: ready   # draft | ready — seules les pages ready sont publiées
translated_from: 60b0d8bf393e
---

# Questions fréquentes

Voici les questions réellement posées par des personnes qui essaient strata-kit ou envisagent de l'adopter. Les réponses restent courtes et renvoient le détail à la page liée à la fin de chacune. Cherchez les mots inconnus dans le [glossaire](glossary.md).

## Installation et environnement

**Peut-on l'utiliser sans Claude Code ?**
Oui. Les consignes sont un simple fichier `AGENTS.md`, les procédures de simples fichiers `SKILL.md`, et le moteur de base de connaissances est à la fois un outil en ligne de commande et un serveur MCP. Pour Codex, le script d'installation installe les mêmes skills (quand `codex` est présent ; le paquet est construit par `tools/gen_codex_bundle.py`). Seules les parties qui reposent sur des hooks (l'en-tête affiché au démarrage de la session, l'instantané de l'avancement pris juste avant le compactage du contexte) diffèrent d'une application à l'autre. Voir [Utiliser le kit dans d'autres applications](guides/other-harnesses.md).

**L'installation modifie-t-elle mon Python ou la configuration de mon shell ?**
Non. L'installation du plugin ne touche ni au Python du système, ni au pip global, ni à `PATH`, ni aux fichiers de configuration du shell, ni à la version de Python par défaut. Le kit emprunte le uv déjà présent pour créer son propre environnement sous `~/.strata/runtime/` ; s'il n'y a pas de Python adapté, uv en télécharge un dans son propre dépôt. Sans uv, rien n'est installé, et l'en-tête vous invite à installer uv ou à désigner dans `STRATA_PYTHON` le Python à utiliser. L'emplacement du kit et son Python ne sont transmis qu'aux commandes Bash que Claude Code lance dans la session, et ne restent pas dans votre shell. Pour tout retirer, lancez `claude plugin uninstall strata-kit@strata-kit` et supprimez le dossier `~/.strata/runtime`. Si vous avez installé les skills Codex avec le script d'installation, supprimez aussi `~/.strata/codex`. Le détail se trouve dans « Ce qui change sur votre ordinateur » de [Installation](getting-started/01-install.md).

**Faut-il installer un plugin différent pour chaque langue ?**
Non. Il n'y a qu'un plugin, et il contient les six langues. La langue des consignes et des skills se choisit avec `--locale` de l'assistant au moment de créer les consignes d'un projet ; la valeur par défaut pour toute la machine se place dans `locale:` de `~/.strata/config.yaml`. Pour changer une seule session, utilisez la variable d'environnement `STRATA_LOCALE`. La langue de la session en cours se lit à la fin de la première ligne de l'en-tête, par exemple `· locale fr`.

**J'ai ouvert une session mais aucun en-tête n'apparaît.**
Vérifiez d'abord que `claude plugin list` contient `strata-kit@strata-kit`. Lors de la toute première session, une ligne indiquant que l'environnement Python du kit est en préparation peut remplacer l'en-tête ; l'en-tête apparaît alors à partir de la session suivante. Si le plugin est là mais que l'en-tête manque ou signale une erreur, c'est le plus souvent que le hook n'a pas obtenu de Python pour faire tourner le kit. Si l'en-tête dit ne pas trouver uv, installez uv ; si vous avez défini vous-même `STRATA_PYTHON`, vérifiez que ce Python est en version 3.11 ou plus récente et dispose des dépendances du kit (PyYAML, numpy, mcp). Un en-tête en échec se termine par `run: sh <plugin>/hooks/run.sh sync, or set STRATA_PYTHON`, et `sh <plugin>/hooks/run.sh where` montre quel moteur et quel Python sont utilisés. Si vous utilisez un clone de développement, vérifiez aussi que `STRATA_KIT` désigne l'emplacement du clone. La section « Vérifier que c'est terminé » de [Installation](getting-started/01-install.md) contient un tableau classé par symptôme.

**Le vault doit-il être un dépôt git ?**
Ce n'est pas obligatoire, mais c'est recommandé. Les passations et les notes de décision sont écrites dans le vault, et c'est la synchronisation git du vault qui fait passer ces traces vers vos autres machines et vers la session suivante. Sans dépôt git, les traces sont quand même écrites, mais la clôture de session avertit que la synchronisation a été sautée.

**La recherche a-t-elle besoin d'un GPU ou d'un modèle d'embeddings ?**
Non. Quand la base de connaissances n'a pas d'embeddings, la recherche se fait en plein texte (FTS), d'après les mots que contiennent les documents. Pour une recherche hybride qui y mêle la recherche sémantique, installez les dépendances optionnelles avec `uv sync --extra embed` (le serveur MCP du plugin l'active avec `STRATA_KB_EMBED=1`), puis calculez les embeddings des documents avec `"$STRATA_PYTHON" "$STRATA_KIT/kb" embed`. Sans embeddings, seule la recherche plein texte est utilisée, et chaque résultat indique la méthode qui l'a trouvé.

## Adoption

**Puis-je l'essayer seul dans un dépôt où mon équipe ne l'utilise pas encore ?**
Oui. Avec le placement detached (choisir le vault plutôt que le dépôt de code comme emplacement des traces), les consignes et les traces se trouvent toutes dans le vault et rien n'est committé dans le dépôt de l'équipe. Voir [Utiliser le kit seul dans un dépôt d'équipe](guides/use-in-a-team-repo-alone.md).

**Dans un projet ancien, ne vais-je pas crouler sous les avertissements ?**
C'est pour cela que tous les contrôles démarrent au niveau advisory, qui se contente de signaler, et que les problèmes déjà présents le jour de l'adoption sont placés dans une base de référence. Seuls les nouveaux problèmes, hors de la base de référence, sont comptés, et vous faites monter le niveau d'un cran à la fois après avoir regardé les chiffres. Voir [Contrôles et niveaux](concepts/grades-and-checks.md) et [Faire monter de niveau](guides/promote-a-grade.md).

**Il n'y a pas de profil pour ma stack.**
Vous pouvez commencer avec `core.generic`, qui n'utilise que les consignes communes. Cinq profils active ont été vérifiés sur des projets réels (`core.generic`, `frontend.next-web`, `backend.kotlin-spring-cqrs`, `frontend.swiftui`, `cli.go`) ; les trois autres sont des brouillons (draft) qui ont des documents et des règles, mais dont les vérificateurs n'ont pas encore été éprouvés sur un projet. Python n'a pas de profil, seulement une [proposition de conventions](reference/conventions/python.md).

**Peut-on désactiver une carte must qui ne convient pas à notre projet ?**
Les règles de base et les cartes must conditionnelles ne peuvent pas être désactivées. Les cartes must optionnelles (opt-in) peuvent être refusées avec une raison au moment de l'adoption, et les cartes should peuvent être désactivées avec une raison. L'objection selon laquelle une carte ne convient pas est consignée comme candidate au contre-exemple de cette carte, et sert plus tard d'argument pour la corriger. Voir [Cartes et règles de base](concepts/cards-and-constitution.md).

## Spécifications et contrôles

**Faut-il écrire une spécification pour chaque modification ?**
Non. Si vous avez modifié du code dont une spécification est propriétaire mais que le comportement n'a pas changé (une refactorisation pure, par exemple), il suffit d'écrire `doc_change: none` et une raison dans la trace de session. Quand le comportement change, vous mettez la spécification à jour sur place. Voir [Spécifications et convergence](concepts/specs-and-convergence.md).

**Faut-il installer un nouveau vérificateur de couches ?**
Non. Le kit enveloppe les vérificateurs que vous utilisez déjà (ArchUnit, dependency-cruiser, depguard, linters) avec `kb enforce run`, leur attribue un niveau et consigne chaque exécution. Les vérificateurs eux-mêmes ne sont pas modifiés. Voir [Envelopper un vérificateur existant](guides/wrap-an-existing-checker.md).

**Si la planification et le code divergent, l'agent corrige-t-il de lui-même ?**
Non. C'est une personne qui juge lequel des deux a tort. L'agent rassemble les preuves et laisse une demande de jugement, puis fait la suite selon le jugement que la personne a choisi. Voir [Juger un écart entre planification et implémentation](guides/judge-a-divergence.md).

## Comparaison avec d'autres outils

**En quoi est-ce différent des outils qui génèrent le code à partir d'une spécification ?**
Régénérer le code à partir d'une spécification permet de supposer que la spécification et le code sont toujours identiques. strata-kit, lui, met à jour sur place, sur une base de code existante, une spécification de ce que fait le code aujourd'hui ; il ne fait donc pas cette supposition. À la place, à la clôture de la session, la porte de couverture rapproche le code modifié des spécifications qui en sont propriétaires, et signale les modifications qui n'ont ni spécification propriétaire ni déclaration « aucun changement de document nécessaire ».

**En quoi est-ce différent des autres collections de skills qui installent des consignes d'agent dans le dépôt ?**
Ces outils placent généralement les consignes à la racine du dépôt, pour tous les contributeurs. Dans un dépôt où d'autres personnes committent, strata-kit fait l'inverse par défaut : tant que l'équipe ne l'a pas adopté, consignes, hooks et traces restent hors du dépôt, et le dépôt ne garde que les contrôles exécutés par la CI et `.strata/profile.yaml`.

**Existe-t-il des preuves que cette méthode est meilleure ?**
Pour l'instant, seulement celles qu'une personne a recueillies sur quelques projets. Chaque skill a des scénarios de pression (des tests qui vérifient que l'agent saute des étapes sans la skill et suit la procédure avec elle), mais aucune mesure ne montre qu'elle est plus productive que d'autres façons de travailler.
