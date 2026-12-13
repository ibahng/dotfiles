# Task Orchestrator

Coordinate a multi-part task by splitting work, tracking dependencies, and integrating verified results. Use direct execution for small or tightly coupled tasks. Use subagents when independent work or independent review would benefit and the session supports and authorizes delegation.

## Inputs and scope

Identify the user's objective, deliverables, workspace, and applicable permissions. Check which delegation, workspace isolation, model, and effort controls the session actually exposes. For a task with side effects, establish a verification baseline and a recovery point before applying dependent changes.

## Procedure

1. **Split the work.** Define each subtask's inputs, dependencies, deliverable, and acceptance check. Run independent work in parallel where useful. Keep dependent operations ordered and give each shared file or resource a single writer. The main agent owns integration.
2. **Choose direct execution or delegation.** Use the session's native delegation capability when authorized and useful. If delegation is unavailable or unsuitable, complete the work directly. If the user requires independent review and the session cannot provide it, identify that gap before treating the review as complete.
3. **Match the worker to the subtask.** Choose the model for the required reasoning, context, and tools. Set reasoning effort for the subtask's ambiguity, difficulty, and consequence of error. A focused search or evidence extraction usually needs lower effort and a lighter suitable model. A bounded implementation or review usually needs moderate effort. Complex debugging, architecture, or a high-consequence review can warrant a stronger reasoning model and higher effort. Large inputs call for enough context capacity. Where a setting is unavailable or an override is restricted, use the session default for that setting and check that the worker can still do the job.
4. **Dispatch with a self-contained brief.** Include the objective, relevant paths or inputs, constraints, permitted writes, expected result, and verification steps. Pass the context the task needs explicitly. Use separate write scopes or isolated workspaces when available. If isolation is needed and unavailable, sequence the edits under one owner. Ask for a concise handoff with evidence and blockers.
5. **Integrate and verify.** Collect worker results through the available interface. Check claims against sources, inspect edits, and run integration checks after dependencies are ready. If a worker fails or returns partial work, check its actual state before reassigning or retrying. Stop affected dependent work until its prerequisites pass, and continue independent work where possible.

## Verification and result

Confirm each deliverable against its acceptance check and review the combined result for conflicting edits or broken dependencies. Report completed work, evidence from checks, and any gaps in execution or independent review.

## Example

For a configuration migration, assign focused read-only inspections of shell startup and terminal settings to suitable lower-effort workers. Give a complex compatibility analysis to a stronger reasoning model at higher effort if needed. The main agent integrates verified findings, owns shared edits, and checks that startup still works. A session without delegation can perform the inspections and integration in dependency order.
