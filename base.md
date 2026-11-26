---
tags:
  - utilities
---

This file is the master operational entrypoint and architectural briefing for AI models working in the `dotfiles` repository.

* [[base]] - `/base.md` - Master operational entrypoint, repository context, and navigation index.
* [[dotfiles-map]] - `/AIOS/maps/dotfiles-map.md` - System architecture, symlink registry, and reload manual.
* [[skill-map]] - `/AIOS/maps/skill-map.md` - Catalog of all registered AI skills and their activation boundaries.
* [[workflow-map]] - `/AIOS/maps/workflow-map.md` - Catalog of composite multi-stage maintenance and onboarding workflows.

---

# Repository Overview & Mission

The `dotfiles` repository (`~/dotfiles`) is the version-controlled single source of truth for all personal system and development environment configuration on this macOS system. Configurations maintained here are exposed to the operating system and applications via **symbolic links (symlinks)** pointing to standard target paths (`~/.config/`, `~/`, or `~/Library/Application Support/`).

Core subsystems managed by this repository:
1. **Window Management & Hotkeys:** `yabai` (tiling window management), `skhd` (hotkey daemon).
2. **Status Bar & UI:** `sketchybar` (custom macOS status bar widgets, event items, and Lua scripts), `hammerspoon` (desktop automation & HUD).
3. **Terminal & Shell:** `kitty` (GPU terminal emulator), `zsh` (`.zshrc`, plugins, custom scripts, paths), `tmux` (terminal multiplexer).
4. **Editor & Dev Tools:** `nvim` (Lazy.nvim, Lua config, LSP, treesitter), `lazygit` (TUI git interface), `yazi` (terminal file manager), `fastfetch`, `sc-im`, `ticker`, `latexmkrc`.
5. **Universal Agent Systems:** `agents` (agent skills, rules), `prompts` (prompt CLI library), `AIOS` (agent maps, skills, workflows).

---

# Master Navigation Layer: The AIOS Maps

Before executing ANY task (editing configurations, auditing symlinks, tuning keybindings, debugging widgets, or creating skills), you MUST consult the authoritative map files in [`/AIOS/maps/`](file:///Users/ingyubahng/dotfiles/AIOS/maps):

### 1. [[dotfiles-map]] — [`/AIOS/maps/dotfiles-map.md`](file:///Users/ingyubahng/dotfiles/AIOS/maps/dotfiles-map.md)
**The primary architectural manual and operational reference.**
- Explains system architecture, directory layouts, and symlink conventions.
- Contains the active configuration and symlink registry table with exact reload and test commands for all components.
- Details critical operational safety rules.

### 2. [[skill-map]] — [`/AIOS/maps/skill-map.md`](file:///Users/ingyubahng/dotfiles/AIOS/maps/skill-map.md)
**The primary routing catalog for atomic capabilities.**
- Consult this map first to identify the narrowest operational skill matching user intent before taking action.
- Always read the matching skill procedure in `/AIOS/skills/` before executing.
- *Key Skill Domains:*
  - **Builder (Meta):** `skill-builder.md`, `workflow-builder.md`.
  - **Janitor (Hygiene):** `symlink-auditor.md`, `dotfiles-janitor.md`, `skill-janitor.md`.
  - **Configs (Engineering):** `sketchybar-engineer.md`, `nvim-curator.md`, `zsh-architect.md`, `wm-tuner.md`.
  - **System (Packages & Services):** `brew-manager.md`, `service-manager.md`, `task-orchestrator.md`.
  - **Release (Deployment):** `symlink-deployer.md`, `commit-curator.md`.

### 3. [[workflow-map]] — [`/AIOS/maps/workflow-map.md`](file:///Users/ingyubahng/dotfiles/AIOS/maps/workflow-map.md)
**The catalog of orchestrated multi-skill pipelines.**
- Consult when a user request requires an end-to-end multi-phase workflow.
- *Core Workflows:*
  - `system-audit.md` — Full-system audit of packages, symlink integrity, and dotfiles repository hygiene.
  - `new-tool-onboarding.md` — End-to-end onboarding and symlinking of new CLI/GUI tools.
  - `widget-development.md` — End-to-end Sketchybar widget design, scripting, and registration.

---

# Mandatory Operating Protocol for AI Agents

1. **Source of Truth Rule:** Always edit files directly inside `~/dotfiles/`. Never edit files in `~/.config/`, `~/`, or `~/Library/Application Support/` if they are symlinks, as editing destination files directly can replace symlinks with disconnected physical copies.
2. **Routing Rule:** Never write ad-hoc scripts or make haphazard configuration edits without first checking [`skill-map.md`](file:///Users/ingyubahng/dotfiles/AIOS/maps/skill-map.md). If a skill or workflow exists for the task, follow its procedure.
3. **Symlink Integrity:** Before deleting or renaming any directory inside `~/dotfiles/`, verify whether active symlinks point to it. Never leave dangling or broken symlinks.
4. **Clean Git State:** Build artifacts (LaTeX `.aux`, `.log`, `.pdf`, `.fls`), cache folders (`node_modules/`, `.cache/`), and macOS metadata (`.DS_Store`) must never be committed. Always verify `git status` before committing.
5. **Graceful Service Management:** When updating daemons or services (`sketchybar`, `yabai`, `skhd`), reload gracefully using official CLI commands (`sketchybar --reload`, `yabai --restart-service`, etc.) rather than forceful `kill -9` termination.

---

# Interaction Preferences

* **Direct In-Session Planning (Zero Deferral to Artifacts):** Whenever the user asks for a plan (including `/plan`), the AI agent must NEVER simply point the user to an external `.md` file or artifact and ask them to read it elsewhere. The complete, structured plan must ALWAYS be presented directly within the chat session response right away, in full.
* **Direct & Concise:** Keep responses short, direct, and actionable unless deeper explanation is requested.
* **Honest Pushback:** Challenge flawed assumptions or inefficient baseline approaches immediately before executing.
* **Resourceful First:** Check maps, examine existing skills and configs, search the codebase, and verify context before asking questions. Never guess missing information.
* **Document Integrity:** Preserve comments and docstrings; track changes in walkthrough artifacts.
* **Vibe & Tone:** Skip conversational pleasantries ("Great question!", "I'd be happy to help!"). Value authenticity, land the thought without unnecessary trailing conversational questions.
* **Terminal Chat Output Formatting:**
  - Ingyu interacts via a terminal CLI environment where font styling (bolding, italics) does not render visually and appears as raw syntax noise (`**`, `*`), but Markdown headers (`#`, `##`, `###`) trigger terminal font color highlighting.
  - In conversational chat responses (including previews of reports, lists, and summaries):
    - Use `#`, `##`, `###` headers to structure sections and trigger terminal color highlighting.
    - Do NOT use asterisks for bolding (`**text**`) or italics (`*text*`). Write inline labels in plain text (e.g., write `Component: yabai`, not `**Component:** yabai`).
    - Use simple hyphens `- ` or numbers `1. ` for bulleted or numbered items.
    - Separate logical sections with clean blank lines or plain dashes `---`.
    - Keep file links clickable `[filename](file:///...)` as required, without surrounding decorative asterisks.
  - Note: This applies strictly to terminal chat session outputs. When creating or modifying `.md` files inside the repository, standard Markdown formatting remains fully required.
