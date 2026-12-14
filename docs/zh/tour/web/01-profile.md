---
title: "1. 选择配置文件"
sidebar: { order: 1 }
status: ready   # draft | ready — 只有 ready 页面会公开
translated_from: 7a5b9dc20849
---

# 1. 选择配置文件

## 本课要做的事

Web 课程面向已学完通用课程的人，只讲在前端仓库中有所不同的部分。学完本课，你就能为 Next.js 仓库生成合适的指引，
并能说明向导为什么选了那个配置文件（profile）、配置文件给指引添加了什么。

步骤与通用课程的[3. 生成指引](../common/03-guidance.md)相同（诊断 → 提议 → 人工批准 → 生成）。不同之处只有一点：
与只有文档的 `shop-docs` 不同，这次向导会查看文件并找出**配置文件** `frontend.next-web`。
配置文件是按技术栈打包好的卡片选择、层顺序、检查工具和约定（[术语](../../glossary.md)）。选择这个配置文件后，
通用卡片之外会再加上两张前端卡片（层、设计契约），指引里也会写上层顺序和检查工具。

由于假定你已学完通用课程，`STRATA_KIT`、`STRATA_VAULT` 环境变量应当已经设置好。

## 动手试试

先在 vault 里为 `shop-web` 的记录准备好位置。已有的文件不会被覆盖，所以重复运行也没关系。

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" vault-init "$STRATA_VAULT" --project shop-web
```

接着创建示例仓库。如果是真实项目，直接用 `create-next-app` 生成的仓库即可。像下面这样只放最少的文件也可以，
是因为向导判断是否为 Next.js 时，只看 `next.config.*` 文件和 `package.json` 里的 `"next"` 依赖。

```sh
$ mkdir -p ~/workspace/shop-web && cd ~/workspace/shop-web && git init
$ cat > package.json <<'EOF'
{
  "name": "shop-web",
  "private": true,
  "scripts": { "dev": "next dev", "build": "next build" },
  "dependencies": {
    "next": "^15.0.0", "react": "^19.0.0", "react-dom": "^19.0.0",
    "@tanstack/react-query": "^5.0.0"
  },
  "devDependencies": { "typescript": "^5.6.0" }
}
EOF
$ printf 'const nextConfig = {};\nexport default nextConfig;\n' > next.config.ts
$ mkdir -p app/orders && printf 'export default function Page() {\n  return <main>주문</main>;\n}\n' > app/orders/page.tsx
$ git add -A && git commit -m init
```

### 诊断

诊断只读取仓库里的文件，写出哪个配置文件合适，以及还需要问些什么。

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" diagnose . --apply
```

```text
matched_profiles:
  frontend.next-web:
  - file:next.config.ts
  - content:package.json~"next"
always_loaded_total: 0
budget_ok: true
open_questions:
- key: domain
…
```

`matched_profiles` 下面出现 `frontend.next-web` 以及据以判断的两行依据（文件名、文件内容）就可以了。

### 提议

沿用通用课程里给出的回答，只把 `--profile frontend.next-web` 改掉。向导根据这些回答和诊断结果挑选要启用的卡片，写出提议书。

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" recommend . \
    --profile frontend.next-web --uses-vault yes --domain personal --harness claude --locale ko \
    --answer team_size=1 --answer lifetime=years --answer shared_envs=none --answer runtime=uv-venv \
    --apply
```

```text
proposal: 21 cards (12 must), 0 waived, 0 problems → .strata/kit/proposal.yaml
  facts: uses_vault True, uses_quilt False, domain_work False
  = rec.decision.orchestrator-decisions-flow-to-records: not loaded (condition uses_quilt)
  = rec.kb.generated-views: loaded (condition uses_vault)
  = rec.kb.link-currency: loaded (condition uses_vault)
  ? rec.data.soft-delete-only: not adopted — “삭제는 소프트 삭제만” 카드를 이 프로젝트의 must 로 채택합니까? …
  …
  ? enforcement: none declared — undeclared families are block (coverage, stages: advisory); --enforce family=advisory|default|block (layers, naming, rules, coverage, links, stages)
  …
