---
title: La visión general
status: ready   # draft | ready — solo se publican las páginas ready
translated_from: 46a2645db777
---

# La visión general

> La primera página de conceptos que conviene leer si strata-kit es nuevo para ti. Al terminarla podrás explicar de qué partes se compone el kit, dónde se escribe una regla una sola vez y hacia dónde se propaga desde ahí, y qué cosas el kit no hace a propósito.

## Resumen

strata-kit se divide en tres niveles. El **núcleo** es la metodología en sí, sin atarse a ninguna aplicación (reglas base, tarjetas de recomendación, roles, reglas de capas y de nombres, skills, documentos). Los **adaptadores** son archivos generados a partir del núcleo para que los lean aplicaciones como Claude Code y Codex. Las **herramientas** son los programas que ponen el núcleo en marcha, como el asistente y el motor de la base de conocimiento. Las reglas se escriben una sola vez, en el núcleo, y todos los archivos que necesita cada aplicación y cada proyecto se generan desde ahí.

El kit respeta cinco principios y deja de hacer algunas cosas a propósito. Ambas cosas se resumen más abajo, en "Cómo funciona".

## Por qué hace falta

La forma más sencilla de explicarle a un agente cómo trabajar es escribir las reglas en prosa en un archivo de guía. Con un solo proyecto basta. Pero cuando se multiplican los proyectos y las aplicaciones, las mismas reglas acaban copiadas en varios archivos, cada una un poco distinta. No se sabe qué archivo está al día, y corregir una regla en un sitio no llega a los demás proyectos.

strata-kit guarda el original de las reglas en un único lugar, el núcleo, y genera desde ese original los archivos que necesita cada proyecto y cada aplicación. Cada archivo generado lleva anotada la revisión del núcleo que lo produjo (un commit del repositorio del kit). Así, cuando el núcleo cambia, ves enseguida qué proyectos tienen la guía desfasada.

## Cómo funciona

### Los tres niveles

La tabla muestra qué contiene cada nivel y en qué carpeta del repositorio del kit está. Las unidades que seleccionan y agrupan el núcleo para un proyecto (perfiles y skills) tienen su propia fila.

| Nivel | Qué contiene | Carpeta del kit |
|---|---|---|
| Núcleo | Reglas base, tarjetas de recomendación, los seis roles, esquemas, reglas de capas y de nombres, documentos de metodología | `core/` |
| Unidades que agrupan el núcleo | Selección de tarjetas y verificadores por stack (perfiles), procedimientos de las skills y tabla de enrutamiento | `profiles/`, `skills/` |
| Adaptadores | El plugin de Claude Code, el paquete de Codex, los `AGENTS.md` y `CLAUDE.md` generados para cada proyecto | Se generan a partir de las entradas de `adapters/` en `dist/` y en cada proyecto |
| Herramientas | El asistente de guía, los generadores del plugin y del paquete, el motor de la base de conocimiento (`kb`) y su servidor MCP, verificadores como doctor | `tools/`, `kb/` |

El núcleo no conoce el nombre de ninguna aplicación concreta. Una tarjeta que dice "registra la decisión en la misma sesión" es igual en cualquier aplicación; cómo se incorpora esa tarjeta a la guía de Claude Code es tarea del adaptador. Por eso, dar soporte a una aplicación nueva no exige tocar el núcleo.

Los adaptadores no se editan a mano. La primera línea de un `AGENTS.md` generado lleva `core_revision` y `adapter_revision`, y cuando el núcleo cambia se vuelve a generar con `generate` del asistente.

### Cinco principios que respeta el kit

1. **Por fuera es desarrollo guiado por especificaciones; por debajo, conocimiento personal.** Se deja constancia de qué se hizo y por qué (las alternativas descartadas, el contexto consultado, incluso las revisiones y las réplicas) para que los agentes lo encuentren y lo usen con precisión y las personas puedan volver más tarde a aprender de ello. En las retrospectivas y al dar forma a las ideas, el agente no entrega conclusiones ni ideas en tu lugar: aporta preguntas y procedimientos.
2. **Las recomendaciones se escriben como tarjetas.** Cada regla se anota en campos fijos: su fuerza (must, should, may), cuándo se aplica, la evidencia, los contraejemplos y cómo verificarla. Se explica en [Tarjetas y reglas base](cards-and-constitution.md).
3. **Las skills no son documentos para leer sino procedimientos para seguir, y terminan con evidencia.** Se explica en [Skills y flujo de trabajo](skills-and-flow.md).
4. **La especificación describe la forma deseada, los documentos de conocimiento describen la forma construida, y terminar significa que ambas coinciden.** Se explica en [Especificaciones y convergencia](specs-and-convergence.md).
5. **Las reglas existen una sola vez, en el núcleo.** Los adaptadores se generan y llevan la revisión del núcleo que los produjo.

