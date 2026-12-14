---
title: Skills y flujo de trabajo
status: ready   # draft | ready — solo se publican las páginas ready
translated_from: f97f0594d2ca
---

# Skills y flujo de trabajo

> Para quien quiere saber qué ocurre, y en qué orden, cuando le encarga un trabajo a un agente. Al terminar podrás explicar qué es una skill y por qué exige evidencia en cada paso, qué documentos quedan en cada etapa del trabajo y de qué se encarga cada uno de los seis roles.

## Resumen

Una skill es un **procedimiento que el agente sigue**. No es un documento de referencia para hojear: cada paso numerado tiene fijada la evidencia que debe dejar, y solo termina cuando todos los puntos de verificación son ciertos. El kit tiene 16 skills del núcleo y, además, paquetes opcionales que solo activa quien los quiere (ideación, diseño).

El trabajo fluye de la planificación a la especificación, la orden, la implementación, la verificación, la revisión, el despliegue y la operación, y en cada etapa queda un documento determinado. Hay seis roles entre los que se reparte el trabajo. Aun así, el kit no impone este orden: cuando una skill termina, solo propone lo que se puede hacer a continuación, y quien elige es la persona. Hacer crecer una idea y volver la vista sobre el trabajo pasado no son etapas de este flujo: la persona recurre a ellas cuando juzga que hacen falta.

## Por qué hace falta

Por defecto, el agente toma atajos. Juicios como "es un cambio pequeño, saltemos la especificación" o "las pruebas seguramente pasan" parecen razonables durante la conversación, pero después impiden saber en qué se basó para decir que estaba terminado. Escribir las reglas en prosa no basta para frenar ese hábito.

La skill pone puntos de control justo donde aparecen esos atajos. Cada paso tiene fijada la evidencia que debe dejar (archivos, salida de comandos, ids de registro), y junto a ella se escriben las excusas que el agente suele poner cuando quiere saltarse un paso, con su réplica. Así, "está terminado" significa siempre lo mismo.

## Cómo funciona

### Cómo es una skill

Una skill es un único archivo, `skills/<nombre>/SKILL.md`. La descripción al principio del archivo empieza por "Use when" y solo dice cuándo usarla, porque la aplicación elige la skill a partir de esa descripción. El cuerpo tiene seis secciones.

| Sección | Qué contiene |
|---|---|
| Visión general | Qué produce esta skill |
| Cuándo usarla | Las situaciones en que se usa y en las que no |
| Procedimiento | Pasos numerados, con la evidencia que deja cada uno |
| Racionalizaciones | Las excusas que surgen para saltarse pasos y la réplica a cada una |
| Señales de alarma | Señales visibles de que la skill se está saltando |
| Verificación | Lo que debe ser cierto antes de informar de que está terminado, y su evidencia |

Cada skill tiene escenarios de presión en `evals/`. Un escenario de presión es una situación en la que el agente siente la tentación de tomar un atajo, como la falta de tiempo o un usuario que mete prisa. Ahí queda el registro de la comprobación: sin la skill el agente se salta pasos, y con la skill los supera.

### Skill de entrada y enrutamiento

Todas las sesiones empiezan con `using-strata`. Esta skill solo hace dos cosas: muestra en la cabecera el proyecto, las tarjetas que hay que cumplir y lo siguiente que toca hacer, y envía lo que quieres hacer a la skill que se encarga de ello. A qué skill se envía lo decide la tabla de enrutamiento de `skills/registry.yaml`, y el perfil y el proyecto pueden añadir rutas o anularlas. Por eso no hace falta memorizar nombres de skills: basta con decir lo que quieres hacer, como "traspaso" o "¿ya está?".

### Etapas y lo que queda

La tabla muestra qué queda documentado en cada etapa del trabajo y qué skill y qué rol se encargan de esa etapa. Leída de arriba abajo, es el camino de un trabajo desde la planificación hasta la operación.

