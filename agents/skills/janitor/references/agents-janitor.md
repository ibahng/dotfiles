# Agents Janitor

## Purpose

Audit and repair existing repository guidance against [Agents Builder](../../builder/references/agents-builder.md). Keep repository guides consistent in structure, navigation, applicable standards, and links to their nearest parent. Reconcile drift between guidance and the files it governs using the source of truth selected by the user.

An audit or preview is read-only. Authorized format repairs may proceed from the shared standard. Use Agents Builder for new guidance.

## Inputs and prerequisites

Identify the target repository, directory or subtree, intent (audit, format repair, or alignment), and any chosen alignment direction. Read ancestor guidance, the target files, and relevant descendant instructions. Inspect the actual layout, entrypoints, build and test configuration, and referenced contracts. Read the linked Agents Builder procedure before evaluating the guidance. The audit requires Python 3.9 or later and the sibling Builder scripts.

## Procedure

### Inventory and run the mechanical checks

Run:

```sh
python3 "/path/to/janitor/scripts/agents_janitor.py" --root "/path/to/repository"
```

Use root-relative `--scope`, `--include`, and `--exclude` to bound the scan. The script discovers repository guides and reports their ancestor chains. It imports the same section and parent-link checks as Agents Builder, and reuses Skill Janitor's path scanner for links, commands, and path mentions. Review the findings, path review, and skipped paths.

Each repository guide must have one H1 followed by exactly these two H2 sections in order.

| Section | Check |
| --- | --- |
| Navigation | One complete bullet per source line describing components, destinations, or responsibilities; direct links to nearest child guides. |
| Standards | One complete bullet per source line describing local rules, constraints, exceptions, or checks. |

A section without applicable guidance contains exactly the plain-text marker `None required.` At least one section contains real guidance. The script reports missing, duplicated, misordered, unexpected, or empty headings, misplaced instructions, nonconforming bullets, marker misuse, and missing nearest-parent Navigation links. Repository root guidance follows this same format. The separately maintained global preferences file has its own purpose and is outside repository guide formatting.

### Review content and resolve drift

Compare Navigation against live paths, ownership, and entrypoints. Verify that each nearest child guide is linked from the appropriate Navigation section and that descriptions convey the correct responsibility. Review Standards against the applicable ancestor rules, files, interfaces, conventions, and verification commands. Record the instruction, evidence, inherited rule, and deliberate exception when relevant.

Check missing path candidates against the actual layout. Distinguish moved or obsolete resources from deliberate examples, relative paths with a different base, and runtime inputs or outputs. Correct verified moved references or rewrite obsolete instructions so they no longer require removed resources. Confirm that each replacement still serves the intended purpose.

### Repair structure and align with the chosen source

For a format repair, map existing instructions into the correct sections, preserve valid requirements, and use the shared Builder renderer to generate exact headings and bullet formatting. Fill gaps with verified guidance, or use the marker only where no guidance applies. A missing section alone does not imply that it should be empty. Keep an existing instruction's meaning and permissions intact.

For substantive alignment, use the direction already specified by the user. If the current implementation and guidance disagree and the desired source of truth is unclear, establish which to follow before changing the affected rule or behavior. Proceed with independent format fixes within the authorized scope. Align guidance to verified current behavior, or align implementation to the established guidance and run its checks. Resolve conflicts with inherited standards or deliberate exceptions before changing their meaning.

## Verification

Rerun the audit over the affected scope and account for every remaining finding, path candidate, and skipped resource. Verify the changed guides against the shared Builder check and their ancestor chains. Check that all documented links and affected commands resolve. Run applicable tests for changed implementation and review the diff for preserved instructions, permissions, and exceptions. The audit reports JSON and exits zero if its static checks found no defects, one for findings or an incomplete scan, and two for invalid input. Content quality and behavior require evidence beyond static checks.

## Output

Report the audited scope, alignment direction when applicable, structural or path findings, guidance-to-implementation discrepancies, and repairs by path. State which checks ran and any unresolved conflicts, intentional path exceptions, or unverified behavior. For an audit, provide actionable proposed changes.
