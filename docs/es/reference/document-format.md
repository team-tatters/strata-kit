---
title: Formato de documentos
status: ready   # draft | ready — solo se publican las páginas ready
translated_from: 288878ad74a2
---

# Formato de documentos

## Resumen

Esta es la página que consulta quien escribe documentos directamente en el vault o quiere comprobar si el frontmatter de un documento escrito por un agente es correcto. Todo documento Markdown del vault lleva al principio un bloque YAML, el frontmatter. No es lo mismo que la [cabecera](../glossary.md) que aparece al empezar la sesión: es el bloque donde se anotan el tipo y el estado del documento. Todos los documentos necesitan tres campos, `title`·`type`·`created`, y el resto de campos obligatorios dependen de `type`. Esta página resume el frontmatter de los tres tipos más usados.

- Los **documentos de conocimiento** (especificación `specification`, concepto `concept`, etc.) describen cómo están las cosas ahora y se actualizan en el sitio. Las especificaciones y los conceptos indican con `covers` el código del que son fuente de verdad.
- Los **documentos de planificación** (`planning`) son el texto original de una planificación traída de fuera. El original no se edita; solo se actualizan la sección final `## 구현 검토` (revisión de implementación) y el bloque `implementation` del frontmatter.
- Las **notas de decisión** (`decision`) son la copia para personas que se genera a partir del registro de decisión. No se escriben a mano. La fuente de verdad de una decisión es el registro YAML que escribe `decision add`.

Los campos obligatorios los fija `_meta/taxonomy.yaml`, y el formato de los valores, la [fuente de verdad del formato de documentos](../../../core/docs/es/knowledge-base/document-format.md) del kit.

## Tabla

**Campos comunes a todos los documentos**

| Campo | Obligatorio | Significado |
|---|---|---|
| `title` | todos los documentos | título del documento |
| `type` | todos los documentos | tipo de documento. Determina los campos obligatorios y la estructura del cuerpo |
| `created` | todos los documentos | fecha de creación, `YYYY-MM-DD` |
| `id` | recomendado | id del documento que no cambia aunque se mueva o se renombre |
| `project` | documentos de proyecto | nombre del proyecto |
| `status` | según el tipo | estado del documento. El flujo por defecto es `draft → active → review-needed → superseded → archived` |
| `nodes` | especificaciones·conceptos·decisiones·sesiones, etc. | lista de ids de los [nodos](../glossary.md) de tema a los que pertenece el documento |
| `sources` | al modificar un documento de conocimiento | enlaces a las sesiones·tareas en que se basa |
| `updated` | opcional | última fecha de modificación. Si instalaste el hook `kb stamp`, la anota ese hook (el plugin no instala este hook) |
| `superseded_by` | con `status: superseded` | documento que reemplazó a este |
| `related` | opcional | enlaces de mención. La relación de propiedad se anota con `covers` |
| `tags` | opcional | se recomienda el formato `namespace/value` (`project/shop-api`, `domain/refund`) |

**Campos obligatorios adicionales según el tipo**

| `type` | Campos obligatorios adicionales |
|---|---|
| `specification` | `status`, `nodes` |
| `concept` | `nodes` |
| `planning` | `project`, `status`, `nodes`, `source`, `implementation` |
| `decision` | `project`, `status`, `nodes` |
| `session` | `project`, `machine`, `nodes` |

**Las cuatro claves de `covers`** — solo las usan las especificaciones y los conceptos.

| Clave | Qué contiene | Ejemplo |
|---|---|---|
| `paths` | rutas relativas a la raíz del repositorio. Coinciden como subcadena | `service/order-api/src/main/kotlin/com/example/order/refund/` |
| `symbols` | nombres de clases·funciones | `RefundCalculationService` |
| `endpoints` | método HTTP y prefijo de ruta | `POST /v1/orders/{id}/refunds` |
| `tables` | nombres de tablas | `refund_items` |

**El bloque `implementation` de los documentos de planificación**

