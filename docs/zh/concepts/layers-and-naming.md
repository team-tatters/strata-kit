---
title: 层与命名
status: ready   # draft | ready — 只有 ready 页面会公开
translated_from: ff469a6ad49a
---

# 层与命名

> 本文写给想把工具包的层规则按自己的语言和技术栈落地的人。读完后，你能说明为什么层由角色而非文件夹决定、这些角色在 Kotlin 或 Go 中如何体现，以及用什么工具拦截违规。

## 摘要

strata-kit 的层由代码**承担的角色**决定。“处理命令的服务”“组合多个服务的用例”“接收请求的入口”这类角色就是概念层，哪一层可以引用哪一层就是规则。至于在代码中用什么文件夹和名字体现这些角色，由**语言的惯例**决定。在 Kotlin 中通过包和后缀体现，在 Go 中通过 `internal/` 下的层目录和其中的关注点包体现。

文件属于哪一层，可以用注释**标记**留下。规则违规尽可能由工具而不是人来拦截：首先是编译器和语言的可见性，其次是各语言的架构检查工具，工具包的钩子是快速通道，评审只看工具拦不住的部分。

## 为什么需要

如果用文件夹名定义层，每换一种语言，规则就会走样。例如，表明层的东西在 Kotlin 中是包段，在 Rust 中是模块路径，在 TypeScript 中则是文件夹和文件后缀。把一种语言的文件夹名，或者为每个结构体配接口的做法，原样强加给另一种语言，代码会变得不像那种语言，团队也会想办法绕开规则，而不是遵守它。

用角色定义层，含义与语言无关，只有表达方式随语言调整。“CommandService 不直接引用同一层（同一段）的其他服务”这条规则在 Kotlin 和 Go 中含义相同，但拦截的手段因语言而异。在 Kotlin 中，各个服务是不同的类，ArchUnit 这类工具看得见；在 Go 中，它们是同一个数据服务包内的类型，检查 import 的 linter 无法区分，只能靠评审来守。

## 如何运作

### 概念层

层的含义和依赖方向由 `core/rules/layer-rules.yaml` 规定。后端是把命令（写）和查询（读）分开的结构，下表按从下往上堆叠的顺序排列。上层调用下层，反过来不允许。

层同时使用全称和简称。L 后面的数字是堆叠的高度，LM 是夹在两层之间、辅助紧邻上层的中间层（高度 1.5、2.5）。文档在第一次出现时像“无依赖组件层（L1）”这样把全称和简称一起写出，之后也可以只写简称。简称来自检查器和层映射读取的标识符，因此不会改变。

| 层 | 承担的角色 |
|---|---|
| 无依赖组件层 (L1) | 纯函数、常量、类型这类既不知道框架、也不知道其他层的部件 |
| 共享基础层 (LM1) | 基础实体、数据库配置、审计记录之类由 L2 注入的公共基础 |
| 数据访问层 (L2) | 单个领域的存储与查询、命令服务与查询服务 |
| 领域协调层 (LM2) | 把同一关注点的 L2 服务组合起来、供 L3 复用的协调 |
| 用例组合层 (L3) | 完整处理一个用例的组合服务 |
| 请求入口层 (Route) | 接收并校验请求、只调用 L3 的入口 |

Web 前端使用 Foundation → Contract → DataState → Primitive UI → Semantic Component → Feature Block → Route Surface → App Shell 顺序的层。每一层可以引用哪些层、同一段之间能否相互引用，也都写在这个文件里。

### 落地到语言

落地到具体语言时有三条原则。

- **以任何项目中都有的载体为基础。** 层的布局用该语言任何项目中都有的东西来表述。Kotlin 是包段，Go 是 `internal/` 下的包路径，Rust 是模块路径，TypeScript 是文件夹和文件后缀。
- **更强的载体叠加在其上。** 如果有 Gradle 模块、Cargo workspace、Nest 模块，方向就由编译器或容器来守。没有也不跳过布局。
- **边界由该语言的编译器、包系统和 linter 守住。**

