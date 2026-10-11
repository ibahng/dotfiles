---
name: commit-curator
description: Stages changes with precision, excludes unintended temporary files, and writes clear conventional git commit messages for the dotfiles repository.
tags:
  - utilities
  - release
---

# Purpose

Ensure that the Git history of `~/dotfiles` remains clean, descriptive, and free of accidental secret leaks, build outputs, or untracked debris.

# Trigger Conditions

Use this skill when:
- The user asks to save, commit, or sync dotfiles changes.
- Finalizing a configuration modification or janitorial cleanup.

# Procedure

### Step 1: Pre-Commit Safety Check
1. Inspect `git status` for untracked artifacts (`.aux`, `.DS_Store`, `.log`). If found, run [[dotfiles-janitor]] first.
2. Inspect `git diff` to ensure no private API tokens, SSH keys, or plain passwords in `.zshrc_secrets` are staged.

### Step 2: Conventional Staging & Commit
Stage specific files or directories rather than a blind `git add .`:
```zsh
git add <target_files>
```
Commit using conventional commits format:
- `feat(sketchybar): add cpu and ram load monitors`
- `fix(zsh): remove archived reports directory from PATH`
- `chore(janitor): prune dangling symlinks and build debris`

### Step 3: Verification
Verify with `git log -n 1 --stat`.
