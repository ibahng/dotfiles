---
tags:
  - utilities
  - catalog
---

# Dotfiles Skill Map

This file is the authoritative catalog and routing layer for the skills an AI can use within this dotfiles repository. Skill instructions live in `/AIOS/skills/`; this map explains what exists, when to use it, and how the capabilities relate.

* [[dotfiles-map]] - `/AIOS/maps/dotfiles-map.md` - System architecture and navigation manual.
* [[skill-map]] - `/AIOS/maps/skill-map.md` - The catalog of defined atomic AI skills.
* [[workflow-map]] - `/AIOS/maps/workflow-map.md` - The catalog of composite multi-skill workflows.

---

# How to Use the Skill Map

Before performing substantial work in this repository:

1. Identify the user's intended outcome (e.g. debugging a widget, cleaning dead links, tuning a keymap).
2. Consult this map for the narrowest skill whose trigger and purpose fit that outcome.
3. Read the complete skill file before acting.
4. Execute the skill following its step-by-step procedure and verify the change with the application's reload command.

---

# Catalog of Skills

## Builder (Meta-Skills)
Builder skills govern the creation, standardization, and revision of AIOS operational artifacts.

* [[AIOS/skills/builder/skill-builder|skill-builder]]  
  **Status:** Operational  
  **Purpose:** Creates or revises reusable dotfiles skills following the canonical schema.  
  **Trigger:** Use when the user asks to formalize, create, or update an AI capability in `/AIOS/skills/`.

* [[AIOS/skills/builder/workflow-builder|workflow-builder]]  
  **Status:** Operational  
  **Purpose:** Creates or revises composite workflows in `/AIOS/workflows/`.  
  **Trigger:** Use when creating or updating a multi-step routine or diagnostic pipeline.

---

## Janitor (Hygiene & Integrity)
Janitor skills keep the system clean, consistent, and free of orphaned configurations and drift.

* [[AIOS/skills/janitor/symlink-auditor|symlink-auditor]]  
  **Status:** Operational  
  **Purpose:** Scans `~`, `~/.config`, and `~/Library/Application Support` for broken, missing, or redundant symlinks.  
  **Trigger:** Use when auditing dotfiles symlinks, troubleshooting configuration loading, or after moving files.

* [[AIOS/skills/janitor/dotfiles-janitor|dotfiles-janitor]]  
  **Status:** Operational  
  **Purpose:** Identifies and cleans obsolete configurations, build artifacts (`.aux`, `.log`), caches, and `.DS_Store`.  
  **Trigger:** Use when cleaning up repo bloat, purging unused tools, or prepping commits.

* [[AIOS/skills/janitor/skill-janitor|skill-janitor]]  
  **Status:** Operational  
  **Purpose:** Lints and verifies AIOS links, schemas, and catalog consistency.  
  **Trigger:** Use when verifying that AIOS documentation matches the repository state.

---

## Configs (Application Engineering)
Domain-specific engineering skills for the primary tools managed in this repository.

* [[AIOS/skills/configs/sketchybar-engineer|sketchybar-engineer]]  
  **Status:** Operational  
  **Purpose:** Designs, configures, and debugs Sketchybar items, Lua scripts, SF Symbol icons, and event providers.  
  **Trigger:** Use when adding, editing, ordering, or repairing Sketchybar widgets or status indicators.

* [[AIOS/skills/configs/nvim-curator|nvim-curator]]  
  **Status:** Operational  
  **Purpose:** Manages Neovim Lua configurations, Lazy.nvim plugins, LSP settings, keybindings, and treesitter.  
  **Trigger:** Use when modifying Neovim plugins, editing `init.lua`, or fixing editor errors.

* [[AIOS/skills/configs/zsh-architect|zsh-architect]]  
  **Status:** Operational  
  **Purpose:** Curates Zsh configuration, `$PATH` entries, aliases, navigation functions, and completions.  
  **Trigger:** Use when modifying `.zshrc`, adding shell shortcuts, or adjusting environment variables.

* [[AIOS/skills/configs/wm-tuner|wm-tuner]]  
  **Status:** Operational  
  **Purpose:** Tunes Yabai window management rules, space layouts, and Skhd keyboard shortcuts.  
  **Trigger:** Use when adjusting window tiling rules, workspace behaviors, or keyboard shortcuts.

---

## System (Packages & Services)
System-level operations managing Homebrew packages and running daemons.

* [[AIOS/skills/system/brew-manager|brew-manager]]  
  **Status:** Operational  
  **Purpose:** Audits, installs, updates, or cleans Homebrew formulae, casks, and taps without orphan bloat.  
  **Trigger:** Use when adding or removing software packages or auditing installed tools.

* [[AIOS/skills/system/service-manager|service-manager]]  
  **Status:** Operational  
  **Purpose:** Inspects, stops, restarts, and monitors background daemons (Yabai, Skhd, Sketchybar).  
  **Trigger:** Use when services crash, fail to respond to reloads, or need lifecycle management.

* [[AIOS/skills/system/task-orchestrator|task-orchestrator]]  
  **Status:** Operational  
  **Purpose:** Plans and coordinates multi-component system changes with safety rollbacks.  
  **Trigger:** Use when a task spans multiple independent configurations simultaneously.

---

## Release (Deployment & Version Control)
Deployment and Git lifecycle skills.

* [[AIOS/skills/release/symlink-deployer|symlink-deployer]]  
  **Status:** Operational  
  **Purpose:** Deploys, updates, or bootstraps all symlinks from `~/dotfiles` to their target system paths.  
  **Trigger:** Use when setting up on a new machine or registering a newly added configuration.

* [[AIOS/skills/release/commit-curator|commit-curator]]  
  **Status:** Operational  
  **Purpose:** Verifies clean staging, creates conventional git commits, and maintains documentation.  
  **Trigger:** Use when staging, committing, and saving dotfiles updates to Git.
