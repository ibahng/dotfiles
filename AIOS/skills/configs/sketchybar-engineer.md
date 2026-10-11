---
name: sketchybar-engineer
description: Designs, scripts, styles, reorders, and debugs Sketchybar items, Lua configurations, event providers, and SF Symbol icons.
tags:
  - utilities
  - configs
---

# Purpose

Provide expert configuration, troubleshooting, and extension of the macOS Sketchybar status bar. Ensure consistent SF Symbol typography, bracket aesthetics, event handling, and minimal CPU/battery impact.

# Trigger Conditions

Use this skill when:
- Adding a new widget or status item to Sketchybar.
- Modifying widget order, icons, font sizes, colors, or update intervals.
- Debugging event provider binaries or shell scripts in `helpers/`.
- Fixing widget layout or drawing glitches.

# Inputs & Prerequisites

- Configuration directory: `~/dotfiles/sketchybar/`
- Key entrypoints:
  - `sketchybarrc` (initial execution script)
  - `items/widgets/init.lua` (active widget registry and ordering)
  - `items/widgets/*.lua` (individual widget implementations)
  - `icons.lua` and `colors.lua` (symbol definitions and palette)
  - `helpers/event_providers/` (C/Shell background event daemons)

# Procedure

### Step 1: Understand Right-Bar Ordering
In Sketchybar, right-side items (`position = "right"`) are packed from the right edge of the screen toward the left.
- To display item A to the right of item B, item A must be loaded **before** item B in `items/widgets/init.lua`.

### Step 2: Widget Design Conventions
Every widget should follow the established architecture:
1. **Bracket Grouping:** Group related icon and label items inside an `sbar.add("bracket", ...)` with `background.color = colors.bg1`.
2. **Padding Item:** Always append an empty spacing item:
   ```lua
   sbar.add("item", "<widget_name>.padding", {
     position = "right",
     width = settings.group_paddings
   })
   ```
3. **Typography:** Use `settings.font.numbers` (SF Mono) for numeric readouts and `settings.font.text` (SF Pro) for icons and labels.
4. **Icons:** Use Apple SF Symbols mapped to Unicode Plane 16 (e.g. `icons.cpu = "􀫥"`).

### Step 3: Event Providers & Efficiency
- For high-frequency polling, prefer compiled C event providers in `helpers/event_providers/` over shell subprocesses.
- Use `update_freq` judiciously (e.g., 1–3s for dynamic loads, 15m+ for network/weather).

### Step 4: Verification & Live Reload
1. Validate Lua syntax:
   ```zsh
   lua -p ~/dotfiles/sketchybar/items/widgets/<new_widget>.lua
   ```
2. Reload Sketchybar:
   ```zsh
   sketchybar --reload
   ```
3. Query the created item to verify drawing state and bounding box:
   ```zsh
   sketchybar --query <item_name>
   ```

# Failure Modes & Rollback

- If Sketchybar crashes or freezes on reload, inspect running processes:
  ```zsh
  ps aux | grep sketchybar
  ```
- Check logs or run manually to catch Lua runtime errors:
  ```zsh
  lua ~/.config/sketchybar/sketchybarrc
  ```
