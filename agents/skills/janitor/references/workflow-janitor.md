# Workflow Janitor

## Purpose

Audit and repair existing workflows against [Workflow Builder](../../builder/references/workflow-builder.md). Verify the specialized router, phase structure, external domain dependencies, handoffs, review gates, and recovery behavior. Audit and preview mode are read-only. Repair formatting and established references when requested, preserving sequencing, authorization, and execution intent.

## Inputs and prerequisites

Identify the workflow package or collection, canonical skill root, current phase references, external domain skills, and whether the request is an audit or a repair. Read the linked Workflow Builder procedure. Establish the intended final outcome, representative run, verified dependencies, and approval rules from current guidance and prior user decisions. The audit command requires Python 3.9 or later and the sibling Builder scripts. Use isolated fixtures or static traces when testing could trigger live side effects.

## Procedure

### Run the shared structural audit

Run:

```sh
python3 "/path/to/janitor/scripts/workflow_janitor.py" --root "/path/to/repository" --scope ".agents/skills"
```

Select the actual skill root or the target workflow directory. Root-relative include and exclude globs select the discovery scope. Once a workflow is selected, the shared validator checks its complete router and phase set, including unlinked phase files. The path scanner also checks filesystem mentions in discovered workflow Markdown. Review skipped files, the package inventory, and any uncertain path candidates.

Workflow Janitor uses the same structural checks as Workflow Builder, including:

- Workflow prefix, package name, entrypoint metadata, and one title.
- Router sections Phases and Choose a phase, in order, with the standard shared routing rules.
- A numbered direct link for each phase, matching the file number and phase title, with unique phase names.
- Missing, unlinked, or incorrectly named phase files.
- Phase title, no frontmatter, and the exact Inputs, Domain procedure, Outputs, Verification, and Review gate sections in order.
- Nonempty output and verification bullets, valid input bullets or the explicit inapplicable marker, and a single-line review rule or explicit marker.
- One canonical relative domain-procedure link to a valid entrypoint or directly routed reference owned by an external non-workflow skill.
- Commands named in the workflow instructions at the top of `scripts/`, with import-only helpers in `scripts/supp/`.

The report locates individual findings by source path. A missing dependency is a concrete defect. Dynamic paths and missing examples, generated outputs, or runtime inputs may require judgment. Confirm their purpose before modifying instructions.

### Review handoffs and runtime behavior

Compare each phase's inputs and outputs with its assigned procedure, current repository layout, and successor's needs. Check that the required inputs exist or have a documented acquisition path, outputs are verifiable, and the review rule specifies the correct approval requirement. Ensure the workflow delegates implementation work to its domain skills. Inspect relevant supporting helpers for current behavior and verify any documented commands.

Trace start, resume after approval, an existing verified output awaiting review, an explicit phase request with unmet prerequisites, an inapplicable review, a failed phase, an altered approved artifact, and completion. Confirm that approvals are tied to the correct run and verified output version, and that changed or failed prerequisites block dependent work until revalidated. The shared static rules establish the intended routing instructions; only runtime evidence can establish actual behavior.

### Repair established intent

For an audit, report proposed fixes. For an authorized repair, use the Builder-generated headings, labels, relative links, and shared rules. Move existing phase-specific information into the correct sections. Add missing inputs, outputs, checks, or review rules from verified evidence. Use the explicit inapplicable marker only when the section genuinely does not require an input or review. Do not treat a missing review rule as permission to bypass an approval.

Update moved domain links to the verified replacement. If a dependency is obsolete, establish the current external procedure that fulfills the phase or report the missing capability. Resolve or remove unlinked phases only after accounting for their role, prerequisites, and dependent outputs. Preserve established approvals and run state. If a custom routing rule differs from the shared text, identify its meaning and preserve any required behavior when aligning it. Use Workflow Builder when the repair changes sequencing, deliverables, authorization, or review policy.

## Verification

Rerun Workflow Janitor and the Builder check on the affected workflow. Review every remaining finding, uncertain path, and skipped resource. Check the external dependencies and applicable script behavior with isolated inputs. Repeat the affected runtime traces after edits, verifying handoffs, gates, and recovery. Review the diff for preserved approvals, permissions, and phase outcomes. The audit is read-only and reports JSON. Exit zero indicates no static findings, one indicates findings or an incomplete scan, and two indicates invalid input.

## Output

Report the package scope, phase and dependency inventory, structural findings, handoff or review issues, and proposed or applied repairs by path. State which static checks and runtime traces actually ran, along with unresolved conflicts, intentionally deferred paths, and unverified behavior.
