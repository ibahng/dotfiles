---
tags:
  - utilities
  - manual
---

# Dotfiles System Manual

This file is the authoritative manual for AI agents operating within this dotfiles repository. It explains the system architecture, directory layouts, symlink conventions, and reload commands.

* [[dotfiles-map]] - `/AIOS/maps/dotfiles-map.md` - System architecture and navigation manual.
* [[skill-map]] - `/AIOS/maps/skill-map.md` - Authoritative catalog of atomic dotfiles skills.
* [[workflow-map]] - `/AIOS/maps/workflow-map.md` - Catalog of composite multi-skill workflows.

---

# Architecture Overview

This repository (`~/dotfiles`) is the single source of truth for all personal environment configuration on this macOS system. Configurations are stored here and exposed to the operating system and applications via **symbolic links (symlinks)** pointing to standard target paths (`~/.config/`, `~/`, or `~/Library/Application Support/`).

```mermaid
flowchart TD
    Repo["~/dotfiles/<app>/<br/>(Git Single Source of Truth)"]
    HomeConfig["~/.config/<app><br/>(Standard Linux/macOS Config)"]
    HomeRoot["~/.<app>rc<br/>(Home Directory Config)"]
    AppSupport["~/Library/Application Support/<app><br/>(macOS Native App Data)"]

    Repo -->|Symlink| HomeConfig
    Repo -->|Symlink| HomeRoot
    Repo -->|Symlink| AppSupport
```

---

# Active Configurations & Symlink Registry

The following table documents all verified, active configurations in this repository, their external symlink destinations, and how changes must be reloaded.

| Component | Repository Source | Active Symlink Destination | Reload / Test Command |
| :--- | :--- | :--- | :--- |
| **Sketchybar** | `~/dotfiles/sketchybar` | `~/.config/sketchybar` | `sketchybar --reload` |
| **Yabai** | `~/dotfiles/yabai` | `~/.config/yabai` | `yabai --restart-service` |
| **Skhd** | `~/dotfiles/skhd` | `~/.config/skhd` | `skhd --restart-service` |
| **Hammerspoon** | `~/dotfiles/hammerspoon/.hammerspoon` | `~/.hammerspoon` | `hs -c "hs.reload()"` |
| **Kitty** | `~/dotfiles/kitty/kitty.conf` | `~/.config/kitty/kitty.conf` | `kill -SIGUSR1 $(pgrep -a kitty)` |
| **Zsh** | `~/dotfiles/zshrc/.zshrc` | `~/.zshrc` | `source ~/.zshrc` |
| **Neovim** | `~/dotfiles/nvim` | `~/.config/nvim` | Restart nvim or `:source $MYVIMRC` |
| **Lazygit** | `~/dotfiles/lazygit/config.yml` | `~/Library/Application Support/lazygit/config.yml` | Restart lazygit |
| **Fastfetch** | `~/dotfiles/fastfetch` | `~/.config/fastfetch` | `fastfetch` |
| **Yazi** | `~/dotfiles/yazi` | `~/.config/yazi` | Restart yazi |
| **Sc-im** | `~/dotfiles/sc-im` | `~/.config/sc-im` | Restart sc-im |
| **Tmux** | `~/dotfiles/tmux/.tmux.conf` | `~/.tmux.conf` | `tmux source-file ~/.tmux.conf` |
| **Latexmk** | `~/dotfiles/latexmkrc/.latexmkrc` | `~/.latexmkrc` | Checked on next `latexmk` run |
| **Ticker** | `~/dotfiles/ticker/` | `~/.ticker-indices.yaml`<br/>`~/.ticker-industry.yaml` | `ticker` |
| **Antigravity Hooks** | `~/dotfiles/gemini/config/hooks.json` | `~/.gemini/config/hooks.json` | Tested on agent lifecycle events |

---

# Operational Safety Rules

When working within this repository:

1. **Source of Truth Integrity:** Always edit files directly inside `~/dotfiles/`. Never edit files in `~/.config/` or `~/` if they are symlinks, as editing some files with certain tools can replace the symlink with a disconnected physical copy.
2. **Symlink Verification:** Before deleting or renaming any directory inside `~/dotfiles/`, verify whether active symlinks in `~`, `~/.config/`, or `~/Library/Application Support/` point to it. Never leave dangling symlinks behind.
3. **Clean Git State:** Build artifacts (LaTeX `.aux`, `.log`, `.pdf`, `.fls`), cache folders (`node_modules/`, `.cache/`), and macOS metadata (`.DS_Store`) must never be committed. Always verify `git status` before committing.
4. **Reload Without Disrupting:** When updating services (`sketchybar`, `yabai`, `skhd`), always reload or restart gracefully using their official CLI commands rather than killing processes forcefully with `kill -9`.
