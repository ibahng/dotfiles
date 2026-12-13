# Harmonize

Apply an established or newly specified convention to the current artifacts it governs. Use this for recurring changes such as standardizing headings, metadata, filenames, or document structure across eligible records.

## Inputs and scope

Identify the exact rule and its authority, the eligible artifacts, and the intended exceptions. Discover existing templates, generators, validators, or downstream consumers where relevant. Resolve conflicting rules or unspecified values before changing affected artifacts. Preserve historical records, intentional exceptions, and meaning outside the convention.

## Procedure

1. **Inventory the impact.** Search for eligible artifacts as well as the old pattern so the inventory includes missing or partly conforming structures. Distinguish conforming, convertible, exempt, and ambiguous cases.
2. **Preview the conversion.** Define the smallest change for each recognizable old form. Check a representative artifact, a partially conforming one, and an exception. Preserve content, meaningful values and types, and unrelated formatting. Flag conflicting fields or missing values the rule does not specify. For an audit or preview, report drift and proposed corrections and stop here.
3. **Apply a bounded change.** When the request establishes a new rule, update the authoritative source and applicable templates or generators before updating eligible artifacts. Regenerate derived outputs only where the task calls for it. Check affected links or consumers when changing names, anchors, or field keys. If work stops partway through, re-inventory the current state before resuming.

## Verification and result

Use `python3 "/path/to/janitor/scripts/reference_scan.py" --root "/path/to/repository" --term "Old pattern"` to discover existing forms. For an agreed exact convention, run `python3 "/path/to/janitor/scripts/convention_check.py" --root "/path/to/repository" --include "notes/*.md" --heading "## Next steps" --forbid "## Key Points"`. Repeat `--heading`, `--require`, or `--forbid` to add checks. Required headings are checked exactly once outside code fences. Required text and forbidden patterns apply to all text. `--regex` changes forbidden patterns to regular expressions. Review the eligible file set as well as textual matches so missing structures are detected.

Re-scan the eligible set and run applicable format or consumer checks. Confirm that future outputs follow the same rule where a template or generator was changed. Check that a second application would produce no further changes. Report the applied convention, changed sources and artifacts, and any exceptions or unresolved cases.

## Example

If a team standardizes weekly updates on `## Next steps`, update the template and eligible updates. Flag an update that already contains both the old and new headings for review if merging them would change meaning.
