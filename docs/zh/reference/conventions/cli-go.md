---
title: Go CLI · 守护进程约定
status: ready   # draft | ready — 只有 ready 页面会公开
translated_from: 4c7f91b2d786
---

# Go CLI · 守护进程约定

## 摘要

这是为用 Go 编写命令行工具或长期运行的守护进程的人准备的查阅页：如何划分包，用什么来守住边界。配置文件（profile）是 `cli.go`，状态为 active，意思是有在真实项目（拥有多个二进制文件的 Go 守护进程）中运行过这个配置文件检查器的记录。那份记录不是 CI，而是直接运行检查器得到的测量，其中留下了违规数逐步减少的过程。

CLI·守护进程不用后端服务的六层，而是用**入口 → 核心 → 适配器**的形状。工具包规则文件中的 `cli` 层组（Core·Adapter·Entry）是这个形状的正本。思路是一样的。适配器（文件、网络、外部进程、存储）只做简单的控制，核心包把它们组合起来完成工作，由 `cmd/<二进制>` 一处挑选实现并把它们接起来。核心用小接口（端口）自行定义所需的功能，不知道适配器。适配器之间也互不知道。

边界由编译器（禁止循环 import）、`internal/`，以及配置文件的 depguard 模板来守住。命名、错误、格式等 Go 惯例与 [Go 服务约定](go.md)相同，从那里可以接到官方文档。

## 表

各个包负责的工作如下。

| 位置 | 负责 | 可以 import 什么 |
|---|---|---|
| `cmd/<二进制>` | 解析标志、读取配置、创建并注入适配器、处理信号、退出码 | 任何东西 |
| `internal/<功能>`（核心） | 工作本身。所需的外部功能用小接口自行定义 | 其他核心包、标准库 |
| `internal/adapters/<名称>` | 与文件·网络·进程·存储等外部的连接，只做简单的控制 | 核心定义的类型、标准库 |

配置文件的 depguard 模板（`.golangci.yml.template`）拦截的是下面两条规则。

| 规则 | 拦截什么 |
|---|---|
| `adapters-stay-apart` | 适配器 import 其他适配器或 `cmd` |
| `core-has-no-adapters` | 不是适配器的 `internal/` 包 import 适配器或 `cmd` |

`cmd/` 没有规则，因为那是挑选并接起适配器的地方。

## 补充

**`main` 保持轻薄。** `cmd/<二进制>` 是接线的地方，不是干活的地方。这里没有检查规则，工作一旦堆积，边界就看不见了。实际上在使用这个配置文件的项目中，最大的二进制包也长到了几万行，出现了好几个直接调用适配器的文件。只把标志·配置·组装·信号·退出码放在 `main` 中，其余搬到 `internal/` 的核心包。多个二进制使用同一段代码时，把那段代码放在 `internal/`，由各个 `cmd/` 引用。

**`os.Exit` 只在 `main` 中调用。** 核心和适配器返回错误，退出码由 `main` 决定。`os.Exit` 会跳过 `defer`，在深处调用的话清理代码就不会执行。

**守护进程的生命周期。** 用 `signal.NotifyContext` 把信号转换为 `context` 取消，并把这个 `context` 传给核心。所有长期运行的 goroutine 都必须在 `context` 被取消时结束，`main` 等它们结束后再退出。

**标志与子命令。** 标准 `flag` 够用就用它。只有子命令很多、需要帮助和自动补全时才选用库，并且一个项目只用一个。

**日志。** 统一为一种。新代码推荐使用能输出结构化日志的标准 `log/slog`。核心包通过注入获得 logger，不自己创建全局 logger。

**平台相关代码。** 不同操作系统的不同实现用文件名后缀（`_windows.go`、`_darwin.go`）或 `//go:build` 行来区分。同一功能的各平台文件放在同一个包中，公共接口在核心一侧定义。CI 在每个支持的操作系统上运行构建和测试。

**一起打包的文件。** 模板、静态页面、默认配置这类文件用 `go:embed` 打进二进制。打包的文件放在使用它的包旁边。

**测试。** 默认使用 `go test -race ./...`，同时启动多个二进制的测试放在单独的目录（比如 `e2e/`）中。测试文件（`*_test.go`）默认不受 depguard 规则约束（`files` 中的 `"!$test"`）。这是因为测试可能会把适配器当作测试替身使用；如果连测试也要检查，就从规则中删掉 `"!$test"`。

**引入检查器。** 把模板中的 `{{MODULE}}` 换成 `go.mod` 的模块路径，保存为 `.golangci.yml`。把适配器放在 `internal/adapters/` 以外位置的项目，只需修改两条规则中的路径。第一次运行会出现原有的违规，先分成要修的（并写下理由）和要保留的，再逐步减少。在 CI 中挂上 `go vet ./... && golangci-lint run ./... && go test -race ./...`。模板说明见[执行模板说明](../../../../profiles/cli.go/enforcement/README.md)。

**记录检查结果。** 模板只开启 depguard，所以用 `"$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family layers --count-regex '\(depguard\)' -- golangci-lint run ./...` 包装后，只会统计层违规并留在 vault 中。详见[包装已有检查器](../../guides/wrap-an-existing-checker.md)。本页的工具包命令写作 `"$STRATA_PYTHON" "$STRATA_KIT/…"`。在 Claude Code 会话中，这两个值由插件设置；在会话之外，`sh <plugin>/hooks/run.sh where` 会显示它们（[安装](../../getting-started/01-install.md)）。

**卡片。** 这个配置文件没有默认开启的卡片。如果是没有数据库的工具，就在采纳提问中拒绝“删除只做软删除”这类存储卡片，并写下理由。

**标记。** 放在 godoc 注释中，不带 `@`。适配器用 `// strata:adapter <库>` 写明它包装的是什么。文件的层用工具包规则文件中 `cli` 组的名称来写，如 `// strata:layer Core`、`// strata:layer Adapter`、`// strata:layer Entry`。标记是什么，见[层与命名](../../concepts/layers-and-naming.md)。
