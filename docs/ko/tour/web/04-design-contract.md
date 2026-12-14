---
title: "4. 디자인 계약"
sidebar: { order: 4 }
status: ready   # draft | ready — ready 만 공개된다
---

# 4. 디자인 계약

## 이 레슨에서 할 일

1 레슨에서 프로필이 더한 두 번째 카드는 디자인 계약입니다. 색·간격·글자 크기는 **토큰**(이름을 붙여 한곳에 모아 둔
디자인 값)에서 가져오고, 컴포넌트는 임의 값을 쓰지 않는다는 약속입니다. 이 레슨을 마치면 그 약속이 코드에서 어떻게
지켜지는지 알고, 정말 필요한 예외를 기한과 함께 남길 수 있습니다.

주문 합계를 보여 주는 컴포넌트를 하나 더하면서 시안의 색과 여백을 코드에 바로 적어 봅니다. 3 레슨에서 함께 복사해 둔
**diff 규칙** 검사가 새로 더한 줄에서 그 값을 잡아내는 것을 보고, 토큰으로 바꿔 통과시킵니다.

## 해 보기

### 토큰

`shop-web` 의 토큰은 가장 아래 층인 Foundation 에 있습니다. 토큰은 두 단입니다. 실제 값을 가진 원값(검사 메시지에서는
T1)에는 팔레트 이름을, 그 원값을 가리키는 별칭(T2)에는 **쓰임새의 뜻**을 붙입니다. 컴포넌트는 별칭만 씁니다.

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

### 값을 바로 적은 컴포넌트

diff 규칙은 기준 브랜치(`main`)와의 차이만 보므로 새 브랜치에서 작업합니다. 합계 컴포넌트를 만들면서 시안에서 본
색과 여백을 그대로 옮겨 적었습니다.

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

위반마다 파일과 줄, 규칙 이름, 대신 쓸 방법이 나옵니다. 한 줄에서 세 규칙이 걸렸습니다. 모서리 반경 `rounded-[6px]`,
배경색 `bg-[#f4f5f7]`, 그리고 스타일 객체의 `color`·`padding` 입니다.

### 토큰으로 바꾸기

색과 여백은 이미 별칭이 있으니 그것을 가리키면 됩니다. 반경 토큰은 아직 없으니 Foundation 에 하나 더하고, 컴포넌트가
그 변수를 가리키게 고칩니다.

```css
/* src/foundation/tokens.css — :root 안에 한 줄 */
  --radius-sm: 6px;
```

```tsx
<p className="rounded-[--radius-sm] bg-[var(--color-surface-default)]" style={{ color: 'var(--color-text-muted)', padding: 'var(--space-3)' }}>
```

```sh
$ git add -A && git commit -m "주문 합계: 토큰으로"
$ npm run --silent check:diff-rules
```

## 이렇게 보이면 된 것

```text
✅ diff rules passed (10 added lines, 13 rules)
```

`tokens.css` 에 원값(`6px`)을 더한 줄은 걸리지 않습니다. 원값은 Foundation 에만 있어야 하고, 규칙도 `foundation/`
폴더는 검사하지 않습니다.

