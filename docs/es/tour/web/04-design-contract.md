---
title: "4. Contrato de diseño"
sidebar: { order: 4 }
status: ready   # draft | ready — solo se publican las páginas ready
translated_from: fb4ab4af49bc
---

# 4. Contrato de diseño

## Qué harás en esta lección

La segunda tarjeta que añadió el perfil en la lección 1 es el contrato de diseño. Es el compromiso de que colores,
espaciados y tamaños de letra salen de **tokens** (valores de diseño con nombre, reunidos en un solo lugar) y de que los
componentes no usan valores arbitrarios. Al terminar esta lección sabrás cómo se cumple ese compromiso en el código y
podrás dejar, con fecha límite, una excepción que de verdad haga falta.

Al añadir un componente que muestra el total de un pedido, escribes directamente en el código el color y el margen
interior de la maqueta. Verás cómo la comprobación de **reglas de diff** que copiaste en la lección 3 detecta esos
valores en las líneas recién añadidas, y luego los cambiarás por tokens para que pase.

## Pruébalo

### Tokens

Los tokens de `shop-web` están en Foundation, la capa más baja. Los tokens tienen dos niveles. El valor primitivo, que
contiene el valor real (T1 en los mensajes de la comprobación), lleva un nombre de paleta, y el alias que apunta a ese
valor primitivo (T2) lleva **el significado de su uso**. Los componentes solo usan alias.

```css
/* src/foundation/tokens.css */
:root {
  --blue-60: #2f6fde;
  --gray-10: #f4f5f7;
  --gray-70: #4a4f57;
  --space-2: 8px;
  --space-3: 12px;

  --color-surface-default: var(--gray-10);
  --color-text-muted: var(--gray-70);
  --color-action-primary-bg: var(--blue-60);
}
```

### Un componente con valores escritos a mano

Las reglas de diff solo miran la diferencia con la rama base (`main`), así que trabaja en una rama nueva. Al crear el
componente del total, copias tal cual el color y el margen que viste en la maqueta.

```sh
$ git checkout -b order-total
```

```tsx
// src/ui/semantic/OrderTotal.tsx
import { formatWon } from '../../foundation/money.util';

export function OrderTotal({ amount }: { amount: number }) {
  return (
    <p className="rounded-[6px] bg-[#f4f5f7]" style={{ color: '#4a4f57', padding: '12px' }}>
      합계 {formatWon(amount)}
    </p>
  );
}
```

```sh
$ git add -A && git commit -m "주문 합계"
$ npm run --silent check:diff-rules
```

```text
❌ diff rule violations: 3

src/ui/semantic/OrderTotal.tsx:5  [no-arbitrary-design-value] Do not use raw arbitrary values in spacing, font size, line height, radius, shadow or z-index utilities — use an alias token class or a variable reference (p-[--space-3], p-(--space-3), p-[var(--space-3)]) …
    <p className="rounded-[6px] bg-[#f4f5f7]" style={{ color: '#4a4f57', padding: '12px' }}>
src/ui/semantic/OrderTotal.tsx:5  [no-arbitrary-color-value] Do not use raw color arbitrary values (bg-[#fff], text-[rgb(…)]) in color utilities — use an alias color class or bg-[var(--…)] …
    <p className="rounded-[6px] bg-[#f4f5f7]" style={{ color: '#4a4f57', padding: '12px' }}>
src/ui/semantic/OrderTotal.tsx:5  [no-raw-style-value] Do not use raw values for design properties of a style object (color, margin/padding/gap, fontSize/lineHeight, borderRadius, boxShadow, zIndex) — use 'var(--…)' or a token constant. …
    <p className="rounded-[6px] bg-[#f4f5f7]" style={{ color: '#4a4f57', padding: '12px' }}>
```

Cada infracción indica el archivo y la línea, el nombre de la regla y qué usar en su lugar. Una sola línea activó tres
reglas: el radio de las esquinas `rounded-[6px]`, el color de fondo `bg-[#f4f5f7]` y los `color` y `padding` del objeto
de estilo.

### Cambiar a tokens

El color y el margen ya tienen alias, así que basta con apuntar a ellos. Todavía no hay token de radio, así que añade
uno en Foundation y haz que el componente apunte a esa variable.

```css
/* src/foundation/tokens.css — una línea dentro de :root */
  --radius-sm: 6px;
```

```tsx
<p className="rounded-[--radius-sm] bg-[var(--color-surface-default)]" style={{ color: 'var(--color-text-muted)', padding: 'var(--space-3)' }}>
```

```sh
$ git add -A && git commit -m "주문 합계: 토큰으로"
$ npm run --silent check:diff-rules
```

## Qué deberías ver

```text
✅ diff rules passed (10 added lines, 13 rules)
```

La línea que añadió un valor primitivo (`6px`) a `tokens.css` no se detecta. Los valores primitivos solo deben estar en
Foundation, y las reglas tampoco comprueban la carpeta `foundation/`.

