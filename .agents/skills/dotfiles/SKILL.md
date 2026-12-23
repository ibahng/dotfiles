---
name: dotfiles
description: Manage this repository's configuration deployment or onboard a new tool into dotfiles. Use for checking or repairing symlinks, setting up a new machine from the checkout, or researching and integrating an application configuration.
---

# Dotfiles

## Purpose

Manage this repository's configuration deployment between the checkout and the home directory, and integrate new tools into the repository. This covers symlink verification and repair, setup from a fresh checkout, and onboarding a new tool. It does not cover diagnosing a failing desktop service, which belongs to the desktop skill, or ordinary edits to an existing configuration, which use the component's own guidance.

## When to use

Use when the request involves expected link locations, checking or repairing symlinks, deploying this checkout to a new machine, or researching and integrating a new tool. For an ordinary configuration edit, follow the applicable `AGENTS.md` and inspect the component directly. For a desktop service that fails to start or stops responding, use the desktop skill instead.

## Shared rules

- Read the selected procedure before acting. Resolve repository-relative command paths from this checkout's root.
- The single registry is `.agents/skills/dotfiles/assets/links.json`. Sources are relative to the checkout; destinations are relative to the selected home directory.
- Scripts require Python 3.9 or later on POSIX. Use `--root` and `--home` to test against an isolated checkout and home directory.
- After adding, renaming, or deleting a global skill in `agents/skills/`, update its Claude Code link with `python3 .agents/skills/dotfiles/scripts/symlinks.py apply --tool claude-skills`.
- Inspect the destination an application actually reads before changing a registry entry or deploying links.
- Link changes and service restarts are separate operations. Obtain authorization before applying links or changing a user's destination.
- After changing the registry or deployment engine, regenerate `scripts/install.py` and the `README.md` link table with `python3 .agents/skills/dotfiles/scripts/symlinks.py generate`, then verify synchronization with `--check`.

## Routes

- For expected link locations, deployment checks, or link repairs, read [Symlinks](references/symlinks.md) before running or changing links.
- For researching, installing, and integrating a new tool, read [Tool Onboarding](references/onboard-tool.md). It reuses the Symlinks procedure for deployment details; load that procedure too when you need exact command flags or repair behavior.

## Output

Report the selected scope, what was checked, and what changed by path, with source and destination for each link. State the verification evidence for each change. List remaining conflicts, unresolved decisions, and any manual steps or runtime checks that were not performed.
