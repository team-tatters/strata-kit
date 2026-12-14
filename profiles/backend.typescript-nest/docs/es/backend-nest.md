# Backend TypeScript (NestJS) — Proyección del modelo conceptual

> Canónico: strata-kit `profiles/backend.typescript-nest/docs/es/backend-nest.md` (2026-10-29, DEC-2026-10-29-06 — la base de la disposición cambió a carpetas y sufijos de archivo el 2026-12-11, DEC-2026-12-11-09)
> Modelo conceptual: `core/docs/es/architecture/backend-cqrs.md`

## Resumen

- Las capas se expresan como **carpetas y sufijos de archivo** bajo `src/<domain>/` (una carpeta por dominio). Esto vale en cualquier proyecto TypeScript, tenga Nest o no.
- Nest es un recipiente más fuerte que se pone encima. En un proyecto Nest, el dominio es además un **módulo Nest** y las clases de abajo son sus providers. NestJS tiene una estructura de módulos, DI y providers casi idéntica a la forma de la JVM, así que es el campo donde el modelo conceptual se traslada de la manera más directa.
- Stack de referencia: NestJS, Prisma (cliente tipado) o TypeORM como ORM, `class-validator` (validación de peticiones), Jest para las pruebas. El bus CQRS (`@nestjs/cqrs`) es opcional — para la separación comando/consulta del modelo conceptual basta con separar servicios, y el bus se elige cuando hay mucho manejo de eventos.
- En un proyecto Nest, los límites los hace cumplir la DI de Nest: **un provider que no está en los `exports` del módulo no puede ser inyectado por otro módulo.** Por eso **las piezas se reciben del contenedor**: una clase conectada a mano no se ve en `exports`, y nada hace cumplir su límite. Los límites de import de archivos los hace cumplir `dependency-cruiser`, y en un proyecto sin Nest ese es el límite.

## Disposición

```
src/
  kit/                          L1 — funciones puras, códigos de error, tipos (sin imports de Nest)
  platform/                     LM1 — PrismaService (o DataSource), ayudante de transacciones, módulo de configuración
  order/
    order.module.ts             módulo: providers y exports (solo lo que se hace público)
    data/
      order.repository.ts       L2 nivel inferior — Repository que envuelve llamadas a Prisma
      order.template.ts         L2 nivel inferior — consultas complejas (SQL crudo, joins)
      order-command.service.ts  L2 nivel superior — escrituras, se ejecuta con el cliente de transacción que recibe
      order-query.service.ts    L2 nivel superior — solo lectura, devuelve resultados de joins directamente como modelo
      order.model.ts            tipos que no son entidades — modelos de lectura, tipos de estado y de resultado que el servicio pasa hacia arriba
    coordinate/                 LM2 — combinación de L2 de la misma preocupación (solo cuando hace falta)
    order-command.composite-service.ts   L3 — caso de uso
    order.listener.ts           L3 — manejo de eventos (@OnEvent)
    order.task.ts               L3 — programación (@Cron)
    order.controller.ts         Route — validación de DTO, guard de autenticación, conversión de respuesta, solo llama a composite
    dto/                        tipos de petición y respuesta que solo se usan en el camino de entrada (class-validator)
  payment/ …
```

| Capa conceptual | En Nest | Nombre |
|---|---|---|
| L1 | `src/kit`, funciones puras en la carpeta del dominio | `convertUnit()` |
| LM1 | `PlatformModule` | `PrismaService`, `TransactionHost` |
| L2 nivel inferior | Repository / Template con `@Injectable()` | `OrderRepository`, `OrderTemplate` |
| L2 nivel superior | servicios con `@Injectable()` | `OrderCommandService`, `OrderQueryService` |
| LM2 | Coordinator con `@Injectable()` | `PaymentCoordinator` |
| L3 | CompositeService / Listener / Task con `@Injectable()` | `OrderCommandCompositeService` |
| Route | `@Controller()` | `OrderController` |