| Etapa | Lo que queda | Skill | Rol |
|---|---|---|---|
| Planificación | Paquete de planificación: original, fundamentos (lista de hechos, tabla de correspondencias) y versión depurada | `strata.planning` | builder |
| Especificación | Especificación deseada: objetivo, alcance, criterios de aceptación con evidencia, restricciones, lista de diferencias | `strata.spec` | builder |
| Diseño | Brief de diseño y entregables | `design.brief` y otras (paquete de diseño) | builder |
| Orden | Una orden y un archivo de tarea por capa y por worker | `strata.order` | builder |
| Implementación | Código, pruebas, evidencia | `strata.build-task` | worker |
| Verificación | Evidencia adjunta a la afirmación de que está terminado | `strata.verify` | cualquiera |
| Revisión | La respuesta del reviewer y lo que se hizo en consecuencia | `strata.review` | reviewer |
| Despliegue | Nota previa al despliegue con hechos, suposiciones y forma de revertir | Sin skill: tarjetas y rol operator | operator |
| Operación | Indicadores; por cada indicador que empeora, una nota de señal y el destino que eligió la persona | `strata.signal` | librarian, builder |

Hay dos cosas que no son etapas del flujo. `ideation.shape` (paquete de ideación), que hace crecer una idea, deja una nota de idea, y `strata.retro`, que vuelve la vista sobre el trabajo pasado, deja las notas de aprendizaje de la persona. El kit no exige ninguna de las dos como parte del orden: se usan cuando la persona las pide y juzga que es el momento. No es porque importen menos. Hacer crecer las ideas y volver la vista atrás son cosa de la persona, así que el kit no decide cuándo se hacen.

Hay skills que se pueden usar en cualquier etapa: `strata.decision`, que registra decisiones; `strata.kb-update`, que corrige los documentos de conocimiento después de que cambie el código; `strata.handoff`, que cierra la sesión; `strata.distill`, que lleva al conocimiento personal los juicios que también sirven en otros proyectos; `strata.translate`, que crea las versiones de un documento en otros idiomas; y `strata.init-wizard`, que crea la guía del proyecto. Sumando `strata.security`, que se ocupa de la nota de seguridad, hay 16 skills del núcleo.

Si no hay una skill del núcleo para el despliegue es porque el procedimiento de despliegue varía demasiado de un proyecto a otro. En su lugar, la regla base "solo se despliega para comprobar algo que únicamente se reproduce en ese entorno" y el rol operator marcan los límites que hay que respetar.

### Los seis roles

Un rol agrupa lo que se puede hacer y lo que no se hace. En particular, la columna "lo que no hace" es la línea que impide que los roles invadan el trabajo de los demás.

| Rol | Qué hace | Qué no hace |
|---|---|---|
| builder | Habla con la persona, reparte y encarga el trabajo, e informa de lo que está terminado y de lo que espera a la persona | No cierra una sesión sin traspaso |
| worker | Recibe una especificación completa, implementa una tarea dentro de una sola capa e informa con evidencia | No escribe código sin especificación ni se sale de la capa que tiene asignada |
| reviewer | Recibe la petición de revisión en un contexto nuevo y mira primero el cumplimiento de la especificación y después la calidad del código | No modifica el código que revisa |
| supporter | Busca en la base de conocimiento y en las reglas, responde citando las fuentes y deja como propuesta lo que habría que cambiar | No modifica directamente el código ni las especificaciones |
| operator | Solo despliega y cambia entornos después de un informe previo, y mide sobre el terreno los flujos de usuario a los que llega el cambio | No despliega sin informe previo |
| librarian | Una vez al día ajusta los documentos a las mediciones y a los cambios fusionados, recoge indicadores y deja los que han empeorado como notas de señal | No decide el destino de las señales ni modifica código, pruebas o configuración |

El plugin de Claude Code registra estos seis como agentes de rol. Cuando una persona trabaja en una sola sesión, el builder hace la mayor parte del trabajo; cuando el trabajo crece, se reparten los roles.

### El orden es una propuesta

