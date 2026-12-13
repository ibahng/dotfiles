# Symlinks

Check or deploy the expected configuration links using the single registry at `.agents/skills/dotfiles/assets/links.json`. Sources are relative to the checkout, and destinations are relative to the selected home directory. Requires Python 3.9 or later on POSIX.

## Inspect and plan

1. Run `python3 .agents/skills/dotfiles/scripts/symlinks.py check` from the repository root. Use repeatable `--tool <name>` options for a narrower scope. Compare the reported target with the actual application configuration location and any startup flags before changing a registry entry. Consult the installed version's official configuration documentation when establishing a new destination.
2. Run `python3 .agents/skills/dotfiles/scripts/symlinks.py plan` for the same tool selection. Correct links remain in place. A missing destination can be created. A wrong or dangling link whose target is inside this checkout can be replaced. A real file, directory, link to another checkout, or link outside this checkout is reported as a conflict. Resolve those cases with the user before modifying their contents or identity.
3. Review `app_managed` entries separately. Obsidian and Übersicht use configuration locations selected through their application settings. They require no symlinks. Keep those entries informational and select the repository configuration directory through each application when deploying it.

## Apply and verify

For authorized deployment, run `python3 .agents/skills/dotfiles/scripts/symlinks.py apply` with the same selection. The script checks all selected paths before writing, creates missing parent directories, and replaces owned incorrect links. It preserves correctly resolving links and refuses conflicting destinations. If an OS error occurs partway, inspect the report and run `check` before retrying. Repeated successful runs perform no link changes.

Run `check` again and verify that the affected application reads the intended configuration. Do any reload through its supported interface. Moving links and restarting services are separate operations.

The registry covers explicit destinations only. If a configuration was moved to a different destination, inspect and remove its old link only after verifying ownership and that no current consumer needs it. Keep real files and unrelated links intact during this process. After changing the registry or deployment engine, run `python3 .agents/skills/dotfiles/scripts/generate_installer.py` to regenerate `scripts/install.py` and the README deployment table together. Run the same command with `--check` to verify synchronization. Edit the skill sources and regenerate whenever changing deployment behavior. The generated installer embeds the same engine and registry and runs independently of the skill files. Verify both entrypoints with a temporary home before completing a deployment change.

## Output

`check`, `plan`, and `apply` print JSON with each tool's source, destination, and status. Exit `0` means a clean check, an actionable plan, or a verified apply. Exit `1` means drift or a conflict; exit `2` means invalid input or an execution error. A plan may exit `0` with proposed create or replace actions. Use `--root` and `--home` to test an isolated checkout and home directory.
