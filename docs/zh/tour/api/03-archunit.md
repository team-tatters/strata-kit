---
title: "3. ArchUnit 检查"
sidebar: { order: 3 }
status: ready   # draft | ready — 只有 ready 页面会公开
translated_from: 1fbb0ca89e45
---

# 3. ArchUnit 检查

## 本课要做的事

第 2 课定下的层方向目前只是一句“请遵守”，违反了也没有任何东西拦住。本课把这个方向绑定到**测试**上。ArchUnit 是一个用 JUnit 测试检查类之间依赖的库。复制配置文件中的 ArchUnit 模板（`StrataLayerRulesTest`）后，`./gradlew test` 会检查层方向、领域隔离，以及通过名称查找 bean 来绕过检查的做法。学完后，你会知道在这个技术栈中由什么来抓越层（以及什么抓不到），并能设定检查的**等级**（违规会多严格地让工作停下）。

我们故意制造一个控制器直接调用 L2 的违规，并用与 Web 课程相同的方法设定等级。

> **本课的测试运行未能在编写本教程的环境中执行。** 那个环境有 JDK 但没有 Gradle，也没有另外下载 Gradle 来用。因此没有收录 `./gradlew test` 的输出。下面收录的输出全部来自实际运行过的工具包命令（文件复制、编辑钩子、doctor、向导）。测试步骤只写成“运行后要确认的内容”。

## 动手试试

### 安装模板

把两个模板复制到测试源码中，同时把占位符 `{{BASE_PACKAGE}}` 替换为本项目的根包。最后的 `grep` 统计是否还有没替换掉的占位符。

```sh
$ E="$STRATA_KIT/profiles/backend.kotlin-spring-cqrs/enforcement"
$ D=src/test/kotlin/com/example/shop/architecture
$ mkdir -p $D
$ for f in StrataRules StrataLayerRulesTest; do
    sed 's/{{BASE_PACKAGE}}/com.example.shop/g' "$E/$f.kt.template" > "$D/$f.kt"; done
$ grep -c "{{" $D/*.kt
```

```text
src/test/kotlin/com/example/shop/architecture/StrataRules.kt:0
src/test/kotlin/com/example/shop/architecture/StrataLayerRulesTest.kt:0
```

两个文件都是 0，也就是一个占位符都没剩下，就可以了。如果有残留，测试将一个类都找不到。接着把测试依赖加入 `build.gradle.kts`（与配置文件中的 `build.gradle.kts.snippet` 完全相同。JUnit 5 已包含在 Spring Boot 的 starter-test 中）。

```kotlin
dependencies {
    testImplementation("com.tngtech.archunit:archunit:1.4.1")
    testImplementation("org.yaml:snakeyaml:2.2")
}
```

### 运行后要确认的内容

```sh
$ ./gradlew test --tests '*StrataLayerRulesTest'
```

这条命令未能在这个环境中运行。在你的环境中运行时，要看到的是下面三个测试全部通过。第 2 课的代码是按第一个测试的检查方式（按 `can_reference` 表允许层之间的调用和字段访问）编写的——L3 只处理 L2 的 DTO 而不是实体，事务通过 L1 的端口开启。不过没能在这个环境中用测试确认。

| 测试 | 检查的内容 |
|---|---|
| `layer dependency direction - no can_reference violations` | 每个层是否只使用 `can_reference` 中列出的层 |
| `domain slice isolation - no cross-domain references in cross_reference false layers` | 在 L2、LM2、L3 中是否没有 `data.order` 调用 `data.refund` 这类跨领域引用 |
| `no bean lookup by string name - blocks bypassing static layer checks` | 是否没有像 `BeanFactory.getBean("…")` 那样不经类型引用查找 bean、从而绕过静态检查的路径 |

### 制造一个违规

为了在控制器中直接使用查询服务（L2），添加一条 import。正如第 2 课所见，控制器必须经过用例（L3）。

```kotlin
// controller/OrderController.kt
import com.example.shop.data.order.OrderQueryService   // Route → L2: 금지
```

（注释的意思是“Route → L2：禁止”。）Route 只能使用 L3 和 L1，所以第一个测试应当抓到这个依赖并失败（未在这个环境中确认）。智能体修改文件后立即运行的**编辑钩子**也会检查同样的违规。`check-layer` 就是手动运行这个钩子的命令。

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" check-layer src/main/kotlin/com/example/shop/controller/OrderController.kt; echo "exit $?"
```

```text
❌ Strata 레이어 위반 — 쓴 뒤 감지 — src/main/kotlin/com/example/shop/controller/OrderController.kt
   현재 레이어: Route_Controller
   참조 가능: ['L3_Composite', 'L1_Component']

   ⚠ [dependency_direction] Route_Controller에서 L2_DataLayer 참조 불가. 허용: ['L3_Composite', 'L1_Component'] — src/main/kotlin/com/example/shop/data/order/OrderQueryService.kt
     import: com.example.shop.data.order.OrderQueryService

exit 2
```

编辑钩子用层映射把 import 行中的包对应到层，并连同当前层可以使用的层的列表一起告诉你（消息是韩语，依次表示“层违规——写入后检测”、当前层、可引用的层，以及“Route_Controller 不能引用 L2_DataLayer”）。在 Claude Code 中，这条消息会直接返回给智能体，由智能体自己修正。不过钩子看的只有 import 行。同一个包内的引用，或者不经 import 的依赖（例如不经 import、直接写出带包名的完整名称的类型），它都看不到，所以在这个技术栈中，权威的判定是在 CI 中运行的 ArchUnit 测试。确认之后删掉这条 import。

### 确认安装

`doctor` 是把多项检查汇总在一起、显示 strata 是否真的在这个项目中运转的工具。这里运行它，是为了看其中检查器是否已安装、vault 中是否有运行记录。

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/doctor.py" .
```