Para registrar el resultado y detenerse según el grado, como en la lección 3, envuélvelo con `kb enforce run`. Las
reglas de diff pertenecen a la familia de reglas `rules`. Como nunca se fijó un grado para esta familia, se juzga como
`block`.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" enforce run --family rules -- npm run --silent check:diff-rules
```

```text
enforce rules: clean (block)
✅ diff rules passed (10 added lines, 13 rules)
```

## Qué ha pasado

- **Solo se miran las líneas nuevas.** `check-diff-rules.cjs` aplica las reglas solo a las líneas añadidas en la
  diferencia con `main`. Deja tranquilo el código existente que ya tiene valores incrustados y hace que el código que se
  escribe a partir de ahora cumpla el contrato.
- **Por qué los tokens tienen dos niveles**: un valor primitivo como `--gray-70` es un nombre de paleta, y
  `--color-text-muted` es una intención. Si los componentes solo apuntan a intenciones, un modo oscuro o un cambio de
  marca se resuelve cambiando solo los valores de los alias. La ganancia mayor es que diseñadores, agentes y código
  hablan con el mismo vocabulario (los nombres de alias).
- **Las clases de paleta también son valores primitivos.** Si usas en un componente una clase de Tailwind como
  `text-gray-700`, la detecta otra regla.

  ```text
  src/ui/semantic/RefundNotice.tsx:2  [no-primitive-token-class] T1 (palette scale) classes are not allowed in components — use alias classes (bg-surface-*, text-*-muted …) (frontend-tokens.md). Adjust the pattern to the project's palette names
      return <p className="text-gray-700">환불은 3영업일 안에 처리됩니다.</p>;
  ```

- **Lo que queda fuera de las reglas**: los valores de colocación como anchura, altura y posición (`w-[320px]`), el valor
  `0` y los valores arbitrarios que apuntan a una variable de alias no se detectan. La apariencia (color, tipografía,
  margen interior, bordes) es trabajo de los tokens; la colocación es trabajo del layout.
- Esta lección solo usó las reglas por defecto de `diff-rules.json`. Las reglas están en el JSON y el script no sabe nada
  de ellas: si los nombres de tu paleta son otros, ajusta los patrones de ese archivo a tu proyecto.

## Si te atascas

Una excepción que de verdad haga falta se deja en el código como **marcador** de comentario (un comentario que empieza
por `@strata:…`).

| Lo que ves | Qué hacer |
|---|---|
| El valor de verdad solo se usa una vez | Pon `@strata:token-exception <motivo> until YYYY-MM-DD` en la misma línea o en la inmediatamente superior. Si el motivo está vacío o la fecha ya pasó, no tiene efecto |
| Es un valor que se mide en ejecución (posición de un scroll virtual, una anchura medida) | Pon `@strata:computed <motivo>`. No tiene fecha límite. No tiene efecto sobre las clases de paleta |
| `[token-exception-expiry] token-exception expired` | La fecha límite de la excepción ya pasó. Convierte ese valor en un alias (registrando el nuevo alias como decisión) o bórralo. Esta regla mira todos los archivos versionados, incluidas las líneas que no cambiaron |
| Necesitas el mismo valor en varios sitios | No multipliques las excepciones; crea un alias |
| La rama base no es `main` | Cambia `--base-ref <rama>`. Para mirar un solo archivo sin commit, usa `--file <ruta>` |

Así se ve una excepción puesta (el comentario dice, en español: "color del banner de la campaña de fin de año — hasta
que diseño defina un alias"). Mientras esté dentro de su fecha límite, la comprobación pasa.

```text
// @strata:token-exception 연말 행사 배너 색 — 디자인이 alias 를 정하기 전까지 until 2030-12-31
return <p className="bg-[#ff5a00]">환불은 3영업일 안에 처리됩니다.</p>;
```

```text
✅ diff rules passed (4 added lines, 13 rules)
```

Cuando pasa la fecha límite de esa misma excepción (se comprueba enseguida cambiando la fecha por una ya pasada), la excepción pierde su efecto y se detectan a la vez la infracción
original y el vencimiento. Es un mecanismo para que un valor puesto de forma provisional no se quede para siempre.

```text
❌ diff rule violations: 2

src/ui/semantic/RefundNotice.tsx:3  [no-arbitrary-color-value] Do not use raw color arbitrary values (bg-[#fff], text-[rgb(…)]) in color utilities …
src/ui/semantic/RefundNotice.tsx:2  [token-exception-expiry] token-exception expired — promote it to an alias (DEC) or remove the value (core/docs/en/conventions/strata-markers.md)
```

## Siguiente lección

Aquí termina el curso web. Has recorrido una vez todo el flujo: elegir un perfil, dividir las capas, conectar un
verificador y fijar su grado, y agrupar los valores de diseño en tokens.

- Si también trabajas en backend, ve al [curso de API](../api/01-profile.md). Hace el mismo recorrido en un repositorio
  Kotlin y Spring.
- El procedimiento para subir el grado de una comprobación en un proyecto real está en
  [Ascender de grado](../../guides/promote-a-grade.md), y cómo conectar al kit un verificador que ya usas, en
  [Envolver un verificador existente](../../guides/wrap-an-existing-checker.md).
- El contenido completo del contrato de diseño (ejes de variantes, qué combinaciones son válidas, coherencia entre la
  maqueta y el código) está en el documento del contrato de diseño de frontend del repositorio del kit
  (`core/docs/es/architecture/frontend-design-contract.md`).
