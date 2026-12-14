---
title: Convenciones de Next.js · React
status: ready   # draft | ready — solo se publican las páginas ready
translated_from: bb8f06cafcd6
---

# Convenciones de Next.js · React

## Resumen

Esta página es para quien construye pantallas web con Next.js y React y quiere saber en qué capa poner un componente y dónde poner el estado. Los frontends web de Next.js y React usan el perfil `frontend.next-web`. Es un perfil active, con registro de haber ejecutado los verificadores en un proyecto real. El código de pantalla se divide en ocho capas (Foundation → Contract → DataState → Primitive UI → Semantic Component → Feature Block → Route Surface → App Shell), y el flujo desde la ruta hasta la pantalla va en una sola dirección: route file → `Section` → `View` → Primitive.

La regla más importante es dónde vive el estado. `Section` (Feature Block) es la propietaria del estado de su caso de uso, y es también la Section la que llama directamente a los hooks de estado del servidor (DataState). `View` (Semantic Component) solo recibe props y dibuja, y el route file solo interpreta params, aplica la guarda de autenticación, define metadata, hace la precarga del lado del servidor y coloca la Section.

La dirección de las capas la protege dependency-cruiser en la CI, y lo que el análisis estático no puede detectar (una query key inline, valores raw en propiedades de diseño y cosas así) lo bloquean las reglas de diff, que comprueban **solo las líneas recién añadidas**. Las reglas completas están en las [convenciones de React](../../../../profiles/frontend.next-web/docs/es/frontend-react.md), las [convenciones de Next.js](../../../../profiles/frontend.next-web/docs/es/frontend-next.md) y la [explicación de las capas web](../../../../core/docs/es/architecture/frontend-web.md).

## Tabla

Estas son las capas a las que puede hacer referencia cada capa. Cualquier referencia fuera de la tabla está prohibida.

| Capa | Puede hacer referencia a |
|---|---|
| Foundation | ninguna |
| Contract | Foundation |
| DataState | Foundation, Contract |
| Primitive UI | Foundation |
| Semantic Component | Foundation, Contract, Primitive UI |
| Feature Block | Foundation, Contract, DataState, Primitive UI, Semantic Component |
| Route Surface | Foundation, Contract, DataState (solo precarga del lado del servidor), Feature Block, App Shell |
| App Shell | Foundation, Contract, DataState, Primitive UI, Semantic Component |

El sufijo del nombre del componente indica su capa.

| Sufijo | Capa | Llamar a DataState | Hooks del router |
|---|---|---|---|
| route file, `{Route}Page` | Route Surface | solo precarga del lado del servidor | permitido |
| `{UseCase}Section` | Feature Block | permitido | prohibido — los pasa la Page |
| `{UseCase}Panel` · `Dialog` · `Table` | Feature Block | permitido | prohibido |
| `{Domain}{Purpose}View` | Semantic Component | prohibido | prohibido |
| componente Primitive | Primitive UI | prohibido | prohibido |

## Notas

