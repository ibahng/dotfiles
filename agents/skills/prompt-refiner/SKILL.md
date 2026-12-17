---
name: prompt-refiner
description: Refine an unstructured or voice-dictated word-dump prompt into a clear, repository-grounded prompt before running it. Use when asked to clean up a dictated or messy prompt. Do not use for creating or auditing skills (use builder or janitor) or for routine, already-clear requests.
---

# Prompt Refiner

Turn an unstructured or voice-dictated word dump into a concise, accurate, repository-grounded prompt, then execute it immediately unless a genuine ambiguity blocks safe progress.

## Procedure

1. **Parse the raw input.** Strip speech-to-text filler, repetitions, false starts, and conversational hedging. Preserve the user's actual intent, constraints, preferences, and any explicit file or tool names.
2. **Ground in the active repository by default.** When working inside a repository or workspace, read applicable `AGENTS.md` files for the likely area and run targeted searches or file reads to map vague spoken references ("that script", "the bar config", "the test helper") to exact file paths, symbol names, and accurate technical terminology. If outside a repository, or if the user explicitly asks for a standalone prompt to copy elsewhere, refine the text directly without inventing repository context.
3. **Synthesize the refined prompt.** Organize the grounded intent into a crisp internal brief covering:
   - **Objective**: What needs to change or be answered, stated in accurate technical terms.
   - **Targets & Context**: Verified file paths, symbols, and applicable conventions.
   - **Constraints**: Scope boundaries, preserved behaviors, and user-specified rules.
   - **Verification**: How success will be checked.
   Never invent requirements, edge cases, or scope that the user did not imply or that the codebase does not support.
4. **Check for genuine ambiguity, then act.**
   - If a real ambiguity remains that would change the direction of the work (such as conflicting requirements, multiple plausible target components, or a destructive/irreversible action), present the refined prompt briefly and ask only the clarifying question needed before proceeding.
   - Otherwise, briefly show the refined prompt (or summarize the grounded interpretation) and execute it immediately in the same turn.

When a request is already specific and unambiguous, execute the task directly.
