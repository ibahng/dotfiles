---
name: builder
description: Use when asked to create or revise an Agent Skill, design a reusable workflow, write AGENTS.md guidance, or initialize a repository's layout, root guidance, and project skills directory.
---

# Builder

## Purpose

Create or revise Agent Skills, reusable workflows, `AGENTS.md` guidance, and a repository's initial layout. This covers designing new behavior and authoring the artifacts that hold it. Executing an existing skill, performing a one-off task, or authoring a standalone standard falls outside these routes.

## When to use

Use when the user asks to create or revise an Agent Skill, design a reusable workflow, write `AGENTS.md` guidance, or plan and scaffold a repository's layout and guidance. Use the workflow's own router when the user asks to start or resume an existing workflow. Use `init-session` for a briefing on an existing repository at the start of a session. For routine changes that do not create or revise these artifacts, use the artifact's own guidance instead.

## Shared rules

- Read the selected guide before drafting or editing. Use the command in that guide once the inputs are settled.
- Commands require Python 3.9 or later on a POSIX system.
- Pass an explicit repository path with `--root` and a JSON input file with `--spec`, or use `--spec -` for standard input.
- The default is a read-only preview. Use `--apply` for an authorized creation and `--check` to validate an existing artifact after a targeted edit.
- Keep changes scoped to the request. Establish behavior and inputs with the user before drafting, and record remaining decisions.

## Routes

- For a new or revised Agent Skill, read [Skill Builder](references/skill-builder.md).
- For a new or revised sequence of domain skills, including phase handoffs, checkpoints, or review gates, read [Workflow Builder](references/workflow-builder.md).
- For creating or revising `AGENTS.md` guidance with links from the nearest parent guide, read [Agents Builder](references/agents-builder.md).
- For planning and scaffolding a repository's layout and guidance, read [Repository Initializer](references/repo-initializer.md). Use [Agents Builder](references/agents-builder.md) when drafting its `AGENTS.md` files. Load both guides for that part of the work.

## Output

Report the delivered paths, whether the command ran as a preview, an apply, or a check, the verification evidence, and any remaining decisions or unverified runtime behavior.
