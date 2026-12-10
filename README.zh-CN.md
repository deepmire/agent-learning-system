# 共享 Agent 工作系统（ALS）

**简体中文 | [English](README.md)**

ALS（Agent Learning System）是一个轻量、由用户控制的工作流与经验沉淀层，供多个编程 Agent 共享。它让不同 Agent 使用统一的工作方式，并在获得用户明确授权后，将经验保存为跨项目可复用的规则或 Skill。

**ALS 不替代 Agent 自身的 Harness / Runtime。**

## 工作原理

ALS 通过向 Agent 已有的指令发现入口添加少量指针（instruction pointers）来完成集成。指针告诉 Agent 共享 ALS 文件所在的位置。Agent 加载这些指令后，应读取指针引用的工作流和规则，并将其与现有 Workspace、项目指令一起遵循。

~~~text
Agent 启动 / 加载自身原生指令
        |
        v
Agent 全局指令指针
        |
        +----> 共享 WORKFLOW.md
        |
        +----> 共享 RULES.md
        |
        v
Workspace 指令文件（安装时配置）
        |
        +----> Workspace PROJECTS.md
        |
        v
相关项目指令（AGENTS.md、README、架构文档）
        |
        v
Agent 使用自己的 Harness、工具、Hooks 和 MCP 执行任务
        |
        v
用户纠偏？立即应用到当前任务
        |
        v
用户明确授权持久化后，按正确范围保存
        |
        v
其他 Agent 在后续任务中读取同一份共享规则
~~~

这是**基于指令的集成方式**，不是后台服务。ALS 不会向 Agent 强行注入上下文，不会拦截每一次工具调用，也不能强制 Agent 遵守指令。指针何时被加载，取决于 Agent 自身的指令发现机制。Skill 能被发现，也不代表它会在每项任务中自动触发。

## ALS 与 Agent 现有 Harness 的关系

| 层次 | 职责 | 示例 |
|---|---|---|
| Agent Harness / Runtime | 运行 Agent，管理上下文、工具执行、权限、状态和编排 | Agent Loop、Hooks、MCP Server、Commands、原生 Skills |
| ALS 共享工作流 | 描述 Agent 应如何开展通用任务 | WORKFLOW.md |
| ALS 共享学习规则 | 定义如何处理纠偏和可复用流程 | RULES.md、self-improving Skill |
| Workspace / 项目指令 | 描述当前工作区和具体项目的约束 | Workspace AGENTS.md、PROJECTS.md、项目 AGENTS.md、README |

ALS 不接管、不复制，也不负责运行 Agent 自己的 Hooks、MCP、Commands、Skills、设置或 Runtime。这些仍由 Agent 自身配置和执行。项目专属指令也继续保留在各自仓库中。ALS 只是与它们并行提供共享指导，不是新的 Agent Runtime 或编排框架。

## 共享目录结构

共享目录的位置和名称完全由用户决定，没有固定的全局路径：

~~~text
<your-shared-directory>/
├── WORKFLOW.md
├── RULES.md
├── rules/                 # 按需创建领域规则文件
└── skills/
    └── self-improving/
        ├── SKILL.md
        ├── LICENSE
        ├── references/
        │   └── skill-authoring.md
        └── assets/
            └── SKILL.template.md
~~~

- **WORKFLOW.md**：通用任务流程，包括建立上下文、读取相关指令、进行聚焦修改、响应用户纠偏、验证工作并报告实际结果。它描述的是工作流程，不是 Runtime Harness。
- **RULES.md**：经用户明确授权的、简洁且跨项目通用的规则，以及领域规则的 Topic Index。建议软预算为 80 行，但这不是写入限制。
- **rules/<topic>.md**：可选的跨项目技术经验。只有当前任务与 Topic Index 中的领域匹配时才读取。路径以共享 RULES.md 所在目录为基准；不会为每个 Agent 创建副本或链接。
- **skills/self-improving/SKILL.md**：指导 Agent 如何应用纠偏、判断经验范围，以及如何保存经过验证的多步骤流程。

共享目录是跨 Workspace 工作流、规则和共享 Skills 的唯一事实来源。Agent 专属指针文件只保存路径和简短读取说明，不复制这些文档。

## 安装

克隆仓库（或进入已有 checkout），然后运行安装脚本。

### 为当前用户和一个 Workspace 安装

~~~bash
git clone https://github.com/deepmire/agent-learning-system.git
cd agent-learning-system

