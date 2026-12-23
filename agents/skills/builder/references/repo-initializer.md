# Repository Initializer

## Purpose

Turn an agreed project structure into a starting repository layout with clear ownership and consistent guidance. Use this procedure for planning or scaffolding code, research, documentation, and other projects. The initializer automates directory creation, required skill-root setup, standard guidance generation, parent navigation links, collision checks, and scaffold verification. The model determines repository responsibilities, appropriate guidance, and consequential layout decisions.

## Inputs and prerequisites

Identify the target path, project purpose, contributors, anticipated artifacts, agreed directory roles, and whether the request calls for a plan or creation. Before planning changes, read applicable existing repository and ancestor guidance. Recheck it if the scope or instructions change. Inspect the intended target and identify existing files, guidance, and skill discovery roots. For an existing directory, run the read-only [Init Session inventory script](../../init-session/scripts/init_session.py) with the target directory as its root, then inspect the relevant evidence. The [Init Session procedure](../../init-session/SKILL.md) explains its inventory and limits.

Resolve material placement and policy choices using current evidence and prior user decisions. The initializer requires Python 3.9 or later and the sibling Builder scripts. Use [Agents Builder](agents-builder.md) to determine the content of repository and subsystem guidance.

## Procedure

### Agree on the repository layout

Identify responsibilities that need distinct directories and describe each proposed component's purpose. Record which directories warrant their own guidance and which inherit it. Surface consequential choices about source files, generated output, shared assets, and repository-specific skills. An already agreed layout can proceed when creation is requested.

The required scaffold contains root guidance and a canonical project skill directory.

| Path | Purpose |
| --- | --- |
| Root AGENTS.md | Repository map, navigation links, and repository-specific standards. |
| Project skill directory | Home for repository-specific Agent Skills. New repositories default to the conventional .agents/skills directory. |
| `.claude/skills` | Relative link to `../.agents/skills`, so Claude Code loads the same skills. |

Whenever the skill root is `.agents/skills`, the script also creates a real `.claude` directory containing the `skills` link. Author every skill in `.agents/skills`; the link needs no upkeep when skills change. Link only `skills` and keep `.claude` itself a real directory, because Claude Code stores local settings there and refuses to create worktrees when `.claude` is a link. An existing `.claude/skills` that is not this exact link, or a linked `.claude`, stops creation. Review its contents with the user and move any skills into `.agents/skills` before retrying. A custom skill root gets no link.

The script reuses an unambiguous existing conventional skill root. If both conventional locations exist, explicitly select the intended `skills_dir`. Use the same field for a custom location. A symlinked or conflicting target requires resolution before creation. Keep the skills directory empty until there is a useful procedure to capture. Optionally create an empty marker file to preserve the directory in a Git checkout. Add README, ignore files, licenses, Git initialization, or language-specific files only when the agreed project scope calls for them.

### Supply the agreed specification and preview

Run:

```sh
python3 "/path/to/builder/scripts/repo_initializer.py" --root "/path/to/repository" --spec layout.json
```

Provide a list of repository-relative `directories` and an `agents` list of Agents Builder specifications, including exactly one root entry (`directory` set to a dot) and unique local guidance directories. Each guide supplies a title, lists of navigation and standards items, and a one-line summary for each non-root guide. The shared renderer generates the required Navigation and Standards sections, using the exact inapplicable marker where appropriate. Set `keep_empty_skills` to the Boolean `true` when the user requests a marker file. The command accepts standard input as the specification source.

For example, a research project might use:

```json
{
  "directories": ["sources", "analysis", "reports"],
  "agents": [
    {
      "directory": ".",
      "title": "Research project",
      "navigation": [
        "[Sources](sources/) contains original evidence.",
        "[Reports](reports/) contains research deliverables."
      ]
    },
    {
      "directory": "analysis",
      "title": "Analysis",
      "summary": "Owns reproducible analysis of the evidence.",
      "standards": ["Record inputs and reproduction steps."]
    }
  ],
  "keep_empty_skills": true
}
```

The default preview is read-only. It lists missing directories and files, reuses identical existing content, and detects conflicting targets before creating anything. The shared Agents Builder planner adds navigation links from the nearest existing or planned parent. The initializer checks that explicit local inline Markdown link targets in generated guidance exist or are part of the planned scaffold. This catches broken links before creation. Present the generated plan and ownership descriptions for a plan-only request. Resolve any reported conflicts using the intended repository structure and existing guidance.

### Create the scaffold

Use the same specification with `--apply` when creation is authorized. The script creates directories, the `.claude/skills` link, and standard guidance, protects differing existing files, and writes any requested empty marker. The script uses shared Builder preflight checks and file-writing behavior. Repeating the same initialization reuses the agreed scaffold. Optional project-specific files or Git setup are performed only when the user has requested them, using established commands or templates for repeatable parts.

## Verification

Run the same command with `--check` and the complete agreed specification. It checks the selected skill root, its `.claude/skills` link, requested directories, guide structure, nearest-parent Navigation links, local inline Markdown link targets, requested empty marker, and whether the generated content still matches the agreed scaffold. For a later structural check after intentional guidance revisions, provide directory-only entries in the agents list instead of complete guide specifications. Use the same explicit skill-root setting when applicable.

Run the shared Agents Janitor audit for the created repository when useful. Compare the actual layout and guidance to the agreed responsibilities, and walk through the placement of a representative artifact. Use isolated fixtures for changes to the initializer, including successful and repeated creation, existing alternate roots, broken proposed links, and conflicting targets. Report which checks ran and any unresolved path or layout decisions.

## Output

Report the proposed or created root, selected skill directory and its Claude Code link, component responsibilities, generated or reused guidance, intended parent navigation links, and any requested supporting marker. Summarize verified results, unresolved conflicts, and project-specific setup still required by the request.
