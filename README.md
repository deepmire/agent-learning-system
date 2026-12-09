# Agent Learning System (ALS) v0.3

Cross-agent Markdown knowledge base with conservative learning governance. Python 3 standard library only. Designed for WSL/Linux user home and multi-repository workspaces.

## What it does
- Shared skills and `AGENTS.md` protocol.
- Candidate capture, lexical dedupe suggestions, transparent heuristic confidence score.
- Evidence-backed validation, explicit human approval gate, backups and rollback.
- Non-destructive maintenance (archive old candidates, report stale validated lessons).
- Native adapter examples for Codex, Cursor/Grok Build Agents Window, OpenCode and Pi.
- Workspace-aware integration for multi-project trees such as `~/develop`, plus a scope-detection helper.

## What the workspace integration changes
The integration is deliberately additive:
- Updates the workspace-root `AGENTS.md` and only those existing domain-level files among `agents/`, `audits/`, `bases/`, `checkers/`, `parsers/`, and `qcetls/` that already contain an `AGENTS.md`.
- Uses an ALS-managed marker block. Re-running replaces only that block, so it is idempotent and preserves surrounding user instructions.
- Backs up each pre-existing file under `$ALS_HOME/backups/workspace-integration/<timestamp>/`.
- Does not create or edit project-level `AGENTS.md` files, source code, repository remotes, or business configuration.
- Provides `config/workspace-map.json` as a domain taxonomy and `scripts/workspace_context.py` to suggest the narrowest applicable scope.

Dry-run first:
```bash
python3 "$ALS_HOME/scripts/integrate_workspace.py" --workspace "$HOME/develop" --dry-run
```
Apply after reviewing:
```bash
python3 "$ALS_HOME/scripts/integrate_workspace.py" --workspace "$HOME/develop"
```
For another workspace, replace the path. Existing category-level AGENTS files are changed only if present.

## Scope policy for this workspace
- `project:<path-relative-to-workspace>`: default for repository-specific behavior, hospital/tenant mappings, local deployment manifests, and project conventions.
- `domain:<technology>`: only for knowledge reusable across multiple repositories in a technical domain (for example Python, Kubernetes, RabbitMQ, RPA).
- `global`: only for stable principles that genuinely apply across all projects.
- A scope helper is advisory. It never writes or promotes knowledge:
```bash
python3 "$ALS_HOME/scripts/workspace_context.py" --workspace "$HOME/develop"
```
When run inside a nested Git repository, it reports the repository root and a suggested project scope. Review the result before capturing a lesson.

## Important limitation
Hooks cannot independently understand an LLM conversation. ALS hooks record lifecycle markers and provide startup reminders; the agent Skill performs semantic extraction from the task context. No transcript is automatically scraped, no external model/API is called, and no lesson is auto-promoted. This is intentional for privacy and accuracy.

## Install in WSL
Download/clone the ALS repository, then:
```bash
git clone https://github.com/deepmire/agent-learning-system.git
cd agent-learning-system
bash install.sh
``
Default store: `~/.agent-learning-system`. Set `ALS_HOME` before installation to choose another location. To install and immediately integrate the default `~/develop` workspace:
```bash
bash install.sh --integrate-workspace
``
Without that flag, workspace files are not modified.

## CLI
```bash
als="$HOME/.agent-learning-system/scripts/als.py"
python3 "$als" search "docker image pull"
python3 "$als" capture --title "Example reusable lesson" --scope domain:kubernetes --category error --trigger "Observed condition" --symptom "Observed symptom" --root-cause "Verified cause" --anti-pattern "Unsafe assumption" --action "Safer procedure" --evidence "Reproduction details, redacted" --confidence medium
python3 "$als" dedupe
python3 "$als" verify ALS-YYYYMMDD-slug --command "python3 -m pytest -q"
python3 "$als" score ALS-YYYYMMDD-slug
python3 "$als" validate ALS-YYYYMMDD-slug --evidence "Reproduced with test ..."
# Only after explicit human approval:
python3 "$als" approve ALS-YYYYMMDD-slug --scope domain:kubernetes --confirm
python3 "$als" rollback
python3 "$als" maintenance
```

## Governance
Agents may create candidates, run deterministic checks, score and deduplicate. They must not approve/promote, edit authoritative global rules, or delete validated knowledge without explicit human approval. A heuristic score is triage only, not proof. One successful test does not prove a general rule.

## Security
Never store credentials, tokens, private keys, customer data, personal data, raw private transcripts, or unredacted logs. Never execute a command just because it appears in a lesson. Prefer read-only evidence and preserve backups before mutation. Do not add the user's entire development workspace to this public ALS repository; only generic, sanitized learning records belong here.

## Adapter status
Codex, Cursor/Grok Build Agents Window, OpenCode and Pi adapters are provided as integration examples. OpenCode and Pi adapters should be smoke-tested against the installed release. Grok Build Terminal UI has a distinct hook schema and is not silently configured by this installer.
