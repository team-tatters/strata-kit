---
title: Dónde viven los registros
status: ready   # draft | ready — solo se publican las páginas ready
translated_from: e98fb4ce9082
---

# Dónde viven los registros

> Para quien, antes de meter el kit en un proyecto, quiere saber dónde se acumulan los archivos que crea el kit y qué entra en git. Al terminar podrás decidir qué se commitea en tu repositorio y qué ubicación conviene elegir en un repositorio de equipo.

## Resumen

Los archivos que deja strata-kit se reparten en tres sitios según su naturaleza, y cada sitio se llama Tier. Lo que cambia de una máquina a otra y se puede regenerar en cualquier momento va en **Tier L** (`.strata/local/` del proyecto, excluido de git); lo que debe revisarse junto con el código, como las decisiones y las reglas del proyecto, va en **Tier P**; y el historial de trabajo y los productos de colaboración, como los registros de sesión, las tareas y los documentos de conocimiento, van en **Tier V** (el vault).

Tier P se coloca en uno de dos sitios. Lo predeterminado es **embedded**, en `.strata/` dentro del repositorio de código; donde no se debe commitear `.strata`, como en un repositorio de equipo, se usa **detached**, dentro del vault. En cualquiera de los dos casos, en el repositorio de código se deja lo mínimo.

## Por qué hace falta

En los primeros tiempos del kit, para compartir registros entre sesiones, los traspasos y las tareas se commiteaban en el repositorio de código. Eso trajo tres problemas: los registros que cambiaban en cada sesión multiplicaban los commits, el mismo contenido quedaba en dos sitios (el repositorio y el vault), y cada herramienta acababa tomando como original una ubicación distinta.

La solución fue sacar el historial de trabajo fuera del repositorio de código (al vault) y dejar en el repositorio solo la guía ligada a ese proyecto. El historial se comparte sincronizando el vault, y en el repositorio de código solo se commitea cuando cambian el código o la guía.

## Cómo funciona

### Los tres sitios

La tabla muestra, para cada sitio, dónde se colocan los archivos, si entran en git y qué contienen. Los términos nuevos (manifiesto de ubicación, mapa de capas, anulación, línea base) tienen una definición de una línea en el [glosario](../glossary.md).

| Sitio | Ubicación | git | Qué contiene |
|---|---|---|---|
| Tier L | `<proyecto>/.strata/local/` | Excluido | Estado de las tareas en curso, instantáneas previas a la compactación, logs del registro de sesión: lo ligado a la máquina y regenerable |
| Tier P | embedded: `<proyecto>/.strata/` · detached: `$STRATA_VAULT/projects/<proyecto>/strata/` | Versionado | Manifiesto de ubicación (`profile.yaml`), registros de decisión y su índice, lista de restricciones, mapa de capas, anulaciones y líneas base |
| Tier V | `$STRATA_VAULT/projects/<proyecto>/` | git del vault | Traspasos y registros de sesión, tareas y órdenes, documentos de conocimiento, planificación, notas de decisión y páginas de nodo (generadas), registros de medición |

En una línea: si se puede regenerar en cualquier momento, L; si es guía ligada al proyecto, P; si es historial de trabajo o producto de colaboración, V.

### El vault

El vault es una carpeta normal de Markdown, y se recomienda tenerla como repositorio git. También se puede abrir con Obsidian. Varios proyectos comparten un mismo vault, y cada proyecto tiene bajo `projects/<nombre>/` carpetas como `knowledge-base/`, `sessions/` y `tasks/`. El motor solo encuentra el vault mediante la variable de entorno `STRATA_VAULT` y no adivina su ubicación.

El original de una decisión es el registro de Tier P. Las notas de decisión de `decisions/` en el vault son copias generadas a partir de los registros para que las personas las lean y las enlacen, así que no se editan a mano.

### embedded y detached

Dónde se coloca Tier P se llama **ubicación**. La diferencia entre las dos ubicaciones es qué queda en el repositorio de código.

| Ubicación | Dónde está Tier P | Qué queda en el repositorio de código | Dónde encaja |
|---|---|---|---|
| embedded (predeterminada) | `<proyecto>/.strata/` | Los archivos de Tier P en `.strata/` y una línea que excluye `.strata/local/` | Repositorios personales o repositorios en los que el equipo ha adoptado el kit: Tier P se revisa en el mismo PR que el código |
| detached | `$STRATA_VAULT/projects/<proyecto>/strata/` | Cero commits. Solo `.strata/local/`, que git ignora | Sitios donde no se debe commitear `.strata`, como un repositorio de equipo |

