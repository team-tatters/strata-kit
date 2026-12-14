---
title: 检查与等级
status: ready   # draft | ready — 只有 ready 页面会公开
translated_from: f67ad6130260
---

# 检查与等级

> 本文写给想在已经运行的项目上开启规则检查的人。读完后，你能判断检查结果什么时候会叫停工作、如何处理引入之前就存在的违规，以及按什么顺序提升等级。

## 摘要

strata-kit 的检查结果都带有等级。**advisory** 只通知，不叫停工作。**default** 默认拦截，但如果有写明理由和期限的豁免（override）就放行。**block** 不接受豁免，始终拦截。

等级由项目按检查族（层、命名、覆盖率这类规则的分组）分别设定。引入之前就存在的缺口放进**基线**，从等级中排除，只统计新出现的问题。已有的检查器不做修改，而是用 `kb enforce run` 包装起来，赋予等级并留下运行记录。等级只决定工具是否叫停工作，智能体要遵守的规则在任何等级下都一样。

## 为什么需要

在已经运行的项目上第一次开启规则检查，通常会冒出几百条违规。如果全部设为拦截，从那天起谁都干不了活，最后只能关掉检查。反过来，只发警告的检查没人会看，违规越来越多也察觉不到。

等级在两者之间设置了台阶。一开始以 advisory 开启，收集实际会出现多少条的记录；看过数字后升到 default，再升到 block。每次提升都记录为决策，所以日后也能知道为什么现在是这个强度。

## 如何运作

### 三种等级

| 等级 | 检查不通过时 | 豁免 |
|---|---|---|
| advisory | 显示结果并放行 | 不需要 |
| default | 失败（退出码 2——CI 或钩子会停下） | 有写明理由和期限的豁免即放行 |
| block | 失败 | 不接受 |

### 项目在哪里设定等级

等级按检查族写在项目放置清单（`profile.yaml`，[记录存放在哪里](where-records-live.md)）的 `enforcement` 栏位中。给向导的 `recommend` 传入 `--enforce 检查族=等级`，就会填好这一栏。

```yaml
enforcement:
  layers: advisory     # 只记录，不让工作停下
  naming: default      # 没有豁免就失败
  rules: block         # 失败
```

向导认识的检查族有 `layers`、`naming`、`rules`、`coverage`、`links`、`stages`，还有用于三项边界检查的 `boundaries`。没有写的检查族按 block 处理。意思是：如果是原本就有的检查器，在项目另行设定之前，让它照旧叫停工作。例外是 `coverage`、`stages`、`boundaries`，不写时为 advisory。覆盖率门禁（统计没有所属文档就被改动的代码的检查，[规格与收敛](specs-and-convergence.md)）会把引入之前就存在的缺口也全部计入，所以一开始就拦截的话，根本无法工作。

### 豁免

要暂时放过 default 等级的失败，就在 Tier P 的 `gate-overrides.yaml` 中写一条豁免。理由（`reason`）和期限（`until`）都齐全才生效，过了期限就失效，并显示为“过期豁免”。

```yaml
overrides:
- {check: enforce, key: naming, reason: 正在整理基线, until: 2026-12-31, by: alice}
```

### 基线

基线是“引入当天就已存在的问题”的清单。基线内的问题不受等级约束，只统计基线外的新问题。覆盖率基线由 `kb coverage-gate --write-baseline` 写入 Tier P 的 `coverage-baseline.yaml`，链接基线由 `kb link-check --write-baseline` 写入 vault 的 `.kb/link-baseline.json`。每修复一个缺口，基线就缩小一些。

### 包装已有检查器

工具包不新造层检查器，而是使用各语言已有的工具（ArchUnit、dependency-cruiser、depguard 等）。`kb enforce run` 不修改这些检查器，而是包装后运行，根据等级决定退出码，并在每次运行时把结果追加一行到 vault 的 `projects/<项目>/measurements/violations.yaml`。没有违规的运行也会记录，所以能区分“运行了而且干净”和“没有运行”。

包装层会区分检查器发现了违规和检查器本身坏了。只有以规定的退出码（默认 1）结束时才算违规。没能启动或配置损坏导致的失败，在任何等级下都按失败处理，所以 advisory 不会替你掩盖坏掉的检查器。什么都没检查到的运行也不算干净，而是像违规一样按等级处理。详细用法见[包装已有检查器](../guides/wrap-an-existing-checker.md)。

### 等级只约束工具

等级决定的是检查工具是否叫停工作。智能体遵循的卡片与等级无关，始终相同。例如，即使层检查是 advisory，智能体也不应写出新的违规，一旦写出就必须报告。advisory 的意思不是“遵守不遵守都行”，而是“机器暂时还不拦截”。

## 示例

来看看同样的违规如何因等级不同而结果不同。假设 `shop-docs` 项目把 `layers` 设为 advisory，`naming` 没有写。用一个输出违规并以退出码 1 结束的假检查器，分别包装成两个检查族来运行。`echo $?` 用来查看包装命令返回的退出码，也就是 CI 会不会停下。

```text
$ "$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family layers --count-regex '(\d+) violations' -- sh -c 'echo "2 violations: order -> payment"; exit 1'
note   enforce layers — layers 위반 (exit 1, 2건) — 기록: ~/workspace/vault/projects/shop-docs/measurements/violations.yaml
2 violations: order -> payment
$ echo $?
0

$ "$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family naming -- sh -c 'echo "1 violations"; exit 1'
BLOCK  enforce naming — naming 위반 (exit 1) — 기록: ~/workspace/vault/projects/shop-docs/measurements/violations.yaml
1 violations
$ echo $?
2
```

`layers` 是 advisory，所以记录了两条违规后放行；`naming` 没有写，所以按 block 被拦截。（工具的部分消息仍是韩语：`위반` 表示违规，`기록` 表示记录位置。）两次运行都留下了记录，几周后可以用 `kb enforce show` 和 `tools/doctor.py` 查看数字，决定是否提升等级（[提升等级](../guides/promote-a-grade.md)）。

本页的套件命令写作 `"$STRATA_PYTHON" "$STRATA_KIT/…"`。在 Claude Code 会话中，插件会设置这两个值；在会话之外，`sh <plugin>/hooks/run.sh where` 会显示它们（[安装](../getting-started/01-install.md)）。

## 常见误解

- **“豁免是永久允许违规的方法。”** 豁免必须有期限，过期后会再次失败。如果需要长期允许，就不该用豁免，而应通过决策修改规则。
- **“检查器失败就意味着有违规。”** 只有符合规定的退出码和输出模式时才算违规。其他失败会作为检查器错误单独记录。
- **“一开始就设为 block，规则才会被遵守。”** 不了解数字就拦截，很容易导致检查被关掉。建议新团队把所有检查都从 advisory 开始，看过数字后再逐级提升。

## 相关文档

卡片要求什么，见[卡片与基础规则](cards-and-constitution.md)；受等级约束的层规则本身，见[层与命名](layers-and-naming.md)。动手实践时，按顺序跟着下面的操作文档走即可。

- [包装已有检查器](../guides/wrap-an-existing-checker.md) — 给正在用的检查器加上等级和记录
- [提升等级](../guides/promote-a-grade.md) — 根据积累的记录，从 advisory 升到 default、block