### Lo que el kit no hace

- **No impone el orden del trabajo.** Cuando una skill termina propone lo que se podría hacer a continuación, pero en la lista siempre está "no hacer nada", y quien elige es la persona.
- **No juzga en lugar de la persona.** Cuando la planificación y el código no coinciden, es la persona quien decide qué lado está mal, y también adónde se envía un indicador que ha empeorado. El agente reúne evidencia y deja la pregunta planteada.
- **No adivina dónde está el vault.** El vault es la carpeta de Markdown donde se acumulan los registros ([glosario](../glossary.md)). Sin la variable de entorno `STRATA_VAULT`, el motor no lee ni escribe registros.
- **No escribe en los flujos del producto.** Los indicadores de operación se recogen solo con comandos de solo lectura que define el proyecto, y la gestión de incidencias y comentarios del producto sigue siendo trabajo del producto.
- **No despliega para comprobar.** No usar un despliegue para comprobar lo que se puede comprobar en local es una de las reglas base.
- **No planta guía en un repositorio que el equipo no ha adoptado.** En un repositorio compartido, la guía y los registros pueden quedar fuera del repositorio ([Dónde viven los registros](where-records-live.md)).

## Ejemplo

Si ejecutas el asistente en el proyecto de documentación `shop-docs`, se seleccionan las tarjetas del núcleo que corresponden a ese proyecto y se generan en `AGENTS.md`. La primera línea indica con qué kit se generó el archivo.

```text
<!-- generated by strata-kit wizard | core_revision: <hash> | adapter_revision: <hash> | profile: core.generic | 2026-12-07 -->
```

Supón que unas semanas después actualizas el kit y cambia la redacción de una tarjeta. Si la guía se ha quedado atrás lo verás en la cabecera que aparece al empezar la sesión: la revisión con la que se generó la guía y la revisión actual del kit salen una junto a otra en la misma línea.

```text
core revision: <hash> · adapter revision: <hash> (kit now: <hash>)
```

Si los dos valores difieren, genera una propuesta nueva con `"$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" recommend`, léela y apruébala, y vuelve a escribir la guía con `generate`. Los archivos para Codex se generan a partir de las mismas tarjetas, así que nunca ocurre que las dos aplicaciones lean reglas distintas.

Los comandos del kit de esta página se escriben `"$STRATA_PYTHON" "$STRATA_KIT/…"`. Una sesión de Claude Code con el plugin define ambos; fuera de una sesión, `sh <plugin>/hooks/run.sh where` los muestra ([Instalación](../getting-started/01-install.md)).

## Malentendidos frecuentes

- **"strata-kit es un plugin de Claude Code."** El plugin es solo uno de los adaptadores. La metodología está en el núcleo, y otras aplicaciones o personas que leen `AGENTS.md` y `SKILL.md` usan las mismas reglas.
- **"Para cambiar las reglas edito el `AGENTS.md` generado."** Se sobrescribe en la siguiente generación. Para cambiar las reglas de un proyecto, adopta tarjetas con el asistente o desactívalas indicando el motivo; para cambiar las reglas de todo el kit, modifica las tarjetas del núcleo.
- **"Con el kit solo se puede trabajar en un orden fijo."** El orden es solo una propuesta. Lo que hay que cumplir sin excepción son las tarjetas must, y la mayoría tratan de "dejar registro" y "aportar evidencia".
- **"Está demostrado que este método es mejor."** Por ahora la evidencia sale de una sola persona en unos pocos proyectos. No se ha reproducido en otros sitios ni se ha medido frente a otras formas de trabajar.

## Páginas relacionadas

Después de esta página, lee la página de conceptos dedicada a cada principio. Si prefieres probarlo tú mismo, pasa a Primeros pasos.

- [Tarjetas y reglas base](cards-and-constitution.md) — cómo es una regla y qué fuerza tiene
- [Skills y flujo de trabajo](skills-and-flow.md) — los procedimientos que siguen los agentes y las etapas del trabajo
- [Especificaciones y convergencia](specs-and-convergence.md) — con qué se juzga que algo "está terminado"
- [Dónde viven los registros](where-records-live.md) — si un archivo va en el repositorio o en el vault
- [Crear la guía de tu primer proyecto](../getting-started/02-first-project.md) — genera tú mismo un `AGENTS.md` con el asistente
- La metodología completa que leen los agentes: [documentos del núcleo](../../../core/docs/es/)
