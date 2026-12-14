---
title: Preguntas frecuentes
status: ready   # draft | ready — solo se publican las páginas ready
translated_from: 60b0d8bf393e
---

# Preguntas frecuentes

Aquí reunimos preguntas reales que nos han hecho quienes quieren probar strata-kit y quienes están valorando adoptarlo. Las respuestas son breves, y la explicación detallada queda en la página enlazada al final de cada una. Si encuentras una palabra que no conoces, búscala en el [glosario](glossary.md).

## Instalación y entorno

**¿Puedo usarlo sin Claude Code?**
Sí. La guía es un archivo simple llamado `AGENTS.md`, los procedimientos son archivos `SKILL.md`, y el motor de la base de conocimiento es a la vez una herramienta de línea de comandos y un servidor MCP. En Codex, el script de instalación instala las mismas skills (cuando está `codex`; el bundle lo genera `tools/gen_codex_bundle.py`). Solo cambia de una aplicación a otra la parte que depende de los hooks (la cabecera que aparece al empezar la sesión y la instantánea del estado del trabajo que se guarda justo antes de comprimir el contexto). Consulta [Usarlo en otras aplicaciones](guides/other-harnesses.md).

**¿Instalarlo cambia mi Python o la configuración de mi shell?**
No. La instalación del plugin no toca el Python del sistema, el pip global, el `PATH`, los archivos de configuración de la shell ni la versión de Python por defecto. El kit toma prestado el uv que ya tienes para crear su propio entorno bajo `~/.strata/runtime/`, y si no hay un Python adecuado, uv descarga uno en su propio almacén. Si no tienes uv, no se instala nada y la cabecera te indica que instales uv o que indiques con `STRATA_PYTHON` el Python que quieres usar. La ubicación del kit y su Python solo se pasan a los comandos Bash que Claude Code ejecuta dentro de la sesión, y no quedan en tu shell. Para quitarlo, ejecuta `claude plugin uninstall strata-kit@strata-kit` y borra la carpeta `~/.strata/runtime`. Si instalaste las skills de Codex con el script de instalación, borra también `~/.strata/codex`. Los detalles están en «Qué cambia en tu ordenador» de [Instalación](getting-started/01-install.md).

**¿Tengo que instalar un plugin distinto para cada idioma?**
No. Hay un solo plugin y contiene los seis idiomas. El idioma de la guía y de las skills se elige con `--locale` del asistente al crear la guía de un proyecto, y el valor por defecto de toda la máquina va en el `locale:` de `~/.strata/config.yaml`. Para cambiarlo solo en una sesión, usa la variable de entorno `STRATA_LOCALE`. El idioma de la sesión actual se ve en la marca del final de la primera línea de la cabecera, como `· locale es`.

**He abierto una sesión y no veo la cabecera.**
Primero comprueba que `strata-kit@strata-kit` aparece en `claude plugin list`. Si es la primera sesión, en lugar de la cabecera puede aparecer una línea que dice que se está preparando el entorno de Python del kit; en ese caso la cabecera se ve a partir de la siguiente sesión. Si el plugin está y aun así no hay cabecera o habla de un error, casi siempre es que el hook no ha conseguido un Python con el que ejecutar el kit. Si la cabecera dice que no encuentra uv, instala uv; si indicaste tú mismo `STRATA_PYTHON`, comprueba que ese Python es 3.11 o posterior y tiene las dependencias del kit (PyYAML, numpy, mcp). Una cabecera que falla termina con `run: sh <plugin>/hooks/run.sh sync, or set STRATA_PYTHON`, y `sh <plugin>/hooks/run.sh where` muestra qué motor y qué Python se están usando. Quien usa un clon de desarrollo comprueba también que `STRATA_KIT` apunta a la ubicación del clon. En «Comprueba que funcionó» de [Instalación](getting-started/01-install.md) hay una tabla por síntomas.

**¿El vault tiene que ser un repositorio git?**
No es obligatorio, pero sí recomendable. Los traspasos y las notas de decisión se escriben en el vault, y lo que lleva esos registros a otra máquina o a la siguiente sesión es la sincronización git del vault. Si no es un repositorio git, los registros se escriben igual, pero al cerrar la sesión aparece un aviso de que se ha omitido la sincronización.

**¿La búsqueda necesita una GPU o un modelo de embeddings?**
No. Si la base de conocimiento no tiene embeddings, la búsqueda es de texto completo (FTS): encuentra los documentos que contienen las palabras. Si quieres la búsqueda híbrida, que mezcla búsqueda semántica, instala las dependencias opcionales con `uv sync --extra embed` (el servidor MCP del plugin se activa con `STRATA_KB_EMBED=1`) y calcula de antemano los embeddings de los documentos con `"$STRATA_PYTHON" "$STRATA_KIT/kb" embed`. Si no hay embeddings, solo se usa la búsqueda de texto completo, y cada resultado indica con qué método se encontró.

