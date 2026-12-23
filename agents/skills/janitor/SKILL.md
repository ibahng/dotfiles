---
name: janitor
description: Use when asked to cascade a rename, harmonize a shared convention, or audit and repair existing Agent Skills, workflows, or AGENTS.md guidance. Includes skill activation, workflow handoffs and review gates, and drift between local guidance and the files it governs.
---

# Janitor

## Purpose

Inspect and maintain established artifacts, instructions, conventions, and their references. Repair verified defects and preserve established intent.

## When to use

Choose the route by what the user wants checked or changed. Use Workflow Janitor for orchestration even when a workflow has a skill entrypoint. Use Builder to create a new skill or guide or to design new workflow behavior.

## Shared rules

Load multiple routes only for distinct parts of the request and verify their combined effects. Audits and previews are read-only. Execute repairs only within the requested scope and use verified scripts for deterministic operations.

Use the selected guide's Python command for repeatable discovery and structural checks. Commands require Python 3.9 or later and the sibling Builder scripts. Audit commands support a repository root, root-relative scope, and include and exclude globs. Quote globs to avoid shell expansion. They print JSON with exit zero for no findings, one for findings or incomplete coverage, and two for invalid input. `scan` matches from Cascade and Harmonize are candidates needing classification. Their `edit` subcommand previews by default and applies only explicit fingerprinted edits when instructed. Review skipped paths and distinguish static checks from semantic review and full format validation.

## Routes

- For a specific entity, identifier, or path that changed, read [Cascade](references/cascade.md).
- For a shared rule that applies across multiple artifacts, read [Harmonize](references/harmonize.md).
- For an existing skill's outline, instruction quality, activation, or router references, read [Skill Janitor](references/skill-janitor.md).
- For an existing workflow's phase routing, handoffs, dependencies, or review gates, read [Workflow Janitor](references/workflow-janitor.md).
- For an existing guide's outline, navigation, standards, or drift from the directory it governs, read [Agents Janitor](references/agents-janitor.md).

## Output

Report the scope, findings, proposed or applied repairs, verification evidence, and unresolved work or coverage limitations.
