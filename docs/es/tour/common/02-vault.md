---
title: "2. Recorrido por el vault"
sidebar: { order: 2 }
status: ready   # draft | ready — solo se publican las páginas ready
translated_from: af26042aa569
---

# 2. Recorrido por el vault

## Qué harás en esta lección

El script de instalación de la lección 1 ya ha creado el vault. En esta lección lo abrirás por dentro y aprenderás en qué
carpeta se acumularán los registros del proyecto `shop-docs`. Si conoces esta división, en las lecciones siguientes
entenderás enseguida qué quiere decir el agente cuando diga «voy a escribir tal cosa en tal sitio». En esta lección no se
modifica ningún archivo.

## Pruébalo

Entra en el vault, conviértelo en un repositorio git y lista las carpetas del proyecto de ejemplo hasta dos niveles de
profundidad. `git init` no es obligatorio, pero se recomienda: queda el historial de los registros y puedes sincronizar el
vault con otras máquinas.

```sh
$ cd "$STRATA_VAULT"
$ git init
$ find projects/shop-docs -maxdepth 2 | sort
```

## Qué deberías ver

```text
Initialized empty Git repository in ~/workspace/vault/.git/
projects/shop-docs
projects/shop-docs/_meta
projects/shop-docs/_meta/taxonomy.yaml
projects/shop-docs/_meta/toc.yaml
projects/shop-docs/knowledge-base
projects/shop-docs/knowledge-base/_index.md
projects/shop-docs/knowledge-base/architecture
projects/shop-docs/knowledge-base/domain
projects/shop-docs/knowledge-base/guides
projects/shop-docs/knowledge-base/references
projects/shop-docs/overview.md
projects/shop-docs/sessions
projects/shop-docs/tasks
```

Si ves las tres carpetas `sessions`, `tasks` y `knowledge-base`, todo está bien. De momento están todas vacías; se irán
llenando a partir de la próxima lección.

## Qué ha pasado

El espacio de un proyecto reparte tres tipos de registro de naturaleza distinta.

| Ubicación | Tipo de registro | Cómo se trata |
|---|---|---|
| `sessions/`, `tasks/` | **Historial de trabajo** — lo que pasó ese día | Una vez escrito no se modifica; solo se va acumulando. Más adelante es la base para responder «¿por qué lo hicimos así?» |
| las cuatro categorías de `knowledge-base/` (dominio, arquitectura, guías, referencias), `overview.md` | **Documentos vivos** — cómo están las cosas ahora | Un documento por tema, que se actualiza en el sitio. Cada vez que se modifica, se cita como fuente el historial de trabajo en que se basa |
| índices como `_index.md` y la lista de decisiones | **Índice** — listas generadas a partir de los dos anteriores | No se editan a mano; las regeneran las herramientas |

Esta división es el centro de strata-kit. Para «¿qué hicimos la última vez?» el agente lee el historial de trabajo, y para
«¿cuál es ahora la política de reembolsos?» lee los documentos vivos. Como los dos no se mezclan, una nota antigua nunca se
lee como si fuera un hecho actual.

Los otros dos archivos no hace falta tocarlos ahora. `_meta/taxonomy.yaml` define las categorías y etiquetas que usa este
proyecto, y `toc.yaml`, el orden de los documentos de conocimiento (el índice de contenidos que leen las personas). Puedes
empezar dejándolos tal como vienen en la plantilla. El primer tema de `toc.yaml` lo añade el agente en la lección 5.

Por qué los tres espacios se dividen así, y qué queda en el repositorio de código, se explica con más detalle en [Dónde
viven los registros](../../concepts/where-records-live.md).

## Si te atascas

- Si no existe `projects/shop-docs`, es que en la lección 1 instalaste sin `--project`. Puedes crearlo ahora; los archivos
  que ya existen no se sobrescriben.

  ```sh
  $ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" vault-init "$STRATA_VAULT" --project shop-docs
  ```

## Siguiente lección

[3. Crear la guía](03-guidance.md) — crea el repositorio `shop-docs` y genera los archivos de guía que el agente leerá en
cada sesión.
