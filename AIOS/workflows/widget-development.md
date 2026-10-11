---
name: widget-development
description: End-to-end design, Lua scripting, event provider compilation, ordering, and validation for Sketchybar widgets.
tags:
  - workflow
  - sketchybar
---

# Purpose

Streamline the creation or refactoring of custom macOS Sketchybar widgets, ensuring proper SF Symbol rendering, bracket grouping, dynamic data polling, and instant live reload.

# Trigger Conditions

Use this workflow when:
- Designing a new status bar widget (e.g. system load, media player, weather, currency ticker).
- Converting an existing shell script into a native Sketchybar Lua widget.

# Skills Orchestrated

- [[sketchybar-engineer]] - Lua scripting, bracket grouping, and symbol selection.
- [[service-manager]] - Live reloading and querying widget bounding boxes.
- [[commit-curator]] - Recording the new widget into Git history.

# Pipeline Stages

```mermaid
flowchart LR
    Design["1. Design & Icons<br/>(SF Symbols & Colors)"]
    Script["2. Lua Implementation<br/>(items/widgets/<name>.lua)"]
    Register["3. Ordering<br/>(items/widgets/init.lua)"]
    Verify["4. Live Reload<br/>(sketchybar --reload)"]

    Design --> Script --> Register --> Verify
```

## Stage 1: Design & Icon Selection
1. Select appropriate SF Symbol glyphs from Apple typography (Unicode Plane 16).
2. Choose a color palette from `sketchybar/colors.lua`.

## Stage 2: Widget Implementation
1. Create `~/dotfiles/sketchybar/items/widgets/<name>.lua`.
2. Follow bracket grouping and padding item conventions specified in [[sketchybar-engineer]].
3. If background polling is needed, create or configure the event provider.

## Stage 3: Registration & Ordering
1. Add `"<name>"` into the `widgets` list in `items/widgets/init.lua`.
2. Ensure the order respects Sketchybar's right-to-left packing (items loaded first appear furthest to the right).

## Stage 4: Live Reload & Query
1. Run `sketchybar --reload`.
2. Inspect the live widget:
   ```zsh
   sketchybar --query widgets.<name>
   ```
3. Verify click scripts, popup menus, and label updates.
