---
title: 提升等级
status: ready   # draft | ready — 只有 ready 页面会公开
translated_from: 11d4cec1db94
---

# 提升等级

## 摘要

本文面向希望让一段时间以来只做提醒的检查真正拦下工作的人。读完后，你能把已有的缺口作为基线排除在外，依据运行记录把等级提升一级，并把暂时无法修复的违规连同期限一起放行。检查族和等级是什么，见[检查与等级](../concepts/grades-and-checks.md)。

检查族的等级按 `advisory`（只记录）→ `default`（没有写明原因和期限的豁免就失败）→ `block`（总是失败）的顺序逐级提升。提升之前要准备好两件事：引入之前就存在的缺口保存为**基线**，放在等级之外；是否提升，要看 `kb enforce run` 累积在 vault 中的**运行记录数字**来决定。提升之后暂时无法修复的违规，在**豁免**中写明原因和期限后放行。过期的豁免不再生效。

## 准备

- 按照[包装已有检查器](wrap-an-existing-checker.md)用 `kb enforce run` 包装并运行了一段时间的检查族。
- 已生成指引的项目。等级写在项目的放置清单（`profile.yaml`）中。如果是把指引放在代码仓库里的 embedded 放置方式，就是仓库的 `.strata/profile.yaml`；如果是放在 vault 里的 detached 放置方式，就是 vault 的 `projects/<p>/strata/profile.yaml`（[术语](../glossary.md)）。

本页的套件命令写作 `"$STRATA_PYTHON" "$STRATA_KIT/…"`。在 Claude Code 会话中，插件会设置这两个值；在会话之外，`sh <plugin>/hooks/run.sh where` 会显示它们（[安装](../getting-started/01-install.md)）。

## 步骤

1. **保存基线。** 基线是“引入当天就已经存在的缺口”清单。其中的条目不受等级约束，单独计数。每种检查都有自己的基线。

   | 检查 | 保存命令 | 保存位置 |
   |---|---|---|
   | 覆盖率（没有所属规格的源码） | `"$STRATA_PYTHON" "$STRATA_KIT/kb" coverage-gate --project-dir <project> --write-baseline` | 项目指引文件夹中的 `coverage-baseline.yaml` |
   | 链接（断开的链接、指向已被替代文档的链接） | `"$STRATA_PYTHON" "$STRATA_KIT/kb" link-check --write-baseline` | `$STRATA_VAULT/.kb/link-baseline.json` |

   两条命令各用一行告诉你在哪里保存了多少条。这个数字就是“提升之后也不受等级约束的旧缺口”的规模。

   ```text
   기준선 저장: <project>/.strata/coverage-baseline.yaml — 소유 명세 없는 소스 1개
   기준선 기록: 0건 → $STRATA_VAULT/.kb/link-baseline.json
   ```

   覆盖率基线中的文件有了规格后，下次保存时会从清单中移除。链接基线不是每个项目一份，而是整个 vault 只有一份（不能与 `--project` 一起使用），已修复的条目用 `link-check --shrink-baseline` 缩减。层检查器之类的外部工具，直接沿用该工具自己的基线方式（例如 ArchUnit 允许的违规数）。

2. **看数字。** `kb enforce run` 每次运行都会在 vault 的 `projects/<p>/measurements/violations.yaml` 中留下一行。每行包括时间、检查族、结果类型（`violation`·`clean`·`checker_error`）、当时的等级、退出码、违规数和工具包版本。下面两行是同一检查族运行两次的记录，第一行有 2 条违规，第二行是干净的运行。

   ```text
   - {"at": "2026-12-07T13:49:24+00:00", "family": "layers", "kind": "violation", "grade": "advisory", "kit_revision": "<hash>", "command": "./lint.sh", "exit_code": 1, "count": 2, …}
   - {"at": "2026-12-07T13:49:24+00:00", "family": "layers", "kind": "clean", "grade": "advisory", "kit_revision": "<hash>", "command": "true", "exit_code": 0}
   ```

   判断是否提升时要看三点：最近是否持续有运行（不运行的检查即使提升了也拦不住任何东西），违规数是否为 0 或在减少，有没有检查失败或无法判定。`"$STRATA_PYTHON" "$STRATA_KIT/kb" enforce show` 显示当前等级和记录位置，`"$STRATA_PYTHON" "$STRATA_KIT/tools/doctor.py" <project>` 显示最近一次运行和记录数。

3. **提升一级。** 用向导的 `--enforce 检查族=等级` 重新生成提案。

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" recommend <project> --profile <id> --uses-vault yes \
       --enforce layers=default --apply
   ```

   已批准的提案保持不变，新提案会以 `.strata/kit/proposal.next.yaml` 的形式生成在旁边。阅读之后把它改名为 `proposal.yaml`，用 `approved: true` 批准，再运行 `generate --apply`，清单中的 `enforcement:` 就会改变。向导的提案、批准、生成流程与[引入到项目中](set-up-a-project.md)相同。

   ```yaml
   enforcement:   # per rule family: advisory | default | block; undeclared = block
     layers: default
     naming: advisory
   ```

   提升等级会改变团队的工作方式，所以要[记录为决策](record-a-decision.md)。`block` 要在 `default` 下一段时间没有豁免之后再提升。

4. **编写豁免。** 在 `default` 下暂时无法修复的违规，写在项目指引文件夹的 `gate-overrides.yaml`（embedded 时为 `.strata/gate-overrides.yaml`）中。用 `check` 和 `key` 指定对象，`reason` 和 `until` 必须填写。被包装的检查器的豁免是 `check: enforce`、`key: <检查族>`。

   ```yaml
   overrides:
   - {check: enforce, key: naming, reason: "正在整理旧包名", until: 2026-12-31, by: alice}
   ```

   豁免生效后，检查输出中该检查族不再显示失败，而是像下面这样显示为 `pass`，并附上原因和期限。

   ```text
   pass   enforce naming — 덮어씀: 正在整理旧包名 (~2026-12-31)
   ```

   过了期限，豁免就会失效，失败重新出现，输出中标为 `기한 지난 덮어쓰기`（过期的豁免）。缺少原因或期限的豁免从一开始就无效，标为 `무효 덮어쓰기(사유·기한 필수)`（无效豁免，原因和期限必填）。`key` 中也可以使用 `*` 之类的模式。豁免对 `block` 等级不起作用。

## 确认完成

- 清单的 `enforcement:` 中写着提升后的等级，`kb enforce show` 显示相同的等级。
- 提升后的下一条运行记录中标有新等级（`"grade": "default"` 等）。
- 每个仍有效的豁免都有原因和期限，过期的已删除，或已用新的期限和原因重新写过。
- doctor 的 `사유와 기한이 필요한 것(default)`（需要原因和期限的项）一节中，没有剩下未豁免的条目。

## 接下来读什么

- [检查与等级](../concepts/grades-and-checks.md) — 三个等级以及为什么需要基线
- [包装已有检查器](wrap-an-existing-checker.md) — 提升等级之前的步骤：包装检查器、累积记录
- [记录决策](record-a-decision.md) — 记下提升等级这一决策
- [交接与继续](handoff-and-resume.md) — 覆盖率等级阻止会话结束时
