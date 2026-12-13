---
name: commit-organizer
description: "Turn accumulated Git changes into a reviewable sequence of local commits. Use when asked to organize, split, stage, or commit a backlog of changes by purpose. Present the commit plan and wait for approval before making Git changes."
---

# Commit Organizer

## Review and propose

1. Identify the intended checkout, branch, and current commit. Read applicable AGENTS.md files for affected paths and inspect the repository's commit conventions. Work within one checkout at a time.
2. Run the inventory command below, then inspect the staged and unstaged diffs and relevant untracked files. Include existing staged changes in the proposed grouping while preserving the current staging during review. Inspect new files individually. For reorganizations, pair old and new paths by content and report moves together. Check the active branch and flag unfinished Git operations or unresolved conflicts.
3. Group changes by purpose. Keep behavior, tests, and closely related documentation together. Order commits so prerequisites come first. Include a suggested message and the files or specific parts of files for each group. Account for all changes by assigning them to a group, listing them for exclusion, or flagging them for review. Treat credentials, local state, generated files, and binaries according to repository guidance and inspect unfamiliar paths before proposing them.
4. Present the proposed commits and wait for the user's go-ahead on that plan. Keep the preview read-only even when the initial request asks to make commits. For overlapping changes in one file, propose a split only if it can be staged and verified cleanly. Surface inseparable changes for review.

## Apply an approved plan

1. Run the inventory command again and compare its fingerprint with the preview. Recheck the branch, current commit, staged changes, and planned content before applying each group. If they changed materially, show the revised plan and get approval. Resolve unfinished Git operations or conflicts with the user before proceeding.
2. Stage only the changes approved for the next commit. If the existing staging needs rearranging, preserve a recoverable copy of its staged diff, including binary changes, before making adjustments. Avoid broad staging commands. Use explicit paths for whole-file changes and stage reviewed patches for partial changes. Leave working files intact.
3. Inspect the staged diff before each commit and confirm it includes precisely the approved group. Run applicable checks and let normal Git hooks run. If a check requires an isolated view of the commit because other changes are present, verify against the staged contents. Stop if staging, checks, or committing fails. Report completed commits and remaining staged and unstaged work so the user can resume safely.
4. Confirm the resulting commit and review the remaining changes before moving on. Report the commit IDs and messages, checks performed, and anything left over. Pushing is a separate task and requires its own request.

## Inventory command

Run `python3 <skill-directory>/scripts/inspect_changes.py --repo <checkout>` with Git and Python 3.9 or later. Quote both paths if they contain spaces. The compact JSON inventory lists staged and unstaged status codes (a dot means unchanged), untracked paths, detected renames, mixed changes, conflicts, and unfinished Git operations. Unstaged or heavily edited moves may still appear as separate additions and deletions. Exit 2 reports a Git or filesystem error.

The fingerprint compares Git's reported changes and the content of listed working files, including untracked files. Capture it with the proposed plan and rerun the inventory before staging. Review submodule contents separately when in scope and inspect the actual diffs before each commit.

Use Git's built-in commands for staging and committing. Keep this procedure independent of agent-specific tools. To test it, use a disposable repository with staged and unstaged changes in one file, a move, and a commit hook that fails midway through the plan.
