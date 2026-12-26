---
name: cascade
description: Propagate a rename or move to every live reference that identifies the same thing, including names, identifiers, paths, and links. Use when one specific entity changed or is about to change. To apply a shared rule across many files, use harmonize.
---

# Cascade

## Purpose

Propagate an established rename to live references that identify the same entity. Cover documents, identifiers, paths, structured records, and connected systems within the requested scope. Preserve deliberate aliases, historical records, and unrelated uses unless the user explicitly includes them.

## Inputs and prerequisites

Identify the old and new names or paths, the canonical target, authorized scope, and relevant aliases, display labels, generated files, or external systems. Resolve consequential uncertainty about identity or destination before updating affected references. Inspect applicable guidance and existing changes. Local scanning and guarded text edits require Python 3.9 or later and the sibling Janitor and Builder skills, which hold the shared scanning and editing code.

## Procedure

Audits and previews are read-only. Quote globs to avoid shell expansion. Commands print JSON with exit zero for no findings, one for findings or incomplete coverage, and two for invalid input. `scan` matches are candidates needing classification. `edit` previews by default and writes only with `--apply`.

### Inventory the impact mechanically

Run the `scan` subcommand of the [Cascade script](scripts/cascade.py) with the resolved repository root and exact terms, before editing and again after the repair:

```sh
python3 "/path/to/cascade/scripts/cascade.py" scan --root "/path/to/repository" --term "Old name"
```

Repeat the term option for known variants. Use case-insensitive matching or an explicit regex only when appropriate. Bound the scope with root-relative include and exclude options. The scanner enumerates matching path names, text lines and context, file fingerprints, skipped paths, and scan coverage. For a filesystem move, also supply `--old-path` and `--new-path` as repository-relative paths. It reports source and destination status, case-insensitive sibling collisions, and relative Markdown links affected by movement of their source or target, including suggested link destinations. Check incomplete or ambiguous findings and preserve any necessary link fragments or titles. For connected systems, use their structured search and relevant authorized interface.

### Classify and plan the repair

Identify which occurrences refer to the canonical entity, which are generated or historical, which are unrelated, and which remain ambiguous. Trace generated references to their source. Confirm whether the move has already occurred and check collision findings before renaming. In a preview, report the concrete changes and unresolved references.

Use the existing filesystem rename command for an explicitly authorized local move. For a case-only rename on a case-insensitive filesystem, use a verified unique intermediate name if needed. Keep shared edits under one owner and avoid overwriting existing destinations.

For confirmed exact local text changes, use the Cascade script's guarded `edit` subcommand. Supply a JSON plan with a files list; each entry carries its repository-relative path, the SHA-256 fingerprint reported by `scan`, and one or more exact edits with old, new, and positive expected count. Use the literal edit kind for exact replacements and select sufficiently specific context when a file contains both relevant and unrelated occurrences. For example:

```json
{"files":[{"path":"<confirmed-file>","sha256":"<scan-fingerprint>","edits":[{"kind":"literal","old":"Project Atlas","new":"Atlas Initiative","count":1}]}]}
```

Run the `edit` subcommand with `--root` set to the resolved root and `--spec` pointing to the reviewed plan or standard input. The default is a diff preview. An authorized `--apply` verifies all file fingerprints and expected counts before making changes. It refuses stale or conflicting input. This performs exact local transformations without requiring the model to rewrite each file. Use structured update commands for records and external interfaces where suitable. If a move changes a selected file's path, inventory its new location before applying the plan. On partial failure, inspect the actual state and regenerate the remaining plan.

## Verification

Rerun `scan` for all old variants and account for remaining matches and skipped paths. Confirm that the new identity and destination resolve, affected links and structured fields are valid, and moved items' own relative references still work. Verify updated external records through their authorized interfaces. Check normal and conflict cases for modified helpers in isolated fixtures.

## Output

Report the old and new identities, selected scope, concrete changes and automated checks, remaining intentional mentions, unresolved references, and inaccessible systems. For an audit or preview, present the proposed moves and edits with their classifications and evidence.
