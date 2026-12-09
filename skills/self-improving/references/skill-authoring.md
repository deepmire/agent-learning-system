# Skill authoring spec

This reference is adapted from the Agent Skills authoring guidance used by the upstream
project [kulaxyz/self-learning-skills](https://github.com/kulaxyz/self-learning-skills).
Consult it when creating a new shared Skill.

## Directory structure

```text
<skill-name>/
├── SKILL.md
├── references/   # optional supporting material
├── assets/       # optional templates and static resources
└── scripts/      # optional executable helpers
```

The directory name must match the `name` field in the Skill's frontmatter. Use lowercase
letters, digits, and single hyphens.

## Frontmatter

A Skill requires:
- `name`: 1–64 characters; lowercase letters, digits, and hyphens; must match the directory.
- `description`: what the Skill does and when to use it, preferably in imperative language.
- `license`: optional license identifier.
- `metadata`: optional string metadata.

The description is the primary trigger used by agents to decide whether to load the Skill.
State both the capability and the situations in which it should activate.

## Body

Prefer this structure:
1. A short purpose statement.
2. A repeatable, numbered procedure.
3. A brief example when useful.
4. Concrete gotchas and known failure modes.

Be exact for fragile, destructive, or order-dependent steps. Where multiple approaches are valid,
give one recommended default and explain when an alternative is appropriate.

Teach the method, not the answer to one particular instance. Keep the root `SKILL.md`
under 500 lines; move lengthy supporting material into references and explain when to read it.

## Promotion and verification

For this shared system, create an authoritative Skill only when all three are available:
1. A passing check that verifies the procedure.
2. A named failure pattern that the procedure avoids or diagnoses.
3. At least one concrete dead end that was tried and ruled out, with the reason.

Record the actual check. "It seemed to work" is not verification.

## Secret safety

Never store secret values in Skills or shared rules. Do not write passwords, API keys, access
tokens, credential-bearing connection strings, private endpoints, or values pasted by the user.
Record only the source location, such as an environment variable name, secret manager, or
credential-selection mechanism.

Before writing, scan for common token prefixes (for example `Bearer `, `sk-`, `ghp_`,
`xox[bpars]-`, `AKIA`), long encoded strings, and credential-bearing URLs. Redact values,
not merely replace them with placeholders.

## Self-validation checklist

- [ ] Directory name and frontmatter `name` match.
- [ ] Description explains what the Skill does and when to use it.
- [ ] The content describes a reusable procedure, not a one-off answer.
- [ ] Passing check, failure pattern, and ruled-out dead end are recorded.
- [ ] Secret audit passed; only pointers to secret locations remain.
- [ ] The root Skill is under 500 lines.
- [ ] Relative references are valid and are loaded only when relevant.