mkdir -p "$HOME/agent-config/my-rules"
bash install.sh \
  --shared-dir "$HOME/agent-config/my-rules" \
  --workspace "$HOME/develop"
~~~

请将示例路径替换为你实际选择的路径。

### 仅安装全局集成

如果希望共享工作流在多个 Workspace 中可用，但暂时不集成某个具体 Workspace：

~~~bash
bash install.sh --shared-dir "$HOME/agent-config/my-rules"
~~~

这会安装共享文件、全局指令指针，以及受支持的 Skill 发现链接；不会创建 Workspace 的 PROJECTS.md 或 Workspace 级指针。之后可以再次运行安装脚本添加 Workspace：

~~~bash
bash install.sh \
  --shared-dir "$HOME/agent-config/my-rules" \
  --workspace "/path/to/workspace"
~~~

### 安装器会修改什么

安装器会创建缺失的共享文件，确保共享目录中存在 rules/，并通过受支持的发现入口添加指针。已有规则和 Topic Index 内容会被保留；安装器不会为每个 Agent 创建独立的 rules/ 链接或副本。

| Agent | 全局发现集成 | Workspace 集成（提供 --workspace 时） |
|---|---|---|
| Codex | ~/.codex/AGENTS.md | Workspace 根目录 AGENTS.md |
| OpenCode | ~/.config/opencode/AGENTS.md | Workspace 根目录 AGENTS.md |
| Pi | ~/.pi/agent/AGENTS.md | Workspace 根目录 AGENTS.md |
| Grok Build（Terminal） | ~/.grok/AGENTS.md | Workspace 根目录 AGENTS.md 和 .grok/rules/shared-agent.md |
| Cursor | ~/.cursor/plugins/local/shared-agent-working/ 下的本地插件 | .cursor/rules/shared-agent.mdc |
| Claude Code | ~/.claude/CLAUDE.md | Workspace 根目录 CLAUDE.md |
| Gemini CLI | ~/.gemini/GEMINI.md | Workspace 根目录 GEMINI.md |
| Google Antigravity | 共用 ~/.gemini/GEMINI.md | Workspace AGENTS.md / GEMINI.md |
| GitHub Copilot | 个人指令由客户端管理 | Workspace AGENTS.md 和 .github/copilot-instructions.md |
| Windsurf Cascade（旧版兼容） | ~/.codeium/windsurf/memories/global_rules.md | .windsurf/rules/als-shared.md |
| Grok Build Agents Window | 使用兼容 Cursor 的规则集成 | .cursor/rules/shared-agent.mdc |

安装器还会为受支持的 Agent 创建原生 Skill 发现链接，包括 Claude Code、Gemini CLI、Antigravity 和 Copilot Workspace Skills。Copilot 个人指令由客户端管理，安装器不会修改其 UI 设置。Windsurf 目前仅提供旧版 Cascade 规则文件的兼容适配。具体路径和版本限制见[Agent 兼容性说明](docs/agent-compatibility.md)。Cursor 可能需要重新加载窗口或重启，才能加载本地插件和规则。

具体效果仍取决于各 Agent 支持的指令发现机制及其配置。安装器能够创建指针，但不能保证每个 Agent 版本、启动方式或自定义 Runtime 都会加载或遵守它。集成新 Agent 或自定义 Agent 时，请检查其官方文档，并确认指令确实出现在 Agent 当前活动上下文中。

### Workspace 中会发生什么变化

提供 --workspace 后，安装器会向 Workspace 根目录的 AGENTS.md 添加由 ALS 管理的指针区域；仅当 PROJECTS.md 不存在时才创建它，并配置受支持的 Workspace 规则入口。

示例：

~~~text
<workspace>/
├── AGENTS.md             # Workspace 指令 + ALS 指针
├── PROJECTS.md           # 当前 Workspace 自己的项目地图
├── checkers/
│   └── document_checker/
│       ├── AGENTS.md     # 项目专属指令
│       └── ...
└── other-projects/
~~~

PROJECTS.md 属于当前 Workspace，不放在全局共享目录中，因为不同 Workspace 的项目结构各不相同。安装器只会创建一个起始模板，你需要根据实际目录和仓库结构补充项目地图。

全局指针指向共享的 WORKFLOW.md 和 RULES.md。Workspace 指针还会要求 Agent 在文件存在时读取当前 Workspace 的 PROJECTS.md，随后读取相关项目自身的指令。

详细的 Agent 路径、Skill 发现位置及版本兼容边界见 [Agent 兼容性说明](docs/agent-compatibility.md)。\n\n## Agent 执行任务时会发生什么？

