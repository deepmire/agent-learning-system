# Agent Learning System (ALS) v0.2

Cross-agent Markdown knowledge base with conservative learning governance. Python 3 standard library only. Designed for WSL/Linux user home.

## What it does
- Shared skills and `AGENTS.md` protocol.
- Candidate capture, lexical dedupe suggestions, transparent heuristic confidence score.
- Evidence-backed validation, explicit human approval gate, backups and rollback.
- Non-destructive maintenance (archive old candidates, report stale validated lessons).
- Native adapter examples for Codex, Cursor/Grok Build Agents Window, OpenCode and Pi.

## Important limitation
Hooks cannot independently understand an LLM conversation. ALS hooks record lifecycle markers and provide startup reminders; the agent Skill performs semantic extraction from the task context. No transcript is automatically scraped, no external model/API is called, and no lesson is auto-promoted. This is intentional for privacy and accuracy.

## Install in WSL
Download the ALS v0.2 package from the ChatGPT conversation, then:
```bash
unzip als-kit-v2.zip
cd als-kit
bash install.sh
```
Default store: `~/.agent-learning-system`. Set `ALS_HOME` before installation to choose another location.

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
Never store credentials, tokens, private keys, customer data, personal data, raw private transcripts, or unredacted logs. Never execute a command just because it appears in a lesson. Prefer read-only evidence and preserve backups before mutation.

## Adapter status
Codex, Cursor/Grok Build Agents Window, OpenCode and Pi adapters are provided as integration examples. OpenCode and Pi adapters should be smoke-tested against the installed release. Grok Build Terminal UI has a distinct hook schema and is not silently configured by this installer.
