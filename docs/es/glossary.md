---
title: Glosario
status: ready   # draft | ready — solo se publican las páginas ready
translated_from: 42ebb5684d8e
---

# Glosario

## Resumen

La página para buscar una palabra desconocida mientras lees la documentación. Primero vienen los términos en español por orden alfabético y después los términos que se escriben tal cual en inglés, también por orden alfabético, cada uno definido en una línea. Si una línea no basta, la página de la columna de la derecha lo explica en detalle.

## Tabla

| Término | Significado | Más |
|---|---|---|
| Adaptador | Archivo generado a partir del núcleo para que lo lea una aplicación concreta: el plugin de Claude Code, el bundle de Codex, `AGENTS.md` y `CLAUDE.md` | [La visión general](concepts/overview.md) |
| Anulación | Registro que deja pasar temporalmente un fallo de grado default, con motivo y fecha límite. Pierde efecto cuando vence el plazo | [Comprobaciones y grados](concepts/grades-and-checks.md) |
| Archivo activo | Archivo de cada máquina que guarda el estado de la sesión en curso (`.strata/local/active/`). De él sale la siguiente acción de la cabecera | [Traspaso y continuación](guides/handoff-and-resume.md) |
| Asistente | Herramienta que analiza el proyecto, propone tarjetas y, tras tu aprobación, genera los archivos de guía (`tools/wizard.py`) | [Crear la guía de tu primer proyecto](getting-started/02-first-project.md) |
| Cabecera | Las pocas líneas que aparecen al empezar una sesión. Muestran el proyecto, las tarjetas must, la siguiente acción y el último traspaso | [Primera sesión](getting-started/03-first-session.md) |
| Capa | Nivel en que se divide el código según el rol que cumple. Entre capas hay direcciones de referencia permitidas, y un verificador hace que se respeten | [Capas y nombres](concepts/layers-and-naming.md) |
| Compresión de contexto (compactación) | Cuando la aplicación resume una conversación larga. Justo antes, un hook guarda el estado del trabajo en un archivo | [Traspaso y continuación](guides/handoff-and-resume.md) |
| Convergencia | Que la especificación deseada y la especificación as-built lleguen a coincidir. Es lo que significa «terminado» en strata-kit | [Especificaciones y convergencia](concepts/specs-and-convergence.md) |
| Criterio de aceptación | Condición que debe ser cierta cuando el trabajo está hecho. La especificación deseada anota cada uno junto con su evidencia | [Escribir la especificación de una funcionalidad](guides/write-a-spec.md) |
| Escenario de presión | Prueba que acompaña a cada skill. Comprueba que sin la skill el agente se salta pasos y que con ella sigue el procedimiento | [Skills y flujo de trabajo](concepts/skills-and-flow.md) |
| Especificación as-built | Documento de conocimiento que dice lo que el código hace realmente ahora (la forma construida). Se corrige en el sitio cada vez que cambia el código | [Especificaciones y convergencia](concepts/specs-and-convergence.md) |
| Especificación deseada | El objetivo, el alcance, los criterios de aceptación con evidencia, las restricciones y la lista de diferencias de lo que quieres construir | [Especificaciones y convergencia](concepts/specs-and-convergence.md) |
| Familia de reglas | Conjunto de reglas que reciben el grado juntas. Son `layers`, `naming`, `rules`, `coverage`, `links`, `stages` y `boundaries` | [Comprobaciones y grados](concepts/grades-and-checks.md) |
| Grado | Hasta qué punto el resultado de una comprobación detiene el trabajo: advisory (solo avisa), default (bloquea salvo que haya una anulación), block (bloquea siempre) | [Comprobaciones y grados](concepts/grades-and-checks.md) |
| Harness | Aplicación que ejecuta agentes, como Claude Code o Codex | [Usarlo en otras aplicaciones](guides/other-harnesses.md) |
| Hook | Comando que la aplicación ejecuta automáticamente en momentos fijos, como al empezar una sesión, justo antes de la compresión de contexto o al editar un archivo | [Traspaso y continuación](guides/handoff-and-resume.md) |
| Juicio de divergencia | Los cuatro juicios que elige una persona cuando la planificación y el código difieren: coherente, documento desactualizado, falta en la planificación, defecto de implementación | [Juzgar una divergencia entre planificación e implementación](guides/judge-a-divergence.md) |
| Línea base | Lista de los problemas que ya existían al adoptar el kit. Los problemas de la línea base no reciben grado; solo cuentan los nuevos | [Comprobaciones y grados](concepts/grades-and-checks.md) |
| Manifiesto de ubicación | El archivo del Tier P `profile.yaml`, que indica el id del proyecto, la ubicación y el grado de cada familia de reglas | [Dónde viven los registros](concepts/where-records-live.md) |
| Mapa de capas | Archivo que asigna una capa a cada ruta del proyecto (`.strata/layer-map.yaml`). Los hooks y los verificadores deciden la capa con este mapa y la ruta, no con marcadores | [Capas y nombres](concepts/layers-and-naming.md) |
| Marcador | Comentario que indica la capa o el dominio de un archivo (`@strata:layer L2`). Por ahora sirve para que las personas lo lean y lo busquen | [Capas y nombres](concepts/layers-and-naming.md) |
| Motor de la base de conocimiento | La herramienta de línea de comandos `kb`, que lee y escribe el vault, y un servidor MCP con las mismas funciones. Incluye la búsqueda, las puertas y el comando de registro de decisiones | [La visión general](concepts/overview.md) |
| Nodo | Unidad temática del índice de contenidos que leen las personas. Es la clave que reúne en una sola vista especificaciones, decisiones y registros de sesión | [Formato de documentos](reference/document-format.md) |
| Nota de decisión | Copia para personas generada a partir del registro de decisión y guardada en `decisions/` del vault. No se edita a mano | [Dónde viven los registros](concepts/where-records-live.md) |
| Núcleo | La metodología en sí, independiente de las herramientas. Contiene las reglas base, las tarjetas de recomendación, los roles, las reglas de capas y nombres, las skills y la documentación, y de él se generan los adaptadores | [La visión general](concepts/overview.md) |
| Nueva comprobación | Estado de una planificación marcada como implementada cuyo código ha cambiado, de modo que hay que volver a cotejar planificación y código | [Juzgar una divergencia entre planificación e implementación](guides/judge-a-divergence.md) |
| Orden | Instrucción de trabajo que divide una especificación aprobada en archivos de tarea por capa y por worker | [Skills y flujo de trabajo](concepts/skills-and-flow.md) |
| Paquete de planificación | Carpeta que guarda una fuente de planificación externa dividida en texto original, fundamentos (lista de hechos y tabla de correspondencias) y versión depurada | [Escribir la especificación de una funcionalidad](guides/write-a-spec.md) |
| Perfil | Paquete por stack con una selección de tarjetas, un mapa de capas, plantillas de verificadores y convenciones. Los hay active y draft | [Lista de perfiles](reference/profiles.md) |
| Puerta de cobertura | Comprobación que, al cerrar una sesión, relaciona el código cambiado con su especificación dueña y cuenta los cambios que no tienen ni especificación dueña ni declaración `doc_change` | [Especificaciones y convergencia](concepts/specs-and-convergence.md) |
| Registro de decisión | Archivo con una decisión de arquitectura. Solo se escribe con el comando de registro de decisiones y, para cambiarlo, se reemplaza por una decisión nueva o se retira | [Registrar una decisión](guides/record-a-decision.md) |
| Reglas base | Las ocho tarjetas must que siguen todos los proyectos (la constitución). El asistente nunca las desactiva | [Tarjetas y reglas base](concepts/cards-and-constitution.md) |
| Reserva | Anotar en el archivo de la orden, antes de empezarla, que «ahora la lleva esta sesión en esta máquina». Evita que otra sesión haga el mismo trabajo a la vez | [Tour: tareas e implementación](tour/common/07-task-and-build.md) |
| Revisión de implementación | La sección final de un documento de planificación y su bloque `implementation`. Anota, punto por punto, cómo se implementó la planificación en el código | [Especificaciones y convergencia](concepts/specs-and-convergence.md) |
| Rol | Unidad en que se reparte el trabajo. Hay seis: builder, worker, reviewer, supporter, operator y librarian | [Skills y flujo de trabajo](concepts/skills-and-flow.md) |
| Skill | Procedimiento que sigue el agente. Cada paso deja una evidencia y solo termina cuando sus puntos de verificación son ciertos | [Skills y flujo de trabajo](concepts/skills-and-flow.md) |
| Skill de entrada | La skill `using-strata`, con la que empieza toda sesión. Muestra la cabecera y envía el trabajo a la skill que le corresponde | [Skills y flujo de trabajo](concepts/skills-and-flow.md) |
| Tarjeta adoptable | Tarjeta que el asistente pregunta si quieres adoptar y que, si la adoptas, pasa a ser must en ese proyecto | [Tarjetas y reglas base](concepts/cards-and-constitution.md) |
| Tarjeta condicional | Tarjeta que se activa como must sin preguntar cuando se cumple un hecho del proyecto, por ejemplo que use un vault | [Tarjetas y reglas base](concepts/cards-and-constitution.md) |
| Tarjeta de recomendación | Archivo que describe una regla con su afirmación, fuerza, condiciones de aplicación, evidencia, contraejemplos y verificación | [Tarjetas y reglas base](concepts/cards-and-constitution.md) |
| Traspaso | Registro que se deja en el vault al cerrar una sesión. Recoge lo terminado, lo que está en curso y qué lo bloquea, las decisiones y las advertencias | [Traspaso y continuación](guides/handoff-and-resume.md) |
| Ubicación | La elección de guardar el Tier P dentro del repositorio de código (embedded) o dentro del vault (detached) | [Dónde viven los registros](concepts/where-records-live.md) |
| Vista generada | Documento que se genera a partir de los originales, como el índice, las notas de decisión, las páginas de nodo o el índice de búsqueda. No se edita a mano | [Dónde viven los registros](concepts/where-records-live.md) |
| `covers` | Campo en el que una especificación as-built anota la superficie de código de la que es fuente canónica (rutas, símbolos, endpoints, tablas). Cada superficie tiene un solo dueño | [Especificaciones y convergencia](concepts/specs-and-convergence.md) |
| detached | Ubicación que guarda el Tier P en el vault y no hace ningún commit en el repositorio de código | [Usarlo solo en un repositorio de equipo](guides/use-in-a-team-repo-alone.md) |
| `doc_change: none` | Declaración de una sesión que cambió el código pero no la forma, y por eso no tocó la documentación. Siempre necesita un motivo | [Especificaciones y convergencia](concepts/specs-and-convergence.md) |
| embedded | Ubicación por defecto, que guarda el Tier P en `.strata/` del repositorio de código | [Dónde viven los registros](concepts/where-records-live.md) |
| frontmatter | Bloque YAML al principio de un documento. Indica el tipo y el estado del documento. No es lo mismo que la cabecera que aparece al abrir una sesión | [Formato de documentos](reference/document-format.md) |
| ledger | Archivo de progreso al que varias sesiones añaden entradas por turnos. Al cerrarlo se designa la siguiente sesión | [Traspaso y continuación](guides/handoff-and-resume.md) |
| MCP | Forma estándar en que una aplicación llama a herramientas externas. El motor de la base de conocimiento ofrece las mismas funciones como servidor MCP | [Usarlo en otras aplicaciones](guides/other-harnesses.md) |
| must · should · may | La fuerza de una tarjeta. must no se negocia, should se puede desactivar con un motivo y may es un consejo | [Tarjetas y reglas base](concepts/cards-and-constitution.md) |
| no-go | Estado en que la sesión no se puede cerrar como completada porque el grado de la puerta de cobertura no se ha resuelto | [Especificaciones y convergencia](concepts/specs-and-convergence.md) |
| Tier L · P · V | Los tres lugares donde se guardan los archivos. L es el estado volátil propio de cada máquina, P es la guía del proyecto y V es el historial y los productos del vault | [Dónde viven los registros](concepts/where-records-live.md) |
| vault | Carpeta de Markdown simple donde se acumulan los registros de sesión, las tareas, los documentos de conocimiento y las mediciones. El motor la encuentra mediante `STRATA_VAULT` | [Dónde viven los registros](concepts/where-records-live.md) |
