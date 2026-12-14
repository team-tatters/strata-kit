---
title: Personalización y gestión de la configuración
status: ready   # draft | ready — solo se publican las páginas ready
translated_from: 4f9e49263dc6
---

# Personalización y gestión de la configuración

> Para quien quiere adaptar las reglas del kit a su proyecto, a su equipo y a sus propios hábitos. Al terminar sabrás qué puedes cambiar y dónde, por qué lo que cambias se mantiene igual para la siguiente sesión y para la siguiente persona, y podrás distinguir lo que se puede hacer sin tocar el kit de lo que hay que añadir al kit.

## Resumen

strata-kit no es una herramienta que obligue a usar unas reglas fijas tal cual. Los perfiles, las tarjetas, el mapa de capas, los grados de comprobación y las skills son **configuración** escrita en archivos, y cada persona puede elegir, desactivar o añadir esa configuración según su situación. Lo que se cambia queda en un archivo junto con su motivo, así que tanto el agente de la siguiente sesión como quien se una más tarde parten de la misma configuración. En esta página a eso lo llamamos **gestión de la configuración**. Que se pueda personalizar y que esa personalización perdure es el centro de esta metodología.

Hay tres sitios donde se pueden hacer cambios. La mayoría se resuelve en el **proyecto**: se elige el perfil, se desactivan tarjetas should con su motivo, se reclasifica la estructura de carpetas existente con el mapa de capas, se fijan los grados de comprobación y se extraen de las decisiones las restricciones propias del proyecto. Los hábitos propios que abarcan varios proyectos se dejan como skills propias en la **capa de usuario**. Lo que tiene sentido para todo el mundo, como un perfil para un lenguaje nuevo o una tarjeta nueva, se añade al **kit**.

## Por qué hace falta

Las instrucciones para agentes suelen empezar como un único archivo de prompt. Al principio es cómodo, pero a medida que el proyecto crece se descuadran tres cosas. No queda constancia de quién puso una regla ni por qué, así que no se puede juzgar si se puede quitar; la misma regla se copia en cada proyecto con frases ligeramente distintas; y cuando una regla cambia, las instrucciones ya generadas no lo reflejan. El resultado es un ciclo que se repite: al corregir una regla se rompe otra cosa, y al arreglar lo roto se deshace una decisión anterior.

strata-kit trata las reglas no como frases, sino como datos. Una tarjeta tiene fuerza, condiciones de aplicación y contraejemplos; un perfil tiene la lista de tarjetas que activa por defecto; y el proyecto escribe en su manifiesto cuáles de ellas acepta y cuáles desactiva, con su motivo. El asistente vuelve a generar el archivo de instrucciones a partir de estos datos. Por eso, cuando una regla cambia, basta con volver a generar las instrucciones, y lo que eligió el proyecto se mantiene. Como los cambios fluyen en una sola dirección, es menos frecuente que un cambio deshaga otro.

Esta estructura también busca llevar a la misma forma sea cual sea la experiencia de cada persona. Quien desarrolla en Kotlin y quien desarrolla en SwiftUI usan palabras distintas, pero los dos trabajan dentro del mismo marco: "las capas se definen por roles, la dirección la bloquean las herramientas y las excepciones se dejan con su motivo". Aunque cambien el lenguaje y el equipo, la complejidad se acumula en los mismos sitios, así que el criterio aprendido en un proyecto sirve tal cual en otro.

## Cómo funciona

### Lo que se cambia en el proyecto

Lo que se cambia en un proyecto queda en el Tier P de ese proyecto ([Dónde viven los registros](where-records-live.md)) y se revisa junto con el código.

| Qué | Cómo | Dónde queda |
|---|---|---|
| Perfil | elegirlo entre lo que propone el asistente tras leer el repositorio, o indicarlo con `--profile` | `kit_profile` en `profile.yaml` |
| Desactivar una tarjeta should | `--waive <tarjeta>=<motivo>` | en el manifiesto, con el motivo. La cabecera de la sesión muestra las tarjetas desactivadas y su motivo |
| Tarjetas must de adopción | `--adopt <tarjeta>` o `--decline <tarjeta>=<motivo>` | manifiesto |
| Grados de comprobación | `--enforce <familia>=<advisory\|default\|block>` | `enforcement` en el manifiesto |
| Reclasificar carpetas existentes por capas | se escribe la correspondencia entre rutas y capas. Los archivos no se mueven | `layer-map.yaml` |
| Infracciones que ya existían | se congelan con una línea base y solo se bloquean las nuevas | archivo de línea base |
| Reglas propias del proyecto | se extraen de los registros de decisión las restricciones ejecutables | `constraint-registry.yaml`. Las instrucciones incluyen un resumen |

Pedir un motivo al desactivar una tarjeta no es para poner trabas. Con el motivo se puede juzgar más adelante si "se puede volver a activar esta tarjeta". Las tarjetas must no se pueden desactivar. Para cambiar una must hace falta una decisión que modifique la propia tarjeta ([Tarjetas y reglas base](cards-and-constitution.md)).

