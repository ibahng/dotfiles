---
name: wm-tuner
description: Tunes Yabai window manager tiling rules, padding, space assignments, and Skhd keyboard shortcuts.
tags:
  - utilities
  - configs
---

# Purpose

Maintain predictable, smooth tiling window management on macOS. Configure layout rules, float assignments for dialog windows, and ergonomic keybindings in `skhd`.

# Trigger Conditions

Use this skill when:
- Adding or modifying window rules (e.g., forcing a utility app or video player to float).
- Changing padding, gaps, or layout policies in `yabairc`.
- Modifying keyboard shortcuts for space navigation or window focus in `skhdrc`.

# Inputs & Prerequisites

- Yabai configuration: `~/dotfiles/yabai/yabairc` (symlinked to `~/.config/yabai/yabairc`)
- Skhd configuration: `~/dotfiles/skhd/skhdrc` (symlinked to `~/.config/skhd/skhdrc`)

# Procedure

### Step 1: Modifying Window Management Rules
- To float dialogs or specific applications:
  ```zsh
  yabai -m rule --add app="^Preview$" manage=off
  yabai -m rule --add app="^System Settings$" manage=off
  ```

### Step 2: Modifying Keybindings
- Bindings in `skhdrc` follow `modifier - key : command`.
- Ensure modifier combinations (e.g. `alt - <key>` or `cmd + shift - <key>`) do not collide with macOS native or application shortcuts.

### Step 3: Reloading Services
Apply changes immediately:
```zsh
yabai --restart-service
skhd --restart-service
```
Verify status:
```zsh
yabai -m query --spaces
```
