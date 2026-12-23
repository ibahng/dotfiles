# Service Troubleshooting

## Purpose

Diagnose a reported desktop failure from configuration and runtime evidence, apply an authorized correction, and verify the original symptom. This covers Yabai, Skhd, Sketchybar, Hammerspoon, and Übersicht. Routine configuration changes that are not fixing a failure use the component's local guidance instead.

## Inputs and prerequisites

- The reported symptom, the affected component, and when it last worked. Use the conversation and existing evidence before asking for information.
- `wm/AGENTS.md` and the relevant entrypoint, helper, or command. For a shortcut failure, trace the binding through the launched command to its target service.
- Access to the running service, its process and service registration, and the component's query commands and logs.
- Python 3.9 or later for the diagnostic and deployment helpers.
- A compatible Lua compiler such as `luac` if a Lua syntax check is needed.

## Procedure

### Establish the failure

For substantial diagnosis, delegate the read-only local investigation to a fresh subagent with the symptom and scope. Request the cause, evidence, and proposed correction; keep service changes and live verification in the main session.

1. Identify the affected behavior and when it last worked. Use the conversation and existing evidence before asking for information. Read `wm/AGENTS.md` and inspect the relevant entrypoint and any helper or command it invokes. For a shortcut failure, trace the binding through the launched command to its target service.
2. Run the read-only [desktop diagnostic helper](../scripts/troubleshoot_services.py) with `--tool` and the affected component name. It accepts explicit repository root and home options and a per-command timeout. It collects executable discovery, process arguments, matching launch-agent or daemon registrations, registered log tails, deployment checks, and available Sketchybar or Yabai queries into JSON. Repeated tool options select multiple components. Missing commands, failed queries, truncation, and timeouts are included as evidence. Review its reported paths and actual process arguments to identify the running executable and configuration; a locally installed Yabai can differ from a package-manager copy.
3. Review the collected query results and logs, then make targeted queries for missing evidence. Sketchybar exposes `sketchybar --query bar` and named-item queries. Yabai exposes `yabai -m query --spaces` and window queries. Record errors and distinguish missing configuration, a failed helper, service-registration problems, and missing system permissions. Inspect accessibility or automation permissions if the evidence points there.

### Correct the cause

Choose a bounded correction supported by the diagnosis and current authorization. Validate source syntax before reload where practical. For Lua, check with a compatible compiler such as `luac -p <file>` if installed; a syntax check does not validate application-provided APIs. Inspect startup side effects before executing configuration. This repository's Sketchybar helpers can compile code, and Yabai startup invokes elevated scripting-addition commands.

Use the service manager that owns the running component. Confirm current installed help or official documentation before dispatch. Sketchybar supports `--reload`; Yabai and Skhd support their own service lifecycle controls. Hammerspoon offers reload through the app and, when its CLI is configured, `hs -c 'hs.reload()'`. Use Homebrew service controls only for a service actually managed there. For Übersicht, inspect its application and widget errors and use its own refresh controls.

If a correction needs privileges or a system-permission decision, explain the concrete requirement and obtain the needed authorization. Change one dependent component at a time. On failure, preserve useful logs, inspect what changed, and return to the last verified configuration or service state without discarding unrelated user changes.

### Reference

- [Sketchybar queries](https://felixkratz.github.io/SketchyBar/config/querying)
- [Sketchybar reload](https://felixkratz.github.io/SketchyBar/config/reloading)
- [Yabai command reference](https://github.com/asmvik/yabai/blob/master/doc/yabai.asciidoc)
- [Skhd service and configuration documentation](https://github.com/asmvik/skhd)

## Verification

The helper exits zero after collecting a report, including absent or failed services. Exit two indicates invalid arguments or scope. Inspect each command status and the coverage limits. Registrations are matched by filename, so custom service names and app-internal logs need targeted inspection.

Repeat the same query or reproduction used to establish the failure. A new PID alone is insufficient evidence. Check the shortcut's actual action, the widget's event or output, or the application's expected behavior. Report the cause, applied change, evidence of recovery, and any check requiring the user's interactive session. Avoid restarting unrelated desktop components.

## Output

Report the cause, the applied change, the evidence of recovery, and any check that requires the user's interactive session. Name any remaining ambiguity or unverified behavior.
