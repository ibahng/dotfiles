---
name: builder
description: Use when asked to create or revise an Agent Skill, design a reusable workflow, write AGENTS.md guidance, or initialize a repository's layout, root guidance, and project skills directory.
---

# Builder

- For a new or revised Agent Skill, read [Skill Builder](references/skill-builder.md).
- For a new or revised sequence of domain skills, including phase handoffs, checkpoints, or review gates, read [Workflow Builder](references/workflow-builder.md).
- For creating or revising an `AGENTS.md` file that describes repository navigation or local standards, read [Agents Builder](references/agents-builder.md).
- For planning and scaffolding a repository's layout and guidance, read [Repository Initializer](references/repo-initializer.md). Use [Agents Builder](references/agents-builder.md) when drafting its `AGENTS.md` files.

Read the relevant guide before drafting or editing. When the user asks to start or resume an existing workflow, use that workflow's own router. For a briefing on an existing repository at the start of a session, use `init-session`. Requests to execute an existing skill, perform a one-off task, or author a standalone standard fall outside these routes.

Use the command in the selected guide once the inputs are settled. Commands require Python 3.9 or later on a POSIX system. Pass an explicit repository path with `--root` and a JSON input file with `--spec`, or use `--spec -` for standard input. The default is a read-only preview. Use `--apply` for an authorized creation and `--check` to validate an existing artifact after a targeted edit.