**Componentes de servidor y componentes de cliente.** En App Router, `page.tsx` y `layout.tsx` son componentes de servidor, y `Section` y `View`, que tienen estado y efectos, son componentes de cliente marcados con `'use client'`. Dónde se pone `'use client'` decide si el árbol que queda por debajo puede tener estado, así que la frontera se coloca entre Route Surface y Feature Block. Las server actions se consideran un medio de transporte de DataState ([documentación de Next.js](https://nextjs.org/docs/app/getting-started/server-and-client-components)).

**Precargar en `page.tsx`.** Route Surface no usa datos directamente, pero se le permite precargarlos en el servidor. Si llama a `queryClient.prefetchQuery(...)` con la factoría de keys y las opciones de consulta de DataState y pasa el resultado con `HydrationBoundary`, el mismo hook de consulta de la Section hereda esa caché ([documentación de TanStack Query](https://tanstack.com/query/latest/docs/framework/react/guides/advanced-ssr)). Las llamadas de mutación y los hooks de cliente siguen prohibidos. Los hooks de consulta y mutación de cliente dentro de un route file los detecta la regla de diff (`no-client-datastate-in-route`) en las líneas nuevas.

**Sufijos y nombres de hook prohibidos.** No se usan los sufijos `Container`, `Block` ni `Partial`; se usa `Section`. Los hooks de estado del servidor tienen la forma `use{Entity}Query` y `use{Entity}{Action}Mutation`, y no se usan nombres que empiecen por un verbo HTTP como `useFetch`, `useGet`, `usePost`, `usePut`, `usePatch` o `useDelete`. Los verbos HTTP son vocabulario de la capa de transporte.

**Nombres de props.** Partiendo de las [convenciones de eventos de React](https://react.dev/learn/responding-to-events), los props se nombran de modo que, solo con el nombre, se sepa quién es dueño del estado, en qué dirección fluye y si es un valor o una acción. Un valor que pertenece al padre es un sustantivo sin prefijo (`selectedIds`), una petición de cambio es `on{State}Change`, un evento es `on{Event}`, y un par de valor y cambio que comparten varios hijos es un paquete `{state}Control`. No se usan props `set*` que pasan el setter tal cual. Los handlers dentro del componente se llaman `handle{Event}`, para distinguirlos del nombre del prop que se pasa al hijo (`on{Event}`).

**Qué va dentro de la Section.** El estado local, los efectos y los hooks que solo usa esa Section van dentro de la Section. Sacarlos a un hook no es obligatorio. Lo único que se saca fuera son las llamadas a servicios (HTTP, almacenamiento, SDK externos) y la lógica de transformación que usan dos o más Sections.

**Verificadores.** El perfil tiene cuatro plantillas de aplicación. La configuración de dependency-cruiser (`depcruise-layers.cjs`, `depcruise-layers.core.cjs`) lee las reglas de capas del kit y comprueba la dirección de los imports entre capas; si hay muchas infracciones existentes, puedes fijar una línea base y bloquear solo las nuevas (`--ignore-known`). El script de reglas de diff (`check-diff-rules.cjs`) no lee las reglas de capas: solo lee su propio conjunto de reglas (`diff-rules.json`) y comprueba las líneas nuevas de `git diff`. Como desde el principio solo mira las líneas nuevas, no necesita línea base. Los proyectos que conservan su estructura de carpetas existente parten de la plantilla de mapa de capas (`layer-map.yaml.template`) y clasifican las rutas por rol. El orden de aplicación está en la [guía de plantillas de aplicación](../../../../profiles/frontend.next-web/enforcement/README.md).

**Lo que detectan las reglas de diff.** El conjunto por defecto detecta nombres de hook que empiezan por un verbo HTTP, sufijos de componente prohibidos, `queryKey` inline fuera de los archivos de factoría de keys, `invalidateQueries` fuera de los hooks de mutation, valores raw en propiedades de diseño como espaciado, tamaño de letra o color, clases de paleta fuera de Foundation, excepciones de token caducadas y `any` en líneas nuevas. A un valor que se calcula en tiempo de ejecución se le añade `@strata:computed {motivo}` en la misma línea o en la inmediatamente superior, y a un valor de diseño de uso único, `@strata:token-exception {motivo} until YYYY-MM-DD`.

**Cuando usas React sin Next.** Si construyes pantallas de React con una herramienta como Vite, las reglas de capas y de nombres se aplican igual. Solo desaparecen las partes propias de Next (route file, componentes de servidor, precarga en `page.tsx`), y Route Surface pasa a ser la configuración del router y los componentes de entrada a cada pantalla. La plantilla de dependency-cruiser también puede usarse de la misma forma. Todavía no hay un perfil propio para este tipo de pantallas.

**Una estructura con la que comparar.** Si se hace corresponder con [Feature-Sliced Design](https://feature-sliced.design/), de la comunidad, App Shell es app, Route Surface es pages, Feature Block es widgets y features, Semantic Component es la parte de pantalla de entities, DataState es la api y el model de entities y features, Primitive UI es shared/ui y Foundation es shared/lib y config. La diferencia está en la dirección del corte. FSD corta todas las capas por dominio; las capas de este kit atraviesan los dominios, y el aislamiento por dominio solo se hace en Feature Block y DataState.

**Tarjetas que el perfil activa por defecto.** Entran dos tarjetas como should: «Capas de frontend desde la base hasta el shell de la aplicación» y «Los valores de diseño vienen de tokens y variantes».

**Registrar los resultados de las comprobaciones.** Si envuelves las dos comprobaciones así, `"$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family layers -- pnpm depcruise:layers`, el resultado de cada ejecución queda en el vault. Los detalles están en [Envolver un verificador existente](../../guides/wrap-an-existing-checker.md). Los comandos del kit de esta página se escriben `"$STRATA_PYTHON" "$STRATA_KIT/…"`. En una sesión de Claude Code, el plugin define ambos valores; fuera de una sesión, `sh <plugin>/hooks/run.sh where` los muestra ([Instalación](../../getting-started/01-install.md)).
