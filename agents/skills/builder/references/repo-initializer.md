# Repository Initializer

Turn an agreed project structure into a starting layout with clear ownership and repository guidance. Use this when the user wants to plan or scaffold a repository. The same baseline works for code, research, documentation, and other projects.

## Inputs and scope

Identify the target path, the project's purpose, its contributors, and the work and artifacts the repository will contain. Before planning changes, read existing applicable `AGENTS.md` files from the repository root through each affected directory. Recheck guidance when the scope expands or those instructions change. Inspect an existing target for files, guidance, and skill directories before proposing changes. Reuse decisions the user already made about the layout. Ask about unresolved choices that affect where work belongs or what rules apply.

## Required baseline

| Path | Purpose |
| --- | --- |
| `AGENTS.md` | State the purpose, describe the main components and where new work belongs, and include repository-wide guidance and the shared Preferences section. |
| `.agents/skills/` | Provide a home for repository-specific Agent Skills. Leave it empty until there is a procedure worth capturing. |

Add an optional `.gitkeep` when the user wants the empty skills directory preserved in a Git checkout. Create a README, ignore file, license, Git repository, or language-specific files when the agreed project scope calls for them.

## Procedure

1. **Agree on structure.** Identify the responsibilities that need separate locations. Show a short proposed tree with each top-level component's purpose and the directories that warrant local guidance. Surface material choices such as where source material, generated output, or shared assets belong. An already agreed layout can proceed when creation is requested. A plan request ends with the proposed tree.
2. **Check the target.** Review what already exists at each intended path. Reuse compatible files and directories. Report collisions or conflicting guidance before changing the affected paths. If another canonical skills directory exists, resolve where skills should live before creating a competing directory. Keep all changes within the agreed repository scope.
3. **Create the scaffold.** Create the missing baseline and agreed subsystem directories. Use Agents Builder for the root and for subsystem `AGENTS.md` files where a contributor needs distinct navigation, standards, or checks. Let other directories inherit parent guidance. Keep local instructions grounded in agreed decisions and verified project behavior.

## Run the command

Run `python3 "/path/to/builder/scripts/repo_initializer.py" --root "/path/to/repository" --spec layout.json`. Provide `directories` as a list of repository-relative paths and `agents` as a list of Agents Builder specs, including one with `directory` set to `.`. Subsystem entries require a short `summary` for the navigation link in their nearest parent guide. Set `keep_empty_skills` to `true` when the user requests a `.gitkeep`.

```json
{"directories":["sources","analysis","reports"],"agents":[{"directory":".","title":"Research project","navigation":["Store original evidence in sources/ and results in reports/."]},{"directory":"analysis","title":"Analysis","summary":"Owns reproducible analysis of the source evidence.","standards":["Record inputs and reproduction steps."]}],"keep_empty_skills":true}
```

The command previews the baseline, agreed directories, guidance, and missing parent links. It links each subsystem from the nearest existing or planned parent guide. Review the preview and use `--apply` when creation is authorized. A differing file at a planned destination is reported as a conflict. Use `--check` with the agreed paths to verify the resulting scaffold. Optional project files and Git initialization requested as separate work are handled outside this command.

Agents Builder supplies `assets/preferences.md` to the root `AGENTS.md` automatically. These preferences apply across the repository. Subsystem `AGENTS.md` files contain their local navigation and standards and inherit the root preferences.

Agents Builder also inserts the baseline from `assets/root-standards.md` at the start of the root Standards section. Add project-specific rules through the root spec's `standards` list. The baseline requires identifying affected directories and reading applicable `AGENTS.md` files before planning changes or creating, editing, moving, or deleting files, and rechecking guidance when scope or instructions change. Include this rule in every generated root file. Local guidance inherits that baseline.

The shared root baseline also tells agents to present the complete plan in the conversation in plain English by default. The initializer inherits this rule from Agents Builder.

## Verification and result

Confirm that the baseline and agreed directories exist, the documented paths resolve relative to the files that reference them, and the local guidance agrees with its ancestors. Walk through where one representative new artifact would go. Check that repeating initialization with the same layout would reuse the existing scaffold. Report what was created, what was reused, and any unresolved conflicts.

## Example

A research project agrees on `sources/`, `analysis/`, and `reports/`. The root `AGENTS.md` describes the three locations. `sources/AGENTS.md` records project-specific provenance rules, and `analysis/AGENTS.md` describes agreed reproducibility checks. `reports/` inherits the parent guidance. The project can add a repository skill later when it has a repeatable procedure.
