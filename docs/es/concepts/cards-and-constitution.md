---
title: Tarjetas y reglas base
status: ready   # draft | ready — solo se publican las páginas ready
translated_from: 15e0b3720cb8
---

# Tarjetas y reglas base

> Para quien quiere saber cómo están escritas las reglas que siguen los agentes y qué fuerza tienen. Al terminar entenderás por qué, cuando el asistente propone tarjetas, algunas se pueden desactivar y otras no, y por qué la guía generada solo incluye un resumen de una línea.

## Resumen

Las reglas de strata-kit no se escriben en prosa sino como **tarjetas de recomendación**. Cada tarjeta contiene una afirmación, una fuerza, las condiciones de aplicación y de exclusión, la evidencia, los contraejemplos y el método de verificación. Hay tres fuerzas: **must** no se negocia, **should** está activada por defecto pero se puede desactivar dejando constancia del motivo, y **may** es un consejo.

Ocho de las tarjetas must son las **reglas base** (constitution), que siguen todos los proyectos. El resto de tarjetas must son **adoptables**, que el proyecto elige, o **condicionales**, que se activan solas cuando se cumple su condición. La guía que se lee en cada sesión solo incluye un resumen de una línea por cada tarjeta must; el texto completo se lee en el archivo de la tarjeta cuando hace falta.

## Por qué hace falta

Si en un archivo de guía escribes "registra siempre las decisiones", el agente no puede saber qué fuerza tiene esa frase, cuándo hay excepciones ni por qué existe. Con prisa se la salta pensando "esta vez es una decisión pequeña", y tampoco la persona tiene base para juzgar si la regla sigue siendo válida.

La tarjeta llena ese hueco con campos fijos. Como la fuerza está escrita, se distinguen las reglas negociables de las que no lo son; como hay condiciones de aplicación y contraejemplos, se ve hasta dónde llegan las excepciones; y como hay evidencia y método de verificación, se puede comprobar si la regla se cumple de verdad. El asistente no propone tarjetas sin evidencia.

## Cómo funciona

### Cómo es una tarjeta

Las tarjetas están en `core/cards/`, un archivo por tarjeta, y ahora mismo hay 26. Los campos que leen las personas están escritos en seis idiomas. Estos son los campos de una tarjeta.

| Campo | Qué contiene |
|---|---|
| Afirmación | La regla en sí. Las tarjetas must tienen además un resumen de una línea que se incluye en la guía |
| Fuerza | must · should · may |
| Condiciones de aplicación y de exclusión | Las situaciones en que la regla encaja y en las que no |
| Evidencia | Al menos uno de estos: material de referencia, registro de decisión, medición. No se proponen tarjetas sin evidencia |
| Contraejemplos | Otros puntos de vista que chocan con la regla. Aquí se reúnen las objeciones que el usuario planteó en el asistente |
| Verificación | Con qué demuestra el proyecto que cumple la regla (un comando, una comprobación, un paso de revisión) |

### must · should · may

- **must**: el asistente no la desactiva. Si intentas desactivar una tarjeta must, el asistente registra la petición como un problema y guarda tu objeción como candidata a contraejemplo de esa tarjeta, para usarla más adelante como argumento para corregirla. Ahora hay 16 tarjetas must.
- **should**: está activada por defecto. Si no encaja con el proyecto, puedes desactivarla con `--waive tarjeta=motivo`, y el motivo queda anotado en la propuesta y en la cabecera de la sesión. Ahora hay 10 tarjetas should.
- **may**: es un consejo. Ahora mismo el núcleo no tiene ninguna tarjeta may.

### Las ocho reglas base

`core/constitution/constitution.yaml` define la lista y la versión de las reglas base. Se aplican a todos los proyectos y el asistente no las desactiva.

1. Antes de cambiar estado (archivos, commits, despliegues, borrados, llamadas externas) se muestran el objetivo, el impacto y la forma de revertirlo, y se pide confirmación. La lectura es la excepción.
2. Las decisiones de arquitectura se registran en la misma sesión con el comando de registro de decisión. El índice no se edita a mano.
3. Las dependencias solo siguen la dirección de capas declarada, y no se esquiva un bloqueo del verificador.
4. Los nombres siguen las reglas de nombres del perfil; cuando uno se aparta, se anota el motivo.
5. Una sesión que cambia estado guarda el progreso y el traspaso en archivos, no en la conversación.
6. Solo se despliega para comprobar algo que únicamente se reproduce en ese entorno. Antes del despliegue se informa del objetivo, de los hechos y las suposiciones, y de la forma de revertirlo.
7. Cada elemento pendiente de un traspaso indica qué lo bloquea y qué lo desbloquea.
8. Lo terminado solo se informa junto con evidencia (salida de pruebas, código de salida, ruta), y lo que no se pudo verificar se dice tal cual.

Cambiar las reglas base también es una decisión. Hace falta un registro de decisión que añada, reemplace o retire tarjetas y suba la versión, con el motivo, la aprobación del usuario y una nota de transición para los proyectos afectados.

### Adoptables y condicionales

De las 16 tarjetas must, las ocho que no son reglas base entran en un proyecto de dos maneras.

