# Window management and desktop automation

## Navigation

- [yabai/yabairc](yabai/yabairc) controls window management.
- [skhd/skhdrc](skhd/skhdrc) dispatches keyboard shortcuts.
- [hammerspoon/init.lua](hammerspoon/init.lua) loads desktop automation.
- [sketchybar/sketchybarrc](sketchybar/sketchybarrc) loads the status-bar modules.
- [ubersicht/](ubersicht/) contains desktop widgets and their helper scripts.

- [ubersicht/AGENTS.md](ubersicht/AGENTS.md) — Owns desktop widgets and their widget-specific command helpers.

- [sketchybar/AGENTS.md](sketchybar/AGENTS.md) — Owns status-bar modules, widget registration, and compiled event helpers.

- [hammerspoon/AGENTS.md](hammerspoon/AGENTS.md) — Owns Hammerspoon application automation and bundled Spoons.

## Standards

- Inspect the affected tool and any commands it calls before editing behavior shared across components.
- Sketchybar widgets are registered in sketchybar/items/widgets/init.lua. Inspect a neighboring widget's event handling, naming, spacing, and shared settings before extending it.
- Check syntax separately from execution. Startup and reload operations can move windows, change hotkeys, run helpers, or request elevated access.
- Verify changes in the affected application and use its supported reload or restart when needed. Preserve active symlinks when moving configuration.
