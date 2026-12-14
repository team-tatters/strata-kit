---
title: Convenciones de NestJS
status: ready   # draft | ready — solo se publican las páginas ready
translated_from: 19275591889e
---

# Convenciones de NestJS

## Resumen

Esta página es para quien construye un backend con NestJS y quiere saber cómo hacer encajar carpetas y archivos, módulos y providers con las capas y con qué proteger las fronteras. El perfil es `backend.typescript-nest` y sigue en draft. Eso significa que tiene documentación y reglas, pero todavía no tiene plantilla de verificador ni registro de haberse ejecutado en un proyecto real.

Las capas se hacen visibles mediante **carpetas y sufijos de archivo** bajo `src/<domain>/`. Esto vale en cualquier proyecto TypeScript, tenga Nest o no. En un proyecto Nest, el dominio es además un **módulo de Nest**, y las clases de la tabla de abajo son los providers de ese módulo. La estructura de módulos, DI y providers de NestJS se parece a la de la JVM, así que es el stack donde las capas se trasladan de forma más directa, y la frontera más fuerte es la DI de Nest. Un provider que no está en los `exports` del módulo no puede inyectarse en otro módulo, así que a los demás dominios solo se les expone el **contrato** (una fachada o un caso de uso).

Un proyecto que ya contiene su almacenamiento y sus casos de uso en carpetas o tipos de archivo propios conserva esa disposición. Un proyecto que solo tiene un archivo de entrada, un módulo de aplicación vacío y configuración, o en el que todos los archivos están en una sola carpeta, se considera sin disposición y se coloca según las carpetas y sufijos de abajo. Cuál de los dos casos es se anota en `.strata/layer-map.yaml` antes de la primera modificación.

El reparto de roles es el mismo que en otros lenguajes. La Capa de acceso a datos (L2) solo hace control de datos simple y no abre transacciones por su cuenta. La Capa de composición de casos de uso (L3) agrupa varias llamadas, calcula, da forma de respuesta y abre la transacción del conjunto que se guarda de una vez.

Las reglas completas están en la [documentación del perfil de NestJS](../../../../profiles/backend.typescript-nest/docs/es/backend-nest.md).

## Tabla

Las capas se hacen visibles así.

| Capa | En Nest | Ejemplo de nombre |
|---|---|---|
| Capa de componentes sin dependencias (L1) | `src/kit`, funciones puras de la carpeta de dominio (sin imports de Nest) | `convertUnit()` |
| Capa de base compartida (LM1) | `PlatformModule` — cliente ORM, puerto de transacciones, configuración | `PrismaService` |
| Capa de acceso a datos (L2), nivel inferior | Repository y Template `@Injectable()` en `data/` | `OrderRepository`, `OrderTemplate` |
| Capa de acceso a datos (L2), nivel superior | servicios `@Injectable()` en `data/` | `OrderCommandService`, `OrderQueryService` |
| Capa de coordinación de dominio (LM2) | Coordinator `@Injectable()` en `coordinate/` | `PaymentCoordinator` |
| Capa de composición de casos de uso (L3) | CompositeService `@Injectable()`, listeners de eventos y tareas programadas en `*.composite-service.ts`, `*.listener.ts`, `*.task.ts` | `OrderCommandCompositeService` |
| Capa de entrada de peticiones (Route) | `@Controller()` en `*.controller.ts` | `OrderController` |

Estas son las herramientas que protegen cada frontera.

| Qué | Herramienta | Estado actual |
|---|---|---|
| Inyectar un provider que otro módulo no exporta | `exports` del módulo — error de DI al arrancar | funciona, solo con los providers que construye el contenedor. Una clase creada con `new` no se ve |
| Dirección de los imports de archivos (del controlador al Repository, entre carpetas de dominio, de `kit` hacia fuera) | dependency-cruiser | sin plantilla del kit: el proyecto la escribe a partir de la plantilla de Next.js |
| Inyección entre servicios del mismo módulo | comprobación de los tipos de los parámetros del constructor | todavía no existe: revisión |
| Formato, lint, tipos | `biome` o `eslint`+`prettier`, `tsc --noEmit` | funciona |