La ubicación la decide el manifiesto `profile.yaml`. Este archivo está en `.strata/profile.yaml` del repositorio si es embedded, o en `projects/<proyecto>/strata/profile.yaml` del vault si es detached. Por eso, en un proyecto detached, basta con traerse el vault a una máquina nueva para recuperar la configuración. Para borrar por completo el rastro en el repositorio con detached, escribe `.strata/` en tu gitignore global personal (`~/.config/git/ignore`) en lugar del `.gitignore` del repositorio de equipo.

### En el repositorio de código, lo mínimo

Si en el repositorio commitean también otras personas, el kit deja dentro como mucho dos cosas: la configuración de comprobaciones y las pruebas que ejecuta la CI, y `.strata/profile.yaml`, con el id del proyecto y la ubicación. La guía para agentes (`AGENTS.md`, `CLAUDE.md`), los hooks, las skills, los registros de decisión y los traspasos se quedan fuera del repositorio hasta que todo el equipo adopte el kit y registre esa decisión. Así se evita que la guía de una persona se cuele en los PR de otros.

Esta regla es una tarjeta must adoptable (una tarjeta cuya adopción pregunta el asistente; ver [Tarjetas y reglas base](cards-and-constitution.md)), y se propone ya activada si le respondes al asistente que es un proyecto de trabajo (de empresa). En un repositorio que usas tú solo, puedes dejarlo en embedded y commitear los archivos generados.

## Ejemplo

Si creas el mismo `shop-api` con las dos ubicaciones, los archivos quedan así. Comparando izquierda y derecha se ve que con detached no se commitea nada en el repositorio de código.

```text
embedded (área personal)                   detached
~/workspace/shop-api/                      ~/workspace/shop-api/
  .strata/profile.yaml        (commit)        .strata/local/            (git lo ignora)
  .strata/decisions/…         (commit)
  .strata/local/              (ignorado)   ~/workspace/vault/projects/shop-api/
~/workspace/vault/projects/shop-api/          strata/profile.yaml
  sessions/  tasks/  knowledge-base/          strata/decisions/…
  decisions/  (notas de decisión, generadas)  sessions/  tasks/  knowledge-base/
                                              decisions/  (notas de decisión, generadas)
```

La izquierda muestra el área personal (`--domain personal`). En el área de trabajo (el valor por defecto), el asistente escribe un `.gitignore` para que en el repositorio de código solo se commitee `.strata/profile.yaml`. Consulta «En el repositorio de código, lo mínimo» más arriba.

Al empezar un proyecto detached, primero hay que crear en el vault el sitio de Tier P. Si pasas `--detached` a `kb vault-init`, se crean ese sitio y el manifiesto.

```text
$ "$STRATA_PYTHON" "$STRATA_KIT/kb" vault-init ~/workspace/vault --project shop-web --detached
…
created  projects/shop-web/strata/profile.yaml
```

Los comandos del kit de esta página se escriben `"$STRATA_PYTHON" "$STRATA_KIT/…"`. Una sesión de Claude Code con el plugin define ambos; fuera de una sesión, `sh <plugin>/hooks/run.sh where` los muestra ([Instalación](../getting-started/01-install.md)).

## Malentendidos frecuentes

- **"El vault es el original de las decisiones."** El original es siempre el registro de Tier P. En un proyecto detached ese Tier P simplemente está dentro del vault, y las notas de decisión de `decisions/` son copias generadas, sea cual sea la ubicación.
- **"En un proyecto embedded, una decisión se ve en otra máquina en cuanto se registra."** El registro está en el repositorio de código, así que solo se puede leer en otra máquina después de commitearlo y hacer push. Para cubrir ese intervalo se crea a la vez una nota de decisión en el vault, y al cerrar la sesión se avisa si hay registros sin commitear.
- **"Con detached no se puede compartir nada con el equipo."** Las decisiones que haya que compartir con el equipo se pueden pasar a documentos del repositorio, al margen del vault. La configuración de comprobaciones que ejecute la CI también puede estar en el repositorio.
- **"Para continuar en otra máquina hay que commitear el traspaso en el repositorio."** El traspaso se escribe en el vault y viaja con la sincronización del vault. No hace falta commitearlo en el repositorio de código.

## Páginas relacionadas

Si has leído antes [La visión general](overview.md), sabrás dónde encaja esta página. Si ya has elegido la ubicación, pasa a las guías de abajo.

- [Usarlo solo en un repositorio de equipo](../guides/use-in-a-team-repo-alone.md) — adoptarlo sin dejar rastro en un repositorio de equipo con la ubicación detached
- [Traspaso y continuación](../guides/handoff-and-resume.md) — continuar en otra sesión u otra máquina con los registros que quedan en el vault
- [Llevar strata-kit a un proyecto](../guides/set-up-a-project.md) — el procedimiento completo para elegir la ubicación y configurar el proyecto
- Original de las reglas de ubicación: [límites de ubicación de datos](../../../core/docs/es/environment/data-placement.md)
