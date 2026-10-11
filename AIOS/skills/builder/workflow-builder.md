---
name: workflow-builder
description: Creates or revises composite multi-skill workflows for the dotfiles repository and registers them in the Workflow Map.
tags:
  - utilities
  - builder
---

# Purpose

Formalize complex, multi-stage maintenance or onboarding routines into standardized workflows in `/AIOS/workflows/`, establishing pipeline sequences across atomic skills.

# Trigger Conditions

Use this skill when:
- Creating or revising a multi-step routine that spans multiple tools or skills (e.g. system audits, machine provisioning, widget creation).
- Standardizing operational pipelines that combine package management, symlinking, configuration, and verification.

Do not use this skill when:
- Creating an isolated, atomic skill; use [[skill-builder]] instead.

# Required Workflow Schema

Every workflow in `/AIOS/workflows/` must follow this structure:

```markdown
---
name: <kebab-case-name>
description: <summary of the pipeline>
tags:
  - workflow
---

# Purpose
<High-level objective of the multi-skill pipeline>

# Trigger Conditions
<When to activate this workflow>

# Skills Orchestrated
- [[skill-1]] - <role in workflow>
- [[skill-2]] - <role in workflow>

# Pipeline Stages
## Stage 1: <Name>
<Steps, commands, and inputs>

## Stage 2: <Name>
<Steps, commands, and inputs>

# Verification & Rollback
<Full end-to-end verification and safety restoration steps>
```

# Steps

1. **Map the Pipeline:** Identify the necessary stages and existing atomic skills required.
2. **Draft the Workflow:** Follow the schema above, explicitly detailing handoffs between stages.
3. **Register:** Add the workflow entry to [[workflow-map]].
