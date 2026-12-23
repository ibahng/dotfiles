# Symlinks

## Purpose

Check or deploy the expected configuration links using the single registry at `.agents/skills/dotfiles/assets/links.json`. Use this procedure for link verification, planning, and repair. Sources are relative to the checkout, and destinations are relative to the selected home directory. Onboarding a new tool is handled by [Tool Onboarding](onboard-tool.md).

## Inputs and prerequisites

- A selected repository root (`--root`) and home directory (`--home`). The defaults are this checkout and the current user's home directory.
- Python 3.9 or later on POSIX.
- The registry entries to check. Use repeatable `--tool <name>` options for a narrower scope.
- For a new or changed destination, the installed application version's official configuration documentation or startup flags.

## Procedure

### Inspect and plan

1. Run `python3 .agents/skills/dotfiles/scripts/symlinks.py check` from the repository root. Use repeatable `--tool <name>` options for a narrower scope. Compare the reported target with the actual application configuration location and any startup flags before changing a registry entry. Consult the installed version's official configuration documentation when establishing a new destination.
2. Run `python3 .agents/skills/dotfiles/scripts/symlinks.py plan` for the same tool selection. Correct links remain in place. A missing destination can be created. A wrong or dangling link whose target is inside this checkout can be replaced. A real file, directory, link to another checkout, or link outside this checkout is reported as a conflict. Resolve those cases with the user before modifying their contents or identity.
3. Review `app_managed` entries separately. The registry validator checks their names, reasons, and existing in-repository source directories. Tool selection includes these entries and reports them without creating links. Obsidian and Übersicht use configuration locations selected through their application settings. They require no symlinks. Keep those entries informational and select the repository configuration directory through each application when deploying it.

### Apply and verify

1. For authorized deployment, run `python3 .agents/skills/dotfiles/scripts/symlinks.py apply` with the same selection. The script checks all selected paths before writing, creates missing parent directories, and replaces owned incorrect links. It preserves correctly resolving links and refuses conflicting destinations. If an OS error occurs partway, inspect the report and run `check` before retrying. Repeated successful runs perform no link changes.
2. Run `check` again and verify that the affected application reads the intended configuration. Do any reload through its supported interface. Moving links and restarting services are separate operations.
3. After changing the registry or deployment engine, run `python3 .agents/skills/dotfiles/scripts/symlinks.py generate` to regenerate `scripts/install.py` and the generated link table in `README.md` together. Run the same command with `--check` to verify synchronization. The generator validates the complete registry and all source paths before checking or writing generated outputs. Edit the skill sources and regenerate whenever changing deployment behavior. The generated installer embeds the same engine and registry and runs independently of the skill files. Verify both entrypoints with a temporary home before completing a deployment change.

### Linked skill folders

A registry entry with `each_with` links every folder inside `source` that contains the named file into the `destination` folder. The `claude-skills` entry uses it to link each global skill in `agents/skills/` into `~/.claude/skills/`, which also holds skills from other sources. The folders are found on each run, so adding, renaming, or deleting a skill needs no registry change or regeneration. Run `python3 .agents/skills/dotfiles/scripts/symlinks.py apply --tool claude-skills` afterward.

`plan` and `check` report a dead link into `source` as `remove`, and `apply` deletes it. Real folders, working links, and dead links that point elsewhere stay in place. A real folder with the same name as a linked one is a conflict and stops `apply` before any change.

### Moved configurations

The registry covers explicit destinations only. If a configuration was moved to a different destination, inspect and remove its old link only after verifying ownership and that no current consumer needs it. Keep real files and unrelated links intact during this process.

## Verification

- `check` after an apply shows status `correct` for every selected link.
- The affected application reads the intended configuration; reload it only through its supported interface.
- `python3 .agents/skills/dotfiles/scripts/symlinks.py generate --check` exits `0` after registry or engine changes.
- Both `python3 .agents/skills/dotfiles/scripts/symlinks.py` and the generated `scripts/install.py` are exercised with a temporary home before completing a deployment change.
- A normal run leaves correctly deployed links unchanged; a conflict stops `apply` before any write.

## Output

`check`, `plan`, and `apply` print JSON with each tool's source, destination, and status, plus the `app_managed` entries. Exit `0` means a clean check, an actionable plan, or a verified apply. Exit `1` means drift or a conflict; exit `2` means invalid input or an execution error. A plan may exit `0` with proposed create, replace, or remove actions. Use `--root` and `--home` to test an isolated checkout and home directory.