- **Adoptables**: el asistente pregunta si se adoptan y, si se adoptan, pasan a ser must en ese proyecto. Se proponen ya activadas si están en la lista de adopción por defecto del usuario o entre las tarjetas por defecto del perfil, o si se cumple un hecho concreto (por ejemplo, que se usa un vault). Si no se adoptan, se deja constancia del motivo. Ahora hay cinco: usar solo borrado lógico, que el código modificado tenga un documento propietario, guardar los registros de sesión en el vault, dejar en el repositorio de código solo lo que el equipo ejecuta, y crear árboles de trabajo solo con consentimiento.
- **Condicionales**: si se cumple la condición, se activan como must sin preguntar. La condición es un hecho del proyecto, como si usa un vault o un orquestador. Ahora hay tres: si se usa un vault, no editar a mano las vistas generadas y que los enlaces apunten al documento vigente; si se usa un orquestador, registrar también las decisiones que se tomen allí.

### Por qué la guía lleva solo una línea

Todas las sesiones leen `AGENTS.md` y `CLAUDE.md` antes de empezar a trabajar. Si se incluyera ahí el texto completo de cada tarjeta, la guía crecería. El agente pasaría por alto justo las reglas importantes y le quedaría menos contexto (la cantidad de conversación y archivos que el agente recuerda a la vez) para trabajar. Por eso una tarjeta should establece que el conjunto que se lee siempre debe quedar por debajo de 12 KB, y `verify` del asistente mide ese tamaño.

Para caber en ese presupuesto, la guía incluye solo un resumen de una línea de cada tarjeta must y solo el id de cada tarjeta should. El texto completo está en `$STRATA_KIT/core/cards/`, y las skills abren y leen la tarjeta que necesitan en el momento.

## Ejemplo

Las reglas que el agente lee de verdad en cada sesión son esta parte del `AGENTS.md` generado. Se ve que las tarjetas must aparecen con un resumen de una línea y las should solo con su id (abreviado).

```text
## Must cards (never waived; full text in `$STRATA_KIT/core/cards/`)

- **rec.process.confirm-before-state-change** — Antes de cualquier cambio de estado (archivos, commits, despliegues, borrados, llamadas externas) muestra propósito, impacto y reversión y obtén confirmación; las lecturas quedan exentas.
- **rec.handoff.pending-has-blocker** — Cada elemento pendiente del traspaso lleva blocker y unblocked_by.
…

## Should cards (on by default; full text in `$STRATA_KIT/core/cards/`)

`rec.context.entry-view-budget` · `rec.decision.extract-constraint` · `rec.kb.document-roles` · …
```

Si quieres ver el texto completo que hay detrás de un resumen, abre el archivo de la tarjeta. La tarjeta `rec.handoff.pending-has-blocker` contiene lo siguiente (se omiten el campo de verificación y las versiones en otros idiomas).

| Campo | Contenido |
|---|---|
| Afirmación | Cada elemento pendiente de un traspaso lleva el motivo del bloqueo y la condición que lo desbloquea. Está prohibido escribir solo "en espera". Si la siguiente sesión no sabe qué está esperando, el pendiente solo se va arrastrando |
| Fuerza | must (regla base) |
| Condición de aplicación | Todos los traspasos y todos los cierres de registro de sesión |
| Evidencia | Material externo según el cual un plan se escribe para un lector sin contexto, y el registro de decisión que estableció esta regla |

## Malentendidos frecuentes

- **"Una tarjeta must también se puede desactivar si escribes el motivo."** Solo se pueden desactivar las tarjetas should. La petición de desactivar una tarjeta must no se acepta; únicamente la objeción queda como candidata a contraejemplo.
- **"Las reglas base son todas las tarjetas que hay: ocho."** Las reglas base son las ocho que se aplican a todos los proyectos, y según el proyecto se suman tarjetas must adoptables y condicionales. Por eso el número de tarjetas must varía de un proyecto a otro.
- **"Como la guía solo tiene resúmenes, el agente no conoce el texto completo de las tarjetas."** El resumen es la parte que siempre se ve al empezar la sesión, y las skills leen el texto completo de la tarjeta que necesitan en el momento. Se eligió que el resumen fuera corto a cambio de que se vea completo, sin que falte ninguna.
- **"Si pongo el grado de comprobación en advisory, no hace falta cumplir esa tarjeta."** El grado solo determina si la herramienta de comprobación detiene el trabajo. Lo que la tarjeta le exige al agente es lo mismo sea cual sea el grado ([Comprobaciones y grados](grades-and-checks.md)).

## Páginas relacionadas

Esta página desarrolla el segundo principio de [La visión general](overview.md). Cómo se traduce una tarjeta en comprobaciones reales se explica en la página siguiente.

- [Comprobaciones y grados](grades-and-checks.md) — con cuánta fuerza bloquean las herramientas lo que pide una tarjeta
- [Llevar strata-kit a un proyecto](../guides/set-up-a-project.md) — el procedimiento para elegir y desactivar tarjetas con el asistente
- [Lista de tarjetas](../reference/cards.md) — todas las tarjetas que existen ahora
- Original de las reglas base: [constitution.yaml](../../../core/constitution/constitution.yaml)