3 레슨처럼 결과를 기록하고 등급에 따라 멈추게 하려면 `kb enforce run` 으로 감싸서 돌립니다. diff 규칙은 `rules` 검사
묶음에 속합니다. 이 묶음의 등급을 정한 적이 없으니 `block` 으로 판정됩니다.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" enforce run --family rules -- npm run --silent check:diff-rules
```

```text
enforce rules: clean (block)
✅ diff rules passed (10 added lines, 13 rules)
```

## 무슨 일이 일어났나

- **새 줄만 봅니다.** `check-diff-rules.cjs` 는 `main` 과의 차이에서 더해진 줄에만 규칙을 적용합니다. 이미 값이 박혀
  있는 기존 코드는 그대로 두고, 새로 쓰는 코드부터 계약을 지키게 하는 도구입니다.
- **토큰을 두 단으로 나누는 이유**: `--gray-70` 같은 원값은 팔레트 이름이고, `--color-text-muted` 는 의도입니다. 컴포넌트가
  의도만 가리키면, 다크 모드나 브랜드 변경은 별칭의 값만 바꿔서 끝납니다. 디자이너·에이전트·코드가 같은 어휘(별칭
  이름)로 말하게 되는 것이 더 큰 이득입니다.
- **팔레트 클래스도 원값입니다.** Tailwind 의 `text-gray-700` 같은 클래스를 컴포넌트에 쓰면 다른 규칙이 잡습니다.

  ```text
  src/ui/semantic/RefundNotice.tsx:2  [no-primitive-token-class] T1 (palette scale) classes are not allowed in components — use alias classes (bg-surface-*, text-*-muted …) (frontend-tokens.md). Adjust the pattern to the project's palette names
      return <p className="text-gray-700">환불은 3영업일 안에 처리됩니다.</p>;
  ```

- **규칙 밖인 것**: 너비·높이·위치 같은 배치 값(`w-[320px]`), 값 `0`, 별칭 변수를 가리키는 임의 값은 잡지 않습니다.
  외형(색·글자·안쪽 여백·테두리)은 토큰의 일이고, 배치는 레이아웃의 일이기 때문입니다.
- 이 레슨은 `diff-rules.json` 의 기본 규칙만 썼습니다. 규칙은 JSON 에 있고 스크립트는 규칙을 모릅니다 — 팔레트 이름이
  다르면 그 파일의 패턴을 프로젝트에 맞게 고칩니다.

## 막히면

정말 필요한 예외는 코드에 주석 **마커**(`@strata:…` 로 시작하는 주석)를 달아 남깁니다.

| 보이는 것 | 할 일 |
|---|---|
| 정말로 한 번만 쓰는 값이다 | 같은 줄이나 바로 윗줄에 `@strata:token-exception <이유> until YYYY-MM-DD` 를 답니다. 이유가 비었거나 날짜가 지나면 효과가 없습니다 |
| 실행 중에 재는 값이다(가상 스크롤 위치, 측정한 너비) | `@strata:computed <이유>` 를 답니다. 기한이 없습니다. 팔레트 클래스에는 효과가 없습니다 |
| `[token-exception-expiry] token-exception expired` | 예외의 기한이 지났습니다. 그 값을 별칭으로 올리거나(새 별칭은 결정으로 기록) 지웁니다. 이 규칙은 바뀌지 않은 줄까지 모든 추적 파일을 봅니다 |
| 같은 값이 여러 곳에 필요하다 | 예외를 늘리지 말고 별칭을 하나 만듭니다 |
| 기준 브랜치가 `main` 이 아니다 | `--base-ref <브랜치>` 를 바꿉니다. 커밋하지 않은 한 파일만 보려면 `--file <경로>` |

예외를 단 모습입니다. 기한 안이면 검사가 통과합니다.

```text
// @strata:token-exception 연말 행사 배너 색 — 디자인이 alias 를 정하기 전까지 until 2030-12-31
return <p className="bg-[#ff5a00]">환불은 3영업일 안에 처리됩니다.</p>;
```

```text
✅ diff rules passed (4 added lines, 13 rules)
```

같은 예외의 기한이 지나면(날짜를 이미 지난 날로 바꿔 보면 바로 확인됩니다) 예외가 효력을 잃어, 원래 위반과 기한 만료가 함께 잡힙니다. 임시로 둔 값이 그대로 굳지
않게 하는 장치입니다.

```text
❌ diff rule violations: 2

src/ui/semantic/RefundNotice.tsx:3  [no-arbitrary-color-value] Do not use raw color arbitrary values (bg-[#fff], text-[rgb(…)]) in color utilities …
src/ui/semantic/RefundNotice.tsx:2  [token-exception-expiry] token-exception expired — promote it to an alias (DEC) or remove the value (core/docs/en/conventions/strata-markers.md)
```

## 다음 레슨

웹 코스는 여기까지입니다. 프로필을 고르고, 레이어를 나누고, 검사기를 붙여 등급을 정하고, 디자인 값을 토큰으로 묶는
흐름을 한 번씩 해 봤습니다.

- 백엔드도 다룬다면 [API 코스](../api/01-profile.md)로 갑니다. 같은 흐름을 Kotlin·Spring 저장소에서 합니다.
- 검사 등급을 실제 프로젝트에서 올리는 절차는 [등급 올리기](../../guides/promote-a-grade.md)에, 이미 쓰고 있는 검사기를
  키트에 잇는 법은 [기존 검사기 감싸기](../../guides/wrap-an-existing-checker.md)에 있습니다.
- 디자인 계약의 전체 내용(변형 축, 조합의 합법성, 시안과 코드의 정합)은 키트 저장소의 프론트엔드 디자인 계약 문서
  (`core/docs/ko/architecture/frontend-design-contract.md`)에 있습니다.
