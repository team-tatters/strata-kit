---
title: Traspaso y continuación
status: ready   # draft | ready — solo se publican las páginas ready
translated_from: d01c864bfe87
---

# Traspaso y continuación

## Resumen

Esta página es para quien quiere cerrar una sesión con un agente, o retomar al día siguiente una sesión ya cerrada. Al
terminar de leerla podrás dejar un traspaso con el que la siguiente sesión continúe sin más, y comprobar que la sesión
nueva ha vuelto a ese punto.

Al cerrar una sesión dejas un traspaso en el vault. El traspaso es un documento escrito para que una sesión siguiente que
no conoce esta conversación pueda continuar sin más: recoge lo que se hizo y su evidencia, el trabajo sin terminar y qué lo
bloquea, las decisiones registradas y lo que hay que tener en cuenta después. Para cada trabajo sin terminar escribe
siempre **el motivo del bloqueo** y **la condición que lo desbloquea**. Al empezar, la siguiente sesión lee en la cabecera
el último traspaso y la siguiente acción, y arranca desde ese punto. Cuando la conversación se alarga y la aplicación la
resume (la compactación), vuelve del mismo modo, porque justo antes un hook deja el estado del trabajo en un archivo.

## Qué necesitas

- Un proyecto con guía creada y `STRATA_VAULT`.
- La evidencia de lo hecho en esta sesión (salida de pruebas, archivos modificados) y los id de las decisiones registradas.

Los comandos del kit de esta página se escriben `"$STRATA_PYTHON" "$STRATA_KIT/…"`. Una sesión de Claude Code con el plugin define ambos; fuera de una sesión, `sh <plugin>/hooks/run.sh where` los muestra ([Instalación](../getting-started/01-install.md)).

## Pasos

1. **Pide el traspaso.** Si le dices al agente "traspaso" o "cierra la sesión", se encarga la skill `strata.handoff`.
   La skill crea primero el esqueleto del traspaso (un archivo vacío con solo los títulos de sección) y ejecuta a la vez
   las comprobaciones de fin de sesión. También puedes hacer lo mismo tú con el comando.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" handoff refund-partial "cálculo de reembolsos parciales"
   ```

   ```text
   clean — ~/workspace/shop-api/.strata/decisions 미커밋 레코드 없음
   커버리지 게이트 — shop-api (since 2026-12-07)
     명세 없는 변경 코드 0 · 후보 0
     …
   📝 핸드오프 생성: $STRATA_VAULT/projects/shop-api/sessions/session-2026-12-07-refund-partial.md
   핸드오프는 vault(Tier V)에 작성됩니다 — 프로젝트 repo 커밋 불필요.
   Builder가 내용을 채운 뒤 vault 동기화가 실행됩니다.
   링크 검사: 전체 위반 0건 (없음) · … · 새 위반 0건 · 고쳐짐 0건
   ✅ 핸드오프 준비 완료
   ```

   El primer argumento es un nombre en kebab-case y el segundo, el tema. La primera línea dice si hay registros de decisión
   sin commit (`clean` significa que no hay), y después, en la salida, hay que mirar tres cosas. La línea
   de la puerta de cobertura dice si hay código cambiado sin especificación; la línea de creación, dónde se escribió el
   esqueleto; y la línea de la comprobación de enlaces, si esta sesión ha roto algún enlace entre documentos. "Tier V"
   significa que es un registro del lado del vault, y por eso añade que no hace falta hacer commit en el repositorio de
   código ([glosario](../glossary.md)). El esqueleto se escribe en `sessions/` y `sessions/latest.md` apunta a ese
   archivo.

2. **Rellena las secciones.** El esqueleto tiene siete secciones, y cada una es un bloque YAML.

   | Sección | Qué se escribe |
   |---|---|
   | Completado | El trabajo terminado, los archivos creados y modificados, y si las pruebas pasan |
   | En curso | Para cada trabajo sin terminar, `blocker` (el motivo del bloqueo) y `unblocked_by` (la condición que lo desbloquea), y los siguientes pasos |
   | Decisiones | Solo los id de las decisiones registradas en esta sesión. El contenido tiene su versión canónica en el registro |
   | Razonamiento | Lo que se preguntó a la persona y su respuesta, los juicios que se revirtieron y por qué |
   | Hechos e hipótesis | Los hechos confirmados (y con qué se confirmaron), las suposiciones no confirmadas, y las hipótesis descartadas con el motivo |
   | Advertencias | Avisos que la siguiente sesión debe conocer. Si cambiaste código sin corregir la especificación, también el motivo |
   | next_session | El nombre del archivo de la siguiente sesión, o `none` con su motivo. No se cierra con este campo vacío |

   No se escriben pendientes que solo digan "en espera". Si no se sabe a qué se espera, el pendiente solo va pasando de
   una sesión a otra.

   ```yaml
   in_progress:
     - description: "Regla de reembolso de los gastos de envío"
       blocker: "No sabemos si la pasarela de pago permite la cancelación parcial de los gastos de envío"
       unblocked_by: "Cuando alice traiga la respuesta de la pasarela"
       next_steps: ["Registrar la decisión según la respuesta", "Añadir pruebas del cálculo de reembolsos"]
   ```

   Cuando terminas la sesión porque la conversación ha superado la línea de aviso de tokens o porque te has atascado dos
   veces con la misma hipótesis, rellena siempre la sección de hechos e hipótesis. Así la siguiente sesión no vuelve a
   agarrarse a una hipótesis ya descartada.

3. **Atiende las comprobaciones de fin de sesión.** Si la comprobación de cobertura informa de código cambiado sin
   especificación, corrige la especificación que se encarga de ese código, o escribe `doc_change: none` y
   `doc_change_reason` en el frontmatter del traspaso para dejar claro que "la forma no cambió, así que no se corrigió el
   documento". Si el grado de la comprobación es `default` o `block` y sale una línea de fallo, se añade "no-go" al
   principio del traspaso y la sesión no se cierra como completada. En ese caso, escribe la especificación o deja una
   anulación con motivo y fecha límite, y luego anota en el traspaso qué opción elegiste. Los grados y las anulaciones se
   tratan en [Ascender de grado](promote-a-grade.md).

4. **Publica.** La skill hace commit en el vault solo de las rutas que ha escrito esta sesión, e informa fielmente de si
   el push ha tenido éxito. Los registros de decisión de un proyecto embedded hay que commitearlos aparte, en el lado del
   repositorio.

5. **(Si hay un registro que comparten varias sesiones) cierra el ledger.** Cuando varias sesiones se reparten una orden,
   el avance se anota en el ledger de sesiones compartido (un archivo de avance al que varias sesiones van añadiendo por
   turnos). Al cerrarlo, indica siempre la siguiente sesión y comprueba con `validate` que no falta ningún campo.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" ledger close <archivo de ledger> --next <archivo de la siguiente sesión|none> --reason "<motivo>"
   "$STRATA_PYTHON" "$STRATA_KIT/kb" ledger validate <archivo de ledger>
   ```

