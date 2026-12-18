# strata.verify

## Resumen

Sustituye la impresión de que algo está terminado por evidencia. La evidencia se registra en el momento en que se ejecuta una prueba, un verificador o una compilación, y se compara en el momento en que se afirma que está terminado: si un archivo de la tarea cambió entretanto, la evidencia está obsoleta y el comando se vuelve a ejecutar. Construye una tabla con lo que exigía la habilidad responsable, qué prueba cada punto y qué no se pudo verificar, y luego declara go o no-go.

## Cuándo usarlo

Antes de cualquier informe de finalización, solicitud de merge o afirmación de 'listo'; cuando se pregunta si algo funciona; en el momento en que aparece 'debería funcionar' o 'parece correcto'. Nunca se omite porque el cambio sea pequeño.

## Proceso

1. Reúne los puntos de validación de la habilidad responsable y de la tarea. Evidencia: la lista.
2. Ejecuta cada comando que produce evidencia (pruebas, verificadores, compilación) a través del registrador, indicando los archivos que cambió la tarea: `"$STRATA_PYTHON" "$STRATA_KIT/tools/verify_evidence.py" record --files <archivos o directorios de la tarea> -- <comando>`. El registrador muestra la salida, devuelve el código de salida del comando y añade una entrada (comando, código de salida, hora, final de la salida, hash del contenido de los archivos indicados) a `.strata/local/verify/<sesión>.yaml`; la sesión es el archivo activo por sesión más reciente salvo que se indique `--session`. Indica solo los archivos de esta tarea: otras sesiones pueden estar editando la misma copia de trabajo. Evidencia: salidas con códigos de salida y la ruta del archivo de evidencia.
3. Antes del informe, ejecuta `"$STRATA_PYTHON" "$STRATA_KIT/tools/verify_evidence.py" check`. La última entrada de cada comando aparece como superada o fallida, vigente u obsoleta (con los archivos que cambiaron). Vuelve a ejecutar un comando obsoleto; uno fallido es un punto no-go. Evidencia: la salida de check.
4. Comprueba que se alcanza. Cuando la tarea o la orden nombra un punto de entrada para el comportamiento (un socket o un manejador de API, un comando de CLI, una pantalla), una de las evidencias debe invocar el comportamiento a través de ese punto de entrada: una prueba de extremo a extremo o de integración, o el comando real contra una ejecución local. Las pruebas de la capa sola no muestran que se alcance: un manejador nunca cableado las pasa todas. Sin esa evidencia el punto no está verificado (DEC-2026-12-16-02). Evidencia: el comando que pasó por el punto de entrada y su salida.
5. Fallos que también ocurren en main. Una prueba fallida solo puede darse por «también falla en main, no relacionada» cuando, en ese momento, tiene una línea en la lista de fallos intermitentes del proyecto `.strata/flaky-tests.yaml` (prueba, primera vez vista, veces vista, síntoma, la orden que la arregla) o se ha escrito una tarea para arreglarla (una línea de orden o una orden nueva). Una prueba de la lista puede volver a ejecutarse una vez: si pasa, se sube su contador; dos fallos la convierten en un fallo real. Un fallo sin ninguna de las dos cosas es un punto no-go (DEC-2026-12-16-05). Evidencia: la línea de la lista o la tarea, y la salida de la nueva ejecución.
6. Rellena la tabla: punto, evidencia (la línea de check, o la ejecución externa si es CI), verificado o no verificado con motivo. Bajo la tabla, lista lo que se decidió sin instrucción o se hizo distinto de ella, cada cosa con la instrucción y el porqué, o "ninguno" (constitución 1.3.0).
7. Declara go o no-go. Es no-go si algún punto must no está verificado o su evidencia está obsoleta. Un traspaso que diga `tests_passed: true` indica el archivo de evidencia. Un comportamiento que el cambio añade o altera debe ejercitarlo una prueba confirmada; un comando puntual es una comprobación manual, no evidencia de finalización: marca el elemento como no verificado y declara no-go hasta que exista esa prueba.

Cuando la pregunta es el proyecto entero y no una tarea —¿strata funciona de verdad aquí?: comprobadores instalados y ejecutados, guía al día, decisiones confirmadas, decisiones solo sobre fuentes del núcleo, la última ejecución del librarian—, ejecuta `"$STRATA_PYTHON" "$STRATA_KIT/tools/doctor.py" <proyecto>` (solo lectura; `--json` da los mismos elementos). Sus elementos default y block cuentan como los elementos must de arriba; los de referencia se informan, no se califican (DEC-2026-10-31-22·28).

## Racionalizaciones

| Pensamiento | Refutación |
|---|---|
| «Ya ejecuté las pruebas antes.» | `check` dice si ese «antes» sigue siendo válido. Si está obsoleto, ejecútalas ahora. |
| «Registrar es un estorbo; basta con ejecutar el comando.» | El registro es lo que permite comprobar la afirmación más tarde: tú mismo tras una compactación, o la siguiente sesión. |
| «Es un cambio de una línea.» | Los cambios de una línea rompen compilaciones. La tabla son tres líneas. |
| «Aquí no puedo ejecutarlo.» | Entonces escribe «no verificado» y qué lo verificaría. No lo afirmes. |
| «Las pruebas unitarias pasan, así que la función va.» | Muestran que la capa funciona. Solo una llamada por el socket, la CLI o la pantalla muestra que alguien puede alcanzarla. |
| «También falla en main, así que no es nuestro.» | Entonces seguirá fallando en todas las ramas hasta que alguien se haga cargo. Escribe la línea de la lista o la tarea de arreglo donde lo dices. |

## Señales de alerta

- Un informe de finalización sin tabla.
- «Debería funcionar» en un mensaje de finalización.
- Pruebas descritas sin mostrar la salida.
- `tests_passed: true` sin archivo de evidencia, o una tabla que cita evidencia que `check` da por obsoleta.
- Una función dada por terminada cuya única evidencia son pruebas de su propia capa, cuando se usa a través de un punto de entrada.
- «También falla en main» sin línea en la lista de intermitentes y sin tarea de arreglo.

## Verificación

- La tabla está completa.
- `check` devuelve 0 para los comandos citados (vigentes y superados), o el punto cita una ejecución externa.
- Se declaró go o no-go.
- Cada comportamiento con punto de entrada tiene evidencia a través de ese punto de entrada, o no está verificado.
- Cada fallo dado por «también falla en main» nombra su línea en la lista de intermitentes o su tarea de arreglo.
