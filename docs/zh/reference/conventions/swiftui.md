---
title: SwiftUI 约定
status: ready   # draft | ready — 只有 ready 页面会公开
translated_from: be4d97bc2115
---

# SwiftUI 约定

## 摘要

这是为用 SwiftUI 编写应用的人准备的查阅页：类型放在哪一层，状态放在哪里。SwiftUI 应用使用配置文件（profile）`frontend.swiftui`。这个配置文件是 active，意思是文档、规则和检查器模板都已经有了，并且有在真实项目中运行过该配置文件检查器的记录。

层与 Web 一样是八层（Foundation → … → App Shell），引用方向也与 Web 相同。不同之处在于定层的依据：在 Swift 中，层不由目录决定，而由**文件所含类型的角色**决定；文件不必移动，在 `.strata/layer-map.yaml` 中按角色分类即可。执行的权威版本是编译器。把层逐个提升为本地 SPM 包，边界就会通过 `import` 显现出来、由编译器把关；类型引用检查器（`check-swift-layers.py`）只负责同一模块内文件之间的方向。

状态的所有者是 Feature Block。创建 Store 并放入环境的工作只在 App Shell 一处进行。命名遵循 Swift API Design Guidelines，与工具包基础规则冲突时以 Swift 惯例为准。完整规则见 [SwiftUI 配置文件文档](../../../../profiles/frontend.swiftui/docs/zh/frontend-swiftui.md)和[移动端分层说明](../../../../core/docs/zh/architecture/frontend-mobile.md)。

## 表

每一层在 Swift 中对应的内容如下。

| 层 | 在 Swift 中 | 标识 | 禁止 |
|---|---|---|---|
| Foundation | 令牌 enum、纯 `Shape`、常量 | `enum {Name}Tokens`，只有 `static let` | 观察模型、I/O、视图 |
| Contract | `Codable` 模型、界面状态值、纯计算规则、端口协议 | 值类型，只 `import Foundation` | import SwiftUI、名为 `ViewModel` |
| DataState | 主 actor 上的状态所有者与 I/O | `@MainActor @Observable final class {Name}Store`, `{Name}Repository` | 渲染视图、引用其他领域的 Store |
| Primitive UI | 不了解领域的设计系统视图 | 独立包中的 `public struct {Name}: View` | 领域模型、Store |
| Semantic Component | 只接收 props 并渲染的视图 | `struct {Domain}{Purpose}View`，无环境对象 | 访问 Store、创建 Store |
| Feature Block | 界面片段的状态所有者 | 持有 Store 的 `struct {UseCase}View` | 引用兄弟领域的 Feature |
| Route Surface | `TabView`·`NavigationStack` 入口，深链接解析 | `MainTabView`, `{Flow}Flow` | 创建和引用 Store |
| App Shell | `@main`，创建全局 Store 并注入环境 | `{Name}App`, `{Name}Shell` | 领域用例逻辑 |

守住边界的阶梯如下。

| 层次 | 负责 | 强度 |
|---|---|---|
| 本地 SPM 包 | 把 Foundation·Contract·DataState·Primitive UI 从应用中拆出。包之间只允许 `dependencies:` 中声明的方向 | 编译器——权威版本 |
| target（应用·小组件·手表·测试） | target 之间的边界。共享方式是把文件加入 target | 编译器 |
| `check-swift-layers.py` | 同一模块内文件之间的方向、领域隔离、Feature 组装方向、target 共享 | 在 CI 中失败 |
| `--style` 或 SwiftLint 规则 | 视图中新引入的 `Color(hex:)`、hex 颜色字面量、系统字体（模板的三条规则） | 在 CI 中失败，建议以新行为准 |
| 编辑钩子 | git 工作树中改动的文件（`--changed`） | 以退出码 2 通知智能体 |

## 补充

