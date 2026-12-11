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

## 当前实现状态

现有安装器仍是早期的单一共享目录实现，**尚未实现完整的 Global / Workspace / Project 三层协议**。上述三层协议是当前上游重构的目标。

在重构正式发布前，请继续按照当前代码提供的安装方式和行为使用。不要假设新的默认路径或候选审批流程已经在当前版本中实现。

## 当前安装方式（旧版目录布局）

当前安装器使用用户指定的共享目录：

```bash
git clone https://github.com/deepmire/agent-learning-system.git
cd agent-learning-system

bash install.sh \
  --shared-dir "$HOME/agent-config/my-rules" \
  --workspace "$HOME/develop"
```

只安装全局集成时省略 `--workspace`。已有用户文件会被保留；受管理的指针区域使用 marker，遇到没有 ALS 所有权标记的冲突文件时会跳过。当前安装器还不是 Global / Workspace 双 Store 安装器。

## 设计原则

1. 知识属于用户，而不是某一家 Agent 厂商。
2. 更换 Agent 不意味着从头培养。
3. 纠偏立即生效；长期沉淀必须经过用户批准。
4. 知识放在最小且正确的作用域。
5. 项目事实留在项目内部。
6. Markdown 优先，只使用少量确定性工具。
7. 不得把指针当作 Agent 已读取或应用知识的证明。

完整的产品边界、学习规则、MVP 和红线见[核心协议](PROTOCOL.zh-CN.md)。