命名也遵循同样的原则。公共规则（`core/rules/naming-convention.yaml`）只规定大小写写法和应避免的词。例如，用 `Coordinator` 或 `Service` 代替职责含糊的 `Manager`，用 `Util` 代替 `Helper`，实现类不加 `Impl`。其余遵循语言的惯例。各语言的写法见[参考中的约定](../reference/conventions/kotlin.md)文档。

### 用标记留下角色

文件的层和领域可以用注释标记写明。

```kotlin
/**
 * @strata:layer L2
 * @strata:domain order
 */
class OrderCommandService(/* … */)
```

Go 遵循 godoc 惯例，不带 `@`，写成 `strata:layer L2`。标记目前是给人读、用 `grep` 查找的。工具包的钩子不读取标记，而是根据项目的层映射（layer map，按路径写明层的 `.strata/layer-map.yaml`）和文件路径判断层。

### 用工具拦截的顺序

拦截违规的手段按强度从高到低这样使用。

1. **编译器与可见性。** 编译不通过，违规就进不来。Go 的 `internal/` 和禁止循环 import、按 Gradle 模块划分的 Kotlin 项目的模块依赖和 `internal`、Rust workspace 的 crate 依赖方向和 `pub(crate)` 都属于这一类。
2. **在 CI 中运行各语言的架构检查工具。** ArchUnit、dependency-cruiser、depguard 等工具读取层规则进行检查。工具包用 [`kb enforce run`](grades-and-checks.md) 包装它们，附上等级和记录。
3. **工具包的钩子作为快速通道。** 钩子是在应用写文件这类既定时刻自动执行的命令。`kb check-layer` 和 `kb validate-naming` 是每次写文件时都可以运行的钩子命令。项目把它们注册到应用的钩子配置中使用，不必等 CI 就能立刻得到提示。
4. **评审。** 只留给工具拦不住的部分，比如同一个包内文件之间的引用。

新规则从这个顺序的下端（评审、警告）开始，确认数字后再往上提。如何提升等级见[检查与等级](grades-and-checks.md)。

## 示例

用一个服务来验证“含义相同，只是表达不同”这句话。订单领域的“命令服务”在任何语言中都是 L2 层，但放置位置和名字如下所示各不相同。

| 语言 | 位置 | 名字 |
|---|---|---|
| Kotlin · Spring | `com.example.shop.data.order` 包——包段 `data` 表示 L2 | `OrderCommandService` |
| Go | `internal/dataservice/order` 包——路径中的 `dataservice` 表示 L2 | `order.CommandService`——包本身已经是关注点，所以不像 `order.OrderService` 那样重复同一个词 |

两种情况下，这个服务都不把同一段的其他服务作为字段持有，Route 也不直接调用这个服务，而是调用 L3 用例。含义相同，只是表达不同。

## 常见误解

- **“层就是文件夹结构。”** 层是角色，文件夹只是体现角色的一种方式。也有像 Rust 那样用模块路径、像 TypeScript 那样用文件夹加文件后缀来体现层的语言。
- **“加上标记，钩子就会检查层。”** 目前钩子不读取标记。层的判断依据是层映射和路径。
- **“对小项目来说，分层太重了。”** 工具包的一张 should 卡片建议：预计寿命一年以上，或者有两个以上写数据的领域，就从一开始分好层。一次性工具或脚本除外。
- **“命名规则用一套公共规则适用于所有语言。”** 公共规则是最小限度的，其余由语言的惯例决定。

## 相关文档

用工具拦截层规则时以什么强度拦截，接着看[检查与等级](grades-and-checks.md)。层和命名在你的技术栈中是什么样子，请查阅各语言的约定。

- 各语言约定：[Kotlin · Spring](../reference/conventions/kotlin.md) · [Next.js · React](../reference/conventions/next-web.md) · [Go](../reference/conventions/go.md) · [NestJS](../reference/conventions/nest.md) · [Rust](../reference/conventions/rust.md) · [SwiftUI](../reference/conventions/swiftui.md) · [Python（提案）](../reference/conventions/python.md)
- 层规则原件：[layer-rules.yaml](../../../core/rules/layer-rules.yaml)