例如，在一个 Workspace 中启动 Codex，并要求它修改某个 checker 项目：

1. **加载原生指令。** Codex 使用自己的 Runtime 启动，并根据当前启动上下文加载支持的全局和 Workspace 指令。
2. **发现 ALS。** ALS 指针告诉 Codex 共享目录的准确位置，并要求读取 WORKFLOW.md 和 RULES.md。Topic Index 再将任务路由到相关领域规则；领域规则路径以共享 RULES.md 所在目录为基准。
3. **建立 Workspace 上下文。** 如果安装了 Workspace 集成，Codex 会读取 Workspace 的 AGENTS.md 和 PROJECTS.md。
4. **建立项目上下文。** Codex 读取相关项目的 AGENTS.md、README、架构说明、代码和测试。
5. **使用自己的 Harness 执行。** Codex 使用自身的工具、Hooks、MCP Server、Commands 和 Skills 执行任务，并遵循各层适用的指令。
6. **立即应用纠偏。** 如果用户纠正了执行方式，Agent 应停止被否定的做法并调整当前任务，不应为了先写文档而打断工作。
7. **只保存获准的经验。** 用户批准跨项目经验持久化后，通用规则进入 RULES.md，技术经验进入匹配的 rules/<topic>.md，仅属于项目的约定留在项目指令中。写入前先检查目标文件，尽可能更新已有规则。一次性指令不保存。
8. **验证并报告。** Agent 运行相关检查、审查修改，并如实报告通过、失败或未执行的检查。

这些指令应当协同工作，而不是互相覆盖。ALS 提供跨项目工作约定；Workspace 和项目文件提供本地上下文与约束。Agent 仍需按照指令优先级处理真实冲突；如果歧义会实质影响任务，应向用户确认。

## 非破坏性集成与指令冲突

ALS 必须与用户已有的 Workspace 和 Agent 配置共存，不能擅自接管无关的指令文件。

### 文件所有权策略

| 现有目标 | 安装器行为 |
|---|---|
| Workspace 根目录的 AGENTS.md | 保留所有已有文本，只追加或更新 ALS 管理的 marker 区域；修改前备份原文件 |
| Agent 全局指令文件（例如 ~/.codex/AGENTS.md） | 保留所有已有文本，只追加或更新 ALS 管理的 marker 区域；修改前备份原文件 |
| Workspace Cursor / Grok 规则文件（位于 ALS 集成路径） | 仅在文件不存在时创建；如果已有未标记的用户文件，则原样跳过并报告 |
| 已有 Cursor 本地插件或没有有效 ALS 所有权标记的插件规则 | 保持不变，不接管、不覆盖 |
| Workspace PROJECTS.md | 仅在不存在时从模板创建；已有项目地图保持不变 |
| 共享 WORKFLOW.md、RULES.md 和 Skill 文件 | 仅在不存在时创建；重新安装时保留用户自定义内容 |
| 项目级 AGENTS.md 和项目规则 | Workspace 集成过程中绝不修改 |

ALS 管理的区域由明确的 marker 标记。重新安装时，ALS 只能替换自己拥有的、有效 marker 成对包围的内容，区域之外的文本仍归用户所有。如果 ALS 已管理的文件中 marker 缺失、重复或格式错误，安装器会报告错误并保持文件不变。符号链接以及冲突的既有 Agent 专属文件会被跳过，不会跟随或替换。

跳过某个集成入口意味着 ALS 没有通过该入口完成集成。安装器会报告路径和原因，不会为了让安装看起来成功而静默覆盖文件。用户可以选择其他受支持的集成入口，或手动解决冲突。

### 指令冲突处理

ALS 提供跨项目默认约定，不覆盖用户在本地 Workspace 或项目中的要求。

- 系统、平台和安全约束始终具有最高优先级。
- 用户当前任务中的明确指令优先于长期约定，但不能违反更高优先级的安全或平台约束。
- 对正在修改的范围，采用最具体且相关的指令。项目要求约束该项目，Workspace 要求约束该 Workspace，ALS 规则是跨项目通用默认值。
- 某个项目有意采用不同于 ALS 通用规则的本地约定，并不自动构成错误。该项目应遵循适用的本地要求，但不要因此修改共享规则。
- 如果同一范围内的两条适用指令确实冲突，或无法安全判断其意图，应在做出有重大影响的选择前询问用户。
- 绝不通过修改或删除用户拥有的指令来解决冲突。除非用户明确授权扩大适用范围，否则不要把项目专属例外提升为共享 RULES.md 规则。

