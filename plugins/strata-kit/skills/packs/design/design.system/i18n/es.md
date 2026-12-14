# design.system

## Resumen

Una herramienta en la que se trabaja durante horas se juzga por lo bien que encaja — con su propio sistema y con su plataforma —, no por lo nueva que parece. Esta skill sostiene ese encaje en cuatro capas. Los valores del producto (tres o cuatro sensaciones, cada una con aquello contra lo que tira) y sus movimientos (tokens, escalas y la regla para elegir un valor) son del producto y viven en el proyecto: `design/system.md` para las personas, `design/checks.yaml` para los scripts. Entre ambos están las preguntas de `data/principles.md` — principios de diseño, principios de sistema y lo que añade una herramienta de agentes — y las convenciones de plataforma de `data/platform.md`. El paquete lleva solo esos dos; nunca lleva los valores ni los tokens de un producto.

Mirar va antes que juzgar. La pantalla se renderiza en sus estados, un script decide lo que un script puede decidir, y quien lee compara las capturas con una referencia e informa solo de la diferencia que rompe un principio o un movimiento con nombre (`data/protocol.md`).

## Cuándo usarlo

Antes de construir o cambiar una pantalla de una aplicación de escritorio, una aplicación nativa o una herramienta de agentes; cuando un cambio, un pull request o una versión necesita que se revisen sus pantallas; cuando hay que escribir los valores, los movimientos o los estados del producto. No es para una página de aterrizaje o de marketing, ni para elegir un aspecto — una dirección nueva empieza en design.brief y en el gusto de la persona (design.taste). Leer y revisar es de solo lectura; escribir `system.md` o `checks.yaml` eleva la sesión a sesión única.

## Proceso

1. **Encontrar el sistema.** Abre `design/system.md` y `design/checks.yaml` del proyecto. Si faltan, dilo y ofrece un borrador: movimientos medidos del código tal como está, valores a la espera de la persona. Evidencia: las dos rutas, o lo que falta.
2. **Leer las capas.** Los valores y movimientos de `system.md`, luego `data/principles.md`, luego la sección de `data/platform.md` de cada plataforma en la que sale la pantalla. Evidencia: las plataformas nombradas.
3. **Al construir — nombrarlo antes del código.** Di qué pantalla y qué estados cambian, el trabajo para el que existe la pantalla y los movimientos que toma el cambio (tokens y pasos de la escala por su nombre, las reglas de revelar con intención y de estado). Un valor que la escala no tiene no se escribe a mano: usa el paso más cercano o propón un paso nuevo a la persona. Evidencia: esa lista, en la tarea o en la respuesta.
4. **Capturar.** Ejecuta el comando de captura de `checks.yaml` para los estados que toca el cambio (todos para una versión). Lo que ese camino no ve — la ventana nativa, la barra de menús — se mira en la aplicación en marcha o se pregunta a la persona. Evidencia: las rutas de las capturas.
5. **Ejecutar el script.** `"$STRATA_PYTHON" <esta skill>/scripts/lint_tokens.py <proyecto>/.strata/design/checks.yaml`. Sus líneas entran en el informe sin cambios. Evidencia: su última línea y el código de salida.
6. **Juzgar.** Cada captura frente a su referencia: primero la sensación, luego la pantalla y el estado, el principio que rompe, el movimiento que lo arregla, y el valor al final. La gravedad es blocking, misleading, inconsistent o polish (`data/protocol.md`). Un conflicto entre principios se presenta a la persona como excepción. Evidencia: la tabla del informe.
7. **Escribir de vuelta, con la persona.** Un valor, un paso nuevo de la escala, una excepción o un estado que merece captura entra en `system.md` o `checks.yaml` solo después de que la persona acepte la redacción. Evidencia: las líneas añadidas.
8. **Siguiente.** `"$STRATA_PYTHON" "$STRATA_KIT/kb" skills next design.system`: strata.order cuando los hallazgos se convierten en trabajo, design.brief cuando la pantalla necesita una dirección y no un arreglo, strata.review, o nada.

## Racionalizaciones

| Pensamiento | Réplica |
|---|---|
| "El diff es pequeño; ya veo cómo queda." | Un diff muestra valores, no jerarquía ni ruido. Renderiza el estado y mira. |
| "Quedaría mejor más atrevido." | La pregunta no es si es mejor, sino si encaja. Una dirección nueva es de la persona, en un brief. |
| "13px está bastante cerca de la escala." | Un valor fuera de la escala es como deriva un sistema. Toma el paso o propón uno nuevo. |
| "Los estados del agente se ven por el color." | El color solo falla en tema claro, en contraste aumentado y para muchos ojos. Icono, color y palabras juntos. |
| "No hay referencia, juzgaré la pantalla por sus méritos." | Entonces di que no hay referencia y juzga solo contra principios y movimientos con nombre. |
| "El producto no tiene valores escritos; usaré unos sensatos." | Los valores son de la persona. Redacta, márcalo como tuyo y pregunta. |

## Señales de alerta

- Un hallazgo sin captura ni línea de script detrás.
- Un informe que propone una paleta, una tipografía o un concepto de maquetación.
- Una revisión escrita desde el código cuando la aplicación podía renderizarse.
- Un color en bruto o un tamaño fuera de la escala en un cambio que decía seguir el sistema.
- Valores o excepciones en `system.md` que la persona nunca vio.

## Verificación

- El informe (o la nota previa a construir) nombra pantallas y estados, y cada fila tiene evidencia.
- Se ejecutó `scripts/lint_tokens.py`; se citan su línea de resumen y su código de salida.
- Lo que no se capturó está listado.
- Todo lo escrito en `system.md` o `checks.yaml` fue aceptado antes por la persona.
