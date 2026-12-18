# strata.order

## Resumen

Convierte una especificación aprobada en una orden y tareas autocontenidas que un worker puede ejecutar sin la conversación: una capa cada una, archivos explícitos, restricciones tomadas del registro y el comando que prueba la finalización.

## Cuándo usarlo

Después de strata.spec, cuando el trabajo debe dividirse. También cuando el usuario pide un plan. Las órdenes pequeñas (dos o tres tareas, una sola preocupación) usan el modo en línea: se escribe la orden y el ceremonial de tareas se reduce a una lista de comprobación en el mismo archivo.

## Proceso

1. Lee la especificación y el layer-map. Evidencia: rutas.
2. Escribe la orden: objetivo, criterios de aceptación copiados de la especificación, lista de tareas con dependencias. Evidencia: _order.yaml. Cuando las órdenes corren en paralelo, lista en `shared_files` los archivos que más de una cambiará (diccionarios de idioma, listas de acciones, bloques de import) y el orden en que se fusionan sus ramas. Después decide el trabajo en paralelo. Cuando dos o más tareas pueden ir en paralelo (ninguna depende de otra, cada una tiene especificación completa y comando de verificación, y ningún archivo lo cambian dos de ellas salvo que `shared_files` dé el orden de merge), ejecuta `"$STRATA_PYTHON" "$STRATA_KIT/kb" worktree plan --order <_order.yaml>` y escribe en la orden una propuesta de worktrees — el número que da, un nombre de rama por tarea y el plan de limpieza (`kb worktree cleanup` cuando se fusione cada pull request) — y muéstrala a la persona como un solo elemento. Cuando el trabajo no puede ir en paralelo, escribe `parallel_note:` con la razón en una línea (DEC-2026-12-17-01).
3. Escribe cada tarea: capa, archivos a tocar, restricciones filtradas del registro por alcance, comando de verificación, criterios de finalización. Evidencia: archivos de tareas. Una tarea que añade un requisito previo de publicación — una clave de firma, una versión de toolchain, una credencial — escribe también, en la misma orden, el paso que lo crea y la comprobación que lo demuestra antes de publicar; una orden que termina en una publicación empieza con una tarea de comprobación previa que ejecuta esas comprobaciones (el perfil las nombra, como el documento de publicación de cli.go).
4. Indica desde dónde se alcanza cada cambio. Para una tarea cuyo resultado se usa a través de un punto de entrada — un socket o un manejador de API, un comando de CLI, una pantalla — pon "alcanzado desde <punto de entrada>" en sus criterios de aceptación. Cuando la capa de la propia tarea no contiene ese punto de entrada, escribe una tarea de cableado aparte en la capa que sí lo contiene, dependiente de la primera; no dejes la conexión al criterio del worker (DEC-2026-12-16-02). Evidencia: el punto de entrada de cada tarea y las tareas de cableado.
5. Decide el modo en línea si la orden es pequeña y di por qué. Evidencia: la nota en la orden.
6. Comprueba si hay ciclos, tareas que abarquen dos capas y cambios que ninguna tarea conecte con su punto de entrada. Evidencia: el resultado de la comprobación.

## Racionalizaciones

| Pensamiento | Réplica |
|---|---|
| "El worker averiguará los archivos." | Un plan se escribe para un lector sin contexto. Nombra los archivos. |
| "De todos modos las restricciones están en el registro." | Fíltralas dentro de la tarea. Los workers leen la tarea, no el registro. |
| "Cambio pequeño, omite la orden." | Usa el modo en línea. Omitir la orden pierde los criterios de aceptación. |
| "El cableado es obvio; el worker lo hará." | El worker se queda en su capa, así que el cableado cae entre tareas y todas las pruebas siguen pasando. Escribe la tarea de cableado. |

## Señales de alerta

- Una tarea que no nombra ningún comando de verificación.
- Una tarea que toca dos capas.
- Una orden sin criterios de aceptación.
- Una tarea que añade un comportamiento usado desde un socket, una CLI o una pantalla sin punto de entrada en sus criterios de aceptación y sin tarea de cableado.
- Un cambio que añade un requisito previo de publicación sin paso que lo cree ni comprobación previa.
- Una orden con tareas que pueden ir en paralelo y sin propuesta de worktrees ni `parallel_note`.

## Verificación

- Cada tarea tiene capa, archivos, restricciones y verificación.
- No hay ciclos de dependencia.
- El modo en línea, si se usó, se declara con su motivo.
- Cada cambio usado a través de un punto de entrada lo nombra, y una tarea de cableado cubre cada uno que su propia capa no alcanza.
