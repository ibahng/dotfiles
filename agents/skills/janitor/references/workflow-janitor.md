# Workflow Janitor

Audit an existing workflow's phase routing, handoffs, dependencies, and gates. In repair mode, correct mechanical drift while preserving execution and authorization rules.

## Inputs and scope

Identify the `wf-` workflow or collection, its phase references, and the domain skills it uses. Audit the package and runtime rules described by Workflow Builder. Default to read-only for an audit or review. Use static traces or isolated fixtures to inspect behavior without triggering live side effects.

## Procedure

1. **Inventory the workflow.** Check its lowercase `wf-<name>` folder and matching YAML `name` in `SKILL.md`. Verify that the router links directly to one `references/phase-<number>-<name>.md` file per phase, in execution order. Check that each phase starts with an H1 and omits YAML frontmatter.
2. **Verify handoffs and gates.** Resolve domain procedures and other dependencies in the target workspace. Check that each phase declares its inputs, outputs, verification, and review requirements. Trace a fresh start, an approved resume, an output awaiting review, an explicit phase with unmet prerequisites, and a completed run. Confirm that approvals apply to the correct run and output version, and that a failed or changed prerequisite blocks dependent work until revalidated.
3. **Repair established intent.** If requested, fix formatting or unambiguous moved links. Report missing procedures, incompatible artifacts, contradictory phase order, or missing approval rules as design issues. Use Workflow Builder when a repair would change sequencing, outputs, approvals, or permissions.

## Verification and result

Run `python3 "/path/to/janitor/scripts/workflow_audit.py" --root "/path/to/repository" --scope ".agents/skills"` to check workflow packages, ordered phase links, required sections, and domain dependencies. Select the actual skill directory. The command reuses Workflow Builder checks. Trace approval and resume behavior separately and evaluate whether declared inputs, outputs, and verification steps fit together.

Resolve updated links and rerun the affected traces or isolated checks. Report conformance, dependency health, gates, applied repairs, and unresolved issues. State which checks ran and which remain unverified in a live environment.

## Example

In `wf-prepare-report`, the draft exists and passes verification, but the author has not approved it. The router should present the draft and wait. A broken link to the established review procedure can be repaired in fix mode. A router that advances without approval needs a workflow design decision.
