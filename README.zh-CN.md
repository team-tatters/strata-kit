<div align="center">
    <img src="./media/strata-kit-symbol.svg" alt="strata-kit symbol: layers stitched across a fault" width="160" height="160"/>
    <h1>strata-kit</h1>
    <h3><em>Work in layers. Keep the thread.</em></h3>
    <p align="center">分层构建，线索不断。</p>
</div>

<p align="center">
    <a href="https://github.com/team-tatters/strata-kit/stargazers"><img src="https://img.shields.io/github/stars/team-tatters/strata-kit?style=social" alt="GitHub stars"/></a>
    <a href="https://github.com/team-tatters/strata-kit/blob/main/LICENSE"><img src="https://img.shields.io/github/license/team-tatters/strata-kit" alt="License: MIT"/></a>
    <img src="https://img.shields.io/badge/python-3.11%2B-3776AB" alt="Python 3.11+"/>
    <img src="https://img.shields.io/badge/agents-Claude_Code_%C2%B7_Codex_%C2%B7_AGENTS.md-263D3A" alt="Agents: Claude Code, Codex, AGENTS.md"/>
    <img src="https://img.shields.io/badge/locales-6-C86646" alt="6 locales"/>
</p>

<p align="center">
    <a href="./README.md">English</a> ·
    <a href="./README.ko.md">한국어</a> ·
    <a href="./README.ja.md">日本語</a> ·
    <strong>简体中文</strong> ·
    <a href="./README.es.md">Español</a> ·
    <a href="./README.fr.md">Français</a>
</p>

strata-kit 是一套与 AI 编程智能体协作的方法论，以工具包的形式提供。它的核心是记录：工作的每一步都写进一个普通的 Markdown 文件夹（vault），每个主题只保留一份就地更新的文档，每个新的会话、智能体或人都从这些相同的文档开始。正因如此，工作才能保持一致并跨会话延续，而不是每次对话都从头再来。

它首先运行在 Claude Code 上，也可以运行在 Codex 以及任何读取 `AGENTS.md` 和 `SKILL.md` 的智能体上，包括你用 API 密钥自行运行的智能体。

作者：n0roo · 许可证：[MIT](LICENSE)

## 从哪里开始

下方快速入门安装的是完整版。已安装完整版的用户可跳过此步骤。如果只需要手动工作流，请选择 **Strata Workflows**。它沿用现有文档，无需钩子、本地 MCP 服务器或 Python。使用 `/strata-workflows:planning` 开始。添加市场后，只安装所需的版本。

```sh
claude plugin marketplace add team-tatters/strata-kit
claude plugin install strata-workflows@strata-kit
```

