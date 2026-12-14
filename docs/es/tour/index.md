---
title: "Tour"
status: ready   # draft | ready — solo se publican las páginas ready
translated_from: f92103af7ef6
---

# Tour

El tour es un curso para quien usa strata-kit por primera vez: lleva un proyecto de ejemplo de principio a fin para que
aprendas la metodología practicándola. Cada lección trata un concepto, cada lección tiene un comando que ejecutas tú o algo
que le dices al agente, y muestra con salidas de ejecuciones reales qué deberías ver. Al terminar el curso común habrás
recorrido tú mismo una vuelta completa: una nota de reunión pasa por especificación, decisión, implementación y
verificación, y continúa en la sesión siguiente.

Si prefieres empezar por los conceptos, lee primero [La visión general](../concepts/overview.md); si quieres aplicarlo
directamente a tu proyecto, empieza por [Primeros pasos](../getting-started/01-install.md). El tour es ese mismo contenido
convertido en algo que puedes seguir paso a paso con un proyecto de ejemplo.

## Cursos

| Curso | Proyecto de ejemplo | Qué aprendes | Qué necesitas |
|---|---|---|---|
| [Curso común](common/01-install.md) | `shop-docs` — documentación de pedidos, pagos y reembolsos | toda la metodología, desde la instalación pasando por planificación → especificación → decisión → implementación → verificación → traspaso → sesión siguiente | Claude Code, git, uv |
| [Curso web](web/01-profile.md) | `shop-web` — pantalla de pedidos en Next.js | elegir un perfil, capas de frontend, verificador de capas, contrato de diseño | curso común + Node.js |
| [Curso de API](api/01-profile.md) | `shop-api` — servicio de pedidos en Kotlin y Spring | capas CQRS, comprobación con ArchUnit, reglas opcionales como el borrado lógico | curso común + JDK, Gradle |

Si es tu primera vez, empieza por el curso común. Los cursos web y de API dan por hecho que ya lo has terminado y solo tratan
lo que cambia según el stack.

## Lecciones del curso común

1. [Instalación](common/01-install.md) — el plugin con dos comandos, y el vault y el clon del kit con el script de instalación
2. [Recorrido por el vault](common/02-vault.md) — dónde se acumulan los registros y los tres tipos de registro
3. [Crear la guía](common/03-guidance.md) — los cuatro pasos del asistente y la aprobación de una persona
4. [Primera sesión](common/04-first-session.md) — leer la cabecera y encargar el trabajo a la skill de entrada
5. [De la planificación a la especificación](common/05-plan-to-spec.md) — dividir el texto original en hechos y escribir la especificación
6. [Registrar una decisión](common/06-decision.md) — de lo acordado en la conversación a un registro de decisión
7. [Tareas e implementación](common/07-task-and-build.md) — dividir la especificación en trabajo y terminarlo con evidencia
8. [Verificación](common/08-verify.md) — evidencia en lugar de «debería funcionar»
9. [Traspaso](common/09-handoff.md) — cómo cerrar una sesión
10. [Continuar en la sesión siguiente](common/10-resume.md) — cómo un agente sin memoria vuelve al mismo punto

## Lecciones del curso web

1. [Elegir un perfil](web/01-profile.md) — la guía adecuada para un repositorio de Next.js y lo que añade el perfil
2. [Capas de frontend](web/02-layers.md) — dividir una pantalla en capas y escribir el mapa de capas
3. [Verificador de capas](web/03-layer-check.md) — detectar infracciones de capas con dependency-cruiser
4. [Contrato de diseño](web/04-design-contract.md) — los valores de diseño vienen de tokens, y las excepciones, con fecha límite

## Lecciones del curso de API

1. [Elegir un perfil](api/01-profile.md) — la guía adecuada para un repositorio de Kotlin y Spring y lo que añade el perfil
2. [Capas CQRS](api/02-cqrs-layers.md) — separar comandos y consultas en capas y paquetes
3. [Comprobación con ArchUnit](api/03-archunit.md) — fijar la dirección de las capas con pruebas de JUnit
4. [Regla opcional: borrado lógico](api/04-soft-delete.md) — una regla que se elige adoptar y cómo comprobar una regla sin verificador

## Cómo leer una lección

- Todas las lecciones siguen el mismo orden: Qué harás en esta lección → Pruébalo → Qué deberías ver → Qué ha pasado → Si te
  atascas → Siguiente lección.
- En **Pruébalo**, las líneas que empiezan por `$` se escriben en la terminal, y las que empiezan por `>`, al agente.
- La salida de **Qué deberías ver** es el resultado de una ejecución real. Las rutas, los nombres de máquina y los hashes de
  versión serán distintos en tu máquina, y las respuestas del agente pueden variar un poco en la redacción, pero el
  contenido es el mismo.
- El tour se ejecutó y se grabó con las skills y la guía en coreano (`--locale ko`). Por eso, también en las demás ediciones
  las salidas aparecen en coreano tal cual, y el texto que las rodea explica qué significan.
- Las palabras que no conozcas están en el [Glosario](../glossary.md).
- Al terminar una lección, sigue el enlace a la siguiente. Puedes parar donde quieras: devolverte exactamente al punto donde
  paraste es justo el problema que strata-kit quiere resolver, y en las lecciones 9 y 10 verás cómo.
