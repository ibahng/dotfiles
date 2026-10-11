---
name: task-orchestrator
description: Coordinates complex multi-component configuration refactors, ensuring dependency order, dry-run safety, and rollback capabilities.
tags:
  - utilities
  - system
---

# Purpose

Prevent partial or broken states when performing multi-file changes across shell configs, window managers, status bars, and editor settings.

# Trigger Conditions

Use this skill when:
- A change impacts multiple tools at once (e.g., adding an environment variable that affects both Zsh and Sketchybar).
- Refactoring configurations with shared dependencies.
- Migrating tools (e.g. replacing one terminal file manager with another).

# Procedure

1. **Phase 1: Pre-flight Audit.** Record existing working state and symlinks.
2. **Phase 2: Staged Edits.** Apply configuration changes to `~/dotfiles/` sources in dependency order.
3. **Phase 3: Symlink Updates.** Create or update symlinks using [[symlink-deployer]].
4. **Phase 4: Component Verification.** Reload each modified service one by one. If any component errors, halt and revert to the saved pre-flight state.
5. **Phase 5: Final Review.** Run `git diff` and commit changes via [[commit-curator]].
