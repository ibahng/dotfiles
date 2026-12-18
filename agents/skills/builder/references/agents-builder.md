# Agents Builder

## Purpose

Create or revise repository guidance that tells contributors where work belongs and which rules apply. Use a consistent two-section format and connect subsystem guidance to its nearest parent. Choose the depth of guidance according to the directory's role and the decisions contributors face.

## Inputs and prerequisites

Identify the repository root, target directory, kinds of changes the guide will govern, and whether the file already exists. Before planning changes, read applicable ancestor guidance and existing local guidance. Inspect immediate children, representative files, build or test configuration, and documented contracts. Ground placement, rules, and verification commands in the current layout and explicit requirements. Resolve consequential policy decisions with the user.

The Builder command requires Python 3.9 or later and the shared Builder scripts. A non-root guide requires root guidance and a one-line summary describing what the subsystem owns.

## Procedure

### Determine the scope of guidance

| Directory role | Guidance to write |
| --- | --- |
| Repository root | Map the main components, explain where new work belongs, and identify rules and checks that apply throughout the repository. |
| Subsystem with distinct children | Explain how to choose among children and record constraints they share. Link more specific guidance where it matters. |
| Directory that owns implementation | Capture local syntax, architecture, file placement, exceptions, and verification details. Include useful entrypoints or companion files. |

A directory may have multiple roles. Add a local guide where contributors need guidance beyond the parent. Other directories can inherit guidance. Keep the separately maintained global guidance for shared conventions and preferences.

### Write the standard sections

Every repository guide uses the exact filename `AGENTS.md`, one H1, then both H2 headings in this order.

| Section | Required information |
| --- | --- |
| Navigation | Where work belongs, what each component or destination does, and links to key entrypoints and nearest child guides. |
| Standards | Applicable repository or local rules, constraints, exceptions, and verification commands. |

Use one complete bullet per source line. Keep a path with its description, split independently described components into separate bullets, and use relative links to referenced files or directories when applicable. Verify commands and the directory to run them from. Preserve requirements inherited from ancestors and make supported exceptions explicit. Avoid duplicating shared rules unless the repository needs an explicit local requirement. For a section that does not apply, use the single plain-text line `None required.` At least one section must contain actual guidance. The shared renderer handles headings, bullet formatting, order, and the marker consistently.

### Create or revise guidance

For a new file, run:

```sh
python3 "/path/to/builder/scripts/agents_builder.py" --root "/path/to/repository" --spec agents.json
```

Provide the repository-relative `directory` (a dot denotes the root), `title`, optional `navigation` and `standards` lists, and a one-line `summary` for a subsystem. An omitted or empty list, or a list containing only the explicit marker, renders as `None required.` Supply substantive content for at least one section. The script supplies the format and refuses a mixture of the marker and guidance.

For example, a rendering subsystem might use the following input:

```json
{"directory":"src/rendering/2d","title":"2D rendering","summary":"Owns the 2D rendering implementation and its local conventions.","standards":["Keep renderer inputs compatible with the shared interface."]}
```

The command previews the file creation and a link with the summary in the nearest existing or planned parent's Navigation section. It walks up through directories that inherit guidance. It replaces a Navigation marker when adding a child link, and supplies a missing Standards marker on a legacy parent being linked. Existing links and instructions are preserved. Review the preview and use `--apply` for authorized creation. A differing existing target is rejected, so revise an existing guide through a targeted edit and check the result.

When inserting a guide above existing subsystem guides, include navigation links to its newly nearest children and verify their new parent relationships. Confirm the nearest parent links before removing redundant links from higher ancestors.

## Verification

Use the same command with `--check` and a specification containing the `directory` to check the existing file. It validates the title, exact headings and order, one-line bullets, the inapplicable-section marker, direct local Markdown links, and the nearest parent's Navigation link. Agents Janitor uses the same outline and parent-link checks and also scans general path mentions across repository guidance.

Confirm the documented paths and commands against the live project. Read the guidance alongside its ancestors. Walk through a representative new file placement and the applicable rule and verification command. For new script behavior, check a normal case and a failure case in an isolated directory. Resolve contradictory guidance or unverified commands before claiming successful alignment.

## Output

Report the guide's path, scope, and any parent navigation updates. Summarize the created or revised content and checks run. Identify unresolved rules, missing resources, or commands that could not be verified.
