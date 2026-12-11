# Agent Learning System（ALS）

**简体中文 | [English](README.md) · [核心协议](PROTOCOL.zh-CN.md)**

ALS 是一个轻量、Markdown 优先、跨 AI Agent 的个人知识与持续学习系统。

> **经验只需积累一次，就能被不同 Agent 继承。**

ALS 的目标是：无论你使用哪一家兼容的 Agent，它都能继承你长期积累的工作经验，理解你的工作习惯，接受你的纠正，并随着使用时间越来越有效地完成工作。知识属于你，而不是某一家 Agent 厂商或某个记忆系统。

## 学习闭环

```text
用户提出任务
   ↓
Agent 读取相关个人、工作区和项目知识
   ↓
Agent 执行任务
   ↓
用户纠正 / 可复用的失败经验 / 已验证的成功路径
   ↓
形成 pending 候选
   ↓  用户批准
按正确作用域保存为正式知识
   ↓
任何兼容的 Agent 都可以在以后复用
```

用户纠正必须立即应用于当前任务。只有经过用户批准，可复用经验才能成为长期知识。

## 三层知识作用域

| 作用域 | 存放内容 |
|---|---|
| **Global** — `~/.als/` | 用户偏好、通用工作流、跨工作区经验、通用 Skill |
| **Workspace** — `<workspace>/.ALS/` | 工作区约定、共享技术知识、项目地图 |
| **Project** — 项目原生文件 | 项目架构、业务规则、测试、项目专属 Skill |

知识只向下继承：**Global → Workspace → Project**。项目专属知识留在项目仓库，不需要为 Project 单独创建 `.ALS/`。

## 四层职责

- **Memory：** 保存已批准的知识。
- **Learning：** 将有价值的纠偏和经验转化为候选。
- **Governance：** 确保作用域与审批由用户控制。
- **Agent Integration：** 让不同 Agent 发现并读取同一套知识。

四层是逻辑职责，不是四个独立服务或强制目录。

## ALS 是什么，不是什么

ALS 是：
- 不依赖特定 Agent 厂商的可移植 Markdown 知识。
- 持续积累用户偏好、工作方式和可复用经验的机制。
- 由用户控制的学习流程：接受纠正，但不擅自把猜测变成长期规则。

ALS 不是：
- Agent Runtime 或编排框架。
- 数据库、向量库或后台记忆服务。
- 捕获所有对话或自动保存一切的系统。
- 项目文档或 Agent 原生工具、配置的替代品。

## 安装

克隆仓库：

```bash
git clone https://github.com/deepmire/agent-learning-system.git
cd agent-learning-system
```

安装 Global Store 和可选的 Workspace Store：

```bash
bash install.sh --dual-store --workspace "$HOME/develop"
```

Global 知识默认存放在 `~/.als/`，Workspace 知识存放在 `<workspace>/.ALS/`。只安装 Global 时省略 `--workspace`；可以使用 `--dry-run` 预览操作。

安装器会保留已有知识文件和用户自己的 Agent 配置，不会自动迁移旧版单一共享目录中的数据。已有安装可以继续使用旧的 `--shared-dir` 模式，迁移应另行规划并明确批准。

## 设计原则

1. 知识属于用户，而不是某一家 Agent 厂商。
2. 更换 Agent 不意味着从头培养。
3. 纠偏立即生效；长期沉淀必须经过用户批准。
4. 知识放在最小且正确的作用域。
5. 项目事实留在项目内部。
6. Markdown 优先，只使用少量确定性工具。
7. 不得把指针当作 Agent 已读取或应用知识的证明。

完整的产品边界、学习规则、MVP 和红线见[核心协议](PROTOCOL.zh-CN.md)。
