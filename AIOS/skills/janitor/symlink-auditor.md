---
name: symlink-auditor
description: Audits, verifies, repairs, and prunes symbolic links between ~/dotfiles and user system directories (~, ~/.config, ~/Library/Application Support).
tags:
  - utilities
  - janitor
---

# Purpose

Ensure bidirectional integrity between the configuration files stored in `~/dotfiles` and the symlinks active in the macOS user environment. Detect broken/dangling symlinks, missing symlinks for active dotfiles, and duplicate pointers.

# Trigger Conditions

Use this skill when:
- The user requests a symlink check or cleanup.
- A newly added or moved configuration file fails to load in an application.
- Files or directories have been deleted or renamed in `~/dotfiles`.
- Running the [[system-audit]] workflow.

# Inputs & Prerequisites

- User home directory (`~`).
- Standard config directories: `~/.config`, `~/Library/Application Support`.
- Registry of expected symlinks in [[dotfiles-map]].

# Procedure

### Step 1: Scan for Dangling (Broken) Symlinks
Find all symlinks in standard system paths whose targets no longer exist on disk:

```zsh
find ~ ~/.config ~/Library/Application\ Support -maxdepth 2 -type l ! -exec test -e {} \; -print 2>/dev/null
```

### Step 2: Scan for Unlinked Dotfiles
Verify that every directory and standalone config file in `~/dotfiles/` has an active, valid symlink pointing to it:

```zsh
for d in ~/dotfiles/*; do
  [ -d "$d" ] || continue
  bname=$(basename "$d")
  # Check ~/.config/bname and ~/Library/Application Support/bname and ~/.bname
  ls -ld "$HOME/.config/$bname" "$HOME/.$bname" "$HOME/Library/Application Support/$bname" 2>/dev/null
done
```

### Step 3: Present Findings & Propose Actions
Categorize issues into:
- **Dangling Symlinks (Safe to Delete):** e.g., symlink pointing to a removed directory.
- **Missing Symlinks (Needs Creation):** e.g., configuration created in `dotfiles` but not exposed to `~/.config`.
- **Mispointed / Duplicate Symlinks:** e.g., multiple symlinks pointing to the same folder.

### Step 4: Execute Cleanup or Repair
- Remove confirmed broken symlinks using `rm -f <broken_symlink>`.
- Create missing symlinks using `ln -s ~/dotfiles/<source> <target_destination>`.

# Verification & Reload

1. Re-run the find command to confirm 0 broken symlinks:
   ```zsh
   find ~/.config ~ -maxdepth 2 -type l ! -exec test -e {} \; -print 2>/dev/null
   ```
2. Check `ls -la <path>` on any repaired symlink to verify that the pointer and target resolve.
