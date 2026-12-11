# ALS — Agent Learning System

ALS（Agent Learning System）是一个最小化、跨 Agent 的长期知识与持续学习系统。

**无论使用哪一家 AI Agent，都能继承用户长期积累的工作经验，理解工作习惯，接受用户纠正，并随着使用时间越来越准确地完成工作。**

## 核心设计

- **一个学习入口：** self-improving Agent Skill。
- **一种知识格式：** 可移植的 Markdown。
- **三个知识作用域：** Global、Workspace、Project。
- **一个工作区 Skill：** 统一安装在工作区 `.agents/skills/` 目录。
- **集中式知识存储：** 每个工作区只有一个 `.als/`，项目根目录不增加 ALS 文件。
- **用户控制知识升级：** 纠正立即应用；除非用户明确要求保存，否则正式知识变更必须先获批准。
- **Soft Mode：** 不依赖 Hook、强制注入、Gate、数据库、独立 Runtime 或后台服务。

## 知识目录

Global 知识跨工作区共享：

```text
~/.als/
└── rules/
    └── global.md
```

每个开发工作区只需要一个 ALS 目录。Workspace 和所有 Project 知识都集中存放在这里，项目目录本身不受影响：

```text
workspace/
├── .agents/
│   └── skills/
│       └── self-improving/
│           ├── SKILL.md
│           └── LICENSE
├── .als/
│   ├── workspace/
│   │   └── knowledge.md
│   └── projects/
│       ├── services/
│       │   └── api/
│       │       └── knowledge.md
│       └── tools/
│           └── worker/
│               └── knowledge.md
├── services/
│   └── api/
└── tools/
    └── worker/
```

项目知识路径按照项目相对于工作区的路径映射到 `workspace/.als/projects/`。例如
`workspace/services/api` 对应
`workspace/.als/projects/services/api/knowledge.md`。不会在单个项目中创建任何文件或目录。

全局目录默认为 `~/.als`，可通过 `--global-dir` 修改；旧参数 `--shared-dir` 仍作为兼容别名。
Workspace 和 Project 仍是独立作用域，只是物理上集中存放在同一个工作区 ALS 目录中。

## 安装

克隆仓库：

```bash
git clone https://github.com/deepmire/agent-learning-system.git
cd agent-learning-system
```

初始化 Global 知识：

```bash
bash install.sh
```

初始化工作区、将 Skill 安装到工作区共享技能目录，并创建集中知识目录：

```bash
bash install.sh --workspace "/path/to/workspace"
```

Skill 统一安装在 `<workspace>/.agents/skills/self-improving/`。
安装器不再创建用户级 Skill 副本或符号链接。
支持共享 `.agents/skills/` 约定的 Agent 可以发现并使用这份 Skill。

初始化该工作区内某个项目的知识：

```bash
bash install.sh --workspace "/path/to/workspace" --project "/path/to/workspace/services/api"
```

`--project` 必须同时提供 `--workspace`，且项目必须位于工作区内部。项目知识只写入工作区的
`.als/projects/`，不会在项目目录内创建或修改任何文件。如果旧项目知识位于
`<project>/.als/projects/knowledge.md`，且集中存储目标尚不存在，安装器会复制旧文件；
旧文件会保留，不会删除。

安装器只创建不存在的文件，不覆盖已有知识文件或已有 Skill 目录。旧版全局规则和工作区
projects 文件会在新目标不存在时复制迁移，原文件保留。

## Agent Skill 自发现

Skill 在每个工作区只安装一份，路径为
`.agents/skills/self-improving/`。不再创建用户级 Agent Skill 目录或符号链接。

`.agents/skills/` 是多个编码 Agent 采用的共享技能目录约定，但不同 Agent 和版本的发现行为
可能存在差异。Skill 自发现不保证每轮自动调用。ALS 仍然采用 Soft Mode，不安装 Hook 或提示词注入。

## 学习流程

1. 读取当前任务适用的 Global、Workspace、Project 知识。
2. 用户纠正后，立即修正当前任务的做法。
3. 判断经验作用域：One-time、Project、Workspace 或 Global。
4. 检查目标文件，避免重复记录。
5. 展示建议保存的内容和准确路径。
6. 等待用户批准后再写入，除非用户已明确要求记住或保存。
7. 在后续相关任务中读取并复用已批准的经验。

## 知识边界

不保存密码、密钥、访问令牌、敏感个人信息、客户/患者隐私或私人对话原文。知识应简洁、长期有效且可执行。

## 开发与测试

运行：

```bash
python -m unittest discover -s tests -v
bash -n install.sh
```

英文文档见 [README.md](README.md)。
