---
title: "3. Comprobación con ArchUnit"
sidebar: { order: 3 }
status: ready   # draft | ready — solo se publican las páginas ready
translated_from: 1fbb0ca89e45
---

# 3. Comprobación con ArchUnit

## Qué harás en esta lección

La dirección de capas que fijaste en la lección 2 es, por ahora, solo una petición: incumplirla no detiene nada. En esta
lección atas esa dirección a unas **pruebas**. ArchUnit es una biblioteca que comprueba las dependencias entre clases
como pruebas de JUnit. En cuanto copias la plantilla de ArchUnit del perfil (`StrataLayerRulesTest`), `./gradlew test`
comprueba la dirección de las capas, el aislamiento entre dominios e incluso el atajo de buscar beans por nombre para
esquivar las comprobaciones. Al terminar sabrás qué detecta las infracciones de capas en este stack (y qué no), y podrás
fijar el **grado** de la comprobación (con cuánta fuerza una infracción detiene el trabajo).

Vas a crear a propósito una infracción en la que el controlador llama directamente a L2, y fijarás el grado del mismo
modo que en el curso web.

> **Las pruebas de esta lección no se pudieron ejecutar en el entorno donde se escribió este tour.** Ese entorno tenía
> JDK pero no Gradle, y Gradle no se descargó aparte. Por eso no se incluye la salida de `./gradlew test`. Todas las
> salidas que aparecen abajo proceden de comandos del kit que sí se ejecutaron (copia de archivos, el hook de edición,
> doctor, el asistente). Los pasos de prueba se describen solo como «qué comprobar cuando lo ejecutes».

## Pruébalo

### Instalar las plantillas

Copia las dos plantillas en las fuentes de prueba y, al copiarlas, sustituye el marcador `{{BASE_PACKAGE}}` por el
paquete raíz de este proyecto. El `grep` final cuenta si quedó algún marcador sin sustituir.

```sh
$ E="$STRATA_KIT/profiles/backend.kotlin-spring-cqrs/enforcement"
$ D=src/test/kotlin/com/example/shop/architecture
$ mkdir -p $D
$ for f in StrataRules StrataLayerRulesTest; do
    sed 's/{{BASE_PACKAGE}}/com.example.shop/g' "$E/$f.kt.template" > "$D/$f.kt"; done
$ grep -c "{{" $D/*.kt
```

```text
src/test/kotlin/com/example/shop/architecture/StrataRules.kt:0
src/test/kotlin/com/example/shop/architecture/StrataLayerRulesTest.kt:0
```

Lo que quieres es un 0 en los dos archivos, es decir, que no quede ningún marcador. Si queda alguno, las pruebas no
encuentran ninguna clase. A continuación añade las dependencias de prueba a `build.gradle.kts` (es exactamente el
`build.gradle.kts.snippet` del perfil; JUnit 5 viene incluido en el starter-test de Spring Boot).

```kotlin
dependencies {
    testImplementation("com.tngtech.archunit:archunit:1.4.1")
    testImplementation("org.yaml:snakeyaml:2.2")
}
```

### Qué comprobar cuando lo ejecutes

```sh
$ ./gradlew test --tests '*StrataLayerRulesTest'
```

Este comando no se pudo ejecutar en este entorno. Cuando lo ejecutes en el tuyo, lo que debes ver es que pasan las tres
pruebas siguientes. El código de la lección 2 se escribió ajustado a la forma en que mira la primera prueba (permitir
las llamadas y los accesos a campos entre capas según la tabla `can_reference`): L3 maneja solo los DTO de L2 en lugar de
entidades, y abre las transacciones con el puerto de L1. Aun así, en este entorno no se pudo confirmar con las pruebas.

| Prueba | Qué comprueba |
|---|---|
| `layer dependency direction - no can_reference violations` | Que cada capa use solo las capas indicadas en su `can_reference` |
| `domain slice isolation - no cross-domain references in cross_reference false layers` | Que en L2, LM2 y L3 no haya referencias entre dominios, como que `data.order` llame a `data.refund` |
| `no bean lookup by string name - blocks bypassing static layer checks` | Que no haya forma de esquivar las comprobaciones estáticas buscando beans sin referencia de tipo, como `BeanFactory.getBean("…")` |

### Crear una infracción

