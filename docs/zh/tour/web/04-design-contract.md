---
title: "4. 设计契约"
sidebar: { order: 4 }
status: ready   # draft | ready — 只有 ready 页面会公开
translated_from: fb4ab4af49bc
---

# 4. 设计契约

## 本课要做的事

第 1 课中配置文件添加的第二张卡片是设计契约。它约定：颜色、间距、字号从**令牌**（起了名字、集中存放在一处的设计值）中取，组件不使用任意值。学完本课，你会知道这个约定如何在代码中得到遵守，也能把确实需要的例外连同期限一起留下。

我们再加一个显示订单合计的组件，并把设计稿里的颜色和留白直接写进代码。看着第 3 课一起复制的 **diff 规则**检查从新增的行里抓出这些值，再改成令牌让它通过。

## 动手试试

### 令牌

`shop-web` 的令牌放在最底层 Foundation 中。令牌分两级：持有实际值的原始值（检查消息中称为 T1）用调色板名称命名，指向原始值的别名（T2）用**用途的含义**命名。组件只使用别名。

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

### 直接写值的组件

diff 规则只看与基准分支（`main`）的差异，所以在新分支上工作。制作合计组件时，把设计稿里看到的颜色和留白原样搬了进来。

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

每个违规都会给出文件和行号、规则名，以及应改用的写法。同一行触发了三条规则：圆角半径 `rounded-[6px]`、背景色 `bg-[#f4f5f7]`，以及样式对象里的 `color` 和 `padding`。

### 改成令牌

颜色和留白已经有别名，指向它们即可。半径令牌还没有，所以在 Foundation 中加一个，再让组件指向这个变量。

```css
/* src/foundation/tokens.css — :root 中的一行 */
  --radius-sm: 6px;
```

```tsx
<p className="rounded-[--radius-sm] bg-[var(--color-surface-default)]" style={{ color: 'var(--color-text-muted)', padding: 'var(--space-3)' }}>
```

```sh
$ git add -A && git commit -m "주문 합계: 토큰으로"
$ npm run --silent check:diff-rules
```

## 看到这些就对了

```text
✅ diff rules passed (10 added lines, 13 rules)
```

在 `tokens.css` 中加入原始值（`6px`）的那一行不会被抓。原始值只应存在于 Foundation，规则也不检查 `foundation/` 文件夹。

如果想像第 3 课那样记录结果并按等级决定是否停下，就用 `kb enforce run` 包装运行。diff 规则属于 `rules` 检查族。这个检查族从未设定过等级，所以按 `block` 判定。

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" enforce run --family rules -- npm run --silent check:diff-rules
```

```text
enforce rules: clean (block)
✅ diff rules passed (10 added lines, 13 rules)
```

## 发生了什么

- **只看新增的行。** `check-diff-rules.cjs` 只对与 `main` 的差异中新增的行应用规则。已经写死值的现有代码保持原样，这个工具让新写的代码从现在起遵守契约。
- **令牌分两级的原因**：`--gray-70` 这样的原始值是调色板名称，`--color-text-muted` 则是意图。只要组件只指向意图，深色模式或品牌变更只需改别名的值就能完成。更大的收益是，设计师、智能体和代码都用同一套词汇（别名）交流。
- **调色板类也是原始值。** 在组件里使用 Tailwind 的 `text-gray-700` 这类类名，会被另一条规则抓到。

  ```text
  src/ui/semantic/RefundNotice.tsx:2  [no-primitive-token-class] T1 (palette scale) classes are not allowed in components — use alias classes (bg-surface-*, text-*-muted …) (frontend-tokens.md). Adjust the pattern to the project's palette names
      return <p className="text-gray-700">환불은 3영업일 안에 처리됩니다.</p>;
  ```

- **规则之外的东西**：宽度、高度、位置这类布局值（`w-[320px]`）、值 `0`、指向别名变量的任意值都不会被抓。外观（颜色、文字、内边距、边框）是令牌的事，布局是布局的事。
- 本课只用了 `diff-rules.json` 的默认规则。规则在 JSON 里，脚本并不知道规则——如果调色板名称不同，就按项目修改该文件中的模式。

## 遇到问题时

确实需要的例外，在代码中加注释**标记**（以 `@strata:…` 开头的注释）留下。

| 看到的现象 | 怎么做 |
|---|---|
| 这个值真的只用一次 | 在同一行或紧邻的上一行加 `@strata:token-exception <理由> until YYYY-MM-DD`。理由为空或日期已过则无效 |
| 这个值是运行时测量的（虚拟滚动位置、测得的宽度） | 加 `@strata:computed <理由>`。没有期限。对调色板类无效 |
| `[token-exception-expiry] token-exception expired` | 例外的期限已过。把这个值提升为别名（新别名作为决策记录）或删除。这条规则会检查所有被跟踪的文件，包括未修改的行 |
| 同一个值需要用在多处 | 不要增加例外，而是创建一个别名 |
| 基准分支不是 `main` | 修改 `--base-ref <分支>`。只想检查一个未提交的文件，用 `--file <路径>` |

下面是加了例外的样子（注释的意思是“年末活动横幅颜色——在设计确定 alias 之前”）。在期限内检查会通过。

```text
// @strata:token-exception 연말 행사 배너 색 — 디자인이 alias 를 정하기 전까지 until 2030-12-31
return <p className="bg-[#ff5a00]">환불은 3영업일 안에 처리됩니다.</p>;
```

```text
✅ diff rules passed (4 added lines, 13 rules)
```

同一个例外的期限一过（把日期改成已经过去的日子就能马上确认），例外就失效，原来的违规和期限过期会一起被抓到。这是为了防止临时放着的值就此固化。

```text
❌ diff rule violations: 2

src/ui/semantic/RefundNotice.tsx:3  [no-arbitrary-color-value] Do not use raw color arbitrary values (bg-[#fff], text-[rgb(…)]) in color utilities …
src/ui/semantic/RefundNotice.tsx:2  [token-exception-expiry] token-exception expired — promote it to an alias (DEC) or remove the value (core/docs/en/conventions/strata-markers.md)
```

## 下一课

Web 课程到此结束。选择配置文件、划分层、接入检查器并设定等级、把设计值归入令牌，这一流程你都走了一遍。

- 如果也做后端，就去 [API 课程](../api/01-profile.md)。在 Kotlin · Spring 仓库中走同样的流程。
- 在实际项目中提升检查等级的步骤见[提升等级](../../guides/promote-a-grade.md)，把已在使用的检查器接入工具包的方法见[包装已有检查器](../../guides/wrap-an-existing-checker.md)。
- 设计契约的完整内容（变体轴、组合的合法性、设计稿与代码的一致）见工具包仓库中的前端设计契约文档（`core/docs/zh/architecture/frontend-design-contract.md`）。
