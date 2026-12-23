---
name: no-comments
description: "Review code comments, docstrings, and lint or type suppressions, remove them, and resolve the underlying code problems. Use when asked to clean or audit comments, or when shared code-quality guidance requires a review of changed code."
---

# No comments

## Purpose

Keep code self-documenting by removing comments and docstrings and fixing the unclear code, workarounds, or defects behind them. Use a fresh reviewer when possible and verify that the resulting code preserves its intended behavior.

## Inputs and prerequisites

Use explicitly requested files or diff. Otherwise review changed code in the working tree and branch diff against the applicable base; prefer the project’s documented base and use main only when it exists and is appropriate. Read local guidance and identify language syntax, existing checks, and protected artifacts. If no changes or explicit scope exist, report that there is nothing to review.

## Procedure

### Review and classify

1. Review comments and docstrings in scope, including commented-out code and lint, compiler, and type-checker suppressions. Use language-aware syntax or existing repository lint tools where available to distinguish actual comments from strings and other syntax. Exclude generated, vendored, and historical material unless explicitly in scope.
2. Delegate substantive reviews to a fresh read-only subagent with the scope and classification rules below. Require findings with file, line, evidence, and proposed action; review small scopes directly.
3. Classify findings:
   - Remove every comment and docstring that does not meet an exception below, including documentation of public functions. When unsure, remove it.
   - When a program reads a docstring, such as for command help text, move the wording into the code that uses it. Keep the docstring only if the reader requires one.
   - Take every lint, compiler, type-checker, and warning suppression through "Resolve suppressions" below.
   - Investigate workaround justifications and unclear logic. Trace the affected symbol and identify the constraint or root cause. Prefer clearer names, simpler structure, explicit types, boundary validation, or an actionable lint or test.
   - Keep only legal and license notices, text a tool reads, and a one-line note about a verified quirk in an external dependency, platform, protocol, or format that the project cannot change. Link its source where one exists. Also keep provenance or review evidence that repository guidance explicitly requires. A reason to keep a comment must be specific and grounded in current behavior.
4. Evaluate reviewer findings against source and scope before making changes. Remove confirmed redundancy and make the smallest fix that resolves the root cause. Small describes the size of the change, never a reason to stop at the symptom. When a comment states an invariant of the project's own code, make it clear through a name, type, check, or test, then remove the comment. If that exceeds the scope, remove the comment and report the invariant as unenforced. Propose any wider redesign or new enforcement that exceeds the requested scope. Respect repository-specific guidance and production approval gates; report conflicts rather than silently discarding required documentation.
5. Inspect the diff and run the project’s relevant syntax, lint, type, test, or observable behavior checks. If an attempted cleanup breaks behavior, find out why and correct the cause. Restoring the comment is not a resolution unless it meets the exceptions in this procedure.

### Resolve suppressions

A suppression hides a diagnostic. Removing it is the start of the work, and the diagnostic it exposes must be fixed at its cause.

1. **Expose it.** Run the tool that the suppression silences with the suppression removed, using the project's configuration and version. Record the exact diagnostic. For a broad or file-wide suppression, record every diagnostic it hid. If the tool runs and reports nothing, the suppression is unnecessary; leave it out. If the tool cannot run, do not assume the suppression is unnecessary; keep it and report it as unverified. In a read-only audit, do this on a disposable copy.
2. **Trace it to the origin.** Follow the value, type, or state behind the diagnostic back to where it first becomes wrong. State the cause in one sentence before editing. The origin is often in another function or file than the suppression.
3. **Fix the origin.** Change the code that creates the problem so the diagnostic no longer applies. These only hide or move the problem and do not count as fixes:
   - another suppression, a broader one, or disabling the rule in configuration
   - a cast, `any`-style type, non-null assertion, or loosened annotation that contradicts what the code can actually produce
   - catching and discarding the error
   - a default or fallback value that conceals missing or invalid data
   - renaming, reordering, or restructuring code only to evade the tool
   - deleting, skipping, or weakening a test
4. **Look for siblings.** Search for other code with the same cause. Fix occurrences within scope and report the rest.
5. **Prove it.** Rerun the same tool without the suppression, then the relevant tests. Confirm the fix would still be correct if the tool did not exist. Add a regression test for faulty behavior where practical.

Keep a suppression only when evidence shows that the tool is wrong about correct code, or that the cause is in external code this project does not control. Narrow it to the single line and rule, and state the specific reason beside it. Difficulty, time, and an unexplained failure are not valid reasons.

When the root-cause fix needs a redesign, changes a public contract, or clearly exceeds the authorized scope, stop work on that suppression. Restore it unchanged, and report the exposed diagnostic, its cause, and the proposed fix as unresolved for the user to decide. Do not apply an interim workaround. Continue with independent findings.

## Verification

Review the resulting diff for scope, syntax, required directives, contracts, and preserved behavior. Verify accepted root-cause fixes with relevant executable checks. For every suppression in scope, confirm that it was unnecessary, fixed at its origin, retained with evidence, or reported as unresolved, and check the diff for the shallow fixes listed above. Do not claim a comment-free result when review coverage is incomplete or required comments remain.

## Output

Report comments and docstrings removed, exceptions retained, unenforced invariants, proposed structural enforcement, checks run, and unresolved findings. For each suppression, report its location, the diagnostic it hid, the cause, and the fix or the reason it remains. For a read-only audit, report findings without editing.
