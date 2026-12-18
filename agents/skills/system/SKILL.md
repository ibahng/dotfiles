---
name: system
description: Use when asked to coordinate a multi-part task with dependencies or delegated work, or to audit disk usage and identify cleanup candidates in a directory, repository, or the Mac's startup storage.
---

# System

## Purpose

Provide read-only storage auditing and coordinate complex multi-part work using the capabilities of the current session.

## When to use

Choose by the requested outcome. Use storage auditing for measured disk usage or cleanup candidates. Use orchestration for work that benefits from dependency planning, coordinated edits, or independent workers. Handle routine single tasks directly. When running an existing workflow, follow its router and phase rules.

## Shared rules

Use the available execution tools and permissions. Reuse tested scripts and existing commands for deterministic discovery, planning checks, measurement, and verification. Keep storage audits read-only and make task delegation dependent on the session's actual capabilities and authorization.

## Routes

- For a storage audit or cleanup-candidate report, read [Storage Auditor](references/storage-auditor.md).
- For a multi-part task that needs dependency planning, coordinated edits, or subagent delegation, read [Task Orchestrator](references/task-orchestrator.md).

## Output

Report the requested storage findings or coordinated deliverables, verified evidence, and any incomplete coverage or blocked work.
