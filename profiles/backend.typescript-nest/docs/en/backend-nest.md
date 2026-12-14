# Backend TypeScript (NestJS) — Projection of the Conceptual Model

> Canonical: strata-kit `profiles/backend.typescript-nest/docs/en/backend-nest.md` (2026-10-29, DEC-2026-10-29-06 — the base of the layout changed to folders and file suffixes on 2026-12-11, DEC-2026-12-11-09)
> Conceptual model: `core/docs/en/architecture/backend-cqrs.md`

## Summary

- The layers show up as **folders and file suffixes** under `src/<domain>/` (one folder per domain). This holds in every TypeScript project, with or without Nest.
- Nest is a stronger vessel laid on top of that. In a Nest project the domain is also a **Nest module**, and the classes below are its providers. NestJS has a module / DI / provider structure almost identical to the JVM shape, so it is the camp where the conceptual model transfers most directly.
- Reference stack: NestJS, Prisma (typed client) or TypeORM as the ORM, `class-validator` (request validation), Jest for tests. The CQRS bus (`@nestjs/cqrs`) is optional — separating services is enough for the command/query split of the conceptual model, and you choose the bus when there is a lot of event handling.
- In a Nest project boundaries are enforced by Nest DI: **a provider that is not in the module's `exports` cannot be injected by another module.** That is why **providers come from the container** — a class wired by hand does not show in `exports`, so nothing holds its boundary. File import boundaries are enforced by `dependency-cruiser`, and in a project without Nest that is the boundary.

## Layout

```
src/
  kit/                          L1 — pure functions, error codes, types (no Nest imports)
  platform/                     LM1 — PrismaService (or DataSource), transaction helper, config module
  order/
    order.module.ts             module: providers and exports (only what is made public)
    data/
      order.repository.ts       L2 lower tier — Repository wrapping Prisma calls
      order.template.ts         L2 lower tier — complex queries (raw SQL, joins)
      order-command.service.ts  L2 upper tier — writes, runs with the transaction client it is handed
      order-query.service.ts    L2 upper tier — read-only, returns join results directly as models
      order.model.ts            types that are not entities — read models, state and result types a service hands upward
    coordinate/                 LM2 — combines L2 for the same concern (only when needed)
    order-command.composite-service.ts   L3 — use case
    order.listener.ts           L3 — event handling (@OnEvent)
    order.task.ts               L3 — scheduling (@Cron)
    order.controller.ts         Route — DTO validation, auth guard, response conversion, calls only composite
    dto/                        request and response types used only at the way in (class-validator)
  payment/ …
```

| Conceptual layer | In Nest | Name |
|---|---|---|
| L1 | `src/kit`, pure functions in a domain folder | `convertUnit()` |
| LM1 | `PlatformModule` | `PrismaService`, `TransactionHost` |
| L2 lower tier | `@Injectable()` Repository / Template | `OrderRepository`, `OrderTemplate` |
| L2 upper tier | `@Injectable()` services | `OrderCommandService`, `OrderQueryService` |
| LM2 | `@Injectable()` Coordinator | `PaymentCoordinator` |
| L3 | `@Injectable()` CompositeService / Listener / Task | `OrderCommandCompositeService` |
| Route | `@Controller()` | `OrderController` |

- The three kinds in `data/` (Repository and Template, command service, query service) are **one set per entity**. Every table has its own Repository and its own command and query services, named after that entity.
- **Code that is already there.** When something that reads or writes a store and something that carries out a piece of work by calling it are already held in folders or file kinds of their own, follow that layout and do not re-lay it. When the project holds only an entry file, an empty application module, the contract types it was given, configuration and test tooling, or when every file sits in one folder, it has no layout, and code is laid out by the folders and suffixes above. Write which of the two it is in `.strata/layer-map.yaml` before the first edit.
- `@Injectable()` in the table is for a Nest project. **Without Nest**, keep the same folders and file suffixes as plain classes, wire them by hand in one place (`main.ts` or the entry file), and take file imports as the boundary.

## Module Boundaries

```ts
// order.module.ts
@Module({
  imports: [PlatformModule, PaymentModule],
  providers: [OrderRepository, OrderTemplate, OrderCommandService, OrderQueryService, OrderCommandCompositeService, OrderFacade],
  controllers: [OrderController],
  exports: [OrderFacade],     // other domains see only the contract (facade) — references between L3s are forbidden (DEC-2026-12-09-11)
})
export class OrderModule {}
```

- Repositories, services, Coordinators and CompositeServices are all `@Injectable()` providers declared in their own domain module (`<domain>.module.ts`), and they take what they need through the constructor. Do not build them with `new` outside a module's provider definition, and do not wire by hand what the container can wire. What comes from outside when the application starts (a connection, a clock, configuration, a channel) also comes in as a provider — through a dynamic module that provides and exports it.
- Do not put L2 services or Repositories in `exports`. Other domains inject only this module's use cases (or contract interfaces) — a path that skips L2 is blocked at the DI stage.
- If a cycle between modules (`forwardRef`) becomes necessary, that is a design signal. Turn one side into an event, or raise the concern to LM2.
- The ban on same-tier references (service ↔ service) cannot be blocked by DI because they are in the same module. Keep it with a check on constructor injection targets (see Enforcement below). Do not inject one CompositeService into another either — what the two share goes down into a `*Coordinator` in `coordinate/`.

## Commands and Queries

- Writes: `OrderCommandService` does not open a transaction itself; it runs with a transaction client handed in from outside. The use case (L3) opens the transaction (`prisma.$transaction(...)`, TypeORM `DataSource.transaction`, `TransactionHost`) through a transaction port (DEC-2026-12-09-11).
- Reads: `OrderQueryService` puts `select` and join results directly into models (`*.model.ts`). It does not have to pass through the entity.
- The entity type carries the entity's own name (`Item` — no `Entity` suffix on the type; `item.entity.ts` when the ORM requires a class). A service works on the entity and may hand it to what calls it, and the entity stops before the way in (Route). What a controller takes in and sends out are types defined for that purpose, and a type used only there carries a suffix that tells what comes in from what goes out (`Req` and `Res`, or `Params` and `Result`).

## Enforcement

| What | Tool |
|---|---|
| Blocking injection of another module's L2 | Nest module `exports` (DI error at startup) — it applies only to providers the container built. A class built with `new` passes unseen |
| File import direction (controller → repository forbidden, `kit` imports nothing, no imports between domain folders) | `dependency-cruiser` rules (same approach as the depcruise template in `profiles/frontend.next-web/enforcement/`) |
| No injection of same-tier services | check on constructor parameter types — a custom eslint rule or a file-level rule in dependency-cruiser |
| Format, lint, types | `biome` or `eslint`+`prettier`, `tsc --noEmit` |

## Markers

Put them in JSDoc (`core/docs/en/conventions/strata-markers.md`):

```ts
/** @strata:port L2-OrderQueryService */
@Injectable()
export class OrderQueryService { … }
```
