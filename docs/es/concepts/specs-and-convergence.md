---
title: Especificaciones y convergencia
status: ready   # draft | ready — solo se publican las páginas ready
translated_from: 85df8e7be0b4
---

# Especificaciones y convergencia

> Para quien quiere saber qué significa en strata-kit que "el trabajo está terminado". Al terminar podrás explicar de qué se encargan la planificación, la especificación deseada y la especificación as-built, qué comprueba la puerta al cerrar una sesión y quién decide qué cuando la planificación y el código no coinciden.

## Resumen

strata-kit escribe "qué queremos construir" y "qué está construido ahora" en documentos distintos. Partiendo del documento de planificación se escribe la **especificación deseada** (requisitos, criterios de aceptación, lista de diferencias), y cuando el código está hecho, el resultado se anota en la **especificación as-built** (la especificación de la forma construida). La especificación as-built anota en el campo `covers` el código que describe y pasa a ser la propietaria de ese código.

Que el trabajo esté terminado significa que las dos especificaciones coinciden, y a eso se le llama **convergencia**. Al cerrar la sesión, la puerta de cobertura busca el código modificado sin documento propietario, y si la planificación y la implementación divergen, la persona elige uno de cuatro juicios. Si no se resuelve lo que bloquea la puerta, la sesión no se cierra como terminada; a ese estado se le llama no-go.

## Por qué hace falta

Si en una misma especificación se escriben a la vez los requisitos y el comportamiento actual, las funciones que aún no se han construido se leen como si ya existieran, y los cambios de comportamiento posteriores a la construcción no llegan a la especificación. Al cabo de unos meses nadie se fía de ella.

Al separar los dos documentos, el papel de cada uno queda claro. La especificación deseada habla del futuro y, cuando la implementación termina, ha cumplido su función; la especificación as-built habla del presente y se corrige en el sitio cada vez que cambia el código. Y como la especificación as-built es la propietaria del código, si el código cambia y la especificación no lo acompaña, la herramienta puede detectar esa diferencia.

## Cómo funciona

### La cadena de tres documentos

De la planificación a la implementación, tres documentos se enlazan como una cadena. La última columna de la tabla indica cuándo y cómo se corrige cada documento.

| Documento | Qué contiene | Dónde está | Cómo se corrige |
|---|---|---|---|
| Documento de planificación | El original de la planificación que llega de fuera (PRD, políticas, tickets) | `planning/` del vault | El original no se toca; solo se actualiza la sección final "revisión de implementación" |
| Especificación deseada | Objetivo, alcance, criterios de aceptación con evidencia, restricciones, lista de diferencias entre lo deseado y lo actual | El documento de planificación (la versión depurada del paquete de planificación) | Se corrige cuando cambian los requisitos |
| Especificación as-built | Lo que hace realmente el código ahora | `knowledge-base/` del vault, con tipo de documento `specification` | Se corrige en el sitio cada vez que cambia el código, citando como fuente la sesión en que se basa |

Los documentos se apuntan entre sí. El campo `sources` de la especificación as-built apunta al documento de planificación, y el `implementation.spec` del documento de planificación apunta a la especificación as-built.

### Ser propietaria del código con covers

La especificación as-built anota en `covers` las superficies de código de las que es la versión canónica. Hay cuatro claves.

```yaml
covers:
  paths: ["service/order-api/src/main/kotlin/com/example/order/refund/"]   # ruta relativa al repositorio, coincidencia parcial
  symbols: ["RefundCalculationService"]                                  # nombres de clases y funciones
  endpoints: ["POST /v1/orders/{id}/refunds"]                            # método y prefijo de ruta
  tables: ["refund_items"]                                               # nombres de tablas
```

Aquí, superficie es una unidad de código reconocible desde fuera (ruta, símbolo, endpoint, tabla). Cada superficie tiene exactamente un documento propietario. Un documento que solo la menciona la anota en `related`, no en `covers`. Si esta distinción se difumina, varios documentos acaban siendo propietarios del mismo archivo, la puerta se convierte en ruido y se ignora.

Una sesión que modifica código con propietario corrige ese documento o, si la forma no ha cambiado, anota en el registro de sesión `doc_change: none` con el motivo. Si no hay ninguna de las dos cosas, el cambio queda como deuda de documentación.

### Revisión de implementación

La revisión de implementación consiste en dejar anotado, del lado del documento de planificación, hasta qué punto la planificación se ha implementado en el código. La sesión que escribe o corrige una especificación rellena y cierra el bloque `implementation` de los documentos de planificación relacionados. En `status` se anota el resultado de la revisión con uno de estos valores.

| Valor | Significado |
|---|---|
| `unreviewed` | Aún no revisado |
| `implemented` | Implementado según la planificación |
| `partial` | Implementado solo en parte |
| `diverged` | La implementación difiere de la planificación |
| `not-implemented` | No implementado |
| `superseded` | Reemplazado por otra planificación |

Si es `partial` o `diverged`, la tabla "revisión de implementación" del documento de planificación debe tener una línea de diferencia por cada elemento. El `status` del documento de planificación (el estado de la planificación, como solicitada, en curso o desplegada) y `implementation.status` son ejes distintos. Una planificación ya desplegada también puede diferir del código, y eso es `diverged`.

### Los cuatro juicios de divergencia

Cuando la planificación y el código no coinciden, es la persona quien decide qué lado está mal. El agente solo reúne evidencia y deja una petición de juicio con `kb divergence add`. La persona elige uno de cuatro juicios, y cada juicio tiene fijado lo que toca hacer después.

