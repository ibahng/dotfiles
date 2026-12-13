# Tool Onboarding

Integrate a requested CLI or desktop tool into this repository with a verified configuration location and a repeatable deployment.

## Establish the integration

1. Identify the tool, its intended use, and the user's installation request. Inspect existing binaries, package records, configuration, and any running instance before installing a second copy. Read applicable subsystem guidance.
2. Research the official installation and configuration documentation for the intended version. Determine which files are user settings, generated state, credentials, or data. Check configuration precedence, custom path flags, and whether the application rewrites settings on exit. Record the documentation supporting the chosen destination.
3. Propose where the configuration belongs under `apps/`, `shell/`, `terminal/`, or `wm/`. Resolve collisions or existing user settings before adopting a file or directory. Keep secrets local. Include shell aliases or PATH changes only where the intended use requires them.

## Install, deploy, and verify

Carry out the authorized installation using the supported package or vendor method. For Homebrew, inspect `brew info <package>` and installed formula or cask records first. Avoid unrelated upgrades and cleanup while adding one tool. Preserve existing configuration before importing or replacing it.

Add the selected version-controlled settings at the canonical repository path. Register verified source and destination pairs in `.agents/skills/dotfiles/assets/links.json` and use the symlink check, plan, and apply commands. The router also links directly to the Symlinks procedure for deployment details. For applications with configurable paths, document the selected repository location in the registry’s `app_managed` section. Resolve other integration requirements explicitly. After changing deployment definitions or logic, run `python3 .agents/skills/dotfiles/scripts/generate_installer.py` and verify synchronization with `--check`.

Verify the installed executable or application, its configuration loading, and any requested shell integration. Test at least one user-visible operation. Update relevant local navigation when adding a new configuration area and refresh README's generated link table. Report the installation, settings adopted, verification, and remaining limitations. Commit only when requested.

## Reference

- [Homebrew command reference](https://docs.brew.sh/Manpage)
