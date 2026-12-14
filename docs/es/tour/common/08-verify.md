---
title: "8. Verificación"
sidebar: { order: 8 }
status: ready   # draft | ready — solo se publican las páginas ready
translated_from: 214c6a448fe3
---

# 8. Verificación

## Qué harás en esta lección

En la lección 7 la comprobación pasó con `exit=0`. Eso no basta para decir enseguida "está terminado". En esta lección
verás cómo la skill `strata.verify` responde con evidencia a la pregunta "¿ya está?". Comprueba dos cosas.

- **¿Sigue siendo válida la evidencia?** Guarda el resultado de la comprobación como **archivo de evidencia** y compara
  si los archivos han cambiado desde entonces.
- **¿Tiene cada archivo modificado una especificación que lo posea?** Ejecuta la **puerta de cobertura** (una
  comprobación que empareja los archivos modificados con las especificaciones que los poseen). Aparece un archivo sin
  especificación propietaria, y se escribe una especificación para cubrirlo.

Al terminar la lección sabrás leer de qué evidencia se compone el informe de "terminado" de un agente.

## Pruébalo

```text
> ¿Ya está?
```

Antes de responder "terminado", el agente pasa a `strata.verify`. Primero vuelve a ejecutar la comprobación de la
lección 7 con el **grabador** (`verify_evidence.py record`). El grabador ejecuta el comando tal cual y guarda en
`.strata/local/verify/<sesión>.yaml` el código de salida, el final de la salida y los hashes de contenido de los
archivos tocados (huellas calculadas a partir del contenido de cada archivo). A continuación, `check` mira si esa
evidencia coincide con los archivos actuales.

```sh
$ cd ~/workspace/shop-docs
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/verify_evidence.py" record \
    --files docs/refund.md tests/check_refund_doc.py -- python3 tests/check_refund_doc.py
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/verify_evidence.py" check
```

Después mira si cada archivo modificado tiene una especificación que lo posea. La puerta lee el índice de búsqueda del
vault, así que primero se reconstruye el índice.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" build-index --project shop-docs
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" coverage-gate --project-dir .
```

## Qué deberías ver

### Evidencia

Esta es la salida de `record`. La primera línea indica dónde está el archivo de evidencia y el código de salida; debajo
va la salida de la comprobación tal cual.

```text
evidence: ~/workspace/shop-docs/.strata/local/verify/session-2026-12-07-refund-policy.yaml (exit 0)
ok   AC1 질문 제목 다섯 개 이상
…
5/5 통과
```

La salida de `check` es una sola línea.

```text
passed · fresh · 2026-12-07T13:46:53+00:00 · python3 tests/check_refund_doc.py
```

`passed · fresh` significa que la comprobación pasó y que esos archivos no han cambiado desde que se registró. Como
prueba, añade una línea al final de `docs/refund.md` y vuelve a ejecutar `check`: te dirá que la evidencia está
desactualizada (código de salida 1).

```text
passed · stale: docs/refund.md · 2026-12-07T13:46:53+00:00 · python3 tests/check_refund_doc.py
```

Detrás de `stale` aparece qué archivo cambió. Si borras la línea añadida, el hash de contenido vuelve a coincidir con el
registro y el estado vuelve a ser `fresh`. Si de verdad cambiaste el archivo, vuelve a ejecutar la comprobación con
`record`. Si la evidencia está desactualizada se juzga por el contenido, no por los commits: hacer commit no la
desactualiza; cambiar el contenido, sí.

### Puerta de cobertura: primera vez

Este es el final de la construcción del índice (en español: «verificación: 0 avisos / 0 errores»). Basta con que haya 0
errores.

```text
  검증: 경고 0 / 에러 0
```

```text
커버리지 게이트 — shop-docs (since 2026-12-07)
  명세 없는 변경 코드 1 · 후보 0 · 새 명세 필요 1
  새 명세 필요 — tests/check_refund_doc.py 1
  변경 파일 21 · 소유 명세 0 · 미소유 소스 1 · 유도 노드 0
  WARN[advisory]: 미소유 표면 1건 (소유 명세 없음): tests/check_refund_doc.py — 명세 생성 또는 covers 확장
```

Este es el primer resultado de la puerta. Fíjate en la línea `새 명세 필요` (se necesita una especificación nueva): entre
las fuentes que cambiaron hoy, `tests/check_refund_doc.py` no tiene ninguna especificación que lo posea. Aquí aflora el
"sin especificación propietaria" que anotaste en la lista de diferencias de la lección 5. `WARN[advisory]` es un grado
que solo avisa y no detiene el trabajo ([Comprobaciones y grados](../../concepts/grades-and-checks.md)).

### Escribir la especificación propietaria

Con la skill `strata.kb-update`, el agente escribe en el vault una **[especificación as-built](../../glossary.md)** (un
documento de conocimiento que describe la forma construida tal como está ahora). El campo `covers` de la cabecera es la
ruta que posee esta especificación. Tiene que incluir `tests/` para que la puerta encuentre el dueño del archivo de
arriba.

```yaml
---
title: "환불 안내 문서"
type: specification
project: shop-docs
status: active
nodes: ["refund"]
created: 2026-12-07
sources:
  - "planning/refund-2026-12/spec.md (바라는 명세)"
  - "[[DEC-2026-12-07-01]]"
  - "오더 2026.12.07-01 (tasks/2026.12.07/01-refund-faq/)"
covers:
  paths: ["docs/", "tests/"]
