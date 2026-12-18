---
name: prompt-refiner
description: Refine an unstructured or voice-dictated word-dump prompt into a clear, repository-grounded prompt before running it. Use when asked to clean up a dictated or messy prompt. Do not use for creating or auditing skills (use builder or janitor) or for routine, already-clear requests.
---

# Prompt Refiner

## Purpose

Turn messy or dictated input into a concise, accurate prompt and execute it when the user's intent is clear.

## Inputs and prerequisites

Use the raw request, conversation context, and active workspace when relevant. Read applicable guidance and use targeted searches to resolve vague references. For a standalone prompt or work outside a repository, use the supplied context.

## Procedure

1. Remove filler, repetitions, and false starts while preserving intent, constraints, preferences, and named targets.
2. Ground unclear references in verified files, symbols, and terminology.
3. Form a concise brief covering the objective, targets, constraints, and verification. Avoid inventing requirements.
4. Ask only about consequential unresolved ambiguity. Otherwise briefly show the refined prompt or interpretation and execute it in the same turn unless the user only requested the prompt. Handle already-clear requests directly.

## Verification

Check that the refined prompt preserves the original intent and scope, uses verified context, and defines how to verify success.

## Output

Return the refined prompt or brief interpretation and the executed result, unless the user requested a standalone prompt or a consequential ambiguity blocks execution.
