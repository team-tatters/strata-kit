---
title: Next.js · React 约定
status: ready   # draft | ready — 只有 ready 页面会公开
translated_from: bb8f06cafcd6
---

# Next.js · React 约定

## 摘要

这是为用 Next.js·React 编写网页界面的人准备的查阅页：组件放在哪一层，状态放在哪里。Next.js·React Web 前端使用配置文件（profile）`frontend.next-web`，这是一个在真实项目中跑过检查器、有记录的 active 配置文件。界面代码分为八层（Foundation → Contract → DataState → Primitive UI → Semantic Component → Feature Block → Route Surface → App Shell），从路由到界面只沿一个方向流动：route file → `Section` → `View` → Primitive。

最重要的规则是状态的位置。`Section`（Feature Block）是自己用例状态的所有者，直接调用服务端状态钩子（DataState）的也是 Section。`View`（Semantic Component）只接收 props 并渲染，route file 只做 params 解析、认证守卫、metadata、服务端预取，以及放置 Section。

层的方向由 dependency-cruiser 在 CI 中守住；静态分析抓不到的东西（内联 query key、设计属性的原始值之类）则由 diff 规则**只检查新增的行**来拦截。完整规则见 [React 约定](../../../../profiles/frontend.next-web/docs/zh/frontend-react.md)、[Next.js 约定](../../../../profiles/frontend.next-web/docs/zh/frontend-next.md)和 [Web 分层说明](../../../../core/docs/zh/architecture/frontend-web.md)。

## 表

每一层可以引用的层如下。表外的引用一律禁止。

| 层 | 可引用的层 |
|---|---|
| Foundation | 无 |
| Contract | Foundation |
| DataState | Foundation, Contract |
| Primitive UI | Foundation |
| Semantic Component | Foundation, Contract, Primitive UI |
| Feature Block | Foundation, Contract, DataState, Primitive UI, Semantic Component |
| Route Surface | Foundation, Contract, DataState（只限服务端预取）, Feature Block, App Shell |
| App Shell | Foundation, Contract, DataState, Primitive UI, Semantic Component |

组件名的后缀说明了它所在的层。

| 后缀 | 层 | 调用 DataState | 路由钩子 |
|---|---|---|---|
| route file, `{Route}Page` | Route Surface | 只限服务端预取 | 允许 |
| `{UseCase}Section` | Feature Block | 允许 | 禁止——由 Page 传入 |
| `{UseCase}Panel` · `Dialog` · `Table` | Feature Block | 允许 | 禁止 |
| `{Domain}{Purpose}View` | Semantic Component | 禁止 | 禁止 |
| Primitive 组件 | Primitive UI | 禁止 | 禁止 |

## 补充

