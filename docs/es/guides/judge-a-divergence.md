---
title: Juzgar una divergencia entre planificación e implementación
status: ready   # draft | ready — solo se publican las páginas ready
translated_from: 1ad371225b15
---

# Juzgar una divergencia entre planificación e implementación

## Resumen

Esta página es para quien tiene que decidir en qué creer cuando un documento de planificación y el código dicen cosas
distintas. Al terminar de leerla podrás encolar solicitudes de juicio, juzgar cada una con uno de cuatro veredictos y abrir
el siguiente trabajo según el veredicto.

Cuando un documento de planificación y el código no coinciden, quién está equivocado lo decide una persona. El agente solo
reúne la evidencia y deja encolada la solicitud de juicio. Las solicitudes se reúnen en un único archivo por proyecto
(`$STRATA_VAULT/projects/<p>/_meta/divergence-inbox.yaml`), y la persona elige uno de cuatro veredictos. Al registrar el
veredicto, la fecha de revisión de esa planificación pasa a ser la de hoy, así que un cambio ya juzgado no vuelve a generar
otra solicitud de nueva comprobación.

## Qué necesitas

- La ruta dentro del vault del documento de planificación que diverge (`type: planning`). Por ejemplo:
  `projects/shop-api/planning/refund/partial-refund.md`.
- Evidencia que muestre la divergencia: ubicación en el código, resultados de pruebas, pantallas.
- La persona que juzga. Si falta algo en la planificación, el `owner` del frontmatter del documento de planificación; si no
  lo hay, tú.

Los comandos del kit de esta página se escriben `"$STRATA_PYTHON" "$STRATA_KIT/…"`. Una sesión de Claude Code con el plugin define ambos; fuera de una sesión, `sh <plugin>/hooks/run.sh where` los muestra ([Instalación](../getting-started/01-install.md)).

## Pasos

1. **Encola la solicitud.** Si encuentras una diferencia mientras escribes una especificación (la revisión de
   implementación de [Escribir la especificación de una funcionalidad](write-a-spec.md)), el agente deja la solicitud.
   También puedes dejarla tú.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" divergence add --project shop-api \
       --planning projects/shop-api/planning/refund/partial-refund.md \
       --diff "Los gastos de envío no se reembolsan" \
       --evidence "RefundCalculationService no trata los gastos de envío"
   ```

   ```text
   추가: DV-1
   ```

   El `DV-1` de la salida es el número de esta solicitud, y es el que usas al juzgar. Si existe una especificación que
   describe lo que hace ese código ahora (una especificación as-built, la "especificación de la forma construida" del
   [glosario](../glossary.md)), añade `--spec <ruta>`.

   Las solicitudes también surgen de la comprobación de cobertura al cerrar la sesión. Si cambia el código del que se
   encarga una planificación ya implementada, la comprobación emite una fila de "volver a comprobar", y si la ejecutas como
   `kb coverage-gate --divergence-inbox`, esa fila se encola como solicitud de juicio en el mismo archivo.

2. **Mira las solicitudes pendientes.**

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" divergence list --project shop-api
   ```

   ```text
   DV-1 [pending] projects/shop-api/planning/refund/partial-refund.md ↔ -: Los gastos de envío no se reembolsan
   대기 1 · 전체 1 — $STRATA_VAULT/projects/shop-api/_meta/divergence-inbox.yaml
   ```

   Cada línea es una solicitud. A la izquierda de `↔` está el documento de planificación y a la derecha, la especificación
   enlazada; `-` significa que no se ha adjuntado ninguna especificación. El número de pendientes de la última línea es el
   número de solicitudes aún sin juzgar. `--all` muestra también las solicitudes ya juzgadas, y
   `"$STRATA_PYTHON" "$STRATA_KIT/kb" divergence count --project shop-api` solo da el número de pendientes.

3. **Juzga.** Elige uno de los cuatro veredictos y anota quién juzgó.

   | Veredicto | Significado | Qué hacer después |
   |---|---|---|
   | `consistent` coherente | Los archivos cambiaron, pero el comportamiento que describe la planificación sigue igual | Nada. Solo cambia la fecha de revisión |
   | `doc_stale` documento desactualizado | El código tiene razón | Ajusta el documento de planificación o la especificación as-built al código (`strata.kb-update`, `strata.spec`) |
   | `plan_gap` falta en la planificación | La planificación no contempló este caso | Pide al responsable de la planificación que la complete y, cuando responda, corrige la planificación con `strata.spec` |
   | `impl_defect` defecto de implementación | El código está mal | Abre una tarea de corrección de errores que ajuste la implementación a la planificación (`strata.order`) |

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" divergence judge --project shop-api DV-1 \
       --as impl_defect --by alice --note "abrir tarea de corrección del reembolso de envío"
   ```

   ```text
   DV-1 판정: 구현 결함 (alice, 2026-12-07) — 다음: 구현을 기획에 맞추는 버그 태스크를 연다 — strata.order
   ```

   El "다음" (siguiente) del final de la salida coincide con la última columna de la tabla de arriba. El veredicto por sí
   solo no termina el trabajo, así que abre a continuación lo que indica ahí.

4. **Corrige el estado de implementación del documento de planificación.** El veredicto solo cambia
   `implementation.reviewed` del documento de planificación a la fecha de hoy. `implementation.status` (implementado,
   implementado en parte, distinto de la planificación, etc.) lo corrige el agente según el veredicto, en el paso de
   revisión de implementación de `strata.spec`. En el ejemplo de arriba, lo correcto es `diverged` hasta que se corrija el
   defecto de implementación.

### Cómo resuelve un veredicto la solicitud de nueva comprobación

Que un solo veredicto baste para que no se repita la misma pregunta se debe a la fecha de revisión.

- Para una planificación marcada como implementada (`implementation.status: implemented`), la comprobación de cobertura
  emite una fila "implementado pero el código cambió — volver a comprobar" si el código del que se encarga su
  especificación cambia dentro del periodo de comprobación (por defecto, desde el día en que empezó la sesión).
- Sin embargo, una planificación cuya fecha de revisión (`implementation.reviewed`) es igual o posterior al inicio de ese
  periodo se considera ya contrastada con esos cambios y se excluye. Como el veredicto mueve esa fecha a hoy, en la
  siguiente sesión solo se vuelve a preguntar por los cambios nuevos posteriores.
- Las filas de nueva comprobación siguen el grado `coverage` del proyecto. Si ese grado es `default` o `block`, una nueva
  comprobación sin juzgar impide cerrar la sesión.
- Los veredictos se quedan tal cual en el archivo de solicitudes. Aunque la comprobación añada nuevas solicitudes al mismo
  archivo, no borra los veredictos que ha escrito una persona.

## Comprueba que funcionó

- `kb divergence count --project <p>` da 0, o cada solicitud restante tiene asignada la persona que la juzgará.
- El `implementation.reviewed` del documento de planificación juzgado es el día del veredicto, y `implementation.status`
  concuerda con el veredicto.
- Si fue un defecto de implementación, hay una tarea de corrección; si faltaba algo en la planificación, una solicitud
  enviada al responsable; si el documento estaba desactualizado, el documento corregido.

## Qué leer después

- [Especificaciones y convergencia](../concepts/specs-and-convergence.md) — cómo llegan a coincidir la planificación, la
  especificación deseada y la especificación as-built
- [Escribir la especificación de una funcionalidad](write-a-spec.md) — el paso de revisión de implementación, donde se
  suelen encontrar las divergencias por primera vez
- [Ascender de grado](promote-a-grade.md) — decidir si las solicitudes sin juzgar deben impedir el cierre de sesión
