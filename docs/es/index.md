---
title: Documentación de strata-kit
status: ready   # draft | ready — solo se publican las páginas ready
translated_from: e7689c534171
---

# Documentación de strata-kit

Los agentes producen ideas, código y documentos en un instante. Pero entender qué se hizo y por qué, y responder por ello hasta el final, sigue siendo tarea de las personas. **strata-kit** es un kit de metodología que reúne en estructura y registros todo el proceso de pensar y construir junto con agentes, para que el control del resultado se quede en manos de las personas.

Si ejecutas la misma tarea con el mismo modelo, la diferencia se ve en números.

- **De 8~14 violaciones de estructura a 0~2**: sin perder precisión, el código se reparte en las capas y carpetas de la convención, ya se ejecute con Haiku, Sonnet u Opus.
- **Las 14 sesiones empiezan por el plan**: antes de tocar el código, se acuerda primero en un archivo de plan qué va y dónde.
- **Se recupera el 83~88% del trabajo sin terminar**: una sesión nueva que lee el traspaso vuelve a señalar por sí misma el trabajo pendiente (sin traspaso, el 24~30%).
- **Ejecución que continúa aunque cambies de cuenta o de agente**: cuando una cuenta llega a su límite, [Quilt](https://quilt.tatters.io) cambia a otra cuenta de suscripción o a otro agente, y la sesión nueva continúa desde el traspaso del kit y el estado de git.
- **Efectos secundarios comprobados ya en la planificación**: a partir de las especificaciones, decisiones y mapas de código acumulados, muestra antes de implementar dónde repercute una planificación nueva y con qué decisiones choca.
- **Probado en la práctica en 5 áreas**: [Quilt](https://quilt.tatters.io), un producto que abarca Go, Rust, web, iOS y Android, se ha construido con este método desde el principio, encadenando unas 190 decisiones y unos 70 registros de sesión.

Es un kit para quien no se conforma con recibir respuestas de un agente y quiere afinar su propio criterio, y para quien tiene que gestionar y explicar resultados que pasarán a otras sesiones y a sus compañeros. No se limita al desarrollo de software: también enlaza en un mismo registro del [vault](glossary.md) la **ideación**, que hace crecer las ideas, y la **retrospectiva**, que aprende de las decisiones pasadas. Para empezar ya, elige en [Por dónde empezar](#por-dónde-empezar) el camino que encaja con tu situación, y consulta las palabras nuevas en el [glosario](glossary.md).

## El ciclo que siguen los registros y las piezas

![El ciclo: las personas trabajan, todo el proceso queda registrado en el vault y la siguiente sesión lee los mismos registros y continúa el trabajo. Dentro del vault hay documentos vivos, historial de trabajo e índice.](images/strata-loop.svg)

Trabajes por tu cuenta o con un agente, todo el proceso de planificación, especificación, decisión, implementación y verificación queda en el [vault](glossary.md) (una carpeta de Markdown). La siguiente sesión lee estos registros y continúa el trabajo sobre las mismas razones. Dentro del vault, los registros se dividen en tres según su naturaleza.

- **Historial de trabajo** (registros de sesión, tareas): una vez escrito no se modifica; solo se acumula.
- **Documentos vivos**: cada tema tiene un único documento que se sigue reescribiendo, y cada cambio enlaza como fuente el historial de trabajo en el que se apoya.
- **Índice**: se genera automáticamente a partir del historial de trabajo y los documentos vivos, y no se edita a mano.

![Las piezas: a partir de la metodología, el asistente genera la guía del proyecto; Claude Code y otras aplicaciones sin hooks leen esa guía, y ambos leen y escriben el mismo vault a través del motor de la base de conocimiento.](images/strata-kit-parts.svg)

Las piezas son sencillas. La metodología se puede aprender y usar sin agente, y el asistente genera a partir de ella la guía de cada proyecto. Tanto Claude Code, que admite hooks, como otras aplicaciones sin hooks leen y escriben el mismo vault a través del motor de la base de conocimiento.

## Ver los efectos secundarios y el alcance ya en la planificación

Los documentos que dejan los agentes no se quedan en registros de archivo. Pasan a ser la base de conocimiento (KB) de la siguiente planificación y sacan a la luz efectos secundarios y conflictos antes de escribir una sola línea de código.

Los documentos del vault se agrupan en **nodos temáticos**. Al empezar una planificación nueva (`strata.planning`), los textos originales externos, como una planificación en Notion, actas de reunión, tickets o notas de ideas, se dividen en hechos y se decide adónde va cada uno. Después, `kb planning impact` genera un informe de impacto (`audit/impact.md`) a partir del nodo temático de la planificación. El informe reúne cinco cosas de un vistazo.

- La especificación de ese nodo
- El código del que se encarga la especificación
- El código a un paso de distancia y sus pruebas
- Las decisiones de ese nodo
- Las demás planificaciones del mismo nodo

Si la nueva planificación contradice una decisión vigente o se solapa con otra planificación, eso aparece ante la persona antes de implementar. Si se cambia la especificación o se reemplaza la decisión existente lo decide la persona.

## Cuatro cosas que los registros acumulados dan a un equipo

Los registros agrupados en nodos temáticos no se limitan a mostrar el alcance en la planificación. Cuantos más documentos e historial se acumulan, más fuerza devuelven directamente en cuatro situaciones que vive un equipo.

- **La deuda se ve.** La página de nodo reúne automáticamente en una sola hoja, para cada tema, la forma final, las políticas, las decisiones, las planificaciones y el historial de trabajo, junto con la **deuda**. Al empezar una planificación aparece también la deuda pendiente de ese tema, así que las tareas aplazadas no se pierden y entran en el plan.
- **La incorporación de personas nuevas al equipo se acelera.** En lugar de rebuscar en largos historiales de conversación, la persona nueva lee la página de nodo, los documentos vivos y el último traspaso, y empieza desde las mismas razones. Si se ofrece como pieza KB de [Quilt](https://quilt.tatters.io), el agente de la persona nueva también busca y lee los mismos documentos, igual que las sesiones de otras piezas. En 12 puntos de traspaso de proyectos reales, una sesión nueva que leyó el traspaso volvió a señalar el 83~88% del trabajo sin terminar; sin ese único documento, el 24~30%.
- **Las evaluaciones intermedias aceleran la mejora del producto.** Como el texto original de la planificación, la especificación, las decisiones y la implementación están enlazados, al hacer balance a mitad de camino se ve enseguida dónde se separaron planificación e implementación y por qué una decisión salió como salió. Pasando por la retrospectiva y el [juicio de divergencias](guides/judge-a-divergence.md), la siguiente mejora se elige sobre razones, no por intuición.
- **Cuando surge un problema, la causa se encuentra rápido.** El código que cambió se remonta a la especificación que se encarga de él, a sus decisiones y al historial de trabajo. Como queda registrado cuándo cambió qué y por qué decisión, la causa se acota a partir de los registros y no por conjeturas.

## Cómo no perder el control aunque trabajes con agentes

Los agentes terminan rápido, pero suelen dejar resultados en los que, al volver, cuesta entender qué cambió y por qué. strata-kit mantiene en manos de las personas el tamaño y el contexto del trabajo con seis reglas.

- **El pensamiento y el aprendizaje siguen siendo de las personas.** En la **ideación**, que hace crecer ideas que aún no tienen forma, el agente no da la respuesta por ti: aporta preguntas y procedimiento, y de cada idea queda una nota. En la **retrospectiva** tampoco saca la conclusión por ti: busca en los registros las razones de entonces, las alternativas descartadas, el conocimiento de fondo y un camino mejor. Qué aprender lo decide la persona y lo deja en una nota de aprendizaje.
- **El plan se escribe antes que el código.** Antes de ponerse manos a la obra, la sesión escribe en un archivo qué va y dónde. La persona no lee todo el código, sino esas pocas líneas, y corrige la dirección.
- **El tamaño del trabajo se ve.** La sesión declara, con sus razones, si el trabajo es pequeño, mediano, grande o si primero hay que diseñarlo. El trabajo grande y el que necesita diseño suben al lugar donde decide la persona.
- **Lo que cambió se puede seguir y comparar.** Para cambiar una decisión hay que marcar la antigua como sustituida y dejar una nueva, así que las decisiones no se revierten en silencio a mitad de una conversación. La especificación señala el código que describe, de modo que, si el código cambia y la especificación no lo sigue, una comprobación avisa de la diferencia, y la evidencia de verificación también queda en archivos.
- **Las decisiones llegan como propuestas.** Cuando la planificación y el código no coinciden, la persona elige qué lado está mal y qué hacer después. El agente reúne la evidencia y presenta las opciones.
- **La siguiente sesión continúa desde el mismo punto.** Una sesión nueva no recuerda la conversación anterior, pero al empezar lee en el vault las decisiones del proyecto, el último traspaso y la siguiente acción. Aunque cambie el agente o trabaje directamente una persona, se continúa con los mismos documentos.

## El efecto y el coste en números

Resultados de ejecutar con el mismo modelo la misma tarea (16 sesiones) en sus versiones para cinco lenguajes.

| | Sin el kit | Con el kit |
|---|---|---|
| Pruebas ocultas superadas (de 108) | 102~108 | 104~108 |
| Forma del código | concentrado en 4~17 archivos | 65~95 archivos divididos en capas y carpetas |
| Coste de una ejecución | $3.5~4.2 | $5.5~8.8 |

Aunque cambie el modelo, sale la misma forma. Resultados de ejecutar la misma tarea en Kotlin con tres modelos.

| Modelo | Violaciones de estructura (sin el kit → con el kit) | Pruebas ocultas (con el kit) | Multiplicador de coste |
|---|---|---|---|
| Haiku | 10~13 → 0~2 | 104~106 | unas 1.8 veces |
| Sonnet | 8~9 → 0~2 | 105~108 | unas 2 veces |
| Opus | 12~14 → 0~2 | 107~108 | 1.1~1.7 veces |

La mayor parte del coste añadido se va en dividir el código en capas y carpetas. Lo que suman los procedimientos de registro, como las líneas del plan, el resumen para retomar y la skill de entrada, es en total de unos $1 por ejecución. Lo que cuesta el kit es, en su mayor parte, el precio de la estructura misma, y esa estructura se convierte en el mapa con el que la siguiente persona y la siguiente sesión leen el código.

Encaja mejor con el código que retoman varias sesiones y varias personas, con las decisiones de las que más adelante habrá que explicar por qué se tomaron, y con los productos en los que una estructura desordenada sale cara. También encaja con quien quiere hacer crecer no solo el resultado sino su propio criterio: sin registros a los que volver, no hay retrospectiva.

## La misma forma en cada stack: perfiles y convenciones

Si los procedimientos dejan los registros, lo que da forma al código son las convenciones. En la medición en la que se quitó el kit pieza a pieza, lo que decidió la disposición del resultado fue el cuerpo de las convenciones. Con el cuerpo, cada ejecución produce las mismas capas; sin él, cada ejecución sale distinta.

A veces una sola frase cambia el resultado. Antes de añadir a la convención de NestJS «las piezas se reciben del contenedor», las seis ejecuciones tenían 0 piezas inyectables; después subieron a 41, 46 y 52. El perfil de NestJS incluye ahora una comprobación de estructura que hace cumplir esta regla, y las seis ejecuciones produjeron 47~52 y terminaron con 0 violaciones de la comprobación.

Un **perfil** es un paquete que reúne el cuerpo de las convenciones de un stack y las comprobaciones que las hacen cumplir. El mismo tipo de código queda siempre en el mismo lugar y con el mismo nombre, así que, aunque cambie la sesión, se sabe enseguida dónde mirar.

| Perfil | Sin el kit | Con el perfil |
|---|---|---|
| Kotlin · Spring | sin capas, 8~9 violaciones de estructura | las capas de la convención, 0~2 violaciones de estructura |
| NestJS | una sola carpeta, sin sufijos de rol | carpetas y sufijos por rol, 47~52 piezas inyectables |
| Servicio Go | todo plano en un único paquete raíz | paquetes por capa |
| Servicio Go (proyecto que ya tiene estructura) | 8.3 violaciones de estructura de media | 0 violaciones de estructura (en las seis) |
| Rust | `src` plano | módulos por capa |

La lista completa de perfiles está en [Perfiles](reference/profiles.md).

Las convenciones se escriben con cuatro principios.

- **Se escriben con los recipientes que tiene cualquier proyecto.** El lugar de cada capa se expresa con rutas de paquete, rutas de módulo, carpetas y sufijos de archivo, así que se aplica tal cual desde la primera sesión incluso en un proyecto vacío.
- **Los recipientes fuertes se ponen encima.** Si hay módulos de compilación o el contenedor de un framework, el compilador y el contenedor protegen la dirección.
- **El dueño es uno solo.** El estado guardado, los valores de la pantalla y el estado de una tarea concreta los posee cada uno un único lugar. Las piezas de la misma capa no se referencian entre sí de lado; lo compartido se baja a la capa inferior.
- **El código existente se trata con un alcance estrecho.** Si se sigue la disposición existente se decide por lo que el código ya contiene, y esa decisión queda en un archivo para que la siguiente sesión no tenga que volver a tomarla.

Las reglas para dividir en capas según el rol y para poner nombres, el orden que va de la planificación a la especificación y luego a la implementación, y la costumbre de dejar las decisiones en archivos se pueden usar tal cual también cuando trabaja directamente una persona.

## Las cinco piezas del kit

El núcleo de strata-kit se compone de cinco elementos con principios de conducta claros.

- **Tarjetas de recomendación**: documentos que escriben las reglas del trabajo con una afirmación y sus razones, cuándo se aplican y contraejemplos. Se dividen entre lo que hay que cumplir siempre (`must`) y lo que se puede desactivar dejando el motivo (`should`).
- **Skills**: los procedimientos que sigue el agente. Dicen cuándo usarlas, qué evidencia hay que dejar para terminar, e incluso las excusas que se te ocurren cuando quieres saltarte un paso, junto con la respuesta a cada una.
- **Roles**: los puestos que se reparten el trabajo. Cada uno tiene definido lo que puede hacer y lo que no hace.
- **Hooks**: al empezar una sesión muestran en una cabecera el proyecto, las tarjetas que hay que cumplir y la siguiente acción, y antes de que se comprima el contexto guardan el progreso en un archivo.
- **Motor de la base de conocimiento**: una herramienta de línea de comandos y servidor MCP que lee y escribe el vault.

La guía se escribe como `AGENTS.md` y los procedimientos como `SKILL.md`, así que no solo Claude Code, sino también otras aplicaciones como Codex o Gemini CLI, y los agentes que ejecutas directamente con la API, leen las mismas reglas. El kit comprueba incluso, en cada aplicación, que la guía llega de verdad a la sesión. En Gemini CLI, esta comprobación sirvió para corregir la entrega de la cabecera y hacer que llegara a las 16 sesiones.

## Ajustarlo a tu proyecto

Cada proyecto necesita reglas y un rigor distintos. El kit reserva un lugar aparte para elegirlos.

- **Asistente**: analiza el proyecto y propone un perfil y tarjetas; cuando la persona lo aprueba, genera los archivos de guía de ese proyecto. Cuando las tarjetas cambian, vuelve a generar la guía para mantenerla al día.
- **Grados de comprobación**: deciden con qué rigor se mantiene la calidad. Al principio se dejan solo como avisos y se suben de escalón en escalón revisando los números.
- **Mapa de capas**: deja como está la disposición del código existente y solo pone las reglas encima.
- **Excepciones con motivo**: dejando un motivo se puede desactivar una tarjeta `should`, y ese motivo pasa tal cual a la siguiente sesión y a la siguiente persona.

Los detalles están en [Personalización y gestión de la configuración](concepts/customization.md) y en [Comprobaciones y grados](concepts/grades-and-checks.md).

## Más potente junto con Quilt

[Quilt](https://quilt.tatters.io) es un entorno de trabajo en el que una persona reúne varias sesiones de agentes en un hub y las dirige, y se ha desarrollado con strata-kit desde el principio. El hub y la herramienta de línea de comandos están hechos en Go, la base de la aplicación de escritorio en Rust, las pantallas con un frontend web y la parte móvil en iOS y Android, y las cinco áreas se llevaron con el mismo método. Una persona, junto con agentes, ha ido acumulando unas 190 decisiones y unos 70 registros de sesión, lo que demuestra en la práctica que se puede llevar hasta el final un producto que abarca varios lenguajes y plataformas.

La estructura y los registros que acumula strata-kit tienen aún más fuerza cuando varios agentes se mueven juntos sobre Quilt. La mayor diferencia es que **el trabajo no se detiene**. Como el kit deja un traspaso en cada sesión, aunque una cuenta llegue a su límite de uso o su token caduque, Quilt cambia a otra cuenta de suscripción o a otro agente y sigue ejecutando el mismo trabajo. La sesión que lo recoge lee ese traspaso y el estado de git y empieza desde el mismo punto.

- **Seguir ejecutando mientras se cambia de cuenta y de agente**: el hub gestiona un grupo de cuentas de suscripción y vigila por separado el límite de cada cuenta. Cuando una cuenta se acerca a su límite o se detiene, propone el relevo, y si una persona lo aprueba o no hay respuesta, HighFive decide y lo pasa, en este orden, a otra cuenta de suscripción con margen → a otro agente de la misma pieza (Codex · sLLM). Con el relevo viajan el traspaso y el estado de git, y queda un historial del cambio. Aunque una cuenta se detenga, el trabajo y los flujos de las demás cuentas y agentes siguen funcionando. Al publicar un flujo, la pantalla de aprobación muestra de antemano el grupo de cuentas y el orden de agentes que lo sustituirán.
- **Vía de cuenta por agente**: cada agente de una pieza elige su propia vía de acceso a una cuenta. Puede elegir entre su propia cuenta (inicio de sesión dentro de la pieza), un archivo de token (el archivo de este Mac se lee al empezar la sesión y se pasa como variable de entorno, `claude setup-token`) o un provider (un nombre de provider del hub, o un sLLM de una pieza servidora de modelos locales como LM Studio), así que en una misma pieza Claude funciona con un token de suscripción y Codex con un sLLM local. El principio es resolverlo dentro de la suscripción, y cuando se ejecuta con la suscripción se retiran del entorno de la sesión las variables de facturación de la API de pago. El token no queda ni en la configuración, ni en los registros, ni en las exportaciones, y quien recibe un pack o un flujo compartido trabaja con su propia cuenta.
- **Pieza KB (conjunto de documentos)**: como el vault de strata-kit, apunta a una carpeta de la persona o el hub guarda los archivos subidos. Las sesiones de cualquier pieza buscan y leen los mismos documentos con `kb_search` · `kb_read` · `kb_spec` · `kb_node`. La persona busca con esa misma búsqueda en la pantalla Documents de la consola (Ask · Search · Manage · Proposals) y pregunta a una sesión dedicada a los documentos. Los archivos de Word · PowerPoint · PDF · correo que se suben también se convierten en documentos, y la única vía para que una sesión modifique un documento es una propuesta con la aprobación de una persona.
- **Pieza de artefactos**: sea cual sea el agente o la cuenta que los haya creado, publica en un solo lugar y con el mismo nombre maquetas HTML · informes · webs estáticas · imágenes · Markdown · PDF, y guarda cada versión junto con quién la hizo. Como se abren aislados en una dirección separada de la consola, los scripts de gráficos · diagramas también funcionan tal cual, y se abren desde el móvil o el escritorio. Cuando una persona lo aprueba, se publican fuera en MinIO · S3 · Cloudflare R2 · GitHub Pages.
- **Pieza**: un puesto de trabajo que dirige el hub (una carpeta local · una microVM · una máquina remota). En cada pieza funcionan sesiones de agentes como Claude · Codex · Antigravity.

## Por dónde empezar

### Si lo pruebas por primera vez

Si sigues en orden las tres páginas de inicio, recorrerás de una vez todo el camino, desde la instalación hasta cerrar la primera sesión.

1. [Instalación](getting-started/01-install.md)
2. [Crear la guía de tu primer proyecto](getting-started/02-first-project.md)
3. [Primera sesión](getting-started/03-first-session.md)

Cuando termines, lee [La visión general](concepts/overview.md). Entenderás por qué funciona así lo que has visto por el camino. Si quieres seguir un proyecto de ejemplo de principio a fin, desde la planificación hasta la verificación y la siguiente sesión, ese camino es el [tour](tour/index.md).

### Si quieres adoptarlo en un proyecto de equipo

Empieza por [La visión general](concepts/overview.md) y [Tarjetas y reglas base](concepts/cards-and-constitution.md) para ver qué obliga a cumplir siempre el kit y qué deja en manos del proyecto. Dónde quedan los registros, en el repositorio de código o en el vault, lo explica [Dónde viven los registros](concepts/where-records-live.md). Después sigue [Llevar strata-kit a un proyecto](guides/set-up-a-project.md) para elegir un perfil. Conviene empezar con todas las comprobaciones en el grado más ligero; el motivo se explica en [Comprobaciones y grados](concepts/grades-and-checks.md).

Si quieres probarlo tú primero en un repositorio que el equipo aún no ha adoptado, lee [Usarlo solo en un repositorio de equipo](guides/use-in-a-team-repo-alone.md). Explica cómo usarlo sin hacer ningún commit en el repositorio.

### Si solo quieres las convenciones, sin agente

Mira en [Capas y nombres](concepts/layers-and-naming.md) el criterio para dividir en capas y busca las [convenciones](#referencia) de tu lenguaje. La forma de dejar la planificación y los registros está en [Escribir la especificación de una funcionalidad](guides/write-a-spec.md) y en [Registrar una decisión](guides/record-a-decision.md).

### Si quieres contribuir al kit

strata-kit es una metodología para trabajar con agentes, así que también acepta contribuciones hechas con ayuda de IA. A las contribuciones se les aplica el mismo criterio que el kit exige a los agentes: tiene que haber un motivo para el cambio y evidencia que lo muestre, y quien lo envía tiene que poder explicar personalmente cada cambio.

Las contribuciones que más agradecemos son las que solo puede aportar quien ha usado el kit de verdad: informes de defectos con pasos para reproducirlos, registros de comprobaciones que dejó un perfil usado en un proyecto real, casos en los que el agente se saltó el procedimiento aunque había una skill, y situaciones en las que una tarjeta no encajaba. Los cambios que añaden tarjetas o skills nuevas o que cambian la estructura, coméntalos primero en un issue y envíalos después.

El procedimiento detallado está en la [guía de contribución](../../CONTRIBUTING.md). La estructura del kit está en [La visión general](concepts/overview.md) y en [Skills y flujo de trabajo](concepts/skills-and-flow.md), y la metodología completa que leen los agentes está en la [documentación del núcleo](../../core/docs/es/).

## Cómo está organizada la documentación

La documentación se divide en cinco tipos según lo que hace. Los **primeros pasos** son una primera experiencia que termina si la sigues, y el **tour** es un curso que enseña toda la metodología paso a paso con un proyecto de ejemplo. Los **conceptos** explican por qué el kit tiene la forma que tiene. Las **guías** son procedimientos para terminar una tarea concreta, y la **referencia** son listas para consultar cuando las necesites.

### Primeros pasos

- [Instalación](getting-started/01-install.md): instalas el plugin de Claude Code con dos comandos. Tu Python y la configuración de tu shell se quedan como están, y las configuraciones opcionales como el vault se añaden con el script de instalación. Terminas cuando ves la cabecera al abrir una sesión.
- [Crear la guía de tu primer proyecto](getting-started/02-first-project.md): el asistente analiza el proyecto y propone tarjetas; lees la propuesta, la apruebas y se crean los archivos de guía. También explica qué hace cada archivo nuevo.
- [Primera sesión](getting-started/03-first-session.md): lees la cabecera, dices qué quieres hacer para que pase a una skill, registras una decisión y cierras la sesión con un traspaso. Compruebas también que la siguiente sesión continúa desde ese punto.

### Tour

- [Presentación del tour](tour/index.md): presenta los tres cursos y cómo leer las lecciones. El curso común sigue el proyecto de documentación `shop-docs` desde la instalación por planificación → especificación → decisión → implementación → verificación → traspaso → siguiente sesión; el [curso web](tour/web/01-profile.md) y el [curso API](tour/api/01-profile.md) son para quien ya terminó el curso común y quiere aprender además el perfil y la comprobación de capas de cada stack. Cada lección incluye la salida de ejecuciones reales.

### Conceptos

- [La visión general](concepts/overview.md): cómo se divide el kit en tres niveles (núcleo, adaptadores y herramientas), los cinco principios que mantiene y lo que el kit no hace.
- [Tarjetas y reglas base](concepts/cards-and-constitution.md): de qué se compone una tarjeta, en qué se diferencian must, should y may, y cuáles son las ocho reglas base que siguen todos los proyectos.
- [Skills y flujo de trabajo](concepts/skills-and-flow.md): una skill es un procedimiento que sigue el agente y solo termina con evidencia. Explica qué se produce en cada etapa, desde la planificación hasta la operación, y cómo se reparten el trabajo los seis roles.
- [Especificaciones y convergencia](concepts/specs-and-convergence.md): explica el enlace que va del documento de planificación a la especificación deseada y de ahí a la especificación que registra la implementación real. También cubre cómo comprobar que especificación y código coinciden.
- [Comprobaciones y grados](concepts/grades-and-checks.md): el grado decide si el resultado de una comprobación solo avisa, bloquea por defecto o bloquea siempre. También explica por qué se envuelven los verificadores que ya usas en lugar de cambiarlos.
- [Capas y nombres](concepts/layers-and-naming.md): por qué las capas se definen por el rol del código y los nombres siguen las costumbres del lenguaje, y en qué orden se van bloqueando las infracciones con herramientas.
- [Dónde viven los registros](concepts/where-records-live.md): dónde quedan las decisiones, los registros de sesión y los documentos de conocimiento, en el repositorio de código o en el vault, y por qué en el repositorio se deja solo lo mínimo.
- [Personalización y gestión de la configuración](concepts/customization.md): dónde se cambian el perfil, las tarjetas, el mapa de capas, los grados de comprobación y las skills para ajustarlos al proyecto y a los hábitos propios, y por qué lo que cambias pasa tal cual a la siguiente sesión y a la siguiente persona.

### Guías

- [Llevar strata-kit a un proyecto](guides/set-up-a-project.md): el procedimiento para elegir un perfil en un proyecto nuevo o existente, responder a las tarjetas que preguntan si se adoptan y empezar las comprobaciones en el grado más ligero.
- [Usarlo solo en un repositorio de equipo](guides/use-in-a-team-repo-alone.md): cómo dejar la guía y los registros en el vault sin hacer ningún commit en el repositorio del equipo, y cómo trasladarlos al repositorio cuando el equipo lo adopte.
- [Escribir la especificación de una funcionalidad](guides/write-a-spec.md): el procedimiento para escribir la especificación deseada a partir del material de planificación, fijar los criterios de aceptación y su evidencia y, al terminar la implementación, dejarla como la especificación que registra la implementación real.
- [Registrar una decisión](guides/record-a-decision.md): cómo registrar una decisión con las alternativas consideradas y su contexto, y cómo reemplazarla por otra o retirarla cuando cambie.
- [Traspaso y continuación](guides/handoff-and-resume.md): qué dejar al cerrar una sesión, cómo anotar qué bloquea cada trabajo sin terminar y cómo continúa la siguiente sesión con ese registro.
- [Juzgar una divergencia entre planificación e implementación](guides/judge-a-divergence.md): cómo elegir uno de los cuatro juicios cuando la planificación y la implementación no coinciden, y qué hacer después según cada uno.
- [Envolver un verificador existente](guides/wrap-an-existing-checker.md): cómo envolver con `kb enforce run` un verificador que ya usas para que cada ejecución deje registrado su resultado.
- [Ascender de grado](guides/promote-a-grade.md): el procedimiento para guardar una línea base, revisar los números y subir el grado de una comprobación de escalón en escalón.
- [Usarlo en otras aplicaciones](guides/other-harnesses.md): hasta dónde funcionan la guía, las skills, el motor y los hooks en Codex y en otras aplicaciones que leen `AGENTS.md`, y cómo sustituir los hooks con hooks de git y CI cuando no los hay.

### Referencia

Las listas de tarjetas, skills, comandos y perfiles se generan automáticamente a partir de los archivos fuente del kit, así que siempre coinciden con el contenido actual del kit.

- [Tarjetas](reference/cards.md) · [Skills](reference/skills.md) · [Comandos](reference/cli.md) · [Perfiles](reference/profiles.md)
- [Formato de documentos](reference/document-format.md): los campos que van en el frontmatter de los documentos de conocimiento, los documentos de planificación y las notas de decisión.
- Convenciones por lenguaje: [Kotlin · Spring](reference/conventions/kotlin.md) · [Next.js · React](reference/conventions/next-web.md) · [Servicios Go](reference/conventions/go.md) · [Go CLI · demonios](reference/conventions/cli-go.md) · [NestJS](reference/conventions/nest.md) · [Rust](reference/conventions/rust.md) · [SwiftUI](reference/conventions/swiftui.md) · [Python (propuesta)](reference/conventions/python.md)

### Más

- [Preguntas frecuentes](faq.md): preguntas reales que hemos recibido, con respuestas breves.
- [Glosario](glossary.md): define en una línea los términos que aparecen en la documentación y enlaza con la página que los trata en detalle.
