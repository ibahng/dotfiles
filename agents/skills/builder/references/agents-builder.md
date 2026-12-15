# Agents Builder

Create or revise an `AGENTS.md` that tells contributors where work belongs and which rules apply. Use the directory's role to decide how much navigation and standards guidance it needs.

## Inputs and scope

Identify the repository root, target directory, and kinds of changes the file should guide. Before planning changes, read applicable `AGENTS.md` files from the repository root through each affected directory and any existing local guidance. Recheck guidance when the scope expands or those instructions change. Inspect the target's immediate children, representative files, build or test configuration, and documented contracts. Use the current layout and explicit requirements as evidence. Ask the user about unresolved placement or policy decisions before writing those rules.

## Choose the balance

| Directory role | Guidance to write |
| --- | --- |
| Repository root | Map the main components, explain where new work belongs, and include the few rules and checks that apply throughout the repository. |
| Subsystem with distinct children | Explain how to choose among the children and record constraints that they share. Point to more specific instructions where the choice matters. |
| Directory that owns implementation | Capture local syntax, architecture, file placement, and verification details that a contributor needs for the work there. Include navigation when it helps locate an entrypoint or companion file. |

A directory can have more than one role. Choose the balance by the decisions contributors face there, regardless of depth. Add a local file where contributors need guidance beyond the parent. A directory already covered by the parent can inherit it.

## Write the file

1. Use the exact filename `AGENTS.md`. Start with an H1 and write plain Markdown. Use `## Navigation` and `## Standards` as the section names. Include each section only when it adds guidance. Root files also include `## Preferences`, using the shared text in `assets/preferences.md` from the Builder skill root. Subsystem files inherit the root preferences.
2. Under **Navigation**, give each distinct component, destination, or responsibility its own bullet. Keep a component's description with its path, and split independently described components into separate bullets. A supporting link within the same point can stay with it. Cover immediate children or key entrypoints that help readers choose the next step. At the repository root, include the shared guidance-reading rule under Standards so it covers planning, creation, edits, moves, and deletion, with guidance rechecked when scope or instructions change.
3. Under **Standards**, record the scope, local rules, known exceptions, and checks that apply. Verify commands and the directory to run them from. Link to detailed shared contracts with relative paths and surface the constraints needed before editing. Root files begin this section with the shared bullets from `assets/root-standards.md` in the Builder skill, followed by repository-specific rules. Subsystem files inherit the root baseline and add local rules. Preserve inherited guidance and make any supported local exception explicit.
4. Keep each prose paragraph or list item on one source line. When revising a file, preserve existing valid requirements and user edits. Surface contradictory instructions or a decision about a new requirement for the user.

## Run the command

For a new file, run `python3 "/path/to/builder/scripts/agents_builder.py" --root "/path/to/repository" --spec agents.json`. The spec takes `directory` relative to the root (`.` for the root), `title`, and optional `navigation` and `standards` lists. For a subsystem, include a one-line `summary` describing what the subsystem owns.

Supply one distinct navigation point per `navigation` array entry. The script renders each entry as one bullet. Review the entries for combined responsibilities before running it and check the rendered bullets afterward.

```json
{"directory":"src/rendering/2d","title":"2D rendering","summary":"Owns the 2D rendering implementation and its local conventions.","standards":["Keep renderer inputs compatible with the shared interface."]}
```

The command previews a link to the new `AGENTS.md`, with its subsystem summary, in the nearest parent `AGENTS.md`. If the immediate parent directory inherits its guidance, walk up to the first directory with a guide. The root is the fallback and is required for local creation. An ancestor guide created in the same repository initializer run counts as a parent. Use `--apply` to create the file and add the parent link if it is missing. Existing links elsewhere are preserved. For a revision, edit the existing file in place and use `--check` with `directory` to validate its structure and parent link.

When inserting a guide above existing subsystem guides, include navigation links to the guides that now inherit from it. Verify those child guides against their new parent. When aligning an older repository to this convention, confirm its parent links before removing redundant links higher in the tree.

Root generation automatically copies the shared Preferences section into the document. `--check` flags missing or changed root preferences and a Preferences section in a subsystem file. Review existing-file conflicts or preference drift explicitly before editing established guidance.

Root generation also inserts the shared Standards bullets before any `standards` supplied in the spec and avoids exact duplicates of those bullets. This includes identifying affected directories and reading their applicable guidance before planning or file changes, then rechecking guidance when scope or instructions change. Keep this rule in the shared Standards baseline so every generated root file includes it and subsystem files inherit it. `--check` reports missing baseline bullets while allowing repository-specific additions. Review a reported difference before changing existing guidance.

The shared Standards also set the default for plan requests. Present the complete plan in the conversation in plain English, with specific technical changes where they help. Use technical jargon only when requested.

## Verification and result

Resolve referenced paths and verify documented commands against the project. Read the resulting guidance together with its ancestors. Walk through where a new file would go and what rule and check would apply to it. Report the file's path, what it governs, and any unresolved rule or unverified command.

## Examples

- A root file routes contributors to `src/`, `tests/`, and `tools/` and records a repository-wide check.
- An intermediate `rendering/AGENTS.md` explains the split between `2d/`, `3d/`, and `shared/` and states the interface common to both renderers.
- A local `rendering/2d/AGENTS.md` describes where to add a renderer, links to its syntax contract, and names its verification command. It uses a standards-heavy layout when the parent already handles navigation.