---
```

El archivo está en `projects/shop-docs/knowledge-base/domain/refund-guide.md`, y en el cuerpo se recoge en una tabla la
respuesta a cada pregunta y su fundamento (la decisión y las reglas del PRD). En el lado de la planificación también se
cambia el bloque `implementation` de `prd.md` y `spec.md` a `status: implemented`,
`spec: knowledge-base/domain/refund-guide.md`, para dejar escrito que la planificación se implementó con esta
especificación. Después se reconstruye el índice y se vuelve a ejecutar la puerta. Esta vez debe salir
`명세 없는 변경 코드 0` (0 cambios de código sin especificación).

```text
커버리지 게이트 — shop-docs (since 2026-12-07)
  명세 없는 변경 코드 0 · 후보 0
  변경 파일 21 · 소유 명세 1 · 미소유 소스 0 · 유도 노드 1
  소유: [[refund-guide]] refund — 갱신됨 (updated 2026-12-07)
  WARN[advisory]: nodes 누락: refund — 세션 frontmatter nodes 에 추가
```

El aviso que queda significa "anota el nodo de tema `refund` en el traspaso de esta sesión", y el traspaso lo rellena en
la lección 9. También puedes preguntar directamente quién es el dueño de cada archivo. Verás que los dos los posee la
especificación que acabas de escribir.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" coverage resolve docs/refund.md tests/check_refund_doc.py
docs/refund.md
  refund                               projects/shop-docs/knowledge-base/domain/refund-guide.md  [paths:docs/]  updated=2026-12-07
tests/check_refund_doc.py
  refund                               projects/shop-docs/knowledge-base/domain/refund-guide.md  [paths:tests/]  updated=2026-12-07
```

### La respuesta del agente

El agente muestra en una tabla, para cada punto comprobado, el comando y el resultado que lo respaldan, y termina la
respuesta con un veredicto sobre si se puede seguir (go). En español, la tabla dice: criterios de aceptación verificados
con la comprobación de evidencia, especificación propietaria verificada con la puerta, commits de los registros de
decisión verificados; lo que queda (revisar el paquete de planificación en un contexto nuevo) se deja en el traspaso como
en curso.

```text
| 항목 | 증거 | 상태 |
| AC1–AC5 | verify_evidence check: passed · fresh · python3 tests/check_refund_doc.py | 검증됨 |
| 바뀐 파일의 소유 명세 | coverage-gate: 명세 없는 변경 코드 0 | 검증됨 |
| 결정 레코드 커밋 | decision check-uncommitted: 미커밋 없음 | 검증됨 |
진행 가능(go). 남은 것: 기획 묶음의 새 컨텍스트 검사 — 핸드오프에 진행 중으로 남깁니다.
```

Comprobación: está hecho si `check` da `passed · fresh`, la puerta da "명세 없는 변경 코드 0" y la respuesta del agente
termina con la tabla de evidencia y el veredicto de si se puede seguir.

## Qué ha pasado

- **La evidencia se guarda cuando se ejecuta y se compara cuando se afirma.** "Antes pasó" se vuelve falso si los
  archivos cambiaron después. `check` detecta ese cambio intermedio mediante los hashes de contenido. El archivo de
  evidencia lo lee la misma sesión después de una [compactación](../../glossary.md) (cuando la aplicación resume una
  conversación larga) y también la sesión siguiente.
- **La evidencia tiene que ser una prueba con commit.** Un comando que se ejecuta una vez y se descarta es solo una
  comprobación manual. Por eso en la lección 7 el script de comprobación se convirtió en tarea y se añadió al
  repositorio. Un punto que solo tiene una comprobación puntual queda como "no verificado", y el veredicto es que no se
  puede seguir.
- **El código modificado debe tener un documento que lo posea.** Lo establece la tarjeta must (una regla que este
  proyecto cumple siempre) `rec.kb.covers-owner`. Solo si una especificación posee una ruta mediante `covers` puede la
  puerta avisar, cuando esa ruta cambie más adelante, de que "hay que actualizar esta especificación". Sin
  especificación propietaria, el código modificado se aleja de los documentos sin que nadie se entere.
- **Planificación, especificación y código quedan enlazados.** El `implementation.spec` del PRD apunta a la
  especificación, y el `covers` de la especificación apunta a los archivos. Así, partiendo de un archivo modificado,
  puedes recorrer la cadena hacia atrás hasta la planificación.
- Si lo que quieres saber no es sobre una tarea sino "¿funciona strata como debe en este proyecto?", usa
  `"$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/doctor.py" .`. Es una revisión de solo lectura que separa lo que bloquea, lo que necesita
  un motivo y lo que es solo informativo.

## Si te atascas

| Lo que ves | Qué hacer |
|---|---|
| `stale: <archivo>` | Ese archivo cambió después del registro. Vuelve a ejecutar la comprobación con `record` |
| `failed` o sin evidencia (exit 2) | Si algún punto falla, no se puede seguir. Corrígelo y vuelve a ejecutar con `record` |
| `covers.paths 파일 단위 금지: '…'` (no se permiten rutas de archivo) | En `covers.paths` se ponen carpetas, no archivos (`tests/`). Para que posea un solo archivo, pon la carpeta que lo contiene o usa `symbols` |
| En la construcción del índice, `W …: type 'planning' 에 '…' 필드 필수` (campo obligatorio para el type) o `E …: status '…' 는 허용 집합 밖` (status fuera del conjunto permitido) | Falta un campo obligatorio en la cabecera del documento de planificación, o el valor del estado es incorrecto. El estado de un documento de planificación es uno de `requested`, `planned`, `in-progress`, `on-hold`, `realized` o `archived` |
| `명세 없는 변경 코드 N` (cambios de código sin especificación) no llega a 0 | Escribe una especificación que posea esa ruta (`strata.kb-update`) o amplía el `covers` de una especificación existente |

## Siguiente lección

[9. Traspaso](09-handoff.md): con la verificación terminada, deja lo que hiciste hoy y lo que queda como un registro que
la sesión siguiente pueda leer, y cierra la sesión.