| Clave | Significado |
|---|---|
| `status` | resultado de la revisión de implementación. Uno de `unreviewed`·`implemented`·`partial`·`diverged`·`not-implemented`·`superseded` |
| `reviewed` | última fecha de revisión. Se omite si es `unreviewed` |
| `spec` | enlace al documento de conocimiento (especificación de la forma construida) que refleja esta planificación. Solo si existe |

**Los campos del registro de decisión** — los campos bajo `decision:` del YAML que escribe `decision add`.

| Campo | Opción que lo rellena | Significado |
|---|---|---|
| `id`, `date` | automático | `DEC-<fecha>-<secuencia>` y la fecha de registro |
| `topic` | `--topic` | tema |
| `decision` | `--decision` | lo que se decidió |
| `reason` | `--reason` | motivo |
| `alternatives` | `--alternative` (repetible) | alternativas consideradas y no elegidas, y por qué perdieron |
| `background` | `--background` (repetible) | conceptos y materiales consultados |
| `affects` | `--affects` (repetible) | lo que toca esta decisión |
| `session`, `summary` | `--session`, `--summary` | la sesión en que se tomó la decisión y un resumen de una línea |
| `nodes` | `--nodes` | ids de los nodos de tema |
| `supersedes` | `--supersedes` | decisión anterior a la que reemplaza esta |
| `verification_tier` | `--tier` | grado de verificación: `solo`·`self_verified`·`cross_verified` |
| `status`, `withdrawn_reason` | `decision withdraw` | solo al retirarla: `withdrawn` y el motivo |

## Notas

**`covers` es propiedad, no mención.** Cada superficie de código tiene exactamente un documento dueño. Si se solapan, la validación avisa. No se anota archivo por archivo, sino en unidades estables frente a movimientos, como módulos, paquetes o prefijos de ruta. Las relaciones de simple mención van en `related`. Si esta distinción se difumina, un mismo archivo acaba teniendo varios documentos dueños y la comprobación que busca el documento dueño del código modificado se convierte en ruido. Se anotan rutas de código; el código no se copia al vault.

**Cuando cambias el código y no modificas el documento.** Escribe en el documento de la sesión o de la tarea `doc_change: none` junto con `doc_change_reason`. No se admite `none` sin motivo. Si no hay ninguno de los dos y tampoco se actualiza el documento dueño, al cerrar la sesión la comprobación lo registra como deuda de ese nodo.

**Los dos estados de un documento de planificación.** El `status` del frontmatter es el estado de la planificación en sí (`requested`·`planned`·`in-progress`·`realized`·`on-hold`·`archived`), e `implementation.status` es el resultado de compararla con el código. Son ejes distintos. Una planificación ya desplegada (`realized`) puede diferir del código, y eso es `diverged`. Si es `diverged` o `partial`, la tabla `## 구현 검토` debe tener filas con las diferencias. Las columnas de la tabla son `항목 | 기획 | 구현 | 차이 | 근거` (elemento, planificación, implementación, diferencia, fundamento). Cómo se juzgan las diferencias se explica en [Juzgar una divergencia entre planificación e implementación](../guides/judge-a-divergence.md).

**Las notas de decisión son generadas.** En la misma ejecución en que `decision add`·`supersede`·`withdraw` escriben el registro, se regeneran las notas en `projects/<proyecto>/decisions/` del vault. El frontmatter de la nota contiene `title`·`id`·`type: decision`·`project`·`status`·`created`·`aliases`·`source_record`. El `status: superseded` de una decisión reemplazada no se guarda en su registro: se deduce del `supersedes` de otro registro. Si editas una nota a mano, el cambio desaparece en la siguiente generación. Si una nota no coincide con el registro, regénérala con `decision regen-index`; si el contenido de la decisión está mal, reemplázala con una decisión nueva o retírala. El procedimiento para dejar una decisión está en [Registrar una decisión](../guides/record-a-decision.md).

**Reglas del cuerpo.** Los títulos del cuerpo empiezan en `##`, porque `#` se solaparía con el `title` del frontmatter. Los nombres de las secciones del cuerpo de cada tipo los fija `body_sections` de la taxonomía, y generadores como el esqueleto del traspaso también toman de ahí sus títulos.
