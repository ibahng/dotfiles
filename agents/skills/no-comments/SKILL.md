---
name: no-comments
description: "Review code comments and lint or type suppressions, remove redundant commentary, and resolve the underlying code problems. Use when asked to clean or audit comments, or when shared code-quality guidance requires a review of changed code."
---

# No comments

## Purpose

Keep code self-documenting by removing comments that repeat the implementation, justify avoidable workarounds, or conceal defects. Use a fresh reviewer when possible and verify that the resulting code preserves its intended behavior.

## Inputs and prerequisites

Use explicitly requested files or diff. Otherwise review changed code in the working tree and branch diff against the applicable base; prefer the project’s documented base and use main only when it exists and is appropriate. Read local guidance and identify language syntax, existing checks, and protected artifacts. If no changes or explicit scope exist, report that there is nothing to review.

## Procedure

1. Review comments in scope, including commented-out code and lint, compiler, and type-checker suppressions. Use language-aware syntax or existing repository lint tools where available to distinguish actual comments from strings and other syntax. Exclude generated, vendored, and historical material unless explicitly in scope.
2. Delegate substantive reviews to a fresh read-only subagent with the scope and classification rules below. Require findings with file, line, evidence, and proposed action; review small scopes directly.
3. Classify findings:
   - Remove comments that narrate obvious implementation, duplicate nearby information, contain dead code, or serve as decoration.
   - Investigate workaround justifications, unclear logic, and suppressions that hide real faults. Trace the affected symbol and identify the constraint or root cause. Prefer clearer names, simpler structure, explicit types, boundary validation, or an actionable lint or test. Do not remove a necessary directive until its underlying requirement is handled.
   - Keep legal and license notices, interpreter and tool directives required for correct operation, documentation that defines a public contract, and verified non-obvious constraints imposed by an external dependency, platform, protocol, or format. Keep necessary provenance and review evidence required by the project. A reason to keep a comment must be specific and grounded in current behavior.
4. Evaluate reviewer findings against source and scope before making changes. Remove confirmed redundancy and make the smallest authorized root-cause fix. When a claimed invariant cannot safely be removed, preserve its necessary explanation until the invariant is enforced by code, a check, or a demonstrated constraint. Propose any wider redesign or new enforcement that exceeds the requested scope. Respect repository-specific guidance and production approval gates; report conflicts rather than silently discarding required documentation.
5. Inspect the diff and run the project’s relevant syntax, lint, type, test, or observable behavior checks. If an attempted cleanup breaks behavior, correct that change or retain the required comment and explain why.

## Verification

Review the resulting diff for scope, syntax, required directives, contracts, and preserved behavior. Verify accepted root-cause fixes with relevant executable checks. Do not claim a comment-free result when review coverage is incomplete or required comments remain.

## Output

Report redundant comments removed, necessary exceptions retained, root causes fixed, proposed structural enforcement, checks run, and unresolved findings. For a read-only audit, report findings without editing.
