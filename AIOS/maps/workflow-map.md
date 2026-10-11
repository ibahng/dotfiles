---
tags:
  - utilities
  - catalog
---

# Dotfiles Workflow Map

This file is the authoritative catalog for composite multi-skill workflows. Workflows orchestrate multiple atomic skills in a structured sequence to accomplish end-to-end maintenance, onboarding, and development routines.

* [[dotfiles-map]] - `/AIOS/maps/dotfiles-map.md` - System architecture and navigation manual.
* [[skill-map]] - `/AIOS/maps/skill-map.md` - Authoritative catalog of atomic dotfiles skills.
* [[workflow-map]] - `/AIOS/maps/workflow-map.md` - The catalog of composite multi-skill workflows.

---

# Catalog of Workflows

* [[AIOS/workflows/system-audit|system-audit]]  
  **Status:** Operational  
  **Objective:** Conducts a full-system audit of installed applications, Homebrew packages, symlink integrity, and dotfiles repository hygiene.  
  **Skills Orchestrated:** [[symlink-auditor]], [[brew-manager]], [[dotfiles-janitor]], [[service-manager]]  
  **Trigger:** Use when the user requests an audit or cleanup of unused applications, broken links, or repository clutter.

* [[AIOS/workflows/new-tool-onboarding|new-tool-onboarding]]  
  **Status:** Operational  
  **Objective:** End-to-end onboarding of a new CLI or GUI tool into the system and dotfiles repository.  
  **Skills Orchestrated:** [[brew-manager]], [[symlink-deployer]], [[zsh-architect]], [[commit-curator]]  
  **Trigger:** Use when installing a new software tool that should have its configuration version-controlled in `~/dotfiles`.

* [[AIOS/workflows/widget-development|widget-development]]  
  **Status:** Operational  
  **Objective:** End-to-end design, Lua scripting, icon selection, compilation, and registration of a Sketchybar widget.  
  **Skills Orchestrated:** [[sketchybar-engineer]], [[service-manager]], [[commit-curator]]  
  **Trigger:** Use when creating a new custom widget or status indicator on the macOS Sketchybar.
