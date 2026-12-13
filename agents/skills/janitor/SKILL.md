---
name: janitor
description: Use when asked to cascade a rename, harmonize a shared convention, or audit and repair existing Agent Skills, workflows, or AGENTS.md guidance. Includes skill activation, workflow handoffs and review gates, and drift between local guidance and the files it governs.
---

# Janitor

- For a specific entity, identifier, or path that changed, read [Cascade](references/cascade.md).
- For a shared rule that applies across multiple artifacts, read [Harmonize](references/harmonize.md).
- For an existing skill's format, activation, or router references, read [Skill Janitor](references/skill-janitor.md).
- For an existing workflow's phase routing, handoffs, dependencies, or review gates, read [Workflow Janitor](references/workflow-janitor.md).
- For drift between an existing `AGENTS.md` and the directory it governs, read [Agents Janitor](references/agents-janitor.md).

Choose the route by what the user wants checked or changed. Use Workflow Janitor for orchestration even when a workflow has a `SKILL.md`. Load multiple routes only for distinct parts of the request and verify their combined effects. An audit or preview is read-only. Use `builder` to create a skill or an `AGENTS.md`, or to design new workflow behavior.

Use the selected guide's Python command for repeatable discovery and structural checks. Commands require Python 3.9 or later and the sibling Builder scripts. Pass `--root` and optionally a root-relative `--scope`, repeatable `--include` globs, and `--exclude` globs. Quote globs to keep the shell from expanding them. All commands print JSON without modifying files. Exit `0` means no findings, `1` means findings or an incomplete scan, and `2` means invalid input. For Reference Scan, matches are findings that need classification. Review skipped paths to understand coverage. These checks supplement semantic review and the full Agent Skills validator.
