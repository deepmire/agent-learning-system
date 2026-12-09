# Agent Working System

A small, shared working harness for Codex, OpenCode, Cursor, Pi, and other coding agents.

The goal is simple: agents follow the same working method, understand the current workspace and project, and learn from your corrections instead of repeating them.

## The three pieces

- HARNESS.md — the shared way of working: understand first, plan, change only what is needed, verify, and report.
- RULES.md — durable rules learned from your explicit corrections and working preferences. This is the shared source of truth.
- Project instructions — each project keeps its own AGENTS.md, README, architecture notes, and domain-specific constraints.

Agent-specific configuration should contain only real differences: available tools, permissions, model settings, and runtime capabilities. Do not maintain separate copies of the same workflow in every agent harness.

## How it works

1. At the start of a task, the agent reads the shared harness and rules, then reads the workspace and project instructions relevant to the task.
2. The agent works on the task. You can interrupt, correct its approach, or specify how you want the work done.
3. The agent follows your correction immediately.
4. If you explicitly indicate that a correction is a reusable rule (for example, “以后都这样做” or “这是通用要求”), the agent adds a concise rule to RULES.md. If the scope is project-specific, it belongs in that project's instructions instead.
5. Other agents read the same RULES.md on their next task.

No candidate database, scoring, confidence ranking, promotion pipeline, scheduled maintenance, or separate knowledge-management CLI is required.

## Install

Clone this repository and run bash install.sh.

Default shared files: ~/.agent-learning-system/.

To add a small reference block to your workspace root AGENTS.md, run bash install.sh --integrate-workspace "$HOME/develop".

The integration is additive, backs up an existing root AGENTS.md, and does not edit project-level files. Review the diff after installation.

## Connect an agent

Configure the agent's global instructions to read:

- ~/.agent-learning-system/HARNESS.md
- ~/.agent-learning-system/RULES.md

If the agent supports shared skills, install/use skills/shared-working/SKILL.md. Agent-specific config should only point to these shared instructions and describe tool/runtime differences.

## Rule-writing boundaries

- A direct correction applies to the current task immediately.
- Add it to shared RULES.md only when you explicitly say it is reusable or applies generally.
- Project-specific rules stay in that project's own instructions.
- Do not infer a permanent preference from a one-off correction.
- Keep rules short, actionable, and non-duplicative. Edit an existing rule rather than adding a near-copy.
- Never put secrets, customer/patient data, private transcripts, or credentials in shared rules.

This public repository contains generic working instructions only. Your personal shared rules live in your local ALS home. Do not copy your ~/develop workspace, business source code, project configuration, or private data into this public repository.