**SPM 包阶梯。** 已有的应用先从一个设计系统（Foundation + Primitive UI）包开始，再依次提升 Contract、DataState。每提升一级，那条边界就会体现在 `import` 上，检查器负责的范围就缩小到应用 target 内部（Semantic → Feature → Route → Shell）。包管理只用 SPM，项目文件不手改，而是由 XcodeGen 的 `project.yml`（或 Tuist）生成。target 图要能以文本形式评审，关于层和 target 的决策才会体现在 PR 里。

**状态归属。** 环境注入也是引用。含有 `@Environment(TodoStore.self) var store`（或 `@EnvironmentObject var store: TodoStore`）的文件就引用了 `TodoStore`，因此 Semantic Component 中不应有环境对象。用 `@State`（或 `@StateObject`）创建 Store 则是拥有。全局 Store 只在 App Shell 中创建，界面范围内的状态只在 Feature Block 中创建。Route Surface 创建 Store 属于违规。Feature 只在同一领域树中由父向子组装（`today` → `today/mood`），兄弟之间共用的片段下沉为 Semantic Component。

**观察模型。** 部署目标为 iOS 17·macOS 14·watchOS 10 及以上时，默认是 `@MainActor` + `@Observable`（[Apple 迁移说明](https://developer.apple.com/documentation/swiftui/migrating-from-the-observable-object-protocol-to-the-observable-macro)）。要支持更低的目标时，使用 `ObservableObject` + `@Published`。两种模型的属性包装器和更新粒度不同，一个项目只用其中一种；如果项目选定了另一种，就把这个决定记为项目约束，让它优先于工具包默认。例如，决定在提升目标 OS 之前统一使用 `ObservableObject` 的应用，以这个决定为准。

**并发。** 视图接触的 Store 全部是 `@MainActor`。目标状态是用 `actor {Name}Repository` 隔离 I/O，再把结果送回主 actor 上的 Store，并让模型结构体满足 `Sendable`。这并不意味着现在使用这个配置文件的应用已经做到了这一点。Swift 6 的严格并发检查不要一次全开，而按 `SWIFT_STRICT_CONCURRENCY = targeted` → `complete` → 语言模式 6 的顺序开启（[Swift 6 采用指南](https://developer.apple.com/documentation/swift/adoptingswift6)）。

**命名。** 遵循 [Swift API Design Guidelines](https://www.swift.org/documentation/api-design-guidelines/)，有几处与工具包默认不同。enum case 和常量用 lowerCamelCase（`static let graceDays`），而不是 `UPPER_SNAKE`。界面状态值为 `{Name}UiState`，状态所有者为 `{Name}Store`；在移动端，ViewModel 指的是状态所有者，所以值类型不用这个名字。不使用 `Manager`、`Helper`、`Impl` 后缀。文件名与其中的顶层类型一致。

**令牌。** 令牌的权威版本是仓库中的 `tokens.json`，Swift 令牌文件是它的生成物。视图中不用 hex 颜色、系统字体、原始数值，只用 alias 名。临时值用 `/// @strata:token-exception {理由} until YYYY-MM-DD` 标注期限。

**引入顺序。** 用配置文件的 `layer-map.yaml.template` 生成 `.strata/layer-map.yaml`（`variant: mobile`），用 `check-swift-layers.py --summary` 把未分类的文件清零，然后用 `--all` 查看违规。违规分为三类：现在就修的、连同决策一起作为例外保留的、用 `--write-baseline` 固定下来只拦新增的。CI 中挂上 `--all --style --ignore-known`。模板列表见[执行模板说明](../../../../profiles/frontend.swiftui/enforcement/README.md)。

**配置文件默认开启的卡片。** “从 Foundation 到 App Shell 的前端分层”和“设计值来自令牌与变体”两张卡片以 should 加入。

**标记。** 写在 `///` 文档注释中：`/// @strata:layer Contract`。标记是什么，见[层与命名](../../concepts/layers-and-naming.md)。
