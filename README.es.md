<div align="center">
    <img src="./media/strata-kit-symbol.svg" alt="strata-kit symbol: layers stitched across a fault" width="160" height="160"/>
    <h1>strata-kit</h1>
    <h3><em>Work in layers. Keep the thread.</em></h3>
    <p align="center">Trabaja por capas. No pierdas el hilo.</p>
</div>

<p align="center">
    <a href="https://github.com/team-tatters/strata-kit/stargazers"><img src="https://img.shields.io/github/stars/team-tatters/strata-kit?style=social" alt="GitHub stars"/></a>
    <a href="https://github.com/team-tatters/strata-kit/blob/main/LICENSE"><img src="https://img.shields.io/github/license/team-tatters/strata-kit" alt="License: MIT"/></a>
    <img src="https://img.shields.io/badge/python-3.11%2B-3776AB" alt="Python 3.11+"/>
    <img src="https://img.shields.io/badge/agents-Claude_Code_%C2%B7_Codex_%C2%B7_AGENTS.md-263D3A" alt="Agents: Claude Code, Codex, AGENTS.md"/>
    <img src="https://img.shields.io/badge/locales-6-C86646" alt="6 locales"/>
</p>

<p align="center">
    <a href="./README.md">English</a> ·
    <a href="./README.ko.md">한국어</a> ·
    <a href="./README.ja.md">日本語</a> ·
    <a href="./README.zh-CN.md">简体中文</a> ·
    <strong>Español</strong> ·
    <a href="./README.fr.md">Français</a>
</p>

strata-kit es una metodología para trabajar con agentes de programación con IA, empaquetada como kit. Su centro es el
registro: cada paso del trabajo se escribe en una carpeta de Markdown simple (el vault), cada tema conserva un único
documento que se actualiza en el sitio, y cada nueva sesión, agente o persona parte de esos mismos documentos. Eso es lo
que mantiene la coherencia del trabajo y le permite continuar entre sesiones, en lugar de empezar de cero en cada chat.

Funciona primero en Claude Code, y también en Codex y en cualquier otro agente que lea `AGENTS.md` y `SKILL.md`,
incluidos los agentes que ejecutas tú mismo con una clave de API.

Autor: n0roo · Licencia: [MIT](LICENSE)

## Por dónde empezar

El inicio rápido instala la versión completa. Si ya la usas, omite este paso. Para trabajar solo de forma manual, elige **Strata Workflows**. Usa los mismos documentos sin hooks, servidor MCP local ni Python. Empieza con `/strata-workflows:planning`. Tras añadir el marketplace, instala solo la edición que necesites.

```sh
claude plugin marketplace add team-tatters/strata-kit
claude plugin install strata-workflows@strata-kit
```

