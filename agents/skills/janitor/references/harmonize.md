# Harmonize

## Purpose

Apply an established or newly specified convention to eligible current artifacts. Use this for recurring changes such as standardizing headings, metadata, filenames, fields, and document structure. Keep the authoritative rule and future generators aligned with the existing content.

## Inputs and prerequisites

Identify the exact rule and its authority, eligible artifacts, scope, intended exceptions, and any templates, generators, validators, and downstream consumers. Resolve conflicting or unspecified values. Preserve historical material, intentional exceptions, and meaning outside the convention. Local checks and guarded text edits require Python 3.9 or later and the sibling Builder scripts.

## Procedure

### Inventory and define the conversion

Search the eligible artifact set, including items without the old form, so missing or partly conforming structures are visible. Use [Reference Scan](../scripts/reference_scan.py) for known old patterns and the [Convention Check script](../scripts/convention_check.py) for exact rules. For example:

```sh
python3 "/path/to/janitor/scripts/convention_check.py" --root "/path/to/repository" --include "notes/*.md" --heading "## Next steps" --forbid "## Key Points"
```

Repeat heading, required-text, and forbidden-pattern options as needed. The script checks heading occurrence counts outside fenced code. Use ordered, exact, and nonempty heading options to enforce section ordering, the complete outline, or content presence. Required and forbidden text checks include all text; regex is available for explicit forbidden patterns. The script reports eligible, conforming, nonconforming, and unreadable files.

For an exact heading rename, provide `--rename-heading` followed by the complete old and new heading. The script automatically classifies eligible documents as conforming, mechanically convertible, or ambiguous. It produces a fingerprinted edit plan for files with exactly one old heading and no new heading. Conflicting, duplicated, and missing headings need review. It leaves fenced examples untouched.

### Preview and apply

For an audit or preview, report the findings and proposed conversions. Check representative conforming, partially conforming, and exempt artifacts and confirm that transformations preserve meaning and unrelated formatting.

For an authorized change, update the authoritative rule and relevant templates or generators. Reuse the appropriate formatter, generator, or structured migration command when it already performs the exact conversion. For a heading conversion, save the Convention Check JSON report as a plan outside the target artifacts. Review the selected edit plan and use the [guarded text edit helper](../scripts/text_edits.py) with the repository root and the plan file as its specification. It accepts the generated edit plan directly. The default previews the diffs and checks all fingerprints and expected counts; use `--apply` after the conversion is authorized. If an artifact changed since planning, re-inventory it. For other confirmed literal transformations, use the same helper with explicit file paths, fingerprints, old and new strings and expected counts, or implement a reusable parser-based conversion where structure warrants one.

Update affected paths, anchors, or consumers when names or fields change. Regenerate derived artifacts only where requested. Resolve ambiguous cases by examining their content and the applicable rule; do not invent unspecified values. If work stops partway through, re-inventory the current state before resuming.

## Verification

Re-run Convention Check against the full eligible set and run any relevant format or consumer checks. For a heading conversion, the second scan should yield no convertible files among the completed artifacts; review any ambiguous or exempt records. Confirm that future outputs follow the same rule after changing a generator or template. Verify changed scripts with isolated normal, conflict, and failure cases.

## Output

Report the convention, authority, scope, eligible and conforming counts, changed sources and artifacts, automated conversions, and remaining exceptions or unresolved cases. For an audit, include concrete proposed repairs and evidence.
