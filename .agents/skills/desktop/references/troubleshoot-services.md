# Service Troubleshooting

Diagnose a reported desktop failure from configuration and runtime evidence, apply an authorized correction, and verify the original symptom.

## Establish the failure

1. Identify the affected behavior and when it last worked. Use the conversation and existing evidence before asking for information. Read `wm/AGENTS.md` and inspect the relevant entrypoint and any helper or command it invokes. For a shortcut failure, trace the binding through the launched command to its target service.
2. Run `python3 .agents/skills/dotfiles/scripts/symlinks.py check --tool <name>` for registered components from the repository root. Resolve which executable and configuration the running process actually uses. Inspect `command -v <tool>`, `pgrep -fl <tool>`, relevant process arguments, and the affected user's launch-agent or service registration. A locally installed Yabai can differ from a package-manager copy.
3. Query the component where supported and inspect the applicable logs. Sketchybar exposes `sketchybar --query bar` and named-item queries. Yabai exposes `yabai -m query --spaces` and window queries. Record errors and distinguish missing configuration, a failed helper, service-registration problems, and missing system permissions. Inspect accessibility or automation permissions if the evidence points there.

## Correct the cause

Choose a bounded correction supported by the diagnosis and current authorization. Validate source syntax before reload where practical. For Lua, check with a compatible compiler such as `luac -p <file>` if installed; a syntax check does not validate application-provided APIs. Inspect startup side effects before executing configuration. This repository's Sketchybar helpers can compile code, and Yabai startup invokes elevated scripting-addition commands.

Use the service manager that owns the running component. Confirm current installed help or official documentation before dispatch. Sketchybar supports `--reload`; Yabai and Skhd support their own service lifecycle controls. Hammerspoon offers reload through the app and, when its CLI is configured, `hs -c 'hs.reload()'`. Use Homebrew service controls only for a service actually managed there. For Übersicht, inspect its application and widget errors and use its own refresh controls.

If a correction needs privileges or a system-permission decision, explain the concrete requirement and obtain the needed authorization. Change one dependent component at a time. On failure, preserve useful logs, inspect what changed, and return to the last verified configuration or service state without discarding unrelated user changes.

## Verify the symptom

Repeat the same query or reproduction used to establish the failure. A new PID alone is insufficient evidence. Check the shortcut's actual action, the widget's event or output, or the application's expected behavior. Report the cause, applied change, evidence of recovery, and any check requiring the user's interactive session. Avoid restarting unrelated desktop components.

## References

- [Sketchybar queries](https://felixkratz.github.io/SketchyBar/config/querying)
- [Sketchybar reload](https://felixkratz.github.io/SketchyBar/config/reloading)
- [Yabai command reference](https://github.com/asmvik/yabai/blob/master/doc/yabai.asciidoc)
- [Skhd service and configuration documentation](https://github.com/asmvik/skhd)
