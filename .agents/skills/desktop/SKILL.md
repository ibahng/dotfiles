---
name: desktop
description: Diagnose and resolve failures in this repository's desktop services and automation, including Yabai, Skhd, Sketchybar, Hammerspoon, and Übersicht. Use for unresponsive components, startup failures, or behavior that still fails after a configuration change.
---

# Desktop

## Purpose

Diagnose and resolve failures in this repository's desktop services and automation: Yabai, Skhd, Sketchybar, Hammerspoon, and Übersicht. This covers unresponsive components, startup failures, and behavior that still fails after a configuration change. Routine configuration or widget work uses the component's local guidance and source files.

## When to use

Use for a desktop component that is unresponsive, fails to start, or still misbehaves after a configuration change. Cues include a shortcut that does nothing, a status bar item that stops updating, a widget that shows no output, or a service that stops after startup. For routine changes to configuration or widgets, use the component's local guidance and source files. For symlink or deployment problems, use the dotfiles skill instead.

## Shared rules

- Read the selected procedure before acting. Read `wm/AGENTS.md` and inspect the affected entrypoint and any helper or command it calls before editing shared behavior.
- Check syntax separately from execution. Startup and reload operations can move windows, change hotkeys, run helpers, or request elevated access.
- Obtain the authorization needed for privilege or system-permission changes. Change one dependent component at a time and preserve unrelated state and user changes.
- Preserve active symlinks when moving configuration.
- Verify changes in the affected application and use its supported reload or restart when needed. Do not restart unrelated desktop components.

## Routes

- For diagnosing a reported desktop failure and applying an authorized correction, read [Service Troubleshooting](references/troubleshoot-services.md) before investigating the failure.

## Output

Report the cause, the applied change, the evidence of recovery, and any check that needs the user's interactive session. State any unverified runtime behavior.
