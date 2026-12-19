---
name: teach
description: "Explain a concept, codebase subsystem, or change so the user understands what it is, how it works, and why it was designed that way. Use for teaching and walkthroughs; keep the task read-only."
---

# Teach

## Purpose

Build the user’s understanding of the subject through a grounded explanation at their level of experience.

## Inputs and prerequisites

Use the question, conversation context, and any relevant source files, diffs, documentation, or historical records. Identify what the user wants to understand and what they already know.

## Procedure

For substantial investigations, delegate the read-only research in steps 1–2 to a fresh subagent with the question and scope. Present the resulting evidence in the main session; handle small questions directly.

1. Establish the scope and choose the few concepts needed to answer the question. Inspect the applicable repository guidance and relevant entrypoints when explaining code.
2. Trace current behavior from source through the important inputs, decisions, and observable outputs. Identify the owning modules and their interactions. For a design rationale question, inspect the relevant commits, discussions, and documentation; distinguish recorded reasons from your own inference. Use the host’s available research tools when outside sources are needed.
3. Start with a short definition tied to the user’s actual case. Explain the problem solved, then the mechanism, then any tradeoffs or edge cases that matter. Keep the level of detail proportional to the question. Avoid unnecessary implementation details and unexplained jargon.
4. Use a small example, diagram, or other visual when it makes the mechanism easier to grasp. For complex flows, build the explanation in stages, adding one concept at a time. Use real code or observed behavior when it makes the explanation more concrete.
5. Keep the explanation conversational and let the user steer its depth. Answer the requested question without changing the code or starting unrelated work.

## Verification

Check that the explanation matches the relevant source or observed behavior. Label inference and uncertainty, especially explanations of historical intent. Distinguish current behavior from intended behavior when evidence differs.

## Output

Give the explanation itself in plain language, with source pointers when useful. Begin with the smallest complete answer and expand only as needed.