### Cómo continúa la siguiente sesión

Al abrir una sesión nueva, primero aparece la cabecera. Hay dos líneas relacionadas con la continuación.

- `next action:` — la siguiente acción, leída del archivo activo de esta sesión (`.strata/local/active/`). Si no hay
  archivo activo, lo indica.
- `resume:` — la ubicación del último traspaso (`sessions/latest.md`). Si no hay ni traspaso ni archivo activo, indica
  que antes de preguntar se miren los archivos de notas del repositorio, `git log` y las ramas.

La skill de entrada (`using-strata`) muestra esta cabecera tal cual y envía el siguiente trabajo a la skill adecuada. Te
basta con decir "sigue".

### Cuando ocurre la compactación

Justo antes de que el harness (una aplicación de agentes como Claude Code) resuma una conversación que se ha alargado, el
hook previo a la compactación del plugin (`kb pre-compact`) guarda en `.strata/local/last-compaction.yaml` la ubicación del
archivo activo actual y el índice de decisiones. Este hook no impide la compactación. Cuando termina, la cabecera vuelve a
aparecer como una breve indicación de restauración ("restored after compaction" y la siguiente acción), y el agente
recupera el estado del trabajo desde ese archivo. Por eso el estado tiene que estar en archivos y no en la conversación.
Si la conversación se ha alargado tanto que la compactación se repite, es mejor hacer el traspaso en un límite de tarea y
abrir una sesión nueva.

## Comprueba que funcionó

- `$STRATA_VAULT/projects/<p>/sessions/latest.md` apunta a este traspaso.
- Todos los elementos en curso tienen `blocker` y `unblocked_by`, y `next_session` no está vacío.
  `"$STRATA_PYTHON" "$STRATA_KIT/kb" ledger validate <archivo de traspaso>` da `✅ valid 핸드오프`. Si hay un elemento en curso
  al que le faltan esos dos campos, da `❌ invalid 핸드오프` y señala ese elemento.
- En las decisiones están todos los id de las decisiones registradas en esta sesión.
- Al abrir una sesión nueva, la línea `resume:` de la cabecera apunta a este traspaso.

## Qué leer después

- [Primera sesión](../getting-started/03-first-session.md) — cómo leer la cabecera
- [Dónde viven los registros](../concepts/where-records-live.md) — por qué el archivo activo es local y el traspaso va al vault
- [Registrar una decisión](record-a-decision.md) — cómo crear los id que se anotan en las decisiones del traspaso
- [Ascender de grado](promote-a-grade.md) — cuando las comprobaciones de fin de sesión dan no-go
