---
name: dotfiles-janitor
description: Scans the dotfiles repository for junk files, build artifacts (.aux, .fls, .log), unwanted caches (node_modules), and obsolete application configs.
tags:
  - utilities
  - janitor
---

# Purpose

Maintain repository hygiene by identifying and eliminating non-configuration clutter, transient build artifacts, macOS metadata, and obsolete configs from uninstalled applications.

# Trigger Conditions

Use this skill when:
- The user requests a cleanup of dotfiles clutter.
- Preparing commits or reviewing git status for untracked files.
- LaTeX compilation artifacts, python caches, or `node_modules` are inadvertently created in `~/dotfiles`.

# Procedure

### Step 1: Scan for Common Repository Clutter
Run an audit across `~/dotfiles/`:

```zsh
# Check for macOS DS_Store files
find ~/dotfiles -name ".DS_Store"

# Check for LaTeX compilation junk in nvim or config folders
find ~/dotfiles -name "*.aux" -o -name "*.fls" -o -name "*.fdb_latexmk" -o -name "*.synctex.gz" -o -name "*.log"

# Check for unintended dependency or cache directories
find ~/dotfiles -maxdepth 3 -type d \( -name "node_modules" -o -name "__pycache__" -o -name ".cache" \)
```

### Step 2: Cross-Reference Config Folders Against Installed Software
Identify directories in `~/dotfiles/` whose corresponding applications are no longer installed on the macOS host:

```zsh
# Compare top-level dotfiles folders against installed brew packages and Applications
for dir in ~/dotfiles/*; do
  [ -d "$dir" ] || continue
  app=$(basename "$dir")
  which "$app" 2>/dev/null || ls -ld "/Applications/$app.app" 2>/dev/null
done
```

### Step 3: Clean Clutter
- Remove transient build files and metadata:
  ```zsh
  find ~/dotfiles -name ".DS_Store" -delete
  find ~/dotfiles -name "*.aux" -o -name "*.fls" -o -name "*.fdb_latexmk" -delete
  ```
- Before deleting an obsolete application directory:
  1. Confirm with the user.
  2. Check and remove any associated symlinks using [[symlink-auditor]].
  3. Clean references in `.zshrc` and `README.md`.

# Verification

Run `git status` to verify that untracked junk files are gone and only intentional configuration changes remain.