## Adopción

**¿Puedo probarlo yo solo en un repositorio que el equipo todavía no usa?**
Sí. Con la ubicación detached (elegir el vault en lugar del repositorio de código como lugar de los registros), la guía y los registros quedan todos en el vault y no haces ningún commit en el repositorio del equipo. Consulta [Usarlo solo en un repositorio de equipo](guides/use-in-a-team-repo-alone.md).

**Si lo meto en un proyecto antiguo, ¿no me lloverán los avisos?**
Por eso todas las comprobaciones empiezan en el grado advisory, que solo avisa, y los problemas que ya existían el día de la adopción se guardan en una línea base. Solo se cuentan los problemas nuevos, fuera de la línea base, y después de ver los números se sube el grado de escalón en escalón. Consulta [Comprobaciones y grados](concepts/grades-and-checks.md) y [Ascender de grado](guides/promote-a-grade.md).

**No hay ningún perfil para mi stack.**
Puedes empezar con `core.generic`, que solo usa la guía común. Los perfiles active, probados en un proyecto real, son cinco (`core.generic`, `frontend.next-web`, `backend.kotlin-spring-cqrs`, `frontend.swiftui`, `cli.go`); los otros tres son draft: tienen sus documentos y reglas, pero sus verificadores aún no se han probado en un proyecto. Python no tiene perfil, solo una [propuesta de convenciones](reference/conventions/python.md).

**Si una tarjeta must no encaja con nuestro proyecto, ¿puedo desactivarla?**
Las reglas base y las tarjetas must condicionales no se pueden desactivar. Las tarjetas must adoptables se pueden rechazar con un motivo al adoptar el kit, y las tarjetas should se pueden desactivar con un motivo. La opinión de que una tarjeta no encaja queda registrada como posible contraejemplo y sirve más adelante como base para corregir la tarjeta. Consulta [Tarjetas y reglas base](concepts/cards-and-constitution.md).

## Especificaciones y comprobaciones

**¿Hay que escribir una especificación para cada cambio?**
No. Si cambiaste código que pertenece a una especificación pero el comportamiento sigue igual (por ejemplo, una refactorización pura), basta con anotar `doc_change: none` y el motivo en el registro de la sesión. Cuando el comportamiento cambia, corriges la especificación en el sitio. Consulta [Especificaciones y convergencia](concepts/specs-and-convergence.md).

**¿Tengo que instalar un verificador de capas nuevo?**
No. El kit envuelve con `kb enforce run` los verificadores que ya usas (ArchUnit, dependency-cruiser, depguard, linters), les asigna un grado y deja un registro en cada ejecución. El verificador en sí no cambia. Consulta [Envolver un verificador existente](guides/wrap-an-existing-checker.md).

**Si la planificación y el código no coinciden, ¿el agente lo arregla por su cuenta?**
No. Quién está equivocado lo juzga una persona. El agente reúne la evidencia y la deja como solicitud de juicio, y luego hace lo que corresponda según el juicio que elija la persona. Consulta [Juzgar una divergencia entre planificación e implementación](guides/judge-a-divergence.md).

## Comparación con otras herramientas

**¿En qué se diferencia de las herramientas que generan código a partir de una especificación?**
Cuando el código se regenera a partir de la especificación, se puede suponer que especificación y código siempre coinciden. strata-kit trabaja sobre bases de código que ya existen, corrigiendo en el sitio una especificación que describe lo que hace el código ahora, así que no hace esa suposición. En su lugar, al cerrar la sesión, la puerta de cobertura relaciona el código cambiado con la especificación que le corresponde y avisa de los cambios que no tienen ni especificación responsable ni la declaración de que «no hace falta tocar la documentación».

**¿En qué se diferencia de otras colecciones de skills que instalan guía para agentes en el repositorio?**
Esas herramientas suelen poner la guía en la raíz del repositorio para todos los colaboradores. En strata-kit, en un repositorio donde también hacen commits otras personas, lo predeterminado es lo contrario. Hasta que el equipo lo adopte, la guía, los hooks y los registros quedan fuera del repositorio, y en el repositorio solo quedan las comprobaciones que ejecuta la CI y `.strata/profile.yaml`.

**¿Hay evidencia de que este método es mejor?**
Por ahora, solo la que ha reunido una persona en unos pocos proyectos. Cada skill tiene escenarios de presión (pruebas que comprueban que sin la skill el agente se salta pasos y que con ella los sigue), pero no hay ninguna medición de que sea más productivo que otras formas de trabajar.
