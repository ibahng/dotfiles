# Cascade

Propagate a rename to current references that point to the same entity. Use this when a document, project, identifier, path, or other named target changes and its consumers must follow.

## Inputs and scope

Identify the old and new names or paths, the canonical target, and the scope of the change. Check whether aliases, display labels, and external systems are included. If the canonical target or destination is ambiguous, resolve it before changing the affected items. Preserve records that document past state, deliberate aliases, and unrelated uses of the same words unless the user includes them.

## Procedure

1. **Inventory the impact.** Find the canonical target and search the requested scope for confirmed references in paths, links, structured fields, text, configuration, or integrations. Use structured lookup where available. Check for naming collisions, including case-insensitive collisions, and identify references whose relative paths will change when the target moves.
2. **Classify matches.** Use context or resolved targets to distinguish references to this entity from unrelated matches. Trace generated references to their source. Mark unresolved matches and inaccessible systems. For a preview, report the intended moves and updates and stop here.
3. **Apply a bounded change.** Rename the target if the rename is still pending, then update confirmed references. Use a temporary unique name if the platform requires an intermediate step for a case-only rename. Avoid overwriting an existing destination. Use the relevant interface for authorized external changes and read back the resulting state. If an operation fails, stop dependent edits and inspect what landed before retrying.

## Verification and result

Run `python3 "/path/to/janitor/scripts/reference_scan.py" --root "/path/to/repository" --term "Old name"` before editing and again afterward. Repeat `--term` for authorized variants. Use `--ignore-case` when appropriate or `--regex` for an explicit pattern. The report includes matching names, line numbers, and nearby text. Classify matches by meaning and account for skipped paths before claiming coverage. Connected systems still need their own authorized interfaces.

Confirm that the new identity resolves, affected links and structured fields are valid, and moved items still resolve their own relative references. Recheck the old name and account for remaining matches. Report the rename, updated locations or systems, and any unresolved or inaccessible references.

## Example

If a team renames `Project Atlas` to `Atlas Initiative`, update live links and project fields that refer to that project. Preserve a reference to an unrelated atlas and the original wording of a historical transcript.
