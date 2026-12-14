---
title: Next.js · React conventions
status: ready   # draft | ready — only ready pages are published
translated_from: bb8f06cafcd6
---

# Next.js · React conventions

## Summary

This page is for anyone building web screens with Next.js and React who wants to look up which layer a component goes in and where state lives. A Next.js and React web frontend uses the profile `frontend.next-web`, an active profile with a record of its checker being run on a real project. Screen code is split into eight layers (Foundation → Contract → DataState → Primitive UI → Semantic Component → Feature Block → Route Surface → App Shell), and the flow from route to screen goes one way only: route file → `Section` → `View` → Primitive.

The most important rule is where state lives. A `Section` (Feature Block) owns the state of its use case, and it is also the Section that calls server-state hooks (DataState) directly. A `View` (Semantic Component) only receives props and renders them, and a route file only resolves params, guards authentication, sets metadata, prefetches on the server and places Sections.

dependency-cruiser blocks wrong layer direction in CI. What static analysis cannot catch (such as inline query keys and raw values in design properties) is blocked by diff rules that check **only newly added lines**. The full rules are in [React conventions](../../../profiles/frontend.next-web/docs/en/frontend-react.md), [Next.js conventions](../../../profiles/frontend.next-web/docs/en/frontend-next.md) and the [explanation of the web layers](../../../core/docs/en/architecture/frontend-web.md).

## Table

The layers each layer may refer to. Any reference outside this table is forbidden.

| Layer | May refer to |
|---|---|
| Foundation | Nothing |
| Contract | Foundation |
| DataState | Foundation, Contract |
| Primitive UI | Foundation |
| Semantic Component | Foundation, Contract, Primitive UI |
| Feature Block | Foundation, Contract, DataState, Primitive UI, Semantic Component |
| Route Surface | Foundation, Contract, DataState (server-side prefetch only), Feature Block, App Shell |
| App Shell | Foundation, Contract, DataState, Primitive UI, Semantic Component |

A component's name suffix tells you its layer.

| Suffix | Layer | Calling DataState | Router hooks |
|---|---|---|---|
| route file, `{Route}Page` | Route Surface | Server-side prefetch only | Allowed |
| `{UseCase}Section` | Feature Block | Allowed | Forbidden — the Page passes them down |
| `{UseCase}Panel` · `Dialog` · `Table` | Feature Block | Allowed | Forbidden |
| `{Domain}{Purpose}View` | Semantic Component | Forbidden | Forbidden |
| Primitive components | Primitive UI | Forbidden | Forbidden |

## Notes

**Server components and client components.** In the App Router, `page.tsx` and `layout.tsx` are server components, and a `Section` or `View` that has state and effects is a client component marked `'use client'`. Where you put `'use client'` decides whether the tree below it can hold state, so the boundary goes between Route Surface and Feature Block. Server actions are treated as a transport for DataState ([Next.js documentation](https://nextjs.org/docs/app/getting-started/server-and-client-components)).

**Prefetching in `page.tsx`.** Route Surface does not use data itself, but prefetching on the server is allowed. Call `queryClient.prefetchQuery(...)` with the key factory and DataState's query options and pass the result through `HydrationBoundary`; the Section's matching query hook then picks up that cache ([TanStack Query documentation](https://tanstack.com/query/latest/docs/framework/react/guides/advanced-ssr)). Mutation calls and client hooks are still forbidden. Client query and mutation hooks inside route files are caught on new lines by a diff rule (`no-client-datastate-in-route`).

**Forbidden suffixes and hook names.** Do not use the suffixes `Container`, `Block` or `Partial`; use `Section`. Server-state hooks take the form `use{Entity}Query` and `use{Entity}{Action}Mutation`; do not use names that start with an HTTP verb, such as `useFetch`, `useGet`, `usePost`, `usePut`, `usePatch` or `useDelete`, because HTTP verbs belong to the transport layer.

**Prop names.** Building on [React's event conventions](https://react.dev/learn/responding-to-events), name props so that the name alone tells you who owns the state, which way it flows, and whether it is a value or an action. A value the parent owns is a plain noun with no prefix (`selectedIds`), a request to change it is `on{State}Change`, an event is `on{Event}`, and a value-and-change pair shared by several children is a `{state}Control` bundle. Do not pass a setter straight through as a `set*` prop. Handlers inside a component are named `handle{Event}`, to tell them apart from the prop names passed to children (`on{Event}`).

**What stays inside a Section.** Local state, effects and hooks used only by that Section stay inside it. Extracting them into hooks is not required. Only service calls (HTTP, storage, external SDKs) and shaping logic used by two or more Sections move out.

**Checkers.** The profile has four enforcement templates. The dependency-cruiser configuration (`depcruise-layers.cjs`, `depcruise-layers.core.cjs`) reads the kit's layer rules and checks the import direction between layers; if there are many existing violations, you can freeze a baseline and block only new ones (`--ignore-known`). The diff rules script (`check-diff-rules.cjs`) does not read the layer rules; it reads only its own rule set (`diff-rules.json`) and checks the new lines of `git diff`. Because it looks only at new lines from the start, it needs no baseline. A project that keeps its existing folder structure starts from the layer map template (`layer-map.yaml.template`) and classifies its paths by role. The order of steps is in the [enforcement template guide](../../../profiles/frontend.next-web/enforcement/README.md).

**What the diff rules catch.** The default set catches hook names that start with an HTTP verb, forbidden component suffixes, an inline `queryKey` outside the key factory file, `invalidateQueries` outside a mutation hook, raw values in design properties such as spacing, font size and colour, palette classes outside Foundation, token exceptions past their deadline, and `any` on a new line. For a value computed at run time, add `@strata:computed {reason}` on the same line or the line above; for a design value used only once, add `@strata:token-exception {reason} until YYYY-MM-DD`.

**Using React without Next.** If you build React screens with a tool such as Vite, the layer and naming rules still apply. Only the parts specific to Next drop out (route files, server components, prefetching in `page.tsx`), and Route Surface becomes the router configuration and the screen's entry components. The dependency-cruiser template works the same way. There is no separate profile for such screens yet.

**A structure worth comparing.** Mapped onto the community's [Feature-Sliced Design](https://feature-sliced.design/), App Shell is app, Route Surface is pages, Feature Block is widgets and features, Semantic Component is the UI of entities, DataState is the api and model of entities and features, Primitive UI is shared/ui, and Foundation is shared/lib and config. The difference is the direction of the cut: FSD slices every layer by domain, while the kit's layers cut across domains, with domain isolation only in Feature Block and DataState.

**Cards the profile turns on by default.** Two cards come in as should cards: "Frontend layers from foundation to app shell" and "Design values come from tokens and variants".

**Recording the checker's results.** Wrap the two checks, as in `"$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family layers -- pnpm depcruise:layers`, and every run leaves its result in the vault. See [Wrap an existing checker](../../guides/wrap-an-existing-checker.md). Kit commands on this page are written `"$STRATA_PYTHON" "$STRATA_KIT/…"`. In a Claude Code session the plugin sets both values; outside a session, `sh <plugin>/hooks/run.sh where` shows them ([Install](../../getting-started/01-install.md)).