```

输出中的 `?` 行是这个项目可以回答的问题，`=` 行是由项目的事实（是否使用 vault 等）自动决定的卡片。
运行时用了 `--locale ko`，所以问题文本是韩语——软删除那一行问的是：是否把“删除只做软删除”这张卡片采纳为本项目的 must。
最后的 `? enforcement` 一行会在下面的“发生了什么”里说明。

### 批准与生成

阅读提议书 `.strata/kit/proposal.yaml`，如果接受，就把最下面的 `approved: false` 改成 `approved: true`，然后生成指引文件。
`verify` 确认生成的指引在大小预算之内，并且批准的 must 卡片都已写入。

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" generate . --apply
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" verify .
```

## 看到这些就对了

`verify` 的要点（节选）。看 `budget: ok` 和 `approved_musts: 12`。

```text
always_loaded_total: 5539
budget_bytes: 12288
budget: ok
approved_musts: 12
trigger_samples: 8/8
```

此外，生成的 `AGENTS.md` 里包含两张前端卡片（行末的两个 `rec.frontend.…`）和层这一节（因为 `--locale ko`，标题是 `레이어`，即“层”），就算完成。

```text
## Should cards (on by default; full text in `$STRATA_KIT/core/cards/`)

`rec.context.entry-view-budget` · `rec.decision.extract-constraint` · `rec.kb.document-roles` · `rec.kb.update-in-place` · `rec.session.split-at-task-boundary` · `rec.spec.desired-vs-as-built` · `rec.structure.prepaid` · `rec.frontend.layered-surfaces` · `rec.frontend.design-contract`

## 레이어

- 프로필 레이어: `Foundation → Contract → DataState → Primitive UI → Semantic Component → Feature Block → Route Surface → App Shell` · 집행: dependency-cruiser
```

## 发生了什么

- **诊断**只看文件。有 `next.config.ts`，`package.json` 里又有 `"next"`，所以它回答 `frontend.next-web` 合适。
  在通用课程的 `shop-docs` 里，这个位置是 `matched_profiles: {}`。
- **配置文件添加的两张卡片**都是 should。它们默认启用，但写明理由就可以关闭（卡片的强度参见
  [卡片与基础规则](../../concepts/cards-and-constitution.md)）。
  - `rec.frontend.layered-surfaces`——把 UI 代码从 Foundation 到 App Shell 分为八层，每一层只引用表中允许的层（这张表不是一条直线，而是一张图）。
    数据调用放在 DataState，路由画面只负责摆放功能块、可以在服务端预取，除此之外不持有别的东西。这是接下来两课的主题。
  - `rec.frontend.design-contract`——颜色、间距、字号取自令牌，组件使用有名字的变体而不是任意值。这是第 4 课的主题。
- must 卡片数（12）与通用课程相同。配置文件不改变“怎么工作”，只为这个技术栈补充“代码怎么划分”。
- **层这一节**写下了层顺序和检查工具（dependency-cruiser）——`프로필 레이어` 意为“配置文件的层”，`집행` 意为“执行工具”。
  智能体看这一行来决定新文件放在哪一层。真正起阻止作用的，是第 3 课接上的检查器。
- `? enforcement: none declared`——表示检查的**等级**（检查结果让工作停下来的力度）还没有设定。
  没有设定的检查族按 `block`（违规即停止）处理，只有 `coverage`、`stages` 两个仅作提示。第 3 课会改一下等级。

## 遇到问题时

| 看到的内容 | 怎么做 |
|---|---|
| `matched_profiles: {}` | 检查仓库根目录下是否有 `next.config.*` 或 `package.json`（含 `"next"` 依赖）。如果是 monorepo，就针对应用文件夹运行 |
| 提示有两个以上配置文件匹配的问题 | 用 `--profile` 选定一个主技术栈 |
| must 不是 12 | 写在 `~/.strata/config.yaml` 的 `wizard.adopt_cards` 里的卡片，会在所有项目中以已采纳状态被提议。如果那一行末尾带着 `default from user`，就是这种情况 |
| 只有一个画面的页面 | 这属于层卡片不适用的情况（卡片里的“不适用的情况”）。用 `--waive rec.frontend.layered-surfaces=理由` 关闭 |

## 下一课

[2. 前端分层](02-layers.md)——把订单画面实际拆分到指引里写的八个层中，并编写说明哪个路径属于哪一层的层映射（layer map）。
