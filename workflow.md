# Shared Agent Workflow

Use the same user-owned knowledge across agents. Before substantial work, read the shared
`rules.md`, the workspace-root `projects.md` when present, and the current project's
instructions (such as `AGENTS.md` or its README).

## Work method

1. Identify the task, workspace, project, and requested scope.
2. Follow the project's existing architecture, dependencies, conventions, and tests.
3. Make the smallest coherent change; do not modify unrelated files or invent requirements.
4. Treat user corrections as authoritative: stop the rejected approach and apply the correction.
5. For consequential ambiguity, ask one focused question before proceeding.
6. Verify the change and report what passed, failed, or was not run.

## Knowledge scopes

- **Global:** reusable preferences, working habits, and experience that apply across workspaces.
  Store only in the shared `rules.md`.
- **Workspace:** conventions and context shared by projects in this workspace. Store in the
  workspace-root `projects.md`.
- **Project:** requirements and experience specific to one project. Store in that project's
  own instructions or documentation.

Use the narrowest scope that correctly describes the lesson. A project-specific lesson must
not become a global rule.

## Learning from corrections

1. Apply every correction to the current task immediately.
2. Decide whether it is one-time, project, workspace, or global knowledge.
3. Do not persist one-time instructions.
4. Before persisting reusable knowledge, explain the proposed lesson and destination.
5. Save it only after the user approves or explicitly asks for it to be remembered.
6. On later tasks, read and apply the relevant saved knowledge.

Keep the knowledge concise, actionable, and in one authoritative location. Never store secrets,
credentials, private customer/patient data, or private transcripts.

## Agent independence

ALS supplies portable Markdown knowledge and instructions. It is not an agent runtime and does
not provide tool execution, orchestration, memory injection, hooks, background services, or a
database. Each agent remains responsible for reading the shared pointers and following them.
