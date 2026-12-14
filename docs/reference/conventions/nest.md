---
title: NestJS conventions
status: ready   # draft | ready — only ready pages are published
translated_from: 19275591889e
---

# NestJS conventions

## Summary

This page is for anyone building a backend with NestJS who wants to look up how folders and files, modules and providers map onto layers and what guards the boundaries. The profile is `backend.typescript-nest`, and it is still a draft: the document and rules exist, but there is no checker template for this profile yet and no record of it being run on a real project.

Layers show up as **folders and file suffixes** under `src/<domain>/`. This holds in every TypeScript project, with or without Nest. In a Nest project the domain is also a **Nest module**, and the classes in the table below are that module's providers. NestJS's structure of modules, DI and providers resembles the JVM, so it is the stack the layers carry over to most directly, and the strongest boundary is Nest DI itself: a provider not listed in a module's `exports` cannot be injected by another module, so other domains see only a **contract** (a facade or a use case).

A project that already holds its storage and use cases in folders or file kinds of their own keeps that layout. A project that has only an entry file, an empty application module and configuration, or where every file sits in one folder, counts as having no layout and is laid out by the folders and suffixes below. Which of the two it is gets written in `.strata/layer-map.yaml` before the first edit.

The roles divide as in other languages. The Data Access Layer (L2) does plain data handling only and does not open transactions itself. The Use-Case Composition Layer (L3) combines several calls, calculates, shapes the response, and opens the transaction for anything that must be saved together.

The full rules are in the [NestJS profile document](../../../profiles/backend.typescript-nest/docs/en/backend-nest.md).

## Table

How the layers show up:

| Layer | In Nest | Example name |
|---|---|---|
| No-Dependency Component Layer (L1) | `src/kit`, and pure functions in a domain folder (no Nest imports) | `convertUnit()` |
| Shared Base Layer (LM1) | `PlatformModule` — ORM client, transaction port, configuration | `PrismaService` |
| Data Access Layer (L2), lower tier | `@Injectable()` Repository and Template in `data/` | `OrderRepository`, `OrderTemplate` |
| Data Access Layer (L2), upper tier | `@Injectable()` services in `data/` | `OrderCommandService`, `OrderQueryService` |
| Domain Coordination Layer (LM2) | `@Injectable()` Coordinator in `coordinate/` | `PaymentCoordinator` |
| Use-Case Composition Layer (L3) | `@Injectable()` CompositeService, event listeners, scheduled tasks in `*.composite-service.ts`, `*.listener.ts`, `*.task.ts` | `OrderCommandCompositeService` |
| Request Entry Layer (Route) | `@Controller()` in `*.controller.ts` | `OrderController` |

The tool that guards each boundary:

| What | Tool | Status today |
|---|---|---|
| Injecting a provider another module does not export | Module `exports` — a DI error at startup | Works — only for providers the container built. A class built with `new` is not seen |
| File import direction (controller to Repository, between domain folders, out of `kit`) | dependency-cruiser | No kit template — the project writes it, based on the Next.js template |
| Services in the same module injecting each other | Checking constructor parameter types | Not yet — review |
| Formatting, linting and types | `biome` or `eslint`+`prettier`, `tsc --noEmit` | Works |

## Notes

**Providers come from the container.** In a Nest project, Repositories, services, Coordinators and CompositeServices are all `@Injectable()` providers declared in their own domain module, and they take what they need through the constructor. Do not build them with `new` outside a module's provider definition, and do not wire by hand what the container can wire, because a class wired by hand does not show in `exports`, so nothing holds its boundary. The connection, clock, configuration and channel that come from outside at startup also come in as providers. A project without Nest keeps the same folders and suffixes as plain classes, wires them by hand in one place, the entry file, and takes file imports as the boundary.

**Module boundaries and contracts.** Do not put L2 services or Repositories in `exports`. A module exports only its contract (a facade or a use case), and other domains inject only that. Do not inject one CompositeService into another; what the two share goes down into a Coordinator in `coordinate/`. If you find you need a cycle between modules (`forwardRef`), treat it as a design signal ([circular dependency](https://docs.nestjs.com/fundamentals/circular-dependency)): turn one side into events, or lift the concern into LM2.

**Contracts must survive to runtime.** TypeScript interfaces disappear after compilation, so they cannot be DI tokens. Make a contract an abstract class, or use a token such as a `Symbol` with `@Inject()` ([custom providers](https://docs.nestjs.com/fundamentals/custom-providers)).

**Transactions.** The L2 `OrderCommandService` does not open a transaction itself; it runs with a transaction client handed in from outside. L3 opens the transaction through a transaction port. If you use a tool that carries a transaction across several services, such as `TransactionHost` from `@nestjs-cls/transactional`, make L3 the place that opens it.

**Commands and queries.** The Repository and the command and query services in `data/` are one set per entity. For reads, `OrderQueryService` puts query results straight into models (`*.model.ts`). A service may hand an entity to what calls it, and the entity stops before the controller. What a controller takes in and sends out are types defined for that purpose. A CQRS bus ([`@nestjs/cqrs`](https://docs.nestjs.com/recipes/cqrs)) is optional. Splitting services is enough to separate commands from queries; choose a bus when there is a lot of event handling.

**dependency-cruiser.** This profile has no enforcement template of its own yet. The project writes its file import direction rules based on the [Next.js enforcement template](../../../profiles/frontend.next-web/enforcement/README.md).

**Recording the checker's results.** Wrap it, as in `"$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family layers -- npx depcruise --config .dependency-cruiser.cjs src`, and every run leaves its result in the vault. See [Wrap an existing checker](../../guides/wrap-an-existing-checker.md). Kit commands on this page are written `"$STRATA_PYTHON" "$STRATA_KIT/…"`. In a Claude Code session the plugin sets both values; outside a session, `sh <plugin>/hooks/run.sh where` shows them ([Install](../../getting-started/01-install.md)).

**Cards the profile turns on by default.** Because this is a service with a store, the "Soft delete only" card is proposed already switched on in the adoption question.

**Markers.** Record the role in JSDoc. A file's layer is `/** @strata:layer L2 */`; to name the service as well, use `/** @strata:port L2-OrderQueryService */`. What markers are is explained in [Layers and names](../../concepts/layers-and-naming.md).
