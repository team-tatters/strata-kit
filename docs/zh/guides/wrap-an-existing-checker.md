---
title: 包装已有检查器
status: ready   # draft | ready — 只有 ready 页面会公开
translated_from: 83e7fde33b14
---

# 包装已有检查器

## 摘要

本文面向项目中已经有检查器、并想把其结果与 strata-kit 的等级和记录关联起来的人。读完后，你能在不修改检查器的前提下包装运行它，区分违规、干净和检查失败并分别记录，还能更正错误留下的记录。

已经在用的检查器（层测试、dependency-cruiser、lint、项目的检查脚本）不做改动，而是用 `kb enforce run` 包装。被包装的检查器照常运行，但每次运行的结果都会在 vault 的记录文件（`projects/<p>/measurements/violations.yaml`）中追加一行；出现违规时是否拦下工作，由项目设定的等级决定。干净的运行也会被记录，所以能区分“运行了但没有违规”和“没有运行”，这些数字之后会成为[提升等级](promote-a-grade.md)的依据。

## 准备

- 已生成指引的项目和 `STRATA_VAULT`。记录写在 vault 中。
- 要包装的检查器命令。需要知道它在有违规时给出什么退出码、输出什么。
- 该检查器所属检查族（[术语](../glossary.md)）的名称。通常是 `layers`（层依赖）、`naming`（命名）、`rules`（其他 lint 规则）、`boundaries`（数据边界）、`stages`（规划、设计之类的阶段检查）之一。

本页的套件命令写作 `"$STRATA_PYTHON" "$STRATA_KIT/…"`。在 Claude Code 会话中，插件会设置这两个值；在会话之外，`sh <plugin>/hooks/run.sh where` 会显示它们（[安装](../getting-started/01-install.md)）。

## 步骤

1. **包装运行。** 在 `--` 后面原样写上原来的命令。给出 `--count-regex` 时，会从输出中读取违规数：第一个括号分组是数量，没有括号时就数匹配的行数。

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family layers --count-regex '(\d+) violations' -- ./lint.sh
   ```

   如果等级是 `advisory`，即使有违规也会以 0 结束，结果会被记录。第一行是包装层加上的摘要（检查族、退出码、违规数、记录位置），下面是原检查器的原样输出。

   ```text
   note   enforce layers — layers 위반 (exit 1, 2건) — 기록: $STRATA_VAULT/projects/shop-api/measurements/violations.yaml
   src/order/RefundController.kt -> order/infra: forbidden
   src/order/OrderView.kt -> order/infra: forbidden
   2 violations
   ```

   如果等级是 `block`，或者是未声明的检查族，同样的结果会变成 `BLOCK` 行和退出码 2。如果是 `default`，会变成 `FAIL` 行和 2，只有存在写明原因和期限的豁免时才会通过。

2. **告诉它什么算违规。** 检查器失败的原因不只是违规，也可能是没能启动、配置有误或中途崩溃。所以 `kb enforce run` 只在退出码属于 `--violation-exit`（默认 `1`）时才算作违规。可以像 `1-255` 这样给出范围，也可以像 `1,3` 这样给出列表。给出 `--violation-pattern` 时，输出还必须匹配该正则表达式才算违规。其他失败无论等级如何，都记录为“检查失败”并以失败结束。不会因为是 `advisory` 就把坏掉的检查器当作通过而掩盖过去。

3. **警告模式的检查器用模式来捕获。** 对于输出违规却仍以 0 结束的检查器（比如以警告模式运行的 ArchUnit），同时给出 `--violation-exit 0` 和 `--violation-pattern`。即使以 0 结束，只要输出匹配模式就是违规，不匹配就是干净的运行。只给 `0` 而不给模式，会把所有干净的运行都算作违规，所以命令会拒绝执行。

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family layers \
       --violation-exit 0 --violation-pattern 'WARNING:' --count-regex 'WARNING:' -- ./gradlew archCheck
   ```

4. **过滤掉什么都没检查的运行。** 如果用 `-q` 之类的选项隐藏了输出，即使检查器以 0 结束，实际上也可能什么都没有评估。用 `--expect-pattern` 指定检查器每次结束时都会打印的摘要行，没有这一行的运行就会被记录为“无法判定”，而不是干净。

   ```text
   note   enforce layers — layers 판정 불가 — 선언이 코드와 맞지 않음 (깨끗함이 아님): 출력에 기대한 표식 'archCheck:' 이 없음 …
   ```

   无法判定和违规一样遵循等级。`advisory` 会带着警告通过，`default`·`block` 会失败。

5. **原样放进钩子、CI、脚本。** 在当前调用检查器的地方（git 钩子、CI 步骤、项目的运行脚本），只要在原命令前加上 `"$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family <检查族> … --` 即可。配置文件的 `enforcement/README.md` 中有包装该配置文件检查器的命令示例。

6. **更正错误留下的记录。** 记录文件只追加。像试运行这样错误留下的记录，不修改也不删除，而是追加一条指向该记录时间和检查族的更正。时间直接使用记录文件中的 `at` 值。

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/kb" enforce correct --family layers --at 2026-12-07T13:49:24+00:00 \
       --as void --reason "用假检查器试运行的记录"
   ```

   `--as` 是 `violation`（此时用 `--count` 一并给出数量）、`clean`、`void` 之一，`--reason` 必须填写。读取记录的一方看到的是反映了更正之后的值。

7. **查看结果。** 被包装的检查器是否以预期的等级运行，用 `"$STRATA_PYTHON" "$STRATA_KIT/kb" enforce show` 查看。它会显示本项目的等级声明和记录文件位置。

   ```text
   enforcement: layers advisory · undeclared families: block (coverage: advisory)
   ledger: $STRATA_VAULT/projects/shop-api/measurements/violations.yaml
   ```

   检查器是否真的在运行，用 `"$STRATA_PYTHON" "$STRATA_KIT/tools/doctor.py" <project>` 查看。它会把最近一次检查器运行及其结果、记录数、检查器是否已安装，与其他检查项一起显示出来。

   ```text
   - [enforcement] 마지막 검사기 실행 2026-12-07 — violation (layers)
       근거: projects/shop-api/measurements/violations.yaml 기록 7건, kit <hash>
   ```

## 确认完成

- 运行一次检查器后，`violations.yaml` 中有那次运行的记录行。如果是干净的运行，`kind` 为 `clean`。
- 包装一条故意弄坏的命令（不存在的路径等），无论等级如何都会以“检查失败”结束。
- doctor 的 enforcement 项显示最近一次运行的日期。

## 接下来读什么

- [检查与等级](../concepts/grades-and-checks.md) — 为什么包装检查器而不是修改它
- [提升等级](promote-a-grade.md) — 下一步：用累积的数字提升等级
- [命令](../reference/cli.md) — `kb enforce` 的全部选项
