# Workflow Builder

Create or revise a reusable sequence of domain skills. The workflow router decides what runs and when. Each phase describes its handoff, and the referenced domain skill supplies the procedure. Use the target workspace's existing skills and discovery conventions.

## Map the sequence

1. Identify the final deliverable and take a representative run as the starting point. List the phases in order, what each receives and produces, and which domain skill owns the work. For an existing workflow, preserve its outcomes, approvals, and recovery rules unless the user asks to change them.
2. Verify that each domain skill or specific procedure is available and that its inputs and outputs fit the handoff. Flag missing or incompatible dependencies before representing the workflow as ready to run.
3. Define what proves that each output is ready for review and what the next phase needs. Choose durable artifacts that can be checked across sessions. Scope inputs, outputs, and any saved review decisions to the same run.

## Write the workflow

- Name the folder `wf-<lowercase-hyphenated-name>` and give its `SKILL.md` the same `name` in YAML. Describe when to start or resume this workflow. Keep the router focused on the phase order, run state, and shared rules.
- Link directly from `SKILL.md` to one `references/phase-<number>-<name>.md` file per phase. Start each reference with an H1 for the phase and omit YAML frontmatter. List required inputs, the exact domain procedure to use, outputs, verification, and what the user reviews. Resolve cross-skill paths from the target workspace's actual layout. Keep implementation steps in the domain skill.
- Use one source line per prose paragraph or list item. Add execution helpers only when the target workflow needs them.

## Run the command

Run `python3 "/path/to/builder/scripts/workflow_builder.py" --root "/path/to/repository" --spec workflow.json`. Provide the workflow `name`, `title`, `description`, and ordered `phases`. Each phase takes a `name`, `title`, repository-relative Markdown `procedure`, lists of `inputs`, `outputs`, and `verification` items, and a one-line `review` rule. Set `skills_dir` when the skill root differs from `.agents/skills`.

```json
{"name":"review-brief","title":"Review a brief","description":"Start or resume an evidence brief review.","phases":[{"name":"review","title":"Review evidence","procedure":".agents/skills/review-evidence/SKILL.md","inputs":["An evidence brief and its cited sources."],"outputs":["A review with unsupported claims and gaps."],"verification":["Each finding identifies a claim and the supporting evidence checked."],"review":"Present the review and wait for explicit approval."}]}
```

The command checks the procedure paths and previews the router, phase files, and links. Use `--apply` when creation is authorized. For a revision, edit the affected files and use `--check` with `name` and any custom `skills_dir` to verify phase order, reference structure, and procedure links. Walk through the workflow's behavior separately.

## Route, review, and resume

1. For a start or resume request, select the earliest incomplete phase. If the user names a phase, check its inputs and all required prior approvals before selecting it. If a prerequisite is missing, report it and stop. Load only the selected phase reference and its necessary domain procedure.
2. Check the actual output against the phase's verification criteria. If a valid output already exists but awaits review, present it and stop. A file's existence is evidence of output, not approval. When an approval must survive across sessions, use an existing durable record or store the explicit decision against the phase and a verifiable output version. Request review again if that version changes or the approval cannot be verified.
3. Run one phase by default. After verification, show the output and pause at its required review gate. A request to continue through several phases can change the pace, with required reviews still governing progression. Report completion once the final output has passed verification and any required final review.
4. If a phase fails, stop its dependents. Retain usable artifacts, report the last verified checkpoint, and say what is needed to resume. Recheck downstream outputs when a prerequisite changes and rerun those that depended on the superseded input.

## Worked example

In this example, an evidence-gathering skill produces an evidence brief, a writing skill turns the approved brief into a draft, and a review skill checks the approved draft and produces the final report. Each output is presented for review, including final sign-off. The domain skills shown are example dependencies that must resolve in the target workspace.

```text
<skills-root>/
├── evidence-gathering/SKILL.md
├── report-writing/SKILL.md
├── report-review/SKILL.md
└── wf-prepare-report/
    ├── SKILL.md
    └── references/
        ├── phase-1-gather.md
        ├── phase-2-draft.md
        └── phase-3-review.md
```

The router lists the phases in that order and uses `evidence-brief.md`, `draft.md`, and `final-report.md` in the selected run directory as output checkpoints. Here is a complete example of the first phase reference.

```markdown
# Phase 1 — Gather evidence

- **Input** — `request.md` in the selected run directory. It defines the report question and scope.
- **Domain procedure** — Read `evidence-gathering/SKILL.md` from the skills root and use it to gather evidence for the request.
- **Output** — Write `evidence-brief.md` in the same run directory. Include the findings, supporting sources, and unresolved gaps.
- **Verification** — Confirm that the brief addresses the report question, attributes each material claim to a source, and identifies gaps that affect the draft.
- **Review gate** — Present the brief and the verification results. Wait for explicit approval of this version before the drafting phase.
```

## Verify the package

Run `skills-ref validate` on the generated workflow when available. Resolve every phase link and domain reference. Walk through a fresh start, resume after approval, output awaiting review, explicit phase with missing prerequisites, and a completed run. Confirm that the router loads the appropriate phase only, stops at an unmet gate, and invalidates a checkpoint when its inputs or approved output change. Report which checks were static and which were run in the target client.
