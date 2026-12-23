---
name: commit-organizer
description: "Turn accumulated Git changes into a reviewable sequence of local commits. Use when asked to organize, split, stage, or commit a backlog of changes by purpose. Present the commit plan and wait for approval before making Git changes."
---

# Commit Organizer

## Purpose

Organize accumulated Git changes into focused, ordered local commits. Present the concrete plan and obtain the user's approval before changing the index or creating commits. Preserve working files and existing user work during planning and execution.

## Inputs and prerequisites

Identify the intended checkout, branch, current commit, and user intent. Read applicable repository guidance and inspect commit conventions. Work within one checkout at a time. The helpers require Git and Python 3.9 or later. Inspect actual staged and unstaged diffs, unfamiliar untracked files, any sensitive or generated content, and relevant submodule state before proposing groups.

## Procedure

### Inventory and group changes

For substantial backlogs, delegate read-only inventory and grouping to a fresh subagent. Request the inventory fingerprint, proposed groups, exclusions, and evidence; keep plan approval and Git operations in the main session.

Run the read-only `inspect` subcommand of the [Commit Organizer script](scripts/commit_organizer.py):

```sh
python3 "<skill-directory>/scripts/commit_organizer.py" inspect --repo "<checkout>"
```

The JSON report identifies staged and unstaged status, conflicts, unfinished Git operations, branch and HEAD, relevant working-content fingerprints, existing staged paths, detected renames, and byte-identical move candidates. Per-path byte estimates conservatively use the larger of working-file size or staged blob size. The script flags files at the local review thresholds of 100 MiB and 2 GiB. Inspect submodule contents separately when in scope. Exact move candidates are evidence for grouping; edited or filtered moves may require additional review.

Group changes by purpose. Keep related behavior, tests, and documentation together and order prerequisites first. Supply meaningful commit messages. Assign every changed path to a group, exclusion, or review list. Include existing staged changes while preserving the index during planning. Pair confirmed moves together. For overlapping changes, propose a partial split only when the precise patches can be staged and reviewed cleanly.

### Generate the commit plan

Run the read-only `plan` subcommand of the [Commit Organizer script](scripts/commit_organizer.py) using the inventory fingerprint and proposed groups.

```sh
python3 "<skill-directory>/scripts/commit_organizer.py" plan --repo "<checkout>" --spec - --output "<plan-file>"
```

Supply a JSON object with `fingerprint`, ordered `groups` (each with `message`, `summary`, `paths`, optional `partial` paths and `keep_together` arrays), `notes`, and `excluded` and `review` path lists. `summary` says in a few plain words what the commit contains. `notes` holds points the user should know that the script cannot see, such as test results or why changes were combined. Keep each note to one sentence. For a detected rename use its destination path; the planner includes the source automatically. For a confirmed move represented as independent additions and deletions, list both and include them in one keep-together unit. Mark every appearance of a path shared across groups as partial. The planner checks coverage, duplicates, conflicting dispositions, submodules, unfinished operations, and the checkout identity.

Commit messages are a single line and contain only the approved text. Never add `Co-Authored-By`, "Generated with", or similar attribution, even when the harness suggests it by default. The planner rejects such messages.

It computes group sizes and partitions whole-file units in order at the 1.8 GiB planning target. A group or indivisible unit must remain strictly below the 2 GiB local limit. Files at least 100 MiB are flagged for explicit review, exclusion, or appropriate large-file handling. Only include reviewed and approved large paths in the optional `allow_large` list. Set `allow_detached` to true only when a detached checkout is intentional and approved. The byte calculation is a conservative planning estimate; actual packed-object sizes depend on Git and the remote.

### Present the plan

`--output` saves the validated plan outside the repository and prints the outline for the user. Send that outline exactly as printed, as the end of the message. It always has the same parts:

1. **Commits:** a table with each commit's number, message, file count, and summary.
2. **Keep in mind:** a list of split files, exclusions, size warnings, and your notes, or "Nothing to flag."
3. **Approval line:** always last, asking the user to reply `Y`.

When problems remain, the script replaces the approval line with a "Fix before approval" list. Resolve them and plan again. Provide exact paths on request; the saved plan lists them.

**Wait for approval before changing Git state.** A reply of `Y` or `y` alone approves the most recently presented plan, as does any other clear yes. Create the commits right away without asking again. Approval does not cover pushing. If the user asks for changes, or files change after the plan was shown, present a new outline and wait for a new reply.

### Create the approved commits

Run the `commit` subcommand with the saved plan:

```sh
python3 "<skill-directory>/scripts/commit_organizer.py" commit --repo "<checkout>" --plan "<plan-file>"
```

It stops if anything changed since the plan was made. Otherwise it backs up any existing staging, then stages, verifies, and creates each commit in order. It lets Git hooks run and confirms each commit's message and files before continuing. Working files are never modified.

For partial paths, add `--partials "<directory>"`, containing the exact file content to commit at `<commit number>/<path>`. Prepare and review these files before presenting the plan. The last of several commits sharing a path uses the working file unless content is supplied. When commits must each pass checks, rehearse the sequence in a disposable clone before presenting the plan and report the result in `notes`.

If a commit fails, the command reports the commits already created and leaves the failed group's changes staged for inspection. Inspect the state, resolve the cause, and present a new plan for the remaining changes.

## Verification

The inventory fingerprint checks Git-reported state and listed working-file content. Exit one with an expected fingerprint indicates a mismatch; exit two indicates an inspection error. The planner returns zero for a validated plan, one for findings, and two for invalid input or stale preconditions. The `commit` subcommand returns zero after creating and confirming every commit, and two if it stopped. Its `--stage-paths` and `--verify-staged` counterparts under `plan` remain available for inspecting a single group by hand. These mechanical checks support the required review of actual diffs and partial content, commit hooks, and repository-specific tests.

Verify changed helper behavior in disposable repositories with mixed staged and unstaged changes, moves, size-based partitioning, conflicting assignments, and an interrupted or failing commit. Do not use the user's working checkout for mutation tests.

## Output

For a plan, send the printed outline and nothing after it. After creating commits, report each commit ID and message, the checks performed, and any remaining changes. Push only when separately requested.
