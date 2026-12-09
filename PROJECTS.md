# Workspace Project Map

This file is a lightweight index, not a replacement for project documentation.

## Top-level areas

| Directory | Typical contents |
|---|---|
| `agents/` | Agent services, LLM integrations, RAG, knowledge systems |
| `audits/` | Quality-control audit services and related APIs |
| `bases/` | Shared libraries, frameworks, infrastructure and deployment components |
| `checkers/` | Rule checking and document/timeliness checking |
| `parsers/` | Document and data parsing |
| `qcetls/` | ETL and customer-/hospital-specific data processing |

## How to use this map

1. Identify the repository containing the requested task.
2. Read that repository's `AGENTS.md`, README, service description, architecture docs, and tests.
3. Treat those project files as the source of truth for project-specific behavior.
4. Update this map only when the workspace's top-level organization materially changes.

Do not copy project source code, secrets, customer/patient information, or detailed private business rules into this shared directory.
