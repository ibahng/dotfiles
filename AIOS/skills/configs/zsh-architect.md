---
name: zsh-architect
description: Curates Zsh shell configuration, $PATH cleanliness, aliases, directory navigation functions, and prompt settings in ~/dotfiles/zshrc.
tags:
  - utilities
  - configs
---

# Purpose

Maintain an efficient, well-structured interactive shell environment. Ensure clean `$PATH` precedence, responsive startup time, intuitive workspace navigation shortcuts, and secure secrets handling.

# Trigger Conditions

Use this skill when:
- Adding, editing, or pruning shell aliases and shortcuts.
- Adding or modifying `$PATH` search directories.
- Adding workspace jump functions (e.g., `vault()`, `tutor()`).
- Troubleshooting slow shell startup or command-not-found issues.

# Inputs & Prerequisites

- Primary file: `~/dotfiles/zshrc/.zshrc` (symlinked to `~/.zshrc`)
- Secrets file: `~/dotfiles/zshrc/.zshrc_secrets` (sourced conditionally, never committed with plain keys)
- Scripts folder: `~/dotfiles/zshrc/scripts/` (exposed via `$HOME/bin/scripts`)

# Procedure

### Step 1: PATH Management
- Place user binaries (`$HOME/.local/bin`, `$HOME/bin/scripts/utils`) before standard system paths.
- Never add redundant, dead, or non-existent workspace directories to `$PATH`.

### Step 2: Workspace Navigation Shortcuts
- Workspace functions follow the pattern:
  ```zsh
  <name>() { cd ~/Workspaces/<name> && nvim }
  ```
- Always include `<name>` in the `for func in ...; do unalias $func 2>/dev/null; done` cleanup loop at the top of the section to prevent alias collision.

### Step 3: Syntax Verification & Sourcing
1. Check Zsh syntax without opening a subshell:
   ```zsh
   zsh -n ~/dotfiles/zshrc/.zshrc
   ```
2. Verify shell startup execution:
   ```zsh
   zsh -i -c "echo 'Shell syntax valid'"
   ```