### Lo que se cambia en la capa de usuario

Los hábitos propios que abarcan varios proyectos van en `~/.strata/skills`. En `local/` van las skills que crea la persona, y en `packs/` los paquetes opcionales que ofrece el kit (ideación, diseño). La capa de usuario **solo añade** skills. Si una tiene el mismo nombre que una skill del núcleo, se rechaza; solo cuando se quiere cambiar una skill del núcleo se indica explícitamente con `overrides: <skill>`. Entonces la cabecera de la sesión muestra siempre esa sustitución, así que nadie trabaja con otra regla sin darse cuenta.

### Lo que se añade al kit

Los perfiles para un lenguaje o un stack nuevos, y las tarjetas nuevas que tienen sentido para todos los proyectos, se añaden al kit. Un perfil es una carpeta, `profiles/<familia>.<nombre>/`, y en `profile.yaml` se escriben las reglas de detección que reconocen el repositorio, la descripción de las capas, las herramientas de comprobación y las tarjetas que activa por defecto. La expresión propia de cada lenguaje va en la documentación del perfil, y las plantillas de verificador en `enforcement/`. Un perfil nuevo empieza como `draft` y pasa a `active` cuando se han ejecutado sus verificadores en un proyecto real y queda registro. Por ahora la capa de usuario no tiene sitio para perfiles, así que un perfil propio se añade haciendo un fork del kit o contribuyendo.

### Cómo se mantiene lo que cambias

Todo lo que se cambia son archivos, y las instrucciones se generan a partir de esos archivos. Por eso se garantizan tres cosas.

- **La siguiente sesión parte de la misma configuración.** La cabecera de la sesión muestra cada vez el perfil, las tarjetas must que se aplican y las tarjetas desactivadas con su motivo.
- **Aunque actualices el kit, las elecciones del proyecto se mantienen.** Cuando cambia el núcleo, el asistente vuelve a generar las instrucciones, pero lo que el proyecto eligió y desactivó está en el manifiesto, así que se sigue aplicando igual.
- **Se puede rastrear por qué se decidió así.** Las desactivaciones tienen motivo, las restricciones tienen la decisión de la que salen, y las decisiones tienen alternativas y fundamentos.

## Ejemplo

Este es un caso real de adaptación de una aplicación SwiftUI al kit, con los nombres cambiados.

Antes de adoptar el kit, la aplicación ya usaba carpetas como `Data/`, `Health/` y `Shared/`. En lugar de mover las carpetas según las capas del kit, se reclasificaron por roles en el mapa de capas, del tipo "los archivos de esta ruta son propietarios de State, así que son DataState; esta ruta son fragmentos de pantalla, así que es Feature Block". No se movió ni un solo archivo.

Al ejecutar el verificador por primera vez, las infracciones de capas que ya existían se congelaron en un archivo de línea base, y se dejó que solo se bloquearan las nuevas. La regla propia de la aplicación de no usar en las vistas valores de color que no pasen por los tokens de diseño se registró como decisión y luego se trasladó a las reglas de estilo del mapa de capas y a las restricciones del proyecto, para que la bloqueara el verificador. El criterio de "unificar el modelo de observación en una sola forma, e introducir la forma nueva solo junto con la decisión de subir el sistema operativo de destino del despliegue" también se dejó como restricción, para que el agente de la siguiente sesión no volviera a hacer la misma pregunta.

Todo lo que se cambió así está en el `.strata/` del repositorio de esa aplicación, y entró pasando por la revisión de código. El perfil SwiftUI del kit no cambió en nada.

## Malentendidos frecuentes

**"Si personalizo, tendré que volver a ajustarlo cada vez que actualice el kit."** Las elecciones del proyecto no están en el kit, sino en el manifiesto del proyecto. Al actualizar el kit solo se vuelven a generar las instrucciones, y las elecciones se siguen aplicando igual.

**"Desactivar una tarjeta should es saltarse las reglas."** should es una fuerza hecha precisamente para que se pueda desactivar si hay un motivo. Desactivarla dejando el motivo es usarla tal como dicen las reglas.

**"Para seguir la estructura de capas hay que rehacer las carpetas."** Las capas se definen por roles. Si reclasificas las rutas existentes con el mapa de capas, pasas las mismas comprobaciones sin mover archivos.

**"Para crear un perfil propio hay que ponerse de acuerdo con otras personas."** Puedes añadir un perfil a tu fork del kit y usarlo tú solo. Si tiene sentido también para otros, contribúyelo entonces.

## Páginas relacionadas

- [Tarjetas y reglas base](cards-and-constitution.md) — la diferencia entre must y should, y cómo cambiar una tarjeta
- [Capas y nombres](layers-and-naming.md) — por qué las capas se definen por roles
- [Comprobaciones y grados](grades-and-checks.md) — advisory, default, block
- [Dónde viven los registros](where-records-live.md) — dónde queda lo que cambias
- [Llevar strata-kit a un proyecto](../guides/set-up-a-project.md) — el procedimiento para elegir perfil y tarjetas con el asistente
