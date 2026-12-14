---
title: "4. Contrat de design"
sidebar: { order: 4 }
status: ready   # draft | ready — seules les pages ready sont publiées
translated_from: fb4ab4af49bc
---

# 4. Contrat de design

## Ce que vous allez faire

La seconde carte ajoutée par le profil à la leçon 1 est le contrat de design : couleurs, espacements et tailles de police viennent des **tokens** (des valeurs de design nommées et rassemblées en un seul endroit), et les composants n'utilisent pas de valeurs arbitraires. À la fin de cette leçon, vous saurez comment cet engagement est tenu dans le code, et vous pourrez laisser, avec une échéance, une exception réellement nécessaire.

En ajoutant un composant qui affiche le total d'une commande, vous écrivez directement dans le code la couleur et la marge intérieure de la maquette. Vous regardez le contrôle des **règles de diff**, copié à la leçon 3, attraper ces valeurs dans les lignes nouvellement ajoutées, puis vous les remplacez par des tokens pour passer le contrôle.

## À vous de jouer

### Les tokens

Les tokens de `shop-web` se trouvent dans Foundation, la couche la plus basse. Les tokens sont sur deux niveaux. Une valeur brute, qui porte la valeur réelle (T1 dans les messages du contrôle), reçoit un nom de palette, et un alias qui pointe vers cette valeur brute (T2) reçoit **le sens de son usage**. Les composants n'utilisent que les alias.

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

### Un composant avec des valeurs brutes

Les règles de diff ne regardent que la différence avec la branche de référence (`main`) : travaillez donc sur une nouvelle branche. En créant le composant de total, vous avez recopié telles quelles la couleur et la marge intérieure vues sur la maquette.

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

Chaque violation indique le fichier et la ligne, le nom de la règle et ce qu'il faut utiliser à la place. Trois règles ont attrapé une même ligne : le rayon des coins `rounded-[6px]`, la couleur de fond `bg-[#f4f5f7]`, et les `color` et `padding` de l'objet de style.

### Passer aux tokens

La couleur et la marge intérieure ont déjà des alias : il suffit de pointer vers eux. Il n'existe pas encore de token de rayon : ajoutez-en un dans Foundation et faites pointer le composant vers cette variable.

```css
/* src/foundation/tokens.css — une ligne dans :root */
  --radius-sm: 6px;
```

```tsx
<p className="rounded-[--radius-sm] bg-[var(--color-surface-default)]" style={{ color: 'var(--color-text-muted)', padding: 'var(--space-3)' }}>
```

```sh
$ git add -A && git commit -m "주문 합계: 토큰으로"
$ npm run --silent check:diff-rules
```

## Ce que vous devez voir

```text
✅ diff rules passed (10 added lines, 13 rules)
```

La ligne qui a ajouté une valeur brute (`6px`) dans `tokens.css` n'est pas attrapée. Les valeurs brutes n'ont leur place que dans Foundation, et les règles ne contrôlent pas le dossier `foundation/`.