| Juicio | Significado | Qué hacer después |
|---|---|---|
| Coherente | Los archivos cambiaron, pero el comportamiento que describe la planificación sigue igual | Nada |
| Documento desactualizado | El código es correcto | Ajustar la planificación o la especificación as-built al código |
| Falta en la planificación | A la planificación se le escapó algo | Pedir que lo complete al propietario del documento de planificación (o, si no hay, al usuario) |
| Defecto de implementación | El código está mal | Abrir una tarea de bug |

Al registrar el juicio, el `implementation.reviewed` del documento de planificación pasa a la fecha de ese día, y así deja de pedirse una nueva comprobación de esa misma planificación por código modificado antes de esa fecha. El procedimiento está en [Juzgar una divergencia entre planificación e implementación](../guides/judge-a-divergence.md).

### Comprobación de convergencia y no-go

Al cerrar la sesión, el traspaso ejecuta la puerta de cobertura (`kb coverage-gate`). La puerta relaciona el código modificado en esta sesión con su especificación propietaria y cuenta los cambios que no tienen ni propietario ni declaración `doc_change`. La línea de resultado ("명세 없는 변경 코드 N · 후보 M", es decir, código modificado sin especificación N · candidatos M) entra tal cual en el traspaso.

Si la familia de cobertura tiene grado default o block y hay líneas sin resolver (FAIL, BLOCK), se añade una línea no-go al principio del traspaso y la sesión no se cierra como terminada. Hay que escribir la especificación o dejar una anulación con motivo y fecha límite, y anotar en el traspaso cuál de las dos cosas se hizo. En los proyectos que no han fijado grado, la cobertura está en advisory y solo informa.

## Ejemplo

Veamos cómo se detecta el código sin documento propietario y cómo se resuelve al escribir la especificación. En un proyecto con la cobertura en grado default, si añades código nuevo de cálculo de reembolsos en la carpeta `refund` y ejecutas la puerta, sale esto (abreviado; por ahora los mensajes de la herramienta están en coreano). La línea `등급 FAIL` es la que convierte esta sesión en no-go.

```text
$ "$STRATA_PYTHON" "$STRATA_KIT/kb" coverage-gate --project-dir . --enforce
커버리지 게이트 — shop-api (since 2026-12-07)
  명세 없는 변경 코드 1 · 후보 0 · 새 명세 필요 1
  …
  새 명세 필요 — src/refund 1
  등급 FAIL   coverage new_spec:src/refund — 소유 명세 없는 변경 1개 — 명세를 쓰거나 사유·기한을 남긴다 (default: 사유·기한으로 덮어쓸 수 있음)
  …
```

En español: la línea `FAIL` dice que `src/refund` tiene un cambio sin especificación propietaria y que hay que escribir una especificación o dejar un motivo y una fecha límite.

Si en un vault que tiene el nodo temático `refund` escribes una especificación as-built "환불 계산" (cálculo de reembolsos) con `covers: {paths: ["src/refund/"]}`, reconstruyes el índice y vuelves a ejecutar el mismo comando, aparece un propietario y la línea de fallo desaparece.

```text
  명세 없는 변경 코드 0 · 후보 0
  변경 파일 3 · 소유 명세 1 · 미소유 소스 0 · 유도 노드 1
  소유: [[refund]] refund — 갱신됨 (updated 2026-12-07)
```

Los comandos del kit de esta página se escriben `"$STRATA_PYTHON" "$STRATA_KIT/…"`. Una sesión de Claude Code con el plugin define ambos; fuera de una sesión, `sh <plugin>/hooks/run.sh where` los muestra ([Instalación](../getting-started/01-install.md)).

## Malentendidos frecuentes

- **"Si escribes la especificación, el código se genera a partir de ella."** Hay herramientas que regeneran el código a partir de la especificación, pero strata-kit trabaja sobre un código ya existente corrigiendo en el sitio la especificación as-built. Por eso no da por supuesta la convergencia, sino que la comprueba con la puerta.
- **"En la especificación as-built también se apunta lo que queda por hacer."** Los requisitos futuros van en la especificación deseada. Si en la especificación as-built se escribe el futuro, se leen como existentes funciones que todavía no existen.
- **"Todos los documentos relacionados van en covers."** covers indica propiedad, y cada superficie tiene un solo propietario. Las menciones van en `related`.
- **"Las divergencias las puede juzgar y corregir el agente."** Qué lado está mal lo juzga la persona. Si elige el agente, la intención de la planificación puede acabar ajustándose en silencio al código.
- **"Una refactorización también obliga a corregir la especificación."** Si el comportamiento no ha cambiado, basta con `doc_change: none` y el motivo.

## Páginas relacionadas

Esta página desarrolla el cuarto principio de [La visión general](overview.md). Cómo se fija el grado de la puerta de cobertura está en [Comprobaciones y grados](grades-and-checks.md). Para probarlo tú mismo, pasa a las páginas de abajo.

- [Escribir la especificación de una funcionalidad](../guides/write-a-spec.md) — el procedimiento para escribir la especificación deseada a partir de la planificación
- [Juzgar una divergencia entre planificación e implementación](../guides/judge-a-divergence.md) — el procedimiento para elegir cuando recibes una petición de juicio
- [Formato de documentos](../reference/document-format.md) — el formato de los campos de metadatos de los documentos, como `covers` e `implementation`