Añade un import para que el controlador use directamente el servicio de consulta (L2). Como viste en la lección 2, el
controlador tiene que pasar por el caso de uso (L3).

```kotlin
// controller/OrderController.kt
import com.example.shop.data.order.OrderQueryService   // Route → L2: 금지
```

(En español, el comentario dice «Route → L2: prohibido».) Route solo puede usar L3 y L1, así que la primera prueba
debería detectar esta dependencia y fallar (no se confirmó en este entorno). El **hook de edición**, que se ejecuta justo después de que el agente modifique un
archivo, también ve la misma infracción. `check-layer` es el comando para ejecutar ese hook a mano.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" check-layer src/main/kotlin/com/example/shop/controller/OrderController.kt; echo "exit $?"
```

```text
❌ Strata 레이어 위반 — 쓴 뒤 감지 — src/main/kotlin/com/example/shop/controller/OrderController.kt
   현재 레이어: Route_Controller
   참조 가능: ['L3_Composite', 'L1_Component']

   ⚠ [dependency_direction] Route_Controller에서 L2_DataLayer 참조 불가. 허용: ['L3_Composite', 'L1_Component'] — src/main/kotlin/com/example/shop/data/order/OrderQueryService.kt
     import: com.example.shop.data.order.OrderQueryService

exit 2
```

La salida está en coreano. En español dice «infracción de capas de Strata — detectada tras escribir», la capa actual
(`Route_Controller`), las capas a las que puede referirse, y que `Route_Controller` no puede referirse a `L2_DataLayer`.

El hook de edición asigna a una capa, con el mapa de capas, el paquete de la línea de import, y te lo indica junto con la
lista de capas que puede usar la capa actual. En Claude Code este mensaje vuelve directamente al agente, que lo corrige
por su cuenta. Pero el hook solo mira las líneas de import. No ve las referencias dentro del mismo paquete ni las
dependencias que llegan sin import (por ejemplo, un tipo escrito con su nombre completo, paquete incluido, sin import), así que en este
stack el juicio canónico es la prueba de ArchUnit que se ejecuta en CI. Una vez visto esto, borra el import.

### Comprobar la instalación

`doctor` es una herramienta que reúne en una sola vista varias comprobaciones de si strata está funcionando de verdad en
este proyecto. Aquí lo ejecutas para ver, entre ellas, si el verificador está instalado y si hay en el vault un registro
de haberlo ejecutado.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/doctor.py" .
```

```text
## 참고 (4)
…
- [enforcement] 검사기 설치됨
    근거: 프로필 backend.kotlin-spring-cqrs 템플릿 2개 중 2개를 Tier P enforcement/ 또는 저장소에서 찾음 (택일 묶음은 하나로 셈)
    고칠 방법: strata-kit/profiles/backend.kotlin-spring-cqrs/enforcement/README.md 대로 설치, 또는 프로젝트의 검사기를 kb enforce run 으로 감싼다
- [enforcement] 검사기 실행 증거 없음 — 직접 돌린 실행(run.sh 등)은 기록되지 않습니다
    근거: projects/shop-api/measurements/violations.yaml 없음
    고칠 방법: python3 -m kb enforce run --family <묶음> -- <검사기 명령> 으로 감싼다 (…)
…
```

La salida está en coreano. En español, el primer elemento dice «verificador instalado» (se encontraron 2 de las 2
plantillas del perfil; un grupo de elección única cuenta como una); el segundo dice «no hay evidencia de que el
verificador se haya ejecutado — las ejecuciones lanzadas directamente (run.sh, etc.) no se registran» (no existe
`violations.yaml`), y propone envolver el verificador con `kb enforce run`.

- Si dice que encontró 2 de las 2 plantillas, la instalación está hecha. `StrataLayerRulesTest`, para proyectos nuevos, y
  `StrataLayerMapTest`, para proyectos existentes, forman un grupo del que solo se usa una, así que cuentan como una.
  doctor mira la instalación en los archivos commiteados, así que ejecútalo después de commitear las plantillas copiadas.
- La línea de que no hay evidencia de ejecución desaparece cuando ejecutes la comprobación envuelta, en la sección
  siguiente.

### Fijar el grado