## 用户纠偏如何转化为共享经验

- 每次用户纠偏都应立即应用到当前任务。
- 不要把一次性要求转化为永久规则。
- 获得持久化授权后，项目专属约定写入该项目的 AGENTS.md 或文档。
- 只有用户明确表示规则具有通用性、未来也应适用，或明确要求记住 / 保存时，才将跨项目通用规则写入共享 RULES.md，将领域或工具链经验写入共享 rules/<topic>.md。
- 简单的行为纠偏属于规则，不应创建 Skill。
- 只有真正多步骤、可复用，并且具备通过验证的检查、明确的失败模式以及至少一个已排除的失败方案时，才创建独立 Skill。
- 写入前对目标文件进行语义检查；优先更新已有规则，不创建相互竞争的副本。
- 只有 Topic Index 与当前任务匹配时才读取领域文件。路径相对于共享 RULES.md 所在目录。
- 只有用户明确要求时才执行规则 GC。先展示提案和 Diff，等待用户批准后再修改。本地健康检查脚本只验证结构和完全重复项，不判断语义重复或规则是否过时。
- 绝不保存密钥、凭证、客户 / 患者数据或私人对话记录。

由于所有 Agent 都指向同一个共享目录，某条规则写入后，其他 Agent 在后续任务中读取该文件时也能使用它。ALS 不会自动向其他 Agent 广播消息，也不提供实时上下文同步。

## 执行跟踪与能力边界

当前项目是一个 Markdown 指令与安装系统，**不是执行监控平台**。

- 它不会独立记录 Agent 是否真的读取了某个文件。
- 它不会收集每一条 Prompt、工具调用、Hook 或 MCP 调用。
- 它不会创建统一的任务时间线，也不会把用户纠偏与代码变更自动关联起来。
- 它不会自动验证 Agent 是否遵循工作流。
- 它不运行后台守护进程、数据库或中央事件收集器。

Agent 可能有自己的会话历史、日志和工具追踪；Git 记录代码变更；共享文件记录当前沉淀的经验。这些目前是彼此独立的数据来源，并不是统一的 ALS 审计轨迹。因此，不要把指令指针或 Agent 自称已读取某文件，当作其实际执行情况的独立证据。

## 更新、内容保留与迁移

安装器遵循非破坏性集成策略：创建缺失文件，保留用户所有的内容，只更新有效 ALS marker 管理区域，跳过与未标记用户文件冲突的 Agent 专属入口，并在托管修改前备份文件。

- 旧版共享 HARNESS.md 会迁移为 WORKFLOW.md。
- 旧版共享 PROJECTS.md 会在目标 Workspace 尚无该文件时移动到该 Workspace；如果目标位置已经存在文件，则以目标文件为准。

更新 Git 仓库 checkout 时，安装器不会覆盖你已经自定义的共享指令。若要采用仓库中的新版默认内容，请先审查仓库版本，再有意识地将需要的变更合并到自己的共享文件中。

## 第三方归因

self-improving Skill 改编自 [kulaxyz/self-learning-skills](https://github.com/kulaxyz/self-learning-skills)。

- **上游项目：** kulaxyz/self-learning-skills
- **上游作者 / 版权持有人：** kulaxyz
- **许可证：** MIT
- **保留的许可证声明：** [skills/self-improving/LICENSE](skills/self-improving/LICENSE)
- **改编内容：** 从用户纠偏中学习、去重、工作流验证、Skill 编写和敏感信息安全等方面选取的理念与材料。

ALS 根据用户控制的设计调整了上游方案：纠偏立即应用于当前任务，但只有在用户明确表示后才持久化跨项目规则；只有经过验证的多步骤可复用流程才会创建独立 Skill。

完整第三方声明见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。

## 脚本与实现

安装器和集成脚本只负责设置文件和指令发现指针。项目没有 Runtime 数据库、后台守护进程或强制 Hook。你可以直接编辑自己选择的共享目录中的 Markdown 文件。

运行确定性的本地规则健康检查：

~~~bash
python3 scripts/check_rules_health.py --shared-dir "$HOME/agent-config/my-rules"
~~~

检查内容包括 Topic Index 中的路径是否有效、是否存在未登记的领域规则文件、基本 Markdown 格式约定、完全重复的规则条目，以及是否超过建议的软行数预算。

超过预算只会产生 warning，不会阻止写入。语义重叠、规则冲突和规则时效性仍由 Agent 根据上下文判断。该检查脚本不是 CI 门禁。
