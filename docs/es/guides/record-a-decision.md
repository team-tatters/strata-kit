---
title: Registrar una decisión
status: ready   # draft | ready — solo se publican las páginas ready
translated_from: 073b36a8bf18
---

# Registrar una decisión

## Resumen

Esta página es para quien, trabajando con un agente, ha tomado una decisión del tipo «a partir de ahora lo hacemos así».
Al terminarla sabrás registrar la decisión, reemplazarla o retirarla más adelante si cambia, y comprobar que el registro
quedó bien.

Las decisiones que condicionan el código futuro (ubicación por capas, contratos, dónde viven los datos, políticas,
elección de herramientas) se registran con `kb decision add` en la misma sesión en que se toman. Cada decisión es un
archivo, y con ella quedan también las alternativas que se consideraron y no se eligieron, y el contexto consultado. Una
decisión registrada no se edita. Si la decisión cambia, una decisión nueva **reemplaza** a la antigua; si se abandona
sin otra que ocupe su lugar, se **retira**. La lista de decisiones y las notas de decisión del vault se regeneran
automáticamente a partir de los registros, así que no se editan a mano.

## Qué necesitas

- Un proyecto con la guía ya generada ([Llevar strata-kit a un proyecto](set-up-a-project.md)). Ejecuta los comandos
  desde la carpeta del proyecto o añade `--project-dir <project>`.
- La variable de entorno `STRATA_VAULT` debe apuntar al vault, porque la nota de decisión que leen las personas se crea
  allí al mismo tiempo.
- Una decisión que puedas decir en una frase, su motivo y las alternativas que consideraste.

Los comandos del kit de esta página se escriben `"$STRATA_PYTHON" "$STRATA_KIT/…"`. Una sesión de Claude Code con el plugin define ambos; fuera de una sesión, `sh <plugin>/hooks/run.sh where` los muestra ([Instalación](../getting-started/01-install.md)).

## Pasos

Cuando, trabajando con un agente, aparece un «vamos a hacerlo así» o un «a partir de ahora, así», la skill
`strata.decision` sigue los pasos de abajo. Registrarla tú mismo da el mismo resultado.

1. **Registra la decisión.** Indica cada alternativa con `--alternative 'alternativa: por qué perdió'`, y los conceptos o
   materiales que consultaste con `--background`. En una retrospectiva posterior, lo que no se eligió importa tanto como
   lo que sí.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" decision add --slug refund-partial --topic "cálculo de reembolsos" \
       --decision "Los reembolsos parciales se calculan por línea de pedido" \
       --reason "La pasarela de pago solo admite cancelaciones por línea" \
       --alternative "Repartir por proporción del importe: las diferencias de redondeo no cuadran con la liquidación" \
       --background "Documentación de cancelación parcial de la pasarela de pago" \
       --tier solo
   ```

   Si omites las alternativas, el comando avisa con «검토한 대안이 없음» (no se consideraron alternativas). Al
   ejecutarlo se crean o regeneran las cuatro cosas siguientes. La fuente de verdad es el registro de la primera fila;
   las otras tres son copias generadas a partir de él.

   | Qué | Dónde |
   |---|---|
   | Registro de decisión (fuente de verdad) | `.strata/decisions/DEC-<fecha>-<secuencia>-<slug>.yaml` |
   | Índice de decisiones (generado) | `.strata/decisions.yaml` |
   | Nota de decisión (generada, copia legible para personas) | `$STRATA_VAULT/projects/<p>/decisions/` |
   | Lista de notas (generada) | `$STRATA_VAULT/projects/<p>/decisions/_generated-index.md` |

   En la ubicación detached ([glosario](../glossary.md)), que no confirma nada en el repositorio de código, el registro
   y el índice se escriben en `projects/<p>/strata/` del vault en lugar del repositorio. Además, puedes indicar con
   `--affects` el código o el área afectados, y con `--nodes` los nodos de tema relacionados.

2. **Si la decisión cambia, reemplázala.** Registra la decisión nueva añadiendo `--supersedes <id de la decisión antigua>`. El archivo del registro antiguo no se toca; en la lista y en las notas la decisión antigua aparece como
   `superseded`. Comprueba con `decision list` que el reemplazo quedó bien enlazado: si junto a la decisión antigua hay
   una flecha que apunta a la nueva, está hecho.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" decision add --slug refund-partial-v2 --topic "cálculo de reembolsos" \
       --decision "Los reembolsos parciales se calculan por línea de pedido, y los gastos de envío van con la última línea" \
       --reason "Faltaba la regla de reembolso de los gastos de envío" \
       --supersedes <id de la decisión antigua>
   "$STRATA_PYTHON" "$STRATA_KIT/kb" decision list
   ```

   ```text
   DEC-…-01  cálculo de reembolsos  [superseded → DEC-…-02]
   DEC-…-02  cálculo de reembolsos
   ```

   **En la decisión que reemplaza, vuelve a escribir lo que siga siendo válido de la antigua.** Una decisión
   reemplazada deja de estar vigente, así que, en el ejemplo, si no hubieras repetido «se calculan por línea de pedido»
   en la decisión nueva, esa regla desaparecería de los registros vigentes. Para añadir a posteriori una relación de
   reemplazo entre dos decisiones ya registradas, usa
   `"$STRATA_PYTHON" "$STRATA_KIT/kb" decision supersede --id <decisión nueva> --target <decisión antigua>`.

