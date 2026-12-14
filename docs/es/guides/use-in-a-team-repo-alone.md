---
title: Usarlo solo en un repositorio de equipo
status: ready   # draft | ready — solo se publican las páginas ready
translated_from: 947d613f5e92
---

# Usarlo solo en un repositorio de equipo

## Resumen

Esta página es para quien trabaja en un repositorio compartido con su equipo y, aunque el equipo todavía no usa
strata-kit, quiere probarlo primero por su cuenta. Al terminarla podrás usar el kit sin hacer ningún commit en el repositorio
y, si más adelante el equipo lo adopta, mover la guía al repositorio.

En un repositorio cuyo equipo todavía no ha adoptado strata-kit se usa la ubicación **detached**. La guía del proyecto
(registros de decisión, manifiesto de ubicación, originales de la guía generada) y el historial de trabajo (traspasos,
tareas) van todos al vault, y en el repositorio no se confirma nada. En la carpeta del repositorio de la máquina en la que
trabajas sí aparecen archivos de guía, pero se excluyen solo localmente para que git no los vea. Si más adelante el
equipo lo adopta, la guía que estaba en el vault se mueve a `.strata/` del repositorio y se pasa a la ubicación
**embedded**.

## Qué necesitas

- Una máquina que haya completado la [instalación](../getting-started/01-install.md) y un vault.
- Un clon local del repositorio del equipo. **El nombre de la carpeta debe coincidir con el nombre del proyecto en el
  vault.** El kit busca `$STRATA_VAULT/projects/<nombre>/strata/profile.yaml` a partir del nombre de la carpeta del
  repositorio y así sabe que el proyecto es detached.
- Que en este repositorio no haya ni un solo archivo de strata incluido en un commit.

Los comandos del kit de esta página se escriben `"$STRATA_PYTHON" "$STRATA_KIT/…"`. Una sesión de Claude Code con el plugin define ambos; fuera de una sesión, `sh <plugin>/hooks/run.sh where` los muestra ([Instalación](../getting-started/01-install.md)).

## Pasos

