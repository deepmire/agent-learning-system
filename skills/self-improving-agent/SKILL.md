---
name: self-improving-agent
description: Retrieve shared lessons before work and extract, deduplicate, score, validate, and propose durable lessons after debugging, corrections, failures, or non-obvious discoveries.
compatibility: Requires Python 3 and access to ALS_HOME.
---

# ALS learning workflow

1. **Retrieve:** run `python3 "$ALS_HOME/scripts/als.py" search "<task keywords>"`; read relevant validated lessons and verify scope/version.
2. **Observe:** distinguish transient outages, symptoms, workarounds, and proven root causes. Do not infer a universal rule from one incident.
3. **Deduplicate:** run `als.py dedupe`; inspect likely matches and update an existing candidate where appropriate.
4. **Capture:** `als.py capture --title ... --category error|correction|workflow|tool|architecture|security|performance --scope global|domain:<name>|project:<name> --trigger ... --symptom ... --root-cause ... --anti-pattern ... --action ... --evidence ... --confidence low|medium|high`. Redact all sensitive data.
5. **Score:** run `als.py score <ID>`. The deterministic score is only a review aid.
6. **Validate:** require reproduction, focused tests, authoritative documentation, or independent repeated observations. Then run `als.py validate <ID> --evidence "..."`. If not established, leave it candidate.
7. **Approval:** present the candidate, evidence, score, scope, proposed diff and likely side effects to the user. Do not promote until the user explicitly approves. Then `als.py approve <ID> --scope ... --confirm`.
8. **Maintain:** run `als.py maintenance` and `als.py dedupe`. Archive old candidates; never silently delete validated knowledge.

A valid outcome may be “no reusable lesson”. Do not generate noise just to appear self-improving.