3. **Si la abandonas sin nada que la sustituya, retírala.**

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" decision withdraw --id <id de la decisión> --reason "La regla de gastos de envío se aplaza al próximo trimestre"
   ```

   En la lista, la decisión aparece con `[withdrawn]`. Si retiras una decisión que había reemplazado a otra, la relación
   de reemplazo también se deshace y la decisión antigua vuelve a verse como vigente. Escribir «reemplazada» o «retirada»
   en el cuerpo de la decisión no cambia su estado, así que hazlo siempre con el comando.

4. **Fija el grado de verificación.** `--tier` indica quién comprobó la decisión.

   | Valor | Significado |
   |---|---|
   | `solo` | La comprobó quien tomó la decisión |
   | `self_verified` | La comprobó un reviewer independiente dentro de la misma herramienta |
   | `cross_verified` | La comprobó como reviewer otra herramienta o un modelo de otra familia |

   Las decisiones difíciles de revertir o que afectan a muchos sitios pasan por una revisión cruzada. Si pides «hazle una
   revisión cruzada», la skill `strata.review` prepara un paquete de revisión con solo la decisión, la evidencia y lo
   que quieres preguntar, lo envía a un reviewer en una sesión nueva que no conoce esta conversación y deja constancia de
   qué se hizo con la respuesta.

5. **Déjala en el registro de la sesión.** Anota el id de la decisión registrada en las decisiones del traspaso
   (`decisions_made`). En la ubicación embedded (el valor por defecto, que guarda los registros en `.strata/` del
   repositorio de código), el registro es un archivo del repositorio y hay que hacer commit de él para que otras máquinas puedan
   leer la fuente de verdad. Si quedan registros sin commit, el traspaso avisa.

## Comprueba que funcionó

- La decisión aparece en `"$STRATA_PYTHON" "$STRATA_KIT/kb" decision list`, y las marcas de reemplazo y retirada son las que
  esperabas.
- En `projects/<p>/decisions/` del vault está la nota de esa misma decisión.
- No hay rastro de ediciones a mano en el índice (`.strata/decisions.yaml`) ni en las notas. Si una copia no coincide
  con el registro, regénérala con `"$STRATA_PYTHON" "$STRATA_KIT/kb" decision regen-index`; si lo que está mal es el contenido de
  la decisión, cámbialo reemplazándola o retirándola.

## Qué leer después

- [Tarjetas y reglas base](../concepts/cards-and-constitution.md) — por qué «registrar de inmediato las decisiones de
  arquitectura» es una regla base
- [Dónde viven los registros](../concepts/where-records-live.md) — por qué el registro está en el repositorio y la nota
  en el vault
- [Traspaso y continuación](handoff-and-resume.md) — enlazar las decisiones registradas con el registro de la sesión y
  cerrarla