```text
## 참고 (4)
…
- [enforcement] 검사기 설치됨
    근거: 프로필 backend.kotlin-spring-cqrs 템플릿 2개 중 2개를 Tier P enforcement/ 또는 저장소에서 찾음 (택일 묶음은 하나로 셈)
    고칠 방법: strata-kit/profiles/backend.kotlin-spring-cqrs/enforcement/README.md 대로 설치, 또는 프로젝트의 검사기를 kb enforce run 으로 감싼다
- [enforcement] 검사기 실행 증거 없음 — 직접 돌린 실행(run.sh 등)은 기록되지 않습니다
    근거: projects/shop-api/measurements/violations.yaml 없음
    고칠 방법: python3 -m kb enforce run --family <묶음> -- <검사기 명령> 으로 감싼다 (…)
…
```

输出是韩语。第一项的意思是“检查器已安装”（在配置文件的 2 个模板中找到了 2 个，二选一的一组算作一个）；第二项是“没有检查器运行的证据——直接运行（run.sh 等）不会被记录”（没有 `violations.yaml`），并建议用 `kb enforce run` 包装检查器。

- 显示在 2 个模板中找到了 2 个，就说明已经安装好了。新项目用的 `StrataLayerRulesTest` 和现有项目用的 `StrataLayerMapTest` 是二者只用其一的一组，所以算作一个。doctor 根据已提交的文件判断是否安装，所以要在提交复制来的模板之后再运行。
- 关于没有运行证据的那一行，在下一节包装运行之后就会消失。

### 设定等级

方法与 Web 课程的 [3. 层检查器](../web/03-layer-check.md)相同。不设定等级时按 `block`（有违规就停下）处理。如果现有违规很多、无法马上修完，就从 `advisory`（只记录）开始。等级也是指引的一部分，所以要写进向导的提案并经过批准。

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/wizard.py" recommend . \
    --profile backend.kotlin-spring-cqrs --uses-vault yes --domain personal --harness claude --locale ko \
    --enforce layers=advisory --apply
```

```text
…
  ? enforcement: layers advisory — undeclared families are block (coverage, stages: advisory); --enforce family=advisory|default|block (layers, naming, rules, coverage, links, stages)
```

向导会在已批准的提案旁边生成 `proposal.next.yaml`。阅读并接受后把它换上、批准，再重新生成，等级就生效了。用 `kb enforce run` 包装运行测试，结果会记入 vault，并根据等级决定是否停下（未能在这个环境中运行）。

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" enforce run --family layers -- ./gradlew test --tests '*StrataLayerRulesTest'
```

## 看到这些就对了

在这个环境中确认了的：

- `grep -c "{{"` 对两个文件都是 0——模板已按包正确安装。
- doctor 显示 `검사기 설치됨 — 템플릿 2개 중 2개`（检查器已安装——2 个模板中的 2 个）。
- 加入禁止的 import 后，编辑钩子会以 `Route_Controller에서 L2_DataLayer 참조 불가` 提示（退出码 2）。

需要在你的环境中确认的：

- `./gradlew test --tests '*StrataLayerRulesTest'` 的三个测试全部通过。
- 加入上面那条禁止的 import 后 `layer dependency direction` 测试失败，删掉后重新通过。
- 包装运行之后，`"$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" enforce show` 显示的记录文件中留下了这次运行。

## 发生了什么

- **测试本身不持有规则。** `StrataRules.kt` 在运行时读取 `layer-rules.yaml`，生成层和允许的方向。查找顺序是 `-Dstrata.layerRules=<路径>`、仓库中的 `.strata/layer-rules.yaml`、`$STRATA_KIT/core/rules/`。CI 中可能没有 `STRATA_KIT`，所以使用前两者之一。
- **通过包名中的一段识别层。** 包含 `..data..` 的包就是 L2。所以像 `shop-api` 这样新建的项目，只要包名对了，不需要映射就能检查。无法改变现有包结构的项目使用 `StrataLayerMapTest` 和层映射。
- **空规则不等于干净。** 如果 `{{BASE_PACKAGE}}` 替换错误、一个类都没匹配到，ArchUnit 会以 "failed to check any classes" 失败。不要加入关闭这种失败的设置（`archRule.failOnEmptyShould=false`）。
- **等级**与 Web 课程相同：`advisory` 只记录，`default` 没有写明理由和期限的豁免就失败，`block` 失败。包装运行的结果，包括干净的运行，都会记入 vault，看着数字决定何时提升。

## 遇到问题时

| 看到的现象 | 怎么做 |
|---|---|
| `failed to check any classes` | 确认是否已把 `{{BASE_PACKAGE}}` 替换为实际的根包 |
| 找不到 layer-rules.yaml | 在 CI 中传入 `-Dstrata.layerRules=<路径>`，或复制到 `.strata/layer-rules.yaml` |
| 现有违规有几百条 | 使用配置文件 README 中的警告模式（`-Dstrata.warningMode=true`）。它把违规写入文件，只有超过固定的基线时才失败 |
| 看不到 Gradle 输出，包装运行停留在“无法判定”（`판정 불가`） | 去掉 `-q`。测试输出被隐藏的话，包装方无法评估任何东西 |

## 下一课

[4. 可选规则：软删除](04-soft-delete.md)——不是像层那样有检查器的规则，而是对项目自行选择的一条规则作答并遵守它。把取消退款从删除行改为留下删除标记。
