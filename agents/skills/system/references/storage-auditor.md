# Storage Auditor

## Purpose

Produce a read-only storage report for a directory, repository, or the Mac's startup storage. Measure visible allocated space, rank the largest entries, and identify cleanup candidates with supporting evidence and limits. Use the scanner to generate the report instead of manually calculating or ranking files.

## Inputs and prerequisites

Use the directory or repository the user specifies. Interpret a request for the current repository as its Git root. Ask through the available interface only when the storage scope is consequentially ambiguous. The scanner requires Python 3.9 or later on POSIX; startup-wide mode requires macOS. Git is used when available to protect tracked content. Audit access is read-only.

## Procedure

Delegate the scoped read-only audit to a fresh subagent on the machine being measured. Pass the scope and request measured findings, coverage, and actionable candidates.

Run the [Storage Auditor script](../scripts/storage_auditor.py) with the applicable scope:

```sh
python3 "/path/to/system/scripts/storage_auditor.py" --path "/path/to/audit"
python3 "/path/to/system/scripts/storage_auditor.py" --repo
python3 "/path/to/system/scripts/storage_auditor.py" --system
```

Repository mode automatically resolves the Git working-tree root from the current directory or an optionally supplied directory. Startup mode scans accessible startup data, including user and application directories, and reports startup system and data volume capacity. It excludes external and network volumes. Quote paths containing spaces.

The script measures allocated blocks, deduplicates file hard links, skips symlink targets and other filesystems, and automatically ranks the scope's largest entries, directories, files, likely regenerable candidates, and candidates requiring review. It checks tracked content, excludes nested Git working trees from suggestions, includes candidate evidence, and downgrades likely regenerable suggestions when tracked status or hard-link recovery is uncertain.

Use default ranking limits and thresholds unless the user asks for more detail. The options for ranking limit, minimum large review candidate size in MiB, and archive age in days allow consistent customization. Default Markdown gives a short report. Use `--details` for full Markdown rankings and paths or `--format json` for measured counts, rankings, capacity, parameters, and coverage. Do not recreate the rankings or estimate savings by summing overlapping directories.

Investigate the largest plausible cleanup targets before presenting them. Check the owner, contents, active use, supported cleanup method, and what would be lost or rebuilt. Inspect specific files or groups inside broad caches. Confirm whether partial downloads are open or referenced by completed installations. Treat an unknown owner, incomplete inspection, or uncertain recovery as a reason to investigate further.

For document questions, measure the Documents folder and compare it with other home folders, app history, and project data. macOS storage categories span locations. Check Spotlight last-use dates when available, distinguish missing dates from old dates, and verify local allocation, cloud sync, Git tracking, and whether a file is the only copy. Age alone cannot establish that a file is disposable. Keep the audit read-only.

## Verification

Exit zero means the scan completed within its scope, one means the report is partial, and two means the scope could not be initialized or the arguments are invalid. Check the reported coverage, errors, unreadable locations, skipped filesystems, hard links, and Git protection before drawing conclusions. Allocated size differs from recoverable space, particularly when blocks are shared, snapshots exist, or hard links remain. Verify changed scanner behavior on an isolated fixture containing ordinary files, tracked content, caches, symlinks, and hard links. Do not run a startup-wide scan just to validate implementation.

## Output

Use the scanner’s default Markdown structure in the session. Keep the heading order and table columns fixed. Lead with available space and scope. Under Cleanup shortlist, replace preliminary checks with the results of your investigation. Use up to six non-overlapping entries. Start each Next step with **Clean**, **Decide**, or **Investigate**. Give the specific action and consequence for Clean, the retention choice for Decide, and the missing evidence for Investigate. Use Clean only for supported cleanup with verified evidence. Show measured sizes and distinguish them from space recovered.

Under Where space goes, explain the largest contributors and answer any document questions. Under Coverage and limits, report partial coverage and material uncertainties. Offer full paths and rankings on request. Use the full report when explicitly requested.
