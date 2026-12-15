# Agents Janitor

Find and reconcile drift between an existing `AGENTS.md` and the files it governs. Either the guidance or the current implementation can be the source of truth for a requested alignment.

## Inputs and scope

Identify the target directory or subtree and whether the user wants an audit or an alignment. Read the applicable ancestor `AGENTS.md` files, the target file, and any descendant instructions that affect the scope. Inspect the current files, build and test configuration, and referenced contracts to establish how the system works today. Use Agents Builder when the task is to create new guidance.

## Procedure

1. **Inventory drift.** Compare Navigation with the live paths and entrypoints. Compare Standards with the files, interfaces, conventions, and checks they govern. For each difference, record the applicable instruction, the evidence from the current system, and any inherited rule or deliberate exception. An audit or preview ends with these findings and leaves the scope untouched.
2. **Confirm the alignment direction.** Before an alignment, use the direction the user supplied. If none was supplied, briefly show the observed drift and ask through the session's available interface whether to update `AGENTS.md` to describe the current system or update the files to follow `AGENTS.md`. Wait for an answer before editing. Apply the chosen direction throughout the requested scope. Ask separately when a change would conflict with an inherited rule or an existing exception, and continue with independent changes that fit the chosen direction.
3. **Apply the chosen direction.** To align guidance to the current system, update only the affected `AGENTS.md` sections using verified paths, behavior, and commands. Keep the instructions that still apply. To align files to the guidance, change the smallest set of governed files, including affected references or checks where required, and keep the governing rule in place. Stop the affected change if a referenced contract or test contradicts the chosen direction and the conflict cannot be resolved within scope.

## Verification and result

Run `python3 "/path/to/janitor/scripts/agents_audit.py" --root "/path/to/repository"` for structure, local link targets, guidance chains, and the required link from each guide’s nearest parent guide. Add `--scope` for a subsystem. The script reports the full inherited guidance chain even though only the nearest parent supplies the required link. Compare the reported instructions with actual code and commands separately, and resolve the alignment direction before repairs.

The shared Builder check also flags missing or changed root Preferences against `assets/preferences.md`, and a Preferences section in a subsystem file. Report these findings for review. The shared preferences apply at the root across project purposes.

The root Standards section must contain the baseline bullets from Builder's `assets/root-standards.md`. Additional repository-specific standards are allowed. The audit reports missing baseline bullets for review.

Recheck the drift against the chosen source of truth. Resolve modified links, verify documented commands, and run applicable checks for changed implementation. Check inherited guidance and exceptions again after edits. Report the selected direction, changes made, checks run, and any remaining conflicts or verification gaps.

## Example

A subsystem's `AGENTS.md` still points to `tests/unit/`, while the current test configuration and verification command use `test/`. If the user chooses the current system, update the guidance and verify the command. If the user chooses the documented layout, update the affected files and configuration and run the tests. If the user asks only for an audit, report both the documented and observed paths.