**服务端组件与客户端组件。** 在 App Router 中，`page.tsx` 和 `layout.tsx` 是服务端组件，带有状态和副作用的 `Section`·`View` 是标了 `'use client'` 的客户端组件。`'use client'` 放在哪里，决定了它下面的树能否拥有状态，因此把边界放在 Route Surface 与 Feature Block 之间。服务端操作（server action）被视为 DataState 的传输手段（[Next.js 文档](https://nextjs.org/docs/app/getting-started/server-and-client-components)）。

**在 `page.tsx` 中预取。** Route Surface 不直接使用数据，但允许在服务端预先取好。用 key 工厂和 DataState 的查询选项调用 `queryClient.prefetchQuery(...)`，再把结果交给 `HydrationBoundary`，Section 中相同的查询钩子就会接上这份缓存（[TanStack Query 文档](https://tanstack.com/query/latest/docs/framework/react/guides/advanced-ssr)）。变更调用和客户端钩子仍然禁止。route 文件中的客户端查询、变更钩子，由 diff 规则（`no-client-datastate-in-route`）在新行中拦下。

**禁止的后缀和钩子名。** 不用 `Container`、`Block`、`Partial` 后缀，而用 `Section`。服务端状态钩子采用 `use{Entity}Query`、`use{Entity}{Action}Mutation` 的形式，不用 `useFetch`、`useGet`、`usePost`、`usePut`、`usePatch`、`useDelete` 这类以 HTTP 动词开头的名字，因为 HTTP 动词属于传输层的词汇。

**Props 命名。** 以 [React 事件惯例](https://react.dev/learn/responding-to-events)为基础，让人只看 prop 名就能知道谁拥有状态、朝哪个方向流动、是值还是行为。父组件拥有的值用不带前缀的名词（`selectedIds`），变更请求用 `on{State}Change`，事件用 `on{Event}`，多个子组件共用的值与变更对则打包为 `{state}Control`。不使用直接传递 setter 的 `set*` prop。组件内部的处理函数命名为 `handle{Event}`，与传给子组件的 prop 名（`on{Event}`）区分开。

**放在 Section 里的东西。** 局部状态、副作用、只有该 Section 使用的钩子都放在 Section 内部，并不强制抽成钩子。需要抽到外面的只有服务调用（HTTP、存储、外部 SDK），以及两个以上 Section 共用的加工逻辑。

**检查器。** 配置文件的执行模板有四个。dependency-cruiser 配置（`depcruise-layers.cjs`、`depcruise-layers.core.cjs`）读取工具包的层规则，检查层与层之间的 import 方向；已有违规很多时，可以固定基线、只拦截新违规（`--ignore-known`）。diff 规则脚本（`check-diff-rules.cjs`）不读层规则，只读自己的规则集（`diff-rules.json`），检查 `git diff` 中的新行。它从一开始就只看新行，所以不需要基线。沿用已有文件夹结构的项目，从层映射模板（`layer-map.yaml.template`）开始，按职责对路径分类。应用顺序见[执行模板说明](../../../../profiles/frontend.next-web/enforcement/README.md)。

**diff 规则能抓到什么。** 默认规则集会抓：以 HTTP 动词开头的钩子名、禁止的组件后缀、key 工厂文件之外的内联 `queryKey`、mutation 钩子之外的 `invalidateQueries`、间距·字号·颜色等设计属性的原始值、Foundation 之外的调色板类、已过期的令牌例外，以及新行中的 `any`。对运行时计算出的值，在同一行或上一行加 `@strata:computed {理由}`；对只用一次的设计值，加 `@strata:token-exception {理由} until YYYY-MM-DD`。

**不用 Next 而用 React 时。** 即使用 Vite 之类的工具编写 React 界面，层和命名规则也照样适用。去掉的只有 Next 特有的部分（route file、服务端组件、`page.tsx` 预取），Route Surface 则变成路由配置和界面入口组件。dependency-cruiser 模板也可以用同样的方式使用。目前还没有为这类界面单独准备的配置文件。

**可以对照的结构。** 与社区的 [Feature-Sliced Design](https://feature-sliced.design/) 对应起来，App Shell 是 app，Route Surface 是 pages，Feature Block 是 widgets 和 features，Semantic Component 是 entities 的界面，DataState 是 entities·features 的 api 和 model，Primitive UI 是 shared/ui，Foundation 是 shared/lib·config。不同之处在于切分的方向。FSD 按领域切分所有层，而这个工具包的层横跨领域，领域隔离只在 Feature Block 和 DataState 中进行。

**配置文件默认开启的卡片。** “从 Foundation 到 App Shell 的前端分层”和“设计值来自令牌与变体”两张卡片以 should 加入。

**记录检查结果。** 把两项检查像 `"$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family layers -- pnpm depcruise:layers` 这样包装后，每次运行的结果都会留在 vault 中。详见[包装已有检查器](../../guides/wrap-an-existing-checker.md)。本页的工具包命令写作 `"$STRATA_PYTHON" "$STRATA_KIT/…"`。在 Claude Code 会话中，这两个值由插件设置；在会话之外，`sh <plugin>/hooks/run.sh where` 会显示它们（[安装](../../getting-started/01-install.md)）。
