---
name: nvim-curator
description: Manages Neovim Lua configurations, Lazy.nvim plugins, LSP settings, keybindings, and treesitter configurations in ~/dotfiles/nvim.
tags:
  - utilities
  - configs
---

# Purpose

Ensure stable, fast, and modern Neovim functionality. Manage Lazy.nvim plugins, keymaps, LSP language servers, treesitter grammars, and LaTeX writing tools.

# Trigger Conditions

Use this skill when:
- Adding, updating, or removing Neovim plugins.
- Modifying editor keybindings or LSP configurations.
- Resolving startup errors, plugin conflicts, or performance bottlenecks.
- Maintaining LaTeX/VimTeX or Python editing environments.

# Inputs & Prerequisites

- Configuration directory: `~/dotfiles/nvim/`
- Active executable managed via `bob`: `$HOME/.local/share/bob/nvim-bin/nvim`
- Lazy lockfile: `~/dotfiles/nvim/lazy-lock.json`

# Procedure

### Step 1: Plugin Management with Lazy.nvim
- Individual plugin specs live under `lua/main/plugins/*.lua`.
- Each plugin returns a Lua table conforming to Lazy.nvim specification:
  ```lua
  return {
    "author/plugin-name",
    event = "VeryLazy",
    opts = { ... },
    config = function(_, opts) ... end,
  }
  ```

### Step 2: Keymap Hygiene
- Ensure new keymaps do not conflict with existing global bindings in `lua/main/keymaps.lua` or leader key shortcuts.

### Step 3: Verification & Health Check
1. Check Neovim startup time and errors:
   ```zsh
   nvim --headless "+Lazy! sync" +qa 2>&1
   ```
2. Run health check for plugins:
   ```zsh
   nvim --headless "+checkhealth" +qa
   ```
3. Verify that compilation artifacts (e.g. `sandbox.*` or `.aux` files) were not created in the Neovim directory.
