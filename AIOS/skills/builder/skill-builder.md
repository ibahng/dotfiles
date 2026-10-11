---
name: skill-builder
description: Creates or revises reusable AIOS skills for the dotfiles repository in a consistent, executable format and registers them in the Skill Map.
tags:
  - utilities
  - builder
---

# Purpose

Convert recurring configuration tasks, maintenance procedures, or AI engineering workflows into precise, standardized skills that can be discovered through [[skill-map]] and executed reliably.

# Trigger Conditions

Use this skill when:
- The user asks to create, formalize, standardize, or revise an AI skill for the dotfiles repository.
- A recurring configuration or maintenance task needs to be captured as executable AI instructions.
- An existing skill requires updates due to changed tools or directory structures.

Do not use this skill when:
- Simply executing an existing operational skill without modifying its instructions.
- Performing a one-off task with no reuse value.
- Updating repository-wide navigation or symlink mapping; update [[dotfiles-map]] instead.

# Required Skill Schema

Every skill in `/AIOS/skills/` must follow this structure:

```markdown
---
name: <kebab-case-name>
description: <concise summary of purpose and trigger>
tags:
  - utilities
---

# Purpose
<Concrete outcome the skill delivers>

# Trigger Conditions
<Explicit list of when to use and when NOT to use>

# Inputs & Prerequisites
<Files, parameters, tool dependencies, and system state required>

# Procedure
1. <Step-by-step actionable instructions with explicit commands>
2. ...

# Verification & Reload
<Commands and checks to confirm successful execution>

# Failure Modes & Rollback
<How to diagnose and revert if things break>
```

# Steps

1. **Review Context:** Check [[dotfiles-map]] and [[skill-map]] to ensure the proposed skill does not duplicate existing capabilities.
2. **Determine Category:** Place the skill under the appropriate folder (`builder`, `janitor`, `configs`, `system`, or `release`).
3. **Draft the Skill:** Write direct instructions using explicit shell commands, file paths, and observable verification criteria.
4. **Register in Map:** Add the skill entry into `/AIOS/maps/skill-map.md`.
5. **Verify:** Confirm all markdown links resolve correctly and the file adheres strictly to the schema.
