---
title: "3. 层检查器"
sidebar: { order: 3 }
status: ready   # draft | ready — 只有 ready 页面会公开
translated_from: a7b8ba95701c
---

# 3. 层检查器

## 本课要做的事

第 2 课定下的层方向目前只是一句“请遵守”，违反了也没有任何东西拦住。本课接入真正判定这条规则的检查器 dependency-cruiser。学完后，你会知道越层在哪里、以怎样的方式被抓到，并能根据项目情况决定检查的强度。

首先故意制造一个本应只接收 props 的 Semantic Component 直接调用数据钩子的违规，看检查器和编辑钩子如何抓到它。接着保留同一个违规，把检查的**等级**依次改为 `advisory`（只提示）→ `default`（没有写明理由和期限的豁免就拦下）→ `block`（总是拦下），观察结果如何变化（[术语](../../glossary.md)）。

## 动手试试

### 接入检查器

把 dependency-cruiser 和 YAML 解析器装为开发依赖，再把配置文件准备好的四个检查器模板复制到仓库里。

```sh
$ npm install --save-dev dependency-cruiser yaml
$ mkdir -p scripts/strata
$ E="$STRATA_KIT/profiles/frontend.next-web/enforcement"
$ for f in depcruise-layers.cjs depcruise-layers.core.cjs check-diff-rules.cjs diff-rules.json; do
    cp "$E/$f.template" "scripts/strata/$f"; done
```

在 `package.json` 的 `scripts` 中加两行。模板会在自己所在文件夹旁边寻找层映射，所以如果放在了 `scripts/strata/`，就用 `STRATA_LAYER_MAP` 告诉它映射的位置。第二行在第 4 课使用。

```json
"depcruise:layers": "STRATA_LAYER_MAP=.strata/layer-map.yaml depcruise --config scripts/strata/depcruise-layers.cjs src app",
"check:diff-rules": "node scripts/strata/check-diff-rules.cjs --base-ref main"
```

先确认检查器接好了，并且第 2 课的代码是干净的。

```sh
$ npm run depcruise:layers
```

```text
✔ no dependency violations found (12 modules, 12 dependencies cruised)
```

括号里的数字因仓库的文件构成而异。如果显示没有违规，就先把到目前为止的内容提交。下一节会回到这个状态。

### 制造一个违规

想让状态徽章只接收订单 id、自己去查找状态，于是让 Semantic Component `OrderStatusBadge` 直接调用数据钩子。正如第 2 课所见，Semantic Component 不能使用 DataState，所以这违反了规则。

```tsx
// src/ui/semantic/OrderStatusBadge.tsx
import { Badge } from '../primitives/Badge';
import { useOrderListQuery } from '../../data-state/useOrderListQuery';

export function OrderStatusBadge({ id }: { id: number }) {
  const { data = [] } = useOrderListQuery();
  return <Badge intent="success">{data.find((o) => o.id === id)?.status}</Badge>;
}
```

```sh
$ npm run depcruise:layers
```

```text
  error layer:Semantic_Component: src/ui/semantic/OrderStatusBadge.tsx → src/data-state/useOrderListQuery.ts

x 1 dependency violations (1 errors, 0 warnings). 12 modules, 12 dependencies cruised.
```

哪个文件引用了哪个文件而被抓到，一行就能看出来，退出码是 1。智能体修改文件后立即运行的**编辑钩子**也能看到同一个违规。`check-layer` 是手动运行这个钩子的命令。

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" check-layer src/ui/semantic/OrderStatusBadge.tsx
```

```text
❌ Strata 레이어 위반 — 쓴 뒤 감지 — src/ui/semantic/OrderStatusBadge.tsx
   현재 레이어: Semantic_Component
   참조 가능: ['Foundation', 'Contract', 'Primitive_UI']

   ⚠ [dependency_direction] Semantic_Component에서 DataState 참조 불가. 허용: ['Foundation', 'Contract', 'Primitive_UI'] — src/data-state/useOrderListQuery.ts
     import: ../../data-state/useOrderListQuery
```

编辑钩子（它的消息是韩语，依次表示“层违规——写入后检测”、当前层、可引用的层）还会列出当前层可以使用的层。退出码是 2，在 Claude Code 中这条消息会直接返回给智能体，由智能体自己修正。

### 改改等级试试

用 `kb enforce run` 包装运行检查器，结果会记入 vault 的违规记录，并根据项目定下的等级决定是否停下。为了看出等级的差别，保留违规直接运行。

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" enforce run --family layers -- npm run --silent depcruise:layers
```

```text
BLOCK  enforce layers — layers 위반 (exit 1) — 기록: ~/workspace/vault/projects/shop-web/measurements/violations.yaml
…
```

行首的 `BLOCK` 就是判定结果（`위반` 意为“违规”，`기록` 意为“记录于”）。因为从未设定过等级，所以按 `block` 处理，以退出码 2 停下。如果现有代码违规太多、无法马上修完，就从 `advisory` 开始。等级也是指引的一部分，所以要写进向导的提案并经过批准。

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" recommend . \
    --profile frontend.next-web --uses-vault yes --domain personal --harness claude --locale ko \
    --enforce layers=advisory --apply
