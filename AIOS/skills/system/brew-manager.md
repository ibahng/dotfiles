---
name: brew-manager
description: Audits, installs, uninstalls, and manages Homebrew formulae, casks, and custom taps without package accumulation or orphan dependencies.
tags:
  - utilities
  - system
---

# Purpose

Keep the macOS Homebrew package ecosystem lean and traceable. Prevent the buildup of forgotten dependencies, abandoned taps, and unneeded CLI tools.

# Trigger Conditions

Use this skill when:
- The user requests to install or uninstall a tool via Homebrew.
- Auditing installed packages for bloat or unused dependencies.
- Untapping abandoned third-party taps.

# Procedure

### Step 1: Auditing Top-Level Packages
To see only packages explicitly installed by the user (not sub-dependencies):
```zsh
brew leaves --installed-on-request
brew list --cask
```

### Step 2: Safe Uninstallation
When removing an application:
1. Uninstall the formula/cask:
   ```zsh
   brew uninstall <formula_name>
   ```
2. Remove any orphaned sub-dependencies that were only installed for that package:
   ```zsh
   brew autoremove
   ```
3. Untap any associated custom tap if no longer in use:
   ```zsh
   brew untap <author>/<tap>
   ```
4. Clear leftover application caches:
   ```zsh
   brew cleanup
   ```

### Step 3: Verifying Removal
Verify the binary is no longer present in `$PATH`:
```zsh
which <tool_name> || echo "Successfully removed"
```