Lo que se puede hacer después de cada skill está anotado como candidatos en `skills/next.yaml`, y `kb skills next <skill>` lo muestra. Al final de la lista siempre está "no hacer nada". El proyecto puede decidir, por área, si el kit decide directamente o solo propone, pero eso solo cambia el orden y la redacción de las propuestas, no lo que está permitido hacer.

## Ejemplo

Que el orden es una propuesta se ve en la salida real. Si, después de terminar la especificación, preguntas qué puedes hacer a continuación, sale esto. Lo que va entre corchetes indica el área a la que pertenece el candidato y si el proyecto ha dejado que el kit decida directamente en esa área (decides) o solo proponga (proposes). Las áreas no configuradas son decides.

```text
$ "$STRATA_PYTHON" "$STRATA_KIT/kb" skills next strata.spec
strata.spec 다음 후보 (고르는 것은 사용자, 안건마다 자리를 바꿔 고를 수 있다)
  1. strata.order — 명세가 승인됐다 — 오더와 태스크로 나눈다 [planning: decides]
  2. design.brief — 명세에 화면이 있거나 출시에 문서·이미지·포스트가 필요하다 — 디자인을 브리프에서 시작한다(design 팩) [planning: decides]
  3. strata.review — 만들기 전에 기준을 독립적으로 확인한다
  4. strata.decision — 명세를 쓰다가 앞으로의 일을 묶는 제약이 정해졌다 [architecture: decides]
  5. 아무것도 안 함 — 지금은 여기서 멈춘다
```

En español, los candidatos dicen: 1. `strata.order` — la especificación está aprobada; divídela en una orden y tareas; 2. `design.brief` — la especificación tiene pantallas, o el lanzamiento necesita un documento, una imagen o una publicación, así que el diseño empieza por un brief (paquete de diseño); 3. `strata.review` — una comprobación independiente de los criterios antes de construir; 4. `strata.decision` — al escribir la especificación quedó fijada una restricción que condiciona el trabajo futuro; 5. no hacer nada — parar aquí por ahora.

Si la persona elige la 3, se pasa a la revisión; si elige la 5, se para ahí mismo. Lo elegido queda en el archivo de progreso y en la sección del traspaso que recoge el proceso de decisión.

Los comandos del kit de esta página se escriben `"$STRATA_PYTHON" "$STRATA_KIT/…"`. Una sesión de Claude Code con el plugin define ambos; fuera de una sesión, `sh <plugin>/hooks/run.sh where` los muestra ([Instalación](../getting-started/01-install.md)).

## Malentendidos frecuentes

- **"Una skill es un documento que el agente consulta."** Una skill es un procedimiento que se sigue. Los puntos de control y la evidencia están en el cuerpo, así que leer solo la descripción y actuar según el resumen no es seguir la skill.
- **"Todo trabajo tiene que pasar por todas las etapas, de la planificación a la operación."** Las etapas son solo un mapa. Corregir un archivo puede terminarse sin especificación ni orden. Eso sí, el registro de decisiones y la confirmación antes de cambiar estado no faltan en ningún trabajo.
- **"Para usar los seis roles hacen falta seis agentes."** Un rol es un conjunto de lo que se puede hacer y lo que no se hace. Una misma sesión puede asumir varios roles por turnos.
- **"Con una skill está garantizado que el agente no se salta el procedimiento."** Los escenarios de presión solo comprueban que se sigue el procedimiento; todavía no hay mediciones de que esto sea más productivo que otras formas de trabajar.

## Páginas relacionadas

Esta página desarrolla el tercer principio de [La visión general](overview.md). El criterio para decir que una skill ha terminado continúa en la página siguiente.

- [Especificaciones y convergencia](specs-and-convergence.md) — la etapa de especificación y qué significa "terminado"
- [Primera sesión](../getting-started/03-first-session.md) — ver por ti mismo la skill de entrada y la cabecera
- [Lista de skills](../reference/skills.md) — cuándo usar cada skill
- Original de todas las etapas: [flujo de trabajo](../../../core/docs/en/methodology/work-flow.md) (en inglés)
