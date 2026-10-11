---
name: service-manager
description: Inspects, restarts, and monitors background window management and UI daemons (Sketchybar, Yabai, Skhd) running on macOS.
tags:
  - utilities
  - system
---

# Purpose

Ensure background services providing UI components and window management remain responsive, healthy, and gracefully restartable without requiring macOS reboots.

# Trigger Conditions

Use this skill when:
- Sketchybar, Yabai, or Skhd becomes unresponsive or encounters rendering glitches.
- A service needs to be cleanly started, stopped, or restarted after configuration edits.
- Checking system process health for background daemons.

# Procedure

### Step 1: Query Running Services
Inspect current daemon status:
```zsh
ps aux | grep -E 'sketchybar|yabai|skhd|hammerspoon' | grep -v grep
```

### Step 2: Graceful Reloads
Always attempt graceful in-memory reloads first:
- **Sketchybar:** `sketchybar --reload`
- **Yabai:** `yabai --restart-service`
- **Skhd:** `skhd --restart-service`
- **Hammerspoon:** `hs -c "hs.reload()"`

### Step 3: Hard Service Restarts
If a service is hung or frozen:
```zsh
# Restart background brew service
brew services restart <service_name>
```
Verify PID changed and daemon is responsive:
```zsh
sketchybar --query bar
yabai -m query --spaces
```