| 你想要 | 从这里开始 | 你会得到 |
|---|---|---|
| 在一个项目上试用 | [快速开始](#快速开始) | 一个 vault、插件、生成的指引和第一次会话 |
| 理解其理念 | [它提供什么](#它提供什么) | 在一页中了解记录、规格、建议卡片、技能和检查 |
| 为你的技术栈挑选规则 | [配置文件](#配置文件) | 哪些配置文件已在真实项目中验证，哪些仍是草案 |
| 查阅资料 | [文档](#文档) | 卡片、技能、命令和配置文件的生成表格 |
| 了解当前状态 | [当前状态](#当前状态) | 测量了什么、怎样测量的，以及各配置文件的状态 |

## 适用对象

主要面向与编程智能体协作的开发者，尤其是独自把项目从规划带到生产环境的工程师。规划者、设计师和运维人员通过同样的记录参与进来：规划文档与规格、决策以及运维信号。本工具包还没有为这些角色准备完整的专属工作流，也还没有被整个团队使用过。

## 它提供什么

- **始终保持最新的记录。** vault 保存三类记录。工作日志（会话、任务、测试证据）只追加不修改。活文档按主题各一份，描述事物现在的状态，就地更新，并引用其来源的工作日志。索引（决策列表、主题页面）由前两者生成，从不手工编辑。决策由 CLI 写入，每条一个文件，只能通过一条替代它的记录来改变。每个会话都以一次交接结束，交接写明哪些事项未完成以及是什么阻碍了它们。
- **趋于收敛的规格。** 规划文档链接到描述现状形态的规格；规格通过 `covers` 拥有代码；覆盖率门禁会报告没有所有者的已变更代码，以及代码已发生移动的已实现规划，并按项目分级（`advisory` · `default` · `block`），对采用之前就已存在的缺口设有基线。
- **不借助智能体也能学会的方法。** 这些约定（按角色分层、按语言命名，先规划再规格再代码，决策与交接写入文件）是为智能体编写的，但人也可以用同样的方式学习和使用。
- **建议卡片，而不是散文式规则。** 每张卡片都有主张、强度（`must` · `should` · `may`）、适用与不适用的情形、证据、反例以及验证方法。`must` 不容商量；`should` 可以在记录理由后关闭。八条基础规则适用于每个项目。
- **以证据收尾的技能。** 16 个核心技能（入口与路由、指引向导、规划、规格、订单、构建任务、验证、评审、决策、知识更新、交接、提炼、翻译、回顾、运维信号、安全），提供六种语言，另有可选扩展包（构思、设计）。每个技能都说明何时使用、以什么证据结束，以及智能体想跳过某一步时会找的借口和对每个借口的回答。六个角色（builder、worker、reviewer、supporter、operator、librarian）各自规定了可以做和不可以做的事。
- **应用有钩子就用钩子，没有就用普通文件。** 在 Claude Code 中，钩子和卡片引导整个流程：会话开始时的头部信息显示项目、它的 `must` 卡片以及从文件中读取的下一步行动，并且在上下文被压缩之前由钩子保存状态。在没有钩子的地方，同样的指引和技能就是普通的 `AGENTS.md` 和 `SKILL.md` 文件，知识库引擎则是一个命令行工具和一个 MCP 服务器。
- **围绕你已有检查器的分级检查。** `kb enforce run` 包装现有的检查器（分层测试、dependency-cruiser、lint），并记录每一次运行，因此一个规则族可以在其数据明确之后再提升等级。

## 文档

由源文件生成的参考表格：[卡片](docs/reference/cards.md) · [技能](docs/reference/skills.md) · [命令](docs/reference/cli.md) · [配置文件](docs/reference/profiles.md)（韩语：`docs/ko/reference/`）。指南和概念页面正在编写中。面向智能体的完整方法论参考位于 `core/docs/en/`。

## 目录结构

```text
core/       基础规则(constitution/)、建议卡片、角色、模式、分层与命名规则、文档(六种语言)
profiles/   按技术栈打包: 卡片选择、layer-map 与检查器模板、约定
skills/     SKILL.md 流程与 registry.yaml(入口技能读取的路由表); packs/
kb/         知识库引擎: 存储、搜索、门禁、决策 CLI、MCP 服务器
tools/      向导、插件与打包生成器、校验器、doctor、度量、evals 运行器
adapters/   Claude Code 插件与 Codex 打包的输入
i18n/       术语表与待翻译标记
```

## 配置文件

| 配置文件 | 状态 |
|---|---|
| `core.generic` | active |
| `frontend.next-web` (Next.js / React) | active |
| `backend.kotlin-spring-cqrs` | active |
| `frontend.swiftui` | active |
| `cli.go` | active |
| `backend.go-service`, `backend.typescript-nest`, `service.rust` | draft |

*active* 表示该配置文件已在真实项目中使用，其分层规则的检查器已在该项目上运行并留下了记录。draft 配置文件已有文档和规则，但其检查器尚未在项目中得到验证。

## 快速开始

环境要求：Claude Code，以及工具包建立自己的 Python 环境时借用的 [uv](https://docs.astral.sh/uv/)。

1. 安装插件。strata-kit 的公开仓库就是插件市场。

   ```sh
   claude plugin marketplace add team-tatters/strata-kit
   claude plugin install strata-kit@strata-kit
   ```

   它会注册会话开始头部信息钩子、压缩前快照钩子、各项技能、六个角色智能体以及知识库 MCP 服务器，工具包的工具和引擎也一并装在插件里。插件只有一个，包含全部六种语言；指引和技能的语言在生成指引时选择。

2. 打开新会话并阅读头部信息。在第一次打开的会话中，工具包会建立自己的 Python 环境，15 秒内准备好时这次会话就直接显示头部信息。超过时会显示一行正在准备环境的提示，头部信息从下一次会话开始显示。在还没有指引的文件夹中，头部信息会提示先运行向导。

   ```text
   strata: no .strata/profile.yaml here → run strata.init-wizard first · locale en
   ```

   安装几乎不会改动你的电脑。系统 Python、全局 pip、`PATH` 和 shell 配置文件都保持原样，工具包用已有的 uv 在 `~/.strata/runtime/` 下建立自己专用的环境。没有 uv 时什么都不安装，头部信息会提示你安装 uv，或用 `STRATA_PYTHON` 指定要使用的 Python。删除时，运行 `claude plugin uninstall strata-kit@strata-kit` 并删掉 `~/.strata/runtime`（如果用安装脚本安装了 Codex 技能，还有 `~/.strata/codex`）。使用的是哪个引擎和 Python，`sh <plugin>/hooks/run.sh where` 会显示。

3. 需要时用安装脚本添加可选设置。它负责 vault（交接、任务、知识文档和度量都存放在这个普通 Markdown 文件夹里，建议使用 git 仓库）、Codex 技能和开发用的工具包克隆（`--dev`），也会一并安装插件。它不会覆盖已有文件，只有给出 `--write-rc` 时才会把环境变量追加到 shell 配置中。引擎不会猜测 vault 的位置，所以 `STRATA_VAULT` 必须指向 vault。

   ```sh
   curl -fsSL https://raw.githubusercontent.com/team-tatters/strata-kit/main/install.sh | sh -s -- --project my-app --write-rc
   ```

4. 在项目中打开会话，对智能体说“为这个项目设置 strata 指引，用中文”。向导技能会依次走过诊断 → 提议 → 批准 → 生成 → 检查，每个需要选择的地方都会问你。同样的步骤也可以用命令运行。Claude Code 会话会同时设置 `STRATA_KIT` 和 `STRATA_PYTHON`，在会话之外由 `sh <plugin>/hooks/run.sh where` 显示这两个值。

   ```sh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" diagnose  <project>
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" recommend <project> --profile <id> --uses-vault yes --locale zh
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" generate  <project> --apply
   "$STRATA_PYTHON" "$STRATA_KIT/tools/wizard.py" verify    <project>
   ```

5. 从下一次会话起，头部信息会显示项目、它的 must 卡片以及从文件中读取的下一步行动；说出你想做的事，入口技能会把它分派到合适的技能。结束时说“handoff”。

项目也可以完全不把 strata 放进共享仓库（`detached`，即安装脚本的 `--detached`）：此时指引和记录都存放在 vault 中，仓库只接收其 CI 要运行的内容。修改工具包的人如何安装，见文档安装页面中的“面向贡献者的手动安装”。

## 当前状态

- 每个核心技能都有压力场景：没有该技能时失败，有该技能时通过（`skills/*/evals/`）。
- 效果的测量方式是：用 Claude Haiku · Sonnet · Opus 和 Gemini 运行移植到 Kotlin · NestJS · Go · Rust 的 16 个会话的任务，在相同条件下比较不用工具包和使用工具包的情况。三个 Claude 模型的结构违规都从 8～14 处减少到 0～2 处，隐藏测试的通过情况保持不变。读过交接的新会话重新指出了 83～88% 的未完成工作（没有交接时为 24～30%）。
- 三个 draft 配置文件（Go 服务、NestJS、Rust）也已配备守住分层的结构检查。
- `core/docs/en/` 下的文档树以及规则文件、模板和检查器 README 都是英文的。许多 `kb` 代码注释和部分命令行消息仍是韩文。
- 与和本工具包一同打造的工作环境 [Quilt](https://quilt.tatters.io) 一起使用时，即使一个账号的用量达到上限，也会换到其他订阅账号或其他智能体，从工具包的交接接着执行工作。vault 会以 KB piece 的形式提供给所有 piece 中的会话，智能体制作的草稿和报告按版本累积在 artifact piece 中。工具包的任何部分都不依赖 Quilt。
- 新团队应当把所有检查都从 `advisory` 开始，只有在看过数据之后再提升规则组的等级。

## 参与贡献

欢迎提交 Issue 和 Pull Request，详见 [CONTRIBUTING.md](CONTRIBUTING.md)。安全问题请按照 [SECURITY.md](SECURITY.md) 中的说明报告。

第三方材料列在其旁边的 `NOTICE.md` 文件中（`skills/packs/*/`）。
