# Storage Auditor

Produce a read-only storage report for a directory, repository, or the Mac's startup storage. The scanner measures allocated space and highlights possible cleanup candidates with the evidence behind each one.

## Scope

Use the directory or repository the user specifies. Resolve “this repository” to the current Git root. If the scope is missing or ambiguous, ask whether to audit the current repository, a specific directory, or the Mac's startup storage. Use the available user interface. Wait for an answer before starting the scan.

## Run the audit

Requires Python 3.9 or later on a POSIX system. System-wide mode requires macOS. In a Git working tree, the scanner checks tracked content when Git is available. Replace the example paths with the resolved script path and the selected audit directory, then run the applicable command.

```sh
python3 "/path/to/system/scripts/storage_audit.py" --path "/path/to/audit"
python3 "/path/to/system/scripts/storage_audit.py" --system
```

Quote paths that contain spaces. `--system` scans accessible startup data, including user and application directories, and reports startup system and data volume capacity. It excludes external and network volumes. Exit `0` means the scan completed, `1` means the report is partial, and `2` means the requested scope is invalid or could not be initialized.

## Deliver the report

Present the full Markdown report. Include the selected scope, space measured, largest directories and files, likely regenerable items, review candidates, and scan limits. Keep the candidate evidence and suggested checks with each entry. Measured size is distinct from expected space savings, particularly for shared blocks, hard links, and snapshots. Keep the audit read-only even when the user asks which items could be deleted.
