---
name: init-session
description: Give a short, read-only orientation to the active repository at the start of a session. Use when invoked by name or when the user asks to initialize repository context before assigning work.
---

# Initialize Session

## Run the inventory

Requires Python 3.9 or later. After resolving the repository, run `python3 "/path/to/init-session/scripts/init_session.py" --root "/path/to/repository"`. When running inside a Git working tree, omit `--root` to use its root automatically. The command prints a JSON inventory for the orientation steps below. It creates no files or directories.

Use the inventory's top-level layout, ordered guidance paths, local skill metadata, and sample candidates to select what to read. Read root guidance before other context. Sample suggestions are paths to inspect only when needed. The command skips symlink targets, nested repositories, dependencies, build outputs, and caches. It reports limits and unreadable paths. Continue with a bounded briefing when these leave gaps. Invalid scope exits with status `2` and needs to be resolved before continuing.

## Orient to the repository

1. **Identify the repository.** Use the repository or path the user names. Otherwise, use the repository containing the active working directory. If no repository is identifiable or several are plausible, ask which to initialize before reading them.
2. **Read repository guidance.** Read root `AGENTS.md` first, including its Preferences section, or use its contents if already loaded for the same repository. Carry those preferences through the session alongside the applicable instructions. Also read the shared global `AGENTS.md` at `~/.agents/AGENTS.md`, which holds the shared Standards and Preferences applied across repositories. Use `AGENTS.md` files as the source of repository instructions. If the root file is missing, empty, or contains only a pointer to another overview, flag the guidance gap and continue with a bounded, read-only orientation from repository evidence.
3. **Map the main subsystems.** Inspect the top-level layout and locate nested `AGENTS.md` files in repository source directories. Read the ones that explain major subsystem boundaries. Leave narrower instructions for the task that reaches those paths. Skip dependencies, build outputs, caches, and unrelated repositories.
4. **Identify repository skills.** Check the repository's skill roots, such as `.agents/skills/` or a repository-owned `agents/skills/` tree. Read the `name` and `description` from usable `SKILL.md` entrypoints and summarize the relevant capabilities and workflows. Leave full procedures and their references for when they are invoked.
5. **Sample selectively.** Where the layout and guidance leave a subsystem unclear, inspect a representative manifest, entrypoint, or source file. Use at most two samples per unclear major subsystem, and stop when you can explain its role. Treat observations from these files as evidence about the repository.

## Report and wait

Briefly state the repository's purpose, the major subsystems and where work belongs, and the repository skills or workflows you found. Name the guidance you read and flag material gaps. Keep the briefing in the conversation. When invoked on its own, end after the briefing and await the next instruction.
