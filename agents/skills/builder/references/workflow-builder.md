# Workflow Builder

## Purpose

Create or revise a reusable workflow that coordinates existing domain skills. The workflow router selects phases and manages progress, required reviews, and recovery. Each phase declares its handoff and delegates execution to a specific external skill or reference procedure. Domain skills own the implementation steps.

## Inputs and prerequisites

Identify the target repository, skill discovery root, final deliverable, ordered phases, run scope, and existing domain skills. Start from a representative run. Establish each phase's required inputs, outputs, verification criteria, and review rule. Verify that the domain procedures exist and their inputs and outputs fit the handoff. Preserve established sequencing, permissions, approvals, outputs, and recovery rules when revising a workflow. Resolve consequential missing design decisions before representing the workflow as ready.

The command requires Python 3.9 or later and the sibling Builder scripts. Paths to domain procedures are repository-relative. Each dependency must be a valid skill entrypoint or a directly routed reference procedure in a non-workflow skill elsewhere in the repository. Supporting scripts or assets may be added when needed for workflow coordination.

## Procedure

### Design the sequence

List phases in execution order and assign each to one existing domain procedure. Choose durable outputs, checkpoints, and review evidence that can be tied to the same run and verified across sessions. Identify what each phase receives from the preceding phase and what its successor needs. Define required review decisions and what happens when a prerequisite or approved output changes. A phase with no required approval explicitly declares `None required.` for its review gate.

### Use the specialized workflow layout

The script generates the folder name, entrypoint metadata, ordered phase links, phase numbering and titles, headings, relative domain-procedure links, and shared routing rules. Supply the workflow-specific content through the structured specification. A workflow uses its own router and phase outline because it coordinates work performed by external skills.

```text
<skills-root>/
└── wf-<workflow-name>/
    ├── SKILL.md
    └── references/
        ├── phase-1-<phase-name>.md
        └── phase-2-<phase-name>.md
```

The router has one H1 and these exact H2 sections, in order.

| Section | Responsibility |
| --- | --- |
| Phases | A numbered direct link per phase in execution order, with labels matching the phase titles. |
| Choose a phase | Shared instructions for start, resume, explicit phase requests, verification, review gates, completion, and failure recovery, supplied by the script. |

Every phase file has an H1 containing its phase number and title, no YAML frontmatter, and these exact H2 sections in order.

| Section | Responsibility |
| --- | --- |
| Inputs | One bullet per needed input, or the plain-text marker `None required.` |
| Domain procedure | Exactly one generated instruction linking to an established external skill entrypoint or directly routed reference. |
| Outputs | At least one concrete output, one bullet per item. |
| Verification | At least one concrete check, one bullet per item. |
| Review gate | One line with the required review rule, or `None required.` if no review is required. |

Use single-line items and meaningful names. Phase names are unique within the workflow. Every Markdown phase reference is linked exactly once. Put coordination commands named in the phase instructions in `scripts/`, their import-only helpers in `scripts/supp/`, and data in `assets/` rather than placing unrelated procedures among the phase files. Create `scripts/supp/` only when a helper needs it. Phases delegate to domain skills, so workflow scripts do not need to match phase names.

### Generate the package

Run:

```sh
python3 "/path/to/builder/scripts/workflow_builder.py" --root "/path/to/repository" --spec workflow.json
```

Provide `name`, `title`, `description`, and ordered `phases`. The script adds the workflow prefix if needed. Each phase takes its own `name`, `title`, repository-relative `procedure`, lists of `inputs`, `outputs`, and `verification` items, and a single-line `review` rule. An empty or omitted input list renders the marker. Outputs and verification always require substantive items. Set `skills_dir` when the target skill root differs from the default. Use the optional `resources` list to create scripts or assets directories when the workflow needs coordination helpers or supporting data.

For example, a report review might start with this specification, provided the example domain skill is present in the target repository.

```json
{
  "name": "review-brief",
  "title": "Review a brief",
  "description": "Start or resume an evidence brief review.",
  "phases": [
    {
      "name": "review",
      "title": "Review evidence",
      "procedure": ".agents/skills/review-evidence/SKILL.md",
      "inputs": ["An evidence brief and its cited sources."],
      "outputs": ["A review with unsupported claims and gaps."],
      "verification": ["Each finding identifies a claim and the supporting evidence checked."],
      "review": "Present the review and wait for explicit approval."
    }
  ]
}
```

The command validates the specification and external dependencies and previews the generated files. Use `--apply` for authorized creation. Existing differing files are protected. For a revision, edit the affected files using the same layout and check them afterward.

### Apply shared execution rules

The generated router selects the earliest incomplete phase, checks named-phase prerequisites and prior approvals, and loads only the selected phase and its assigned procedure. It verifies outputs for the current run. If a valid output awaits required review, the router presents it without repeating the phase. It runs one phase by default and can honor a request to continue through several phases while respecting all required review gates.

When approval must survive across sessions, record the explicit decision against the phase, run, and verified output version. Request review again when that output changes or approval cannot be verified. On failure, pause dependent phases, retain usable artifacts, report the last verified checkpoint and what is needed to resume, and revalidate dependent work when inputs change. Report completion after final verification and required review.

The script owns the standard rule text. The chosen phase inputs, outputs, review policies, and real runtime decisions require workflow-specific reasoning and evidence.

## Verification

Run the same command with `--check` and the identifying fields `name` and any custom `skills_dir`. Workflow Janitor imports the identical validation logic and reports all findings by source path. The checks cover the workflow directory and entrypoint, the router's exact sections and shared rules, direct ordered phase links, unique phase names, missing and unlinked files, phase titles and sections, nonempty bullets and markers, domain-procedure links and valid external skill ownership, single-line review gates, and script and helper placement. The script checks the presence and format of a review rule; its suitability and enforcement require behavioral review.

Use the full Agent Skills validator when available. Walk through a fresh start, resume after approval, an output awaiting review, an explicit phase with missing prerequisites, a phase without a required review, a failed phase, a changed approved output, and a completed run. Confirm that inputs, outputs, and review decisions belong to the same run and that dependent work remains blocked until its requirements are met. Use isolated inputs or target-client traces where appropriate and state which checks actually ran.

## Output

Report the workflow package path, ordered phases, external dependencies, deliverables, review requirements, and unresolved handoff or runtime issues. State which static checks and behavioral checks passed, and which could not be performed.
