---
name: init-session
description: Give a short, read-only orientation to the active repository at the start of a session. Use when invoked by name or when the user asks to initialize repository context before assigning work.
---

# Initialize Session

## Purpose

Load repository context at the beginning of a session so the model understands the layout, applicable guidance, preferences, and available local skills.

## Inputs and prerequisites

The active Git repository or an explicitly selected directory, and Python 3.9 or later. Clarify the scope only if no repository is identifiable or multiple targets are plausible.

## Procedure

1. Run the read-only [inventory script](scripts/init_session.py) with the selected repository root, or omit the root option to resolve the current Git working tree.

   ```sh
   python3 "/path/to/init-session/scripts/init_session.py" --root "/path/to/repository"
   ```

2. Ingest the returned JSON directly. It includes root and global guidance, nested guidance texts and their scopes, the subsystem map, skill activation metadata, and bounded representative excerpts where guidance is missing. Carry the applicable instructions into the session.
3. Analyze the collected context and infer the repository's purpose and major boundaries. Retrieve additional files only for material missing context. Increase `--guidance-budget`, `--guidance-file-budget`, `--guidance-limit`, or `--sample-budget` if necessary.

## Verification

Check reported gaps, limits, unavailable guidance, and truncated excerpts. Treat excerpts as evidence and apply directory-specific guidance when work reaches that directory. Resolve invalid scope (exit two) before continuing.

## Output

Briefly report the repository purpose, major subsystems, available skill workflows, and material guidance gaps. When invoked on its own, wait for the next instruction. The script creates no files or directories.
