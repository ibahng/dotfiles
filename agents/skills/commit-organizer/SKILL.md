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

Run the read-only [inventory script](scripts/inspect_changes.py):

```sh
python3 "<skill-directory>/scripts/inspect_changes.py" --repo "<checkout>"
```

The JSON report identifies staged and unstaged status, conflicts, unfinished Git operations, branch and HEAD, relevant working-content fingerprints, existing staged paths, detected renames, and byte-identical move candidates. Per-path byte estimates conservatively use the larger of working-file size or staged blob size. The script flags files at the local review thresholds of 100 MiB and 2 GiB. Inspect submodule contents separately when in scope. Exact move candidates are evidence for grouping; edited or filtered moves may require additional review.

Group changes by purpose. Keep related behavior, tests, and documentation together and order prerequisites first. Supply meaningful commit messages. Assign every changed path to a group, exclusion, or review list. Include existing staged changes while preserving the index during planning. Pair confirmed moves together. For overlapping changes, propose a partial split only when the precise patches can be staged and reviewed cleanly.

### Generate and approve the commit plan

Run the read-only [commit planner](scripts/plan_commits.py) using the inventory fingerprint and proposed groups.

```sh
python3 "<skill-directory>/scripts/plan_commits.py" --repo "<checkout>" --spec -
```

Supply a JSON object with `fingerprint`, ordered `groups` (each with `message`, `paths`, optional `partial` paths and `keep_together` arrays), and `excluded` and `review` path lists. For a detected rename use its destination path; the planner includes the source automatically. For a confirmed move represented as independent additions and deletions, list both and include them in one keep-together unit. Mark every appearance of a path shared across groups as partial. The planner checks coverage, duplicates, conflicting dispositions, submodules, unfinished operations, and the checkout identity.

It computes group sizes and partitions whole-file units in order at the 1.8 GiB planning target. A group or indivisible unit must remain strictly below the 2 GiB local limit. A single unit above the target but below the limit is identified for headroom review. Files at least 100 MiB are flagged for explicit review, exclusion, or appropriate large-file handling. Only include reviewed and approved large paths in the optional `allow_large` list. Set `allow_detached` to true only when a detached checkout is intentional and approved. The byte calculation is a conservative planning estimate; actual packed-object sizes depend on Git and the remote.

Present the generated commit messages, exact paths or partial changes, size estimates, near-limit warnings, exclusions, and unresolved items to the user. **Wait for approval of the plan before changing Git state.** Store the validated plan and its inventory fingerprint outside the repository, or otherwise keep them available for the session. Resolve any flagged issues and obtain approval of material revisions.

### Apply the approved plan

Before any index changes, rerun inventory with the approved fingerprint using the `--expect-fingerprint` option. If material changes occurred, re-plan and obtain approval. Preserve a recoverable binary staged diff or equivalent index snapshot before rearranging existing staging. Leave working files intact.

For each group containing whole-file changes, the planner's `--stage-paths` option accepts the validated plan and one-based group number, checks branch, expected HEAD, approved remaining working fingerprints, and unexpected paths, and emits the exact NUL-delimited whole-file paths still needing staging; partial and already fully staged paths are excluded. It does not stage files. After any required index rearrangement, stage those paths using `git --literal-pathspecs add --pathspec-from-file=<path-list-file> --pathspec-file-nul` in the intended checkout; avoid broad staging commands. Check the helper's successful exit before passing a nonempty path list to Git; an empty list needs no additional whole-file staging. For partial changes, stage only the reviewed patches in addition to the planned whole-file paths. After the first group, supply the verified previous commit ID as the `--expected-head` option when verifying or emitting paths for the next group.

Before committing, run the planner's `--verify-staged` option against the validated plan and group number. It checks the exact staged path set, whole-file staging, remaining approved working content, and staged blob-size estimate. Review the staged diff, including the precise partial patches, against the approved group. Run applicable checks and allow normal Git hooks to run. Use an isolated view of staged contents if other working changes would affect verification.

Create the approved local commit with Git and the suggested message. Confirm its ID, parent, and actual contents; then review the remaining inventory before the next group. Stop dependent work if staging, checks, or committing fails. If the actual remaining state differs materially from the approved scope, present the revised plan and request approval.

## Verification

The inventory fingerprint checks Git-reported state and listed working-file content. Exit one with an expected fingerprint indicates a mismatch; exit two indicates an inspection error. The planner returns zero for a validated plan or staged-scope check, one for findings, and two for invalid input or stale preconditions. These mechanical checks support the required review of actual staged diffs and partial patches, commit hooks, and repository-specific tests.

Verify changed helper behavior in disposable repositories with mixed staged and unstaged changes, moves, size-based partitioning, conflicting assignments, and an interrupted or failing commit. Do not use the user's working checkout for mutation tests.

## Output

For a preview, report proposed ordered commits, exact change scopes, size estimates, exclusions, review items, and approval needed. After execution, report commit IDs and messages, performed checks, and remaining staged or unstaged work. If combined commit estimates reach 2 GiB, mention the existing preference to push in small batches when pushing is separately requested.
