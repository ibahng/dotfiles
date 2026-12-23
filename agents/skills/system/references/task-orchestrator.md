# Task Orchestrator

## Purpose

Coordinate multi-part work by mapping dependencies, selecting appropriate execution or delegation, tracking verified results, and integrating the deliverables. Handle small or tightly coupled tasks directly. Use independent workers when useful, available, and authorized in the current session.

## Inputs and prerequisites

Identify the user's objective, deliverables, workspace, applicable permissions, and acceptance checks. Inspect the session's actual delegation, isolation, model, reasoning-effort, and progress controls. Establish an appropriate verification baseline and recovery point for dependent side-effecting work.

## Procedure

### Define the task graph

Give each subtask an objective, inputs, dependencies, deliverable, acceptance check, and intended write scope. Run independent work in parallel when useful. Keep dependent operations ordered and give shared files or resources one writer. The main agent owns integration.

For a substantial task with explicit dependencies or overlapping writes, use the read-only [Task Orchestrator script](../scripts/task_orchestrator.py) to validate the declared graph mechanically before dispatching. It requires Python 3.9 or later and accepts a JSON specification on standard input or from a file. Provide a tasks list with unique identifiers, dependency lists, optional write scopes relative to the workspace or absolute paths, and optional statuses (pending, running, done, failed). Unspecified status is pending. Use a named resource scope prefixed with `resource:` for an external shared resource.

```sh
python3 "/path/to/system/scripts/task_orchestrator.py" --root "/path/to/workspace" --spec -
```

For example:

```json
{"tasks":[{"id":"inspect"},{"id":"change","depends_on":["inspect"],"writes":["<affected-directory>"]},{"id":"verify","depends_on":["change"]}]}
```

The helper reports unknown dependencies, cycles, overlapping writes between independent tasks, and inconsistent statuses. It derives dependency waves, currently ready tasks, and blocked tasks from declared status. Exit zero means the graph has no mechanical findings, one means findings exist, and two means invalid input. Update the supplied statuses from verified results and rerun when the graph changes or tasks fail. The helper does not dispatch agents or verify actual task completion. Use existing session task controls for the real task state. For a small task, direct planning is sufficient.

### Match execution to the current harness

Choose direct execution or the session's native delegation capability based on the work, authorization, and available controls. If delegation is unavailable or unsuitable, complete the work directly. If independent review is required and unavailable, report that limitation.

Choose a worker model and reasoning effort where the session permits those settings. Use the context capacity, tools, and reasoning needed for each subtask. Focused search or evidence extraction can use lower effort; bounded implementation or review usually needs moderate effort; difficult debugging, architecture, or consequential review may need stronger reasoning. Use session defaults when settings or overrides are restricted and confirm the worker can still do the job.

### Dispatch and integrate

Supply self-contained briefs with the objective, relevant inputs or paths, constraints, permitted writes, deliverable, and checks. Use isolated workspaces or nonoverlapping write scopes when available. Sequence shared edits under one owner if isolation is unavailable. Ask workers for concise handoffs with evidence and blockers. Collect actual results through the session's supported interface, verify claims against sources, inspect edits, and run integration checks after dependencies are ready.

When a worker fails or returns partial work, inspect its actual state before retrying or reassigning it. Pause dependent work until prerequisites are verified and continue independent work where possible. Reuse existing commands and validators for repeatable verification and state inspection. Adapt execution to the available harness and user permissions.

## Verification

Confirm each deliverable against its acceptance check and review combined results for conflicting edits or broken dependencies. If a graph was used, rerun the helper with verified statuses and account for unfinished or failed tasks. Exercise the relevant commands and integration checks, and distinguish actual independent review from direct inspection.

## Output

Report completed deliverables, verification evidence, unresolved dependencies, failures, and unavailable execution or independent-review capabilities. Describe any remaining work and the exact blocker or decision needed to resume.
