# Tool Onboarding

## Purpose

Integrate a requested CLI or desktop tool into this repository with a verified configuration location and a repeatable deployment. Use this procedure for a new tool, including its installation, configuration placement, registry entry, and deployment verification. Routine edits to an already integrated tool use the component's own guidance.

## Inputs and prerequisites

- The requested tool, its intended use, and the user's installation request.
- Existing binaries, package records, configuration, and any running instance of the tool.
- Applicable subsystem guidance under `apps/`, `shell/`, `terminal/`, or `wm/`.
- The tool's official installation and configuration documentation for the intended version.
- Python 3.9 or later on POSIX for the deployment scripts.

## Procedure

### Establish the integration

For substantial tool research, delegate read-only discovery to a fresh subagent. Request verified configuration paths, documentation, and conflicts; keep installation and deployment in the main session.

1. Identify the tool, its intended use, and the user's installation request. Inspect existing binaries, package records, configuration, and any running instance before installing a second copy. Read applicable subsystem guidance.
2. Research the official installation and configuration documentation for the intended version. Determine which files are user settings, generated state, credentials, or data. Check configuration precedence, custom path flags, and whether the application rewrites settings on exit. Record the documentation supporting the chosen destination.
3. Propose where the configuration belongs under `apps/`, `shell/`, `terminal/`, or `wm/`. Resolve collisions or existing user settings before adopting a file or directory. Keep secrets local. Include shell aliases or PATH changes only where the intended use requires them.

### Install, deploy, and verify

Carry out the authorized installation using the supported package or vendor method. For Homebrew, inspect `brew info <package>` and installed formula or cask records first. Avoid unrelated upgrades and cleanup while adding one tool. Preserve existing configuration before importing or replacing it.

Add the selected version-controlled settings at the canonical repository path. Register verified source and destination pairs in `.agents/skills/dotfiles/assets/links.json` and use the symlink check, plan, and apply commands. Load [Symlinks](symlinks.md) for deployment details. For applications with configurable paths, document the selected repository location in the registry's `app_managed` section. Resolve other integration requirements explicitly. After changing deployment definitions or logic, run `python3 .agents/skills/dotfiles/scripts/onboard_tool.py generate` and verify synchronization with `--check`.

Verify the installed executable or application, its configuration loading, and any requested shell integration. Test at least one user-visible operation. Update relevant local navigation when adding a new configuration area and refresh the generated link table in `README.md`.

### Reference

- [Homebrew command reference](https://docs.brew.sh/Manpage)

## Verification

- The installed executable or application starts and loads the repository configuration.
- Any requested shell integration works.
- At least one user-visible operation succeeds.
- `python3 .agents/skills/dotfiles/scripts/onboard_tool.py generate --check` reports no stale generated files after registry or engine changes.
- The generated link table in `README.md` matches the registry.

## Output

Report the installation method, the settings adopted and their repository paths, the registry entries added, verification evidence, and remaining limitations. State whether changes were committed. Commit only when requested.