1. **Crea un proyecto detached en el vault.**

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" vault-init "$STRATA_VAULT" --project shop-web --detached
   ```

   Junto al espacio habitual de un proyecto (carpetas de registros de sesión, tareas y documentos de conocimiento) se
   crea `projects/shop-web/strata/profile.yaml`. Este archivo es la declaración de que «la guía de este proyecto está en
   el vault».

   ```yaml
   profile: detached
   project: shop-web
   ```

2. **Ejecuta el asistente como proyecto de trabajo.** Si respondes `--domain work`, la tarjeta «en el repositorio de
   código solo va lo que ejecuta el equipo» (`rec.placement.minimal-strata-in-code-repo`) se propone ya adoptada.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" recommend ~/workspace/shop-web \
       --profile core.generic --uses-vault yes --domain work --harness claude --locale es --apply
   ```

   Lee la propuesta (`.strata/kit/proposal.yaml`), cámbiala a `approved: true` y genera. En la salida, fíjate en qué se
   escribió en el vault y qué se queda solo en la carpeta del repositorio.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" generate ~/workspace/shop-web --apply
   ```

   ```text
   updated detached manifest $STRATA_VAULT/projects/shop-web/strata/profile.yaml: kit_profile: core.generic, domain: work
   updated .git/info/exclude (local only): AGENTS.md, CLAUDE.md, .strata/* except profile.yaml
   wrote AGENTS.md (4216 B)
   wrote canonical $STRATA_VAULT/projects/shop-web/strata/AGENTS.md
   wrote CLAUDE.md (1769 B)
   wrote canonical $STRATA_VAULT/projects/shop-web/strata/CLAUDE.md
   …
   ```

   El asistente hizo tres cosas. Añadió el perfil y el ámbito al manifiesto de ubicación, escribió en el vault los
   originales de `AGENTS.md`·`CLAUDE.md`, y anotó en `.git/info/exclude` las copias de la carpeta del repositorio y
   `.strata/`. Ese archivo es una lista de exclusión local que nunca se confirma, así que tus compañeros no ven ningún
   rastro.

3. **(Opcional) Anótalo también en la exclusión global.** Si lo usas de la misma forma en varios repositorios, añade una
   línea `.strata/` al archivo de exclusión global de git, `~/.config/git/ignore`, y tendrás menos de qué preocuparte en
   cada repositorio. No modifiques el `.gitignore` del repositorio del equipo: eso también sería una confirmación.

4. **Trabaja como de costumbre.** Cuando registras una decisión, el registro va a `projects/shop-web/strata/decisions/`
   del vault, y los traspasos y las tareas a `projects/shop-web/sessions/`·`tasks/`. El git del repositorio no detecta
   nada. En otra máquina, si traes el vault y clonas con el mismo nombre, las decisiones y los registros continúan tal
   cual. Las copias de la guía en la carpeta del repositorio se copian desde los originales del vault o se generan
   volviendo a ejecutar el asistente en esa máquina.

Qué va dónde queda así.

| Qué | Dónde está | Dónde se confirma |
|---|---|---|
| Manifiesto de ubicación `profile.yaml` | vault `projects/<p>/strata/` | vault |
| Registros de decisión e índice | vault `projects/<p>/strata/decisions/` | vault |
| Originales de `AGENTS.md`·`CLAUDE.md` | vault `projects/<p>/strata/` | vault |
| Copias de `AGENTS.md`·`CLAUDE.md`, `.strata/kit/` | carpeta del repositorio | ninguno (exclusión local) |
| Traspasos·tareas·documentos de conocimiento | vault `projects/<p>/` | vault |

### Pasar a embedded cuando el equipo lo adopte

Si el equipo decide usar el kit, mueve la guía al repositorio para que se revise junto con el código. No hay un comando
específico para este traslado, así que hazlo a mano en este orden.

1. Registra como decisión que el equipo lo ha adoptado. El asistente también avisa de que «la adopción por el equipo
   debe registrarse como decisión» cuando ve archivos de strata seguidos por el repositorio.
2. Mueve a `.strata/` del repositorio, desde `projects/<p>/strata/` del vault, `decisions/` (sin el archivo `.lock` que
   contiene) y `decisions.yaml`, y también `layer-map.yaml`·`constraint-registry.yaml`·`gate-overrides.yaml` si
   existen.
3. Retira `projects/<p>/strata/profile.yaml` del vault. Mientras ese archivo siga ahí, el kit seguirá leyendo el
   proyecto como detached.
4. Vuelve a ejecutar el asistente rechazando la tarjeta de ubicación con un motivo.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" recommend ~/workspace/shop-web \
       --profile core.generic --uses-vault yes --domain work --locale es \
       --decline "rec.placement.minimal-strata-in-code-repo=el equipo adoptó el kit" \
       --enforce layers=advisory --enforce naming=advisory --enforce rules=advisory --apply
   ```

   Si omites `--enforce`, el nuevo `.strata/profile.yaml` no tiene `enforcement:` y `layers`, `naming` y `rules` quedan
   todos en `block`. El motivo para dejar escritas todas las familias de comprobación que usa el equipo es el mismo que en
   el paso 3 de [Llevar strata-kit a un proyecto](set-up-a-project.md).

   La propuesta que ya aprobaste se conserva y aparece `proposal.next.yaml` a su lado. Después de leerla, renómbrala a
   `proposal.yaml`, vuelve a aprobarla y ejecuta `generate --apply`. Esta vez `.strata/profile.yaml` se escribe en el
   repositorio.
5. Borra de `.git/info/exclude` las cinco líneas que escribió el asistente (`# strata-kit adapters stay local …`,
   `AGENTS.md`, `CLAUDE.md`, `.strata/*`, `!.strata/profile.yaml`) y, si añadiste `.strata/` a la exclusión global,
   bórralo también. En los proyectos de trabajo, `generate` vuelve a anotar en la exclusión local los archivos de guía
   que todavía no están seguidos, así que haz este paso justo antes de hacer commit.
6. Añade `.strata/local/` y `.strata/cowork/` al `.gitignore` del repositorio. Son estado de ejecución que cambia en cada
   máquina. `.strata/kit/runtime/` también contiene rutas absolutas de la máquina, así que es mejor no incluirlo en ningún commit.
7. Confirma `AGENTS.md`, `CLAUDE.md` y `.strata/` y pásalos por la revisión del equipo. A partir de ahí, `generate` no
   toca los archivos seguidos y solo deja un aviso.

## Comprueba que funcionó

- Mientras lo usas en detached, `git status --short` no muestra nada en el repositorio. Esa línea es la confirmación de
  que no has dejado rastro para tus compañeros.
- La primera línea de `"$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" header <repositorio>` muestra el nombre del proyecto y el
  perfil. Al abrir una sesión aparece la misma línea como cabecera.
- Al registrar una decisión, la ruta del registro sale en `projects/<p>/strata/decisions/` del vault.
- Después de pasar a embedded, la sección «파일 자리» (ubicación de los archivos) del `AGENTS.md` generado indica la
  ubicación `embedded`.

## Qué leer después

- [Dónde viven los registros](../concepts/where-records-live.md) — los tres Tier y la diferencia entre embedded y
  detached
- [Llevar strata-kit a un proyecto](set-up-a-project.md) — las etapas del asistente y las tarjetas adoptables
- [Traspaso y continuación](handoff-and-resume.md) — cambiar de máquina y continuar solo con el vault