Es el mismo método que en [3. Verificador de capas](../web/03-layer-check.md) del curso web. Si no fijas un grado, la
comprobación se trata como `block` (una infracción detiene el trabajo). Si hay demasiadas infracciones existentes para
corregirlas enseguida, empieza con `advisory` (solo registra). El grado también forma parte de la guía, así que se
escribe en la propuesta del asistente y pasa por aprobación.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" recommend . \
    --profile backend.kotlin-spring-cqrs --uses-vault yes --domain personal --harness claude --locale ko \
    --enforce layers=advisory --apply
```

```text
…
  ? enforcement: layers advisory — undeclared families are block (coverage, stages: advisory); --enforce family=advisory|default|block (layers, naming, rules, coverage, links, stages)
```

El asistente crea `proposal.next.yaml` junto a la propuesta ya aprobada. Léela y, si la aceptas, ponla en su lugar,
apruébala y vuelve a generar; entonces el grado entra en vigor. Cuando ejecutas las pruebas envueltas con
`kb enforce run`, el resultado queda registrado en el vault y el grado decide si se detiene el trabajo (no se ejecutó en
este entorno).

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" enforce run --family layers -- ./gradlew test --tests '*StrataLayerRulesTest'
```

## Qué deberías ver

Confirmado en este entorno:

- `grep -c "{{"` da 0 en los dos archivos: las plantillas están instaladas para el paquete.
- doctor dice `검사기 설치됨 — 템플릿 2개 중 2개` (verificador instalado — 2 de 2 plantillas).
- Si añades el import prohibido, el hook de edición avisa con `Route_Controller에서 L2_DataLayer 참조 불가` (código de salida 2).

Por confirmar en tu entorno:

- `./gradlew test --tests '*StrataLayerRulesTest'` pasa las tres pruebas.
- Con el import prohibido de arriba, la prueba `layer dependency direction` falla; al borrarlo, vuelve a pasar.
- Tras una ejecución envuelta, la ejecución aparece en el archivo de registro que muestra
  `"$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" enforce show`.

## Qué ha pasado

- **Las pruebas no contienen las reglas.** Al ejecutarse, `StrataRules.kt` lee `layer-rules.yaml` y construye las capas
  y las direcciones permitidas. Las busca, por este orden, en `-Dstrata.layerRules=<ruta>`, en el
  `.strata/layer-rules.yaml` del repositorio y en `$STRATA_KIT/core/rules/`. En CI puede que no exista `STRATA_KIT`, así
  que usa una de las dos primeras.
- **La capa se reconoce por un segmento del paquete.** Un paquete que contiene `..data..` es L2. Por eso un proyecto
  nuevo como `shop-api` tiene comprobaciones sin mapa con solo nombrar bien los paquetes. Un proyecto que no puede
  cambiar su estructura de paquetes existente usa `StrataLayerMapTest` y un mapa de capas.
- **Una regla vacía no es un resultado limpio.** Si `{{BASE_PACKAGE}}` se sustituye mal y no se captura ninguna clase,
  ArchUnit falla con "failed to check any classes". No añadas el ajuste que desactiva este fallo
  (`archRule.failOnEmptyShould=false`).
- **Los grados** son los mismos que en el curso web: `advisory` solo registra, `default` falla salvo que haya una
  anulación con motivo y fecha de caducidad, y `block` falla. Las ejecuciones envueltas, incluidas las limpias, quedan
  registradas en el vault, así que decides cuándo subir el grado viendo las cifras.

## Si te atascas

| Lo que ves | Qué hacer |
|---|---|
| `failed to check any classes` | Comprueba que sustituiste `{{BASE_PACKAGE}}` por el paquete raíz real |
| No encuentra layer-rules.yaml | En CI, pasa `-Dstrata.layerRules=<ruta>` o cópialo a `.strata/layer-rules.yaml` |
| Hay cientos de infracciones existentes | Usa el modo de aviso del README del perfil (`-Dstrata.warningMode=true`). Escribe las infracciones en un archivo y solo falla cuando superan una línea base fijada |
| No se ve la salida de Gradle y la ejecución envuelta queda como «no se puede juzgar» | Quita `-q`. Si la salida de las pruebas está oculta, el envoltorio no tiene nada que evaluar |

## Siguiente lección

[4. Regla opcional: borrado lógico](04-soft-delete.md): no es una regla con verificador como las capas, sino una regla
que elige el proyecto; la respondes y la cumples. Cambiarás la cancelación de reembolsos para que, en lugar de borrar la
fila, deje una marca de borrado.