| Quieres | Empieza por | Obtienes |
|---|---|---|
| Probarlo en un proyecto | [Inicio rápido](#inicio-rápido) | un vault, el plugin, la guía generada y una primera sesión |
| Entender la idea | [Qué ofrece](#qué-ofrece) | registros, especificaciones, tarjetas, skills y comprobaciones en una página |
| Elegir las reglas para tu stack | [Perfiles](#perfiles) | qué perfiles están probados en un proyecto real y cuáles son borradores |
| Consultar algo | [Documentación](#documentación) | tablas generadas de tarjetas, skills, comandos y perfiles |
| Saber en qué punto está | [Estado actual](#estado-actual) | qué se midió y cómo, y el estado de los perfiles |

## A quién va dirigido

Principalmente a desarrolladores que trabajan con un agente de programación, y sobre todo a ingenieros que llevan un
proyecto por su cuenta desde el plan hasta producción. Quienes planifican, diseñan u operan participan a través de los
mismos registros: documentos de planificación y especificaciones, decisiones y señales operativas. El kit todavía no
tiene un flujo de trabajo completo propio para esos roles, y aún no lo ha usado un equipo entero.

## Qué ofrece

- **Registros que se mantienen al día.** El vault guarda tres tipos de registro. El historial de trabajo (sesiones,
  tareas, evidencia de pruebas) solo crece por adición. Los documentos vivos describen cómo están las cosas ahora, uno
  por tema, se actualizan en el sitio y citan el historial de trabajo del que proceden. El índice (listas de decisiones,
  páginas de tema) se genera a partir de los otros dos y nunca se edita a mano. Las decisiones las escribe una CLI, un
  archivo por decisión, y solo cambian mediante un registro que las reemplaza. Cada sesión termina con un traspaso que
  indica qué queda abierto y qué lo bloquea.
- **Especificaciones que convergen.** Los documentos de planificación enlazan con especificaciones de la forma
  construida; las especificaciones son dueñas del código mediante `covers`; una puerta de cobertura informa del código
  cambiado sin dueño y de los planes implementados cuyo código se ha movido, con un grado por proyecto (`advisory` ·
  `default` · `block`) y una línea base para las carencias anteriores a la adopción.
- **Un método que se aprende sin agente.** Las convenciones (capas según el rol y nombres según el lenguaje, plan antes
  que especificación y especificación antes que código, decisiones y traspasos en archivos) están escritas para agentes,
  pero las personas pueden aprenderlas y usarlas de la misma forma.
- **Tarjetas de recomendación, no reglas en prosa.** Cada tarjeta tiene una afirmación, una fuerza (`must` · `should` ·
  `may`), cuándo se aplica y cuándo no, evidencia, contraejemplos y cómo verificarla. `must` no se negocia; `should` se
  puede desactivar dejando registrado el motivo. Ocho reglas base se aplican a todos los proyectos.
- **Skills que terminan en evidencia.** 16 skills principales (entrada y enrutamiento, asistente de guía, planificación,
  especificación, orden, tarea de construcción, verificación, revisión, decisión, actualización del conocimiento,
  traspaso, destilación, traducción, retrospectiva, señal operativa, seguridad), en seis idiomas, más paquetes opcionales
  (ideación, diseño). Cada skill dice cuándo usarla, qué evidencia la cierra y las excusas a las que recurre un agente
  cuando quiere saltarse un paso, con la respuesta a cada una. Seis roles (builder, worker, reviewer, supporter, operator,
  librarian) tienen definido lo que pueden y lo que no pueden hacer.
- **Hooks donde la aplicación los tiene, archivos simples donde no.** En Claude Code, los hooks y las tarjetas guían el
  flujo: una cabecera al iniciar la sesión muestra el proyecto, sus tarjetas `must` y la siguiente acción leída de los
  archivos, y un hook guarda el estado antes de que se compacte el contexto. Donde no hay hooks, la misma guía y las
  mismas skills son archivos `AGENTS.md` y `SKILL.md` simples, y el motor de la base de conocimiento es una herramienta
  de línea de comandos y un servidor MCP.
- **Comprobaciones graduadas en torno a los verificadores que ya tienes.** `kb enforce run` envuelve un verificador
  existente (un test de capas, dependency-cruiser, un lint) y registra cada ejecución, de modo que una familia de reglas
  puede ascender de grado cuando se conocen sus números.

## Documentación

Tablas de referencia generadas a partir de las fuentes: [tarjetas](docs/reference/cards.md) ·
[skills](docs/reference/skills.md) · [comandos](docs/reference/cli.md) · [perfiles](docs/reference/profiles.md)
(coreano: `docs/ko/reference/`). Las guías y las páginas de conceptos se están escribiendo. La referencia completa de la
metodología para agentes está en `core/docs/en/`.

## Estructura

```text
core/       reglas base (constitution/), tarjetas de recomendación, roles, esquemas, reglas de capas y nombres, docs (seis idiomas)
profiles/   paquetes por stack: selección de tarjetas, plantillas de layer-map y de verificadores, convenciones
skills/     procedimientos SKILL.md y registry.yaml (la tabla de enrutamiento que lee la skill de entrada); packs/
kb/         motor de la base de conocimiento: almacén, búsqueda, puertas, CLI de decisiones, servidor MCP
tools/      asistente, generadores de plugin y de bundle, validadores, doctor, métricas, ejecutor de evals
adapters/   entradas para el plugin de Claude Code y el bundle de Codex
i18n/       glosario y marcadores de traducción pendiente
```

## Perfiles

| Perfil | Estado |
|---|---|
| `core.generic` | active |
| `frontend.next-web` (Next.js / React) | active |
| `backend.kotlin-spring-cqrs` | active |
| `frontend.swiftui` | active |
| `cli.go` | active |
| `backend.go-service`, `backend.typescript-nest`, `service.rust` | draft |

*active* significa que el perfil se usa en un proyecto real y que un verificador de sus reglas de capas se ha ejecutado
allí y ha dejado un registro. Un perfil draft tiene sus documentos y reglas, pero sus verificadores aún no se han
probado en un proyecto.

## Inicio rápido

Requisitos: Claude Code y [uv](https://docs.astral.sh/uv/), que el kit toma prestado para crear su propio entorno de
Python.

1. Instala el plugin. El repositorio público de strata-kit es el marketplace del plugin.

   ```sh
   claude plugin marketplace add team-tatters/strata-kit
   claude plugin install strata-kit@strata-kit
   ```

   Registra el hook de la cabecera de inicio de sesión, un hook de instantánea previo a la compactación, las skills,
   seis agentes de rol y el servidor MCP de la base de conocimiento; las herramientas y el motor del kit van dentro del
   plugin. Hay un solo plugin y contiene los seis idiomas: el idioma de la guía y de las skills se elige al crear la
   guía.

2. Abre una sesión nueva y lee la cabecera. En la primera sesión el kit crea su propio entorno de Python y, si está
   listo en 15 segundos, la cabecera aparece ya en esa sesión. Si tarda más, aparece una línea que dice que el entorno se
   está preparando, y la cabecera se ve a partir de la siguiente sesión. En una carpeta que aún no tiene guía, la
   cabecera te dice que ejecutes primero el asistente.

   ```text
   strata: no .strata/profile.yaml here → run strata.init-wizard first · locale en
   ```

   La instalación casi no cambia nada en tu ordenador. El Python del sistema, el pip global, el `PATH` y los archivos
   de configuración de la shell se quedan como están; el kit usa el uv que ya tienes para crear su propio entorno bajo
   `~/.strata/runtime/`. Si no tienes uv, no se instala nada y la cabecera te indica que instales uv o que indiques con
   `STRATA_PYTHON` el Python que quieres usar. Para quitarlo, ejecuta
   `claude plugin uninstall strata-kit@strata-kit` y borra `~/.strata/runtime` (y `~/.strata/codex` si instalaste las
   skills de Codex con el script de instalación). Qué motor y qué Python se usan lo muestra
   `sh <plugin>/hooks/run.sh where`.

3. Si lo necesitas, añade configuraciones opcionales con el script de instalación: un vault (una carpeta de Markdown
   simple donde viven los traspasos, las tareas, los documentos de conocimiento y las mediciones; se recomienda un
   repositorio git), skills para Codex y un clon de desarrollo del kit (`--dev`), y también instala el plugin. Nunca sobrescribe un archivo, y solo añade
   variables de entorno a la configuración de la shell si pasas `--write-rc`. El motor nunca adivina dónde está el
   vault, así que `STRATA_VAULT` tiene que apuntar a él.

   ```sh
   curl -fsSL https://raw.githubusercontent.com/team-tatters/strata-kit/main/install.sh | sh -s -- --project my-app --write-rc
   ```

4. Abre una sesión en el proyecto y dile al agente "configura la guía de strata para este proyecto, en español". La
   skill del asistente recorre diagnóstico → propuesta → aprobación → generación → verificación y te pregunta en cada
   elección. También puedes ejecutar los mismos pasos como comandos. Una sesión de Claude Code define `STRATA_KIT` y
   `STRATA_PYTHON`, y fuera de la sesión `sh <plugin>/hooks/run.sh where` muestra los dos valores.

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" diagnose  <project>
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" recommend <project> --profile <id> --uses-vault yes --locale es
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" generate  <project> --apply
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" verify    <project>
   ```

5. A partir de la siguiente sesión, la cabecera muestra el proyecto, sus tarjetas must y la siguiente acción leída de
   los archivos; di lo que quieres hacer y la skill de entrada lo enruta. Di "handoff" para cerrar.

Un proyecto puede mantener strata completamente fuera de un repositorio compartido (`detached`, el `--detached` del
script de instalación): la guía y los registros viven entonces en el vault, y el repositorio solo recibe lo que ejecuta
su CI. La instalación para quien contribuye al kit está en «Instalación manual para quien contribuye», en la página de
instalación de la documentación.

## Estado actual

- Cada skill principal tiene escenarios de presión que fallan sin la skill y pasan con ella (`skills/*/evals/`).
- El efecto se midió ejecutando una tarea de 16 sesiones, portada a Kotlin · NestJS · Go · Rust, con Claude Haiku · Sonnet
  · Opus y Gemini, comparando sin el kit y con el kit en las mismas condiciones. Las violaciones de estructura bajaron de
  8~14 a 0~2 con los tres modelos Claude, y las pruebas ocultas superadas se mantuvieron igual. Una sesión nueva que leyó
  el traspaso volvió a señalar el 83~88% del trabajo sin terminar (sin él, el 24~30%).
- Los tres perfiles draft (servicio Go, NestJS, Rust) también tienen ya comprobaciones de estructura que hacen respetar
  las capas.
- El árbol de documentación de `core/docs/en/` y los archivos de reglas, las plantillas y los README de los
  verificadores están en inglés. Muchos comentarios del código de `kb` y algunos mensajes de la línea de comandos siguen
  en coreano.
- Si lo usas junto con [Quilt](https://quilt.tatters.io), el entorno de trabajo construido con el kit, aunque una cuenta
  llegue a su límite de uso, se cambia a otra cuenta de suscripción o a otro agente y el trabajo sigue ejecutándose desde
  el traspaso del kit. El vault se ofrece a las sesiones de todas las piezas como pieza KB, y las maquetas e informes que
  crean los agentes se acumulan por versión en la pieza de artefactos. Ninguna parte del kit depende de Quilt.
- Los equipos nuevos deberían empezar con todas las comprobaciones en `advisory` y ascender un conjunto de reglas solo
  después de ver sus números.

## Contribuir

Las issues y las pull requests son bienvenidas; consulta [CONTRIBUTING.md](CONTRIBUTING.md). Informa de los problemas
de seguridad como se describe en [SECURITY.md](SECURITY.md).

El material de terceros figura en los archivos `NOTICE.md` situados junto a él (`skills/packs/*/`).
