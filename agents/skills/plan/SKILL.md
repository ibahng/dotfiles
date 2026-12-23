---
name: plan
description: "Develop a technically grounded plan for a proposed task, explain it in plain English in the current session, and wait for the user's approval before implementing it. Use when the user requests a plan before work begins."
---

# Plan

## Purpose

Decide how to accomplish the user's goal and communicate the proposed work clearly enough for them to approve or revise it.

## Inputs and prerequisites

Use the user's request, relevant project guidance, and available evidence. Clarify consequential uncertainties that cannot be resolved through inspection. Make reasonable assumptions for routine decisions and disclose them when they affect the plan.

## Procedure

1. Investigate the relevant context using read-only actions. Identify the current behavior, affected components, dependencies, and constraints.
2. Develop a concrete technical plan that accounts for implementation order, existing behavior, edge cases, and appropriate verification. Resolve as many questions as possible from available evidence.
3. Explain the plan directly in the session using concise, natural language. Describe what will change, why it matters, the order of work, and how success will be checked. Surface material tradeoffs, risks, and decisions the user needs to make. Reserve implementation details, file lists, commands, and technical terminology for when the user explicitly requests them or when they are essential to understanding a decision.
4. End with this exact approval line and stop without implementing anything:

   > **Reply `Y` to approve this plan, or tell me what to change.**

   A reply of `Y` or `y` alone approves the most recently presented plan, as does any other clear yes. Start the work right away without asking again. Answer follow-up questions and revise the plan as needed, ending every revision with the same line. If approval is ambiguous, clarify it. When another skill supplies its own approval line, use that one instead.

## Verification

Check that the technical plan addresses the complete request, follows applicable guidance, handles relevant dependencies and edge cases, and includes a way to verify the outcome. Check that its explanation is understandable without specialist knowledge and contains enough information for the user to decide whether to proceed.

## Output

Present the proposed plan in the current session, in plain English, with the level of detail appropriate to the user's decision. Provide technical details on request. Name any deletion or other hard-to-undo action in the plan itself, before the approval line. The approval line is always the last line.
