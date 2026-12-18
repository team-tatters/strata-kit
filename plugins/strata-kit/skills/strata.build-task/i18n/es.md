# strata.build-task

## Resumen

Ejecuta una tarea: lee la especificación que la tarea lleva consigo, cambia solo los archivos nombrados dentro de una capa, ejecuta el comando de verificación e informa la finalización con evidencia y el cumplimiento de cada restricción.

## Cuándo usarlo

Se asigna un archivo de tarea de strata.order, o el usuario pide implementar un cambio planificado. No sin una tarea: una tarea incompleta se rechaza con la lista de lo que falta.

## Proceso

1. Lee la tarea y comprueba que está completa (capa, archivos, restricciones, verificación). Evidencia: la lista de comprobación. Recházala si está incompleta, pero antes lee los archivos nombrados y los documentos a los que apuntan, y enumera las decisiones que faltan como opciones concretas con una recomendación; leer no es adivinar, implementar sí. Después reclama la orden (`"$STRATA_PYTHON" "$STRATA_KIT/kb" order claim <order-id>`); si otra máquina o sesión la tiene, detente y pregunta a la persona. Evidencia: la salida de la reclamación. Cuando la propuesta de worktrees de la orden fue aceptada, crea el worktree de esta tarea con la rama que nombra, regístralo enseguida con `"$STRATA_PYTHON" "$STRATA_KIT/kb" worktree track <path> --order <id> --task <id>` (vuelve a ejecutarlo con `--pr <número>` cuando se abra la pull request) y trabaja allí; sin propuesta aceptada, trabaja en el checkout de la persona (DEC-2026-12-17-01).
2. Lee los archivos nombrados y un ejemplo existente del mismo patrón. Evidencia: rutas.
3. Escribe primero la prueba que falla cuando la tarea añade comportamiento, luego el código mínimo y después refactoriza. Evidencia: la salida de las pruebas antes y después.
4. Ejecuta el comando de verificación de la tarea y el verificador de capas. Evidencia: salidas y códigos de salida.
5. Antes de informar, escribe el resultado en la orden. En la entrada de la tarea (la sección de finalización de su archivo de tarea, o su línea en `_order.yaml` cuando la orden no tiene archivos de tarea) anota el estado, la fecha, el commit y lo que resultó distinto de la tarea tal como estaba escrita: una o dos frases que necesita la tarea siguiente, o «nada» si nada cambió. Publica ese único archivo en el vault ahora, en el límite de la tarea, no al final de la sesión. Evidencia: la entrada modificada. Antes de ese commit, lee las reglas de commit del proyecto como hace el paso 7 de strata.handoff — lista la raíz del proyecto y lee AGENTS.md, CLAUDE.md y cualquier archivo de reglas o notas que haya (README, CONTRIBUTING, archivos con nombres como *NOTES* o *RULES*), y la memoria del proyecto — y donde una regla del proyecto o del usuario difiera de un valor por defecto del harness, como una línea de atribución, sigue la regla del proyecto o del usuario.
6. Trata con cuidado las ramas compartidas. Antes de hacer rebase o reset de la rama de una pull request, comprueba que la pull request sigue abierta (`gh pr view <branch> --json state`); deja en paz una rama ya fusionada y empieza el trabajo nuevo desde main. Donde no se permite force push, trae main con `git merge origin/main`, no con un rebase. Cuando la orden lista `shared_files` (archivos que órdenes paralelas cambian a la vez, como diccionarios de idioma o listas de acciones), fusiona en el orden que indica y conserva ambos lados en esos archivos. Evidencia: el estado de la pull request y el comando de merge. Cuando la pull request se fusione, ejecuta `"$STRATA_PYTHON" "$STRATA_KIT/kb" worktree cleanup`: elimina los worktrees fusionados y limpios con sus ramas locales, y sus líneas de eliminados y conservados van al informe.
7. Informa: archivos cambiados, tabla de cumplimiento de restricciones, evidencia, si el cambio se alcanza desde el punto de entrada que nombra la tarea (y, si no, qué cableado falta y en qué capa — no lo cablees tú cruzando la capa; DEC-2026-12-16-02), todo lo que no se verificó y lo que decidiste sin instrucción o hiciste distinto de la tarea — cada cosa con lo que decía la tarea y por qué lo juzgaste así, o "ninguno" (constitución 1.3.0).

## Racionalizaciones

| Pensamiento | Réplica |
|---|---|
| "La tarea está casi completa, puedo inferir el resto." | Inferir es como se cruzan las capas. Recházala y pide lo que falta. |
| "Las pruebas después del código están bien." | La prueba que falla es la evidencia de que la prueba prueba algo. |
| "La advertencia del verificador es un falso positivo." | Repórtala como advertencia con tu razonamiento; no la silencies. |
| «Haré rebase de la rama para ordenarla.» | Si su pull request ya está fusionada, el rebase pierde commits que solo viven en esa rama. Comprueba antes el estado. |

## Señales de alerta

- Ediciones a archivos que la tarea no nombra.
- Un informe sin salida de comandos.
- Una restricción marcada como cumplida sin motivo.
- Una tarea terminada cuya entrada en la orden sigue diciendo planned.
- Un informe que omite una conexión faltante con el punto de entrada porque está fuera de la capa.
- Un rebase o reset de una rama cuya pull request ya está fusionada.
- Un worktree creado sin propuesta aceptada, o no registrado con `kb worktree track`.

## Verificación

- La salida del comando de verificación está en el informe.
- Solo cambiaron archivos dentro de la capa.
- La tabla de cumplimiento de restricciones está completa.
- El commit siguió las reglas de commit del proyecto, leídas antes de hacerlo.
