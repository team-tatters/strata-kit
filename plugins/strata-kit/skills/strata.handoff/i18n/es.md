# strata.handoff

## Resumen

Escribe el traspaso que permite a la próxima sesión continuar sin esta conversación: qué se hizo con evidencia, qué queda pendiente y por qué, qué decisiones se registraron, qué vigilar y qué destilar hacia el núcleo personal. Luego registra, verifica y publica en tres pasos separados.

## Cuándo usarlo

Al final de una sesión, en el límite de una tarea, antes de una división o una compactación, o a petición. Cuánto escribir lo decide el modo de trabajo (using-strata): solo lectura no escribe traspaso; sesión única lo escribe solo cuando quedan pendientes; varias sesiones y orquestación lo escriben al final de cada sesión.

## Proceso

1. Registra: escribe completed (con archivos y evidencia), in_progress (blocker y unblocked_by para cada uno, y machine —el alias de env-config.yaml— cuando solo una máquina puede desbloquearlo; MB-strata-kit-2026-049), decisions_made (ids DEC), el rastro de juicio (qué se preguntó a la persona y qué respondió, juicios que se revirtieron y por qué, en pocas líneas, en la sección de ese nombre — DEC-2026-10-30-03), deviations (lo que el agente decidió sin instrucción o hizo distinto de ella, cada cosa con la instrucción y el porqué, o "ninguno" — en la misma sección; constitución 1.3.0, DEC-2026-12-13-03), hechos e hipótesis (hechos confirmados y con qué se confirmaron, suposiciones aún no confirmadas, hipótesis descartadas y por qué; se rellena siempre que la sesión termina por una señal de reinicio: la conversación superó la línea de aviso de tokens o los intentos sobre una hipótesis se bloquearon dos veces; DEC-2026-10-31-11, session-splitting 5.1), warnings, next_session. Evidencia: el archivo del traspaso.
2. Columna vertebral: completa los enlaces de orders y kb_updates. Cada orden nombrada allí recoge lo que esta sesión hizo en sus tareas (estado, fecha, commit, lo que resultó distinto); `ledger validate` avisa de una orden cuyo archivo no se escribió durante la sesión. Evidencia: el frontmatter.
3. Destila: lista los candidatos de destilación para el núcleo personal, o 'none' con el motivo. Evidencia: la sección de candidatos.
4. Memoria: ejecuta `"$STRATA_PYTHON" "$STRATA_KIT/kb" hygiene --memory` y mira los hechos que esta sesión escribió o cambió. Propón mover cada hecho de estado de avance (el trabajo en curso, lo siguiente, cambios sin confirmar, bloqueos) a in_progress o warnings de este traspaso, y pon `verified` con la fecha de hoy en los hechos que la persona confirma como aún correctos. Quitar un hecho de la memoria es una pregunta aparte, hecha después de moverlo: solo para los hechos que la persona aprueba uno a uno, moviendo el archivo a `_archive/` con `retired` y `retired_reason` y quitando su línea del índice; nunca un borrado simple (context-protocol §7, DEC-2026-10-31-16·17). Evidencia: la propuesta y las respuestas de la persona, o «ninguna memoria escrita en esta sesión».
5. Resumen de relevo (solo si `revision` en el manifiesto del proyecto incluye `carryover`): reescribe entero el resumen de relevo. La cabecera indica el archivo y `"$STRATA_PYTHON" "$STRATA_KIT/kb" carryover template` da las cinco secciones. No añadas al final: conserva lo que sigue vigente, quita lo que quedó resuelto y da a cada línea su origen (id de decisión, fecha de sesión, ruta de archivo) o márcala como suposición. Los valores vigentes son valores de los que dependen dos o más lugares del código; una regla recibida solo por instrucción sale de la lista cuando un documento del repositorio la recoge (di dónde); una suposición sale cuando la persona la confirma o pasa a un registro de decisión. Después ejecuta `"$STRATA_PYTHON" "$STRATA_KIT/kb" carryover check <archivo>` hasta que salga con 0. Evidencia: la salida de la comprobación.
6. Verifica: ejecuta la puerta de cobertura, la comprobación de enlaces y la comprobación de registros sin confirmar, y `"$STRATA_PYTHON" "$STRATA_KIT/kb" ledger validate <handoff file>` sobre el traspaso recién escrito: rechaza un elemento en curso sin blocker ni unblocked_by (DEC-2026-12-08-02); corrige el elemento hasta que salga con 0. Evidencia: salidas. La línea de la puerta «código cambiado sin especificación N · candidatos M · necesita especificación nueva K» (con los módulos que necesitan su propia especificación) va en el traspaso; sus candidatos de covers esperan en projects/<project>/_meta/covers-candidates.yaml (source: impact) hasta que alguien los apruebe y ejecute `"$STRATA_PYTHON" "$STRATA_KIT/kb" hygiene --covers-apply`. Si la sesión cambió conocimiento y no código (un concepto, una política o una decisión), la puerta también lista «código a revisar de nuevo (advisory)»: los covers de las especificaciones de los mismos nodos temáticos y los affects de las decisiones reemplazadas; anota en el traspaso qué se revisó o por qué no. Si el grado de la puerta queda sin resolver (una línea FAIL o BLOCK; el script deja una línea «no-go» al principio del traspaso y en stderr), la sesión no se cierra como terminada: escribe la especificación (strata.kb-update) o deja una excepción con motivo y fecha en el gate-overrides.yaml de Tier P, e indica en el traspaso cuál de las dos hiciste (DEC-2026-10-29-08).
7. Publica: prepara (stage) solo las rutas listadas (traspaso, ledger, espejos) y confirma (commit) por el canal de fin de sesión; informa con veracidad si el push tuvo éxito o falló. Si el remoto avanzó, nunca hagas rebase ni autostash sobre archivos que esta sesión no escribió: publica los commits de esta sesión sobre el remoto desde un clon temporal, o detente y reporta la superposición. Antes de confirmar, lee las reglas de commit del proyecto: lista la raíz del proyecto y lee AGENTS.md, CLAUDE.md y cualquier archivo de reglas o notas que haya allí (README, CONTRIBUTING, archivos con nombres como *NOTES* o *RULES*); si una regla del proyecto o del usuario difiere de una indicación por defecto del harness, como un trailer de atribución, sigue la regla del proyecto o del usuario.

## Racionalizaciones

| Pensamiento | Réplica |
|---|---|
| "'Esperando al usuario' basta para el elemento pendiente." | ¿Esperando qué, y qué lo desbloquea? Escribe ambas cosas o el elemento se arrastrará para siempre. |
| "Haré commit de todo en el vault." | Solo las rutas de esta sesión. Los cambios de otras sesiones no te corresponde publicarlos. |
| "Esta vez no hay nada que destilar." | Di 'none' y por qué. La ausencia también es información. |

## Señales de alerta

- Un elemento pendiente sin blocker.
- Una publicación que preparó archivos que no escribiste.
- Un traspaso sin valor en next_session.

## Verificación

- Los elementos pendientes están completos: `"$STRATA_PYTHON" "$STRATA_KIT/kb" ledger validate <handoff file>` sale con 0.
- Las salidas de las puertas están en la respuesta.
- Las rutas publicadas están listadas; el estado del push es veraz.