```

```text
proposal: … → .strata/kit/proposal.next.yaml — .strata/kit/proposal.yaml is approved and kept; review proposal.next.yaml, then replace it and set approved: true
…
  ? enforcement: layers advisory — undeclared families are block (coverage, stages: advisory); …
```

向导不会动已经批准的提案，而是在旁边生成 `proposal.next.yaml`。用 diff 确认有什么变化。

```sh
$ diff .strata/kit/proposal.yaml .strata/kit/proposal.next.yaml
```

```text
…
< enforcement: {}
---
> enforcement:
>   layers: advisory
…
< approved: true
---
> approved: false
```

变化的只有等级这一行和批准标记。如果接受，就换成新提案、批准后重新生成，再运行同样的检查。

```sh
$ mv .strata/kit/proposal.next.yaml .strata/kit/proposal.yaml   # 然后改为 approved: true
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" generate . --apply
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" enforce run --family layers -- npm run --silent depcruise:layers
```

```text
note   enforce layers — layers 위반 (exit 1) — 기록: ~/workspace/vault/projects/shop-web/measurements/violations.yaml
…
```

同样的违规，这次只以 `note` 记录，并以退出码 0 通过。用同样的方法应用 `--enforce layers=default` 再运行：

```text
FAIL   enforce layers — layers 위반 (exit 1) — 기록: ~/workspace/vault/projects/shop-web/measurements/violations.yaml (default: 사유·기한으로 덮어쓸 수 있음)
…
```

`FAIL` 表示失败，但正如行尾的提示（意思是“可以用理由和期限豁免”），只要有写明理由和期限的**豁免**就能通过。现在来修正违规。数据由 Feature Block `OrderListSection` 获取，再把状态值作为 props 传给徽章即可。这里先把徽章文件还原。

```sh
$ git checkout src/ui/semantic/OrderStatusBadge.tsx
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" enforce run --family layers -- npm run --silent depcruise:layers
```

## 看到这些就对了

```text
enforce layers: clean (default)

✔ no dependency violations found (12 modules, 12 dependencies cruised)
```

括号里是当前应用的等级。把等级提升到 `--enforce layers=block` 再运行一次，出现 `clean (block)` 就完成了。当前等级是什么、记录存放在哪里，用 `enforce show` 确认。

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" enforce show
```

```text
enforcement: layers block · undeclared families: block (coverage: advisory)
ledger: ~/workspace/vault/projects/shop-web/measurements/violations.yaml
```

## 发生了什么

- **检查器本身不持有规则。** `depcruise-layers.cjs` 在运行时读取工具包的 `layer-rules.yaml` 和你的层映射来生成禁止规则。规则变了也不需要重新复制模板。
- **两道确认**：编辑钩子（`kb check-layer`）是在智能体写完后立即提示的快速通道，CI 中运行的 dependency-cruiser 才是权威判定。编辑钩子只拦下本次编辑**新造成**的违规，文件里原本就有的违规只做提示。
- **仅凭 import 方向无法全部分辨的规则**由 diff 规则负责。路由文件为了在服务端预取可以使用 DataState，所以路由文件调用客户端查询钩子（`use…Query`）仅从 import 方向看并不算违规。因此 dependency-cruiser 和编辑钩子会放行，由一起复制的 diff 规则（`no-client-datastate-in-route`）在新行中拦下。diff 规则在第 4 课中运行。
- **等级**决定如何对待同一个违规。

  | 等级 | 出现违规时 |
  |---|---|
  | `advisory` | 只记录，放行 |
  | `default` | 失败。但如果有写明理由和期限的豁免（`.strata/gate-overrides.yaml`）则放行 |
  | `block` | 失败 |

  没有设定等级的检查族按 `block` 处理（只有 `coverage` 和 `stages` 例外，只做提示）。这是为了不让工具包悄悄放过原有检查器本来会拦下的东西。
- **每次运行都会被记录**，包括干净的运行。看着 `violations.yaml` 里积累的数字，判断“现在违规一直保持为 0，可以提升了”。提升也是一个决策，要经过提案和批准。
- 无论在哪个等级，智能体的规则都一样——不写新的违规，写了就报告。等级只决定运行环境拦得多严。

## 遇到问题时

| 看到的现象 | 怎么做 |
|---|---|
| 检查器寻找 `scripts/strata/.strata/layer-map.yaml` 失败 | 模板会在自己所在文件夹旁边寻找映射。在命令前加上 `STRATA_LAYER_MAP=.strata/layer-map.yaml` |
| 检查器找不到 YAML 模块 | `npm install --save-dev yaml`（或 `js-yaml`） |
| `warn layer:unmapped-target` | 引用了映射中任何一行都不匹配的文件。扩大映射，或把它归入 `_` 层 |
| 包装运行不是因为违规却失败了 | 检查器没能启动，或配置坏了。这不是违规而是检查器错误，所以在 `advisory` 下也会失败——等级不会掩盖坏掉的检查 |
| 现有违规太多 | 从 `advisory` 开始，看过数字后再提升。有意的例外写进映射的 `exceptions:`，并附上确定该例外的决策 id |

提升等级的步骤另见[提升等级](../../guides/promote-a-grade.md)。

## 下一课

[4. 设计契约](04-design-contract.md)——用本课一起复制的 diff 规则检查，看看把颜色和间距直接写进代码时会怎样被抓到。