Pour consigner le résultat et s'arrêter selon le niveau, comme à la leçon 3, enveloppez la commande avec `kb enforce run`. Les règles de diff appartiennent à la famille de contrôles `rules`. Aucun niveau n'ayant été fixé pour cette famille, elle est jugée en `block`.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" enforce run --family rules -- npm run --silent check:diff-rules
```

```text
enforce rules: clean (block)
✅ diff rules passed (10 added lines, 13 rules)
```

## Ce qui s'est passé

- **Seules les nouvelles lignes sont contrôlées.** `check-diff-rules.cjs` n'applique les règles qu'aux lignes ajoutées dans la différence avec `main`. C'est un outil qui laisse tranquille le code existant où des valeurs sont déjà codées en dur, et qui fait respecter le contrat au code écrit à partir de maintenant.
- **Pourquoi deux niveaux de tokens** : une valeur brute comme `--gray-70` est un nom de palette, et `--color-text-muted` est une intention. Quand les composants ne pointent que vers des intentions, un mode sombre ou un changement de marque se règle en changeant seulement la valeur des alias. Le gain le plus important est que designers, agents et code parlent le même vocabulaire (les noms d'alias).
- **Les classes de palette sont aussi des valeurs brutes.** Utiliser dans un composant une classe Tailwind comme `text-gray-700` est attrapé par une autre règle.

  ```text
  src/ui/semantic/RefundNotice.tsx:2  [no-primitive-token-class] T1 (palette scale) classes are not allowed in components — use alias classes (bg-surface-*, text-*-muted …) (frontend-tokens.md). Adjust the pattern to the project's palette names
      return <p className="text-gray-700">환불은 3영업일 안에 처리됩니다.</p>;
  ```

- **Ce qui est hors des règles** : les valeurs de disposition comme la largeur, la hauteur ou la position (`w-[320px]`), la valeur `0`, et les valeurs arbitraires qui pointent vers une variable d'alias ne sont pas attrapées. L'apparence (couleur, typographie, marge intérieure, bordures) est l'affaire des tokens ; la disposition est l'affaire de la mise en page.
- Cette leçon n'a utilisé que les règles par défaut de `diff-rules.json`. Les règles se trouvent dans le JSON et le script ne les connaît pas — si les noms de votre palette sont différents, adaptez les motifs de ce fichier à votre projet.

## En cas de blocage

Une exception réellement nécessaire se laisse dans le code sous la forme d'un **marqueur** en commentaire (un commentaire qui commence par `@strata:…`).

| Ce que vous voyez | Que faire |
|---|---|
| La valeur n'est vraiment utilisée qu'une fois | Ajoutez `@strata:token-exception <raison> until YYYY-MM-DD` sur la même ligne ou sur la ligne juste au-dessus. Avec une raison vide ou une date dépassée, il est sans effet |
| La valeur est mesurée à l'exécution (position de défilement virtuel, largeur mesurée) | Ajoutez `@strata:computed <raison>`. Il n'a pas d'échéance. Il est sans effet sur les classes de palette |
| `[token-exception-expiry] token-exception expired` | L'échéance de l'exception est dépassée. Promouvez la valeur en alias (en consignant le nouvel alias comme décision) ou supprimez-la. Cette règle examine tous les fichiers suivis, y compris les lignes inchangées |
| La même valeur est nécessaire à plusieurs endroits | Ne multipliez pas les exceptions ; créez un alias |
| La branche de référence n'est pas `main` | Changez `--base-ref <branche>`. Pour ne contrôler qu'un seul fichier non commité, utilisez `--file <chemin>` |

Voici une exception en place (le commentaire dit « couleur de la bannière des soldes de fin d'année — jusqu'à ce que le design fixe un alias »). Tant que l'échéance n'est pas atteinte, le contrôle passe.

```text
// @strata:token-exception 연말 행사 배너 색 — 디자인이 alias 를 정하기 전까지 until 2030-12-31
return <p className="bg-[#ff5a00]">환불은 3영업일 안에 처리됩니다.</p>;
```

```text
✅ diff rules passed (4 added lines, 13 rules)
```

Une fois l'échéance de cette même exception dépassée (il suffit de remplacer la date par une date déjà passée pour le constater tout de suite), l'exception perd son effet, et la violation d'origine ainsi que l'expiration sont attrapées ensemble. C'est un mécanisme qui empêche une valeur provisoire de se figer pour de bon.

```text
❌ diff rule violations: 2

src/ui/semantic/RefundNotice.tsx:3  [no-arbitrary-color-value] Do not use raw color arbitrary values (bg-[#fff], text-[rgb(…)]) in color utilities …
src/ui/semantic/RefundNotice.tsx:2  [token-exception-expiry] token-exception expired — promote it to an alias (DEC) or remove the value (core/docs/en/conventions/strata-markers.md)
```

## Leçon suivante

Le parcours web s'arrête ici. Vous avez parcouru une fois le choix d'un profil, le découpage en couches, le branchement d'un vérificateur et le réglage de son niveau, puis le regroupement des valeurs de design en tokens.

- Si vous travaillez aussi sur un backend, passez au [parcours API](../api/01-profile.md). Il reprend le même déroulé dans un dépôt Kotlin et Spring.
- La procédure pour faire monter de niveau un contrôle dans un vrai projet se trouve dans [Faire monter de niveau](../../guides/promote-a-grade.md), et la façon de relier au kit un vérificateur que vous utilisez déjà dans [Envelopper un vérificateur existant](../../guides/wrap-an-existing-checker.md).
- Le contrat de design complet (axes de variantes, combinaisons autorisées, cohérence entre maquettes et code) se trouve dans le document du contrat de design frontend du dépôt du kit (`core/docs/fr/architecture/frontend-design-contract.md`).