## Notas

**Las piezas se reciben del contenedor.** En un proyecto Nest, Repository, servicios, Coordinator y CompositeService son todos providers `@Injectable()` declarados en el módulo de su dominio, y lo que necesitan lo reciben por el constructor. No se crean con `new` fuera de las definiciones de providers del módulo, y no se conecta a mano lo que el contenedor puede conectar. La razón es que una clase conectada a mano no se ve en `exports`, y no queda nada que proteja la frontera. Las conexiones, el reloj, la configuración y los canales que llegan de fuera al arrancar también entran como providers. Un proyecto sin Nest deja las mismas carpetas y sufijos como clases normales, las conecta a mano en un solo lugar, el archivo de entrada, y usa los imports de archivos como frontera.

**Fronteras de módulo y contratos.** En `exports` no se ponen servicios de L2 ni Repository. El módulo solo exporta el contrato (una fachada o un caso de uso), y los demás dominios solo inyectan eso. No se inyecta un CompositeService en otro CompositeService; lo que comparten los dos se baja a un Coordinator en `coordinate/`. Si llega a hacer falta un ciclo entre módulos (`forwardRef`), tómalo como una señal de diseño ([dependencias circulares](https://docs.nestjs.com/fundamentals/circular-dependency)). Convierte uno de los lados en un evento o sube el asunto a LM2.

**Contratos que sobrevivan en tiempo de ejecución.** Las interfaces de TypeScript desaparecen tras la compilación, así que no pueden ser tokens de DI. Los contratos se definen como clases abstractas, o se usa un token como `Symbol` junto con `@Inject()` ([custom providers](https://docs.nestjs.com/fundamentals/custom-providers)).

**Transacciones.** El `OrderCommandService` de L2 no abre transacciones por su cuenta: se ejecuta con el cliente de transacción que recibe desde fuera. La transacción la abre L3 con un puerto de transacciones. Si usas una herramienta que propaga la transacción a través de varios servicios, como el `TransactionHost` de `@nestjs-cls/transactional`, el lugar donde se abre se fija en L3.

**Comandos y consultas.** El Repository y los servicios de comandos y de consultas de `data/` son un juego por entidad. Para la lectura, `OrderQueryService` pone el resultado de la consulta directamente en un modelo (`*.model.ts`). Un servicio puede pasar entidades a quien lo llama, y la entidad se detiene antes del controlador. Lo que un controlador recibe y devuelve son tipos definidos para ese fin. El bus de CQRS ([`@nestjs/cqrs`](https://docs.nestjs.com/recipes/cqrs)) es opcional. Para separar comandos y consultas basta con separar los servicios; el bus se elige cuando hay mucho manejo de eventos.

**dependency-cruiser.** Este perfil todavía no tiene plantilla de aplicación propia. Las reglas de dirección de los imports de archivos las escribe el proyecto a partir de las [plantillas de aplicación de Next.js](../../../../profiles/frontend.next-web/enforcement/README.md).

**Registrar los resultados de las comprobaciones.** Si lo envuelves así, `"$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family layers -- npx depcruise --config .dependency-cruiser.cjs src`, el resultado de cada ejecución queda en el vault. Los detalles están en [Envolver un verificador existente](../../guides/wrap-an-existing-checker.md). Los comandos del kit de esta página se escriben `"$STRATA_PYTHON" "$STRATA_KIT/…"`. En una sesión de Claude Code, el plugin define ambos valores; fuera de una sesión, `sh <plugin>/hooks/run.sh where` los muestra ([Instalación](../../getting-started/01-install.md)).

**Tarjetas que el perfil activa por defecto.** Como es un servicio con almacenamiento, la tarjeta «Solo borrado lógico» se propone ya activada en la pregunta de adopción.

**Marcadores.** El rol se deja en el JSDoc. La capa del archivo es `/** @strata:layer L2 */`, y cuando también se anota el nombre del servicio, `/** @strata:port L2-OrderQueryService */`. Qué es un marcador se explica en [Capas y nombres](../../concepts/layers-and-naming.md).