- Las tres clases de cosas de `data/` (Repository y Template, servicio de comandos, servicio de consultas) son **un juego por entidad**. Cada tabla tiene su propio Repository y sus propios servicios de comandos y de consultas, que llevan el nombre de esa entidad.
- **Código existente.** Si lo que lee y escribe el almacenamiento y lo que lo llama para llevar a cabo un trabajo ya están en carpetas o tipos de archivo propios, se sigue esa disposición y no se vuelve a disponer. Si solo hay un archivo de entrada, un módulo de aplicación vacío, los tipos de contrato recibidos, configuración y herramientas de prueba, o si todos los archivos están en una sola carpeta, no hay disposición y el código se coloca según las carpetas y sufijos de arriba. Cuál de los dos casos es se anota en `.strata/layer-map.yaml` antes de la primera modificación.
- El `@Injectable()` de la tabla es para un proyecto Nest. **Sin Nest**, las mismas carpetas y sufijos de archivo se dejan como clases normales, se conectan a mano en un solo lugar (`main.ts` o el archivo de entrada) y el límite son los imports de archivos.

## Límites de módulo

```ts
// order.module.ts
@Module({
  imports: [PlatformModule, PaymentModule],
  providers: [OrderRepository, OrderTemplate, OrderCommandService, OrderQueryService, OrderCommandCompositeService, OrderFacade],
  controllers: [OrderController],
  exports: [OrderFacade],     // a los demás dominios solo se les expone el contrato (fachada) — las referencias entre L3 están prohibidas (DEC-2026-12-09-11)
})
export class OrderModule {}
```

- Repository, servicios, Coordinator y CompositeService son todos providers `@Injectable()` declarados en el módulo de su dominio (`<domain>.module.ts`), y lo que necesitan lo reciben por el constructor. No se crean con `new` fuera de las definiciones de providers del módulo, y no se conecta a mano lo que el contenedor puede conectar. Lo que llega de fuera cuando arranca la aplicación (conexiones, reloj, configuración, canales) también entra como provider: mediante un módulo dinámico que lo provee y lo exporta.
- No pongas servicios L2 ni Repositories en `exports`. Los demás dominios inyectan solo los casos de uso de este módulo (o interfaces de contrato) — un camino que se salte L2 queda bloqueado en la etapa de DI.
- Si hace falta un ciclo entre módulos (`forwardRef`), es una señal de diseño. Convierte uno de los lados en un evento, o sube la preocupación a LM2.
- La prohibición de referencias en el mismo nivel (servicio ↔ servicio) no la puede bloquear la DI porque están en el mismo módulo. Se hace cumplir con una comprobación de los destinos de inyección por constructor (véase Cumplimiento más abajo). Tampoco se inyecta un CompositeService en otro CompositeService: lo que comparten los dos se baja a un `*Coordinator` en `coordinate/`.

## Comandos y consultas

- Escritura: `OrderCommandService` no abre transacciones por su cuenta: se ejecuta con el cliente de transacción que recibe desde fuera. La transacción (`prisma.$transaction(...)`, `DataSource.transaction` de TypeORM, `TransactionHost`) la abre el caso de uso (L3) con un puerto de transacciones (DEC-2026-12-09-11).
- Lectura: `OrderQueryService` coloca los resultados de `select` y de joins directamente en un modelo (`*.model.ts`). No tiene que pasar por la entidad.
- El tipo de entidad lleva el nombre propio de la entidad (`Item`, sin sufijo `Entity` en el tipo; si el ORM exige una clase, `item.entity.ts`). Un servicio maneja entidades y puede pasarlas a quien lo llama, y la entidad se detiene antes del camino de entrada (Route). Lo que un controlador recibe y devuelve son tipos definidos para ese fin, y los tipos que solo se usan allí llevan un sufijo que distingue lo que entra de lo que sale (`Req` y `Res`, o `Params` y `Result`).

## Cumplimiento

| Qué | Herramienta |
|---|---|
| Bloquear la inyección del L2 de otro módulo | `exports` del módulo Nest (error de DI al arrancar) — solo actúa sobre los providers que construye el contenedor. Una clase creada con `new` pasa sin ser vista |
| Dirección de imports de archivos (controlador → repository prohibido, `kit` no importa nada, sin imports entre carpetas de dominio) | reglas de `dependency-cruiser` (mismo enfoque que la plantilla depcruise de `profiles/frontend.next-web/enforcement/`) |
| Sin inyección de servicios del mismo nivel | comprobación de los tipos de los parámetros del constructor — una regla personalizada de eslint o una regla por archivo de dependency-cruiser |
| Formato, lint, tipos | `biome` o `eslint`+`prettier`, `tsc --noEmit` |

## Marcadores

Se ponen en JSDoc (`core/docs/es/conventions/strata-markers.md`):

```ts
/** @strata:port L2-OrderQueryService */
@Injectable()
export class OrderQueryService { … }
```
