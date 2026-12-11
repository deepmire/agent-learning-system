# ALS — Agent Learning System

ALS is a minimal, vendor-neutral learning system that lets different AI agents reuse one
user-owned body of work experience, preferences, and corrections.

**The goal:** whichever AI agent the user chooses, it can inherit accumulated experience,
understand working habits, accept corrections, and become more accurate over time.

## Design

- **One learning entry point:** the self-improving Agent Skill.
- **One knowledge format:** portable Markdown.
- **Three scopes:** Global, Workspace, and Project.
- **One canonical Skill:** agent discovery directories link to the same installed copy.
- **Centralized knowledge:** no `.als` directory is added to individual project roots.
- **User-controlled learning:** corrections apply immediately; permanent knowledge changes
  require approval unless the user explicitly asks to save.
- **Soft Mode:** no hooks, forced injection, gates, database, runtime, or background service.

## Knowledge layout

Global knowledge is shared across workspaces:

```text
~/.als/
├── rules/
│   └── global.md
└── skills/
    └── self-improving/
        ├── SKILL.md
        └── LICENSE
```

Each development workspace has one ALS directory. Workspace and all project knowledge
are stored centrally there; individual projects remain untouched:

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

A project's knowledge path mirrors its path relative to the workspace under
`workspace/.als/projects/`. For example, `workspace/services/api` maps to
`workspace/.als/projects/services/api/knowledge.md`. No files or directories are created
inside an individual project.

The global directory defaults to `~/.als` and can be changed with `--global-dir`. The legacy
`--shared-dir` option remains an alias. Workspace and Project knowledge remain separate
scopes even though they share one physical ALS directory.

## Install

Clone the repository:

```bash
git clone https://github.com/deepmire/agent-learning-system.git
cd agent-learning-system
```

Install the user-level Skill and Global knowledge (without a workspace):

```bash
bash install.sh
```

Initialize a workspace, install the Skill under its shared Agent Skills directory,
and create its knowledge store:

```bash
bash install.sh --workspace "/path/to/workspace"
```

With `--workspace`, the canonical Skill is installed at
`<workspace>/.agents/skills/self-improving/`. The installer does not also create
user-level per-agent Skill links. Agents that support the shared `.agents/skills/`
convention can discover the same workspace Skill.

Initialize knowledge for a project inside that workspace:

```bash
bash install.sh --workspace "/path/to/workspace" --project "/path/to/workspace/services/api"
```

`--project` requires `--workspace`; the project must be a child directory of that workspace.
The installer writes project knowledge only under the workspace's `.als/projects/` directory.
It does not create or modify files inside the project. If legacy project knowledge exists at
`<project>/.als/projects/knowledge.md`, it is copied to the centralized location when that
destination is absent; the old file is left untouched.

The installer creates missing files only. Existing knowledge files and pre-existing Skill
directories are preserved. Legacy global rules and workspace projects files are copied into
the new layout when the new destination is absent; originals are retained.

## Agent Skill discovery

When no `--workspace` is supplied, the installer links the user-level Skill into these discovery directories:

- ~/.agents/skills (shared Agent Skills discovery)
- ~/.claude/skills
- ~/.codex/skills
- ~/.cursor/skills
- ~/.config/opencode/skills
- ~/.pi/agent/skills

A symlink means every agent reads the same Skill content; it does not create per-agent copies.
Existing paths are never overwritten. Agent support and discovery behavior can vary by version.

**Important:** discovery is not forced invocation. Installing a Skill makes it available to an
agent, but does not guarantee every agent will automatically invoke it on every turn. ALS
remains Soft Mode and does not install hooks or prompt injection.

## How learning works

1. Read the applicable Global, Workspace, and Project knowledge.
2. Apply the user's correction immediately to the current task.
3. Classify the lesson: One-time, Project, Workspace, or Global.
4. Check the target file and avoid duplicate knowledge.
5. Propose the concise lesson and exact destination.
6. Wait for approval before persisting, unless the user explicitly said to save it.
7. Reuse the approved knowledge in later relevant work.

## Knowledge boundaries

Never store credentials, secrets, sensitive personal data, private customer/patient information,
or raw private conversation transcripts. Keep knowledge concise, durable, and actionable.

## Development

Run tests with:

```bash
python -m unittest discover -s tests -v
bash -n install.sh
```

See [README.zh-CN.md](README.zh-CN.md) for the Chinese documentation.
