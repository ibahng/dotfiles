# Skill Builder

Use this guide to create or revise an Agent Skill. A focused revision can start with the current skill and a concrete example of the problem. For a new skill, start with a representative task and check what the available skills already cover.

- [Define the job](#define-the-job)
- [Choose the layout](#choose-the-layout)
- [Write the skill](#write-the-skill)
- [Validate and refine](#validate-and-refine)
- [Worked example](#worked-example)

## Define the job

1. Identify who will use the skill, what they ask for, what the agent receives, and what a successful result looks like. Capture a representative request and a nearby request that should be handled elsewhere. Use the current task and repository evidence to resolve details before asking for a missing decision.
2. Review the strongest available source material. Prefer a completed task with user corrections, existing runbooks, verified commands, schemas, or incident notes. Record the decisions agents tend to get wrong, the relevant constraints, and how to verify success. Check commands and paths against the current repository because older notes can reflect a previous layout.
3. Search the target skill collection for overlap. Extend an existing skill when its scope already covers the requested work. Create a new skill when the request has a distinct outcome and its own activation cues. For a revision, preserve established behavior and focus the change on the reported gap.
4. Before drafting a new skill or changing how an existing skill behaves, discuss edge cases with the user through the session's available interface. Use what you learned to describe a few concrete scenarios whose handling would change the instructions, such as a missing input, conflicting requirements, or a partial failure. Ask how the skill should handle them and invite the user to add cases from experience. Reuse decisions the user already gave. When the user delegates a decision, use a reasonable default and state it. Formatting-only edits can proceed directly.

## Choose the layout

Respect the requested destination and the target project's discovery conventions. In this dotfiles repository, edit the source under `agents/skills/`. The home-level `~/.agents` symlink exposes that source to compatible clients. Discovery paths and invocation controls vary by client. Check the intended client before promising that it will discover or invoke a skill.

| Situation | Structure |
| --- | --- |
| One coherent task with a short procedure | Use `<name>/SKILL.md`. |
| An existing domain skill covers the new task and its procedure is substantial | Add a focused file under its `references/`. Link it directly from the router and explain when to read it. Update the router description if its activation scope expands. |
| A domain skill has grown to cover distinct modes | Keep shared rules and mode selection in `SKILL.md`. Move mode-specific instructions into direct references. Preserve each existing mode and its activation cues. |
| A task needs repeatable execution or a reusable output artifact | Put tested executable helpers in `scripts/` and templates or fixtures consumed during the task in `assets/`. Refer to them from the instructions that use them. |

Only a directory with `SKILL.md` has its own discoverable skill entrypoint. A Markdown file under `references/` relies on its parent skill for activation. Use paths relative to the skill root and keep the router's reference links one level deep. Add supporting files when they serve a demonstrated need.

## Write the skill

### File opening and activation

- **`SKILL.md`** starts on line one with `---`, followed by YAML frontmatter containing `name` and `description` and a closing `---`. After a blank line, begin the Markdown body with an H1 for the skill or router.
- **`references/*.md`** starts on line one with an H1 for the specific procedure, followed by a blank line and the Markdown instructions. Omit YAML frontmatter. The parent `SKILL.md` supplies the activation metadata and explains when to read the reference.

In `SKILL.md`, use lowercase ASCII letters, digits, and single hyphens between parts for portable names. Match the folder name exactly and stay within 64 characters. Keep the description non-empty and at most 1,024 characters. Describe what the user is trying to achieve and when to use the skill. Include a distinguishing cue if a neighboring skill could plausibly match the same request.

Add optional standard frontmatter fields to `SKILL.md` only when they serve the task. Use `compatibility` for real environment requirements and `metadata` for custom string key-value pairs. Keep client-specific invocation settings separate from the portable core and verify their support in the target client if requested.

### Instructions and resources

- Keep the execution procedure agent-neutral. Describe capabilities such as reading a file, running a command, or asking the user. Use the host's available interface for questions, with ordinary chat as a fallback. Document genuine runtime dependencies and keep provider-specific tools, invocation syntax, and configuration out of the shared procedure.
- Lead with the outcome and the decision or action the agent needs to take first. Give a short default path and describe alternatives where they change the outcome.
- Specify required inputs, prerequisites, and expected outputs where they matter. Use ordered steps when sequence matters. For fragile actions, give verified commands, checkpoints, and recovery steps. For flexible work, state the decision criteria and let the agent choose an approach.
- Put easy-to-miss gotchas before the affected step. Include an example or output template if the shape is easier to demonstrate than describe. Keep routine knowledge, repeated instructions, and lengthy documentation out of the active context.
- Tell the agent exactly when it needs a supporting file. For a larger skill, keep the core instructions in `SKILL.md` and move conditional details to references. Treat the specification's 500-line and roughly 5,000-token guidance as upper bounds to aim below.
- Reuse existing commands when they already do the job. If a script adds repeatability, document its dependencies and invocation, accept inputs without interactive prompts, and provide actionable errors and meaningful exit codes. Test a normal run and a failure case. Consider a dry run or retry-safe behavior where the script changes state.

## Run the command

Run `python3 "/path/to/builder/scripts/skill_builder.py" --root "/path/to/repository" --spec skill.json`. Set `kind` to `skill` and give `name`, `description`, `title`, and the Markdown `body`. Use `resources` to request optional directories from `references`, `scripts`, and `assets`. Set `skills_dir` when the repository's skill root differs from `.agents/skills`.

```json
{"kind":"skill","name":"review-evidence","description":"Review an evidence brief when checking source coverage and unresolved claims.","title":"Review evidence","body":"Read the brief and its sources. Report unsupported claims and gaps."}
```

For a routed guide, set `kind` to `reference`, supply the parent skill's `name`, and provide `reference` as the filename stem plus `title` and `body`. Use `--apply` after previewing. If the command reports a missing router link, add it with a specific loading condition and adjust the parent description if the scope changed. For an existing skill or reference, make a targeted edit, then run `--check` with its identifying fields. The command checks entrypoint structure and router links. Use a full Agent Skills validator for YAML conformance.

## Validate and refine

1. **Check the package.** Run `skills-ref validate <skill-directory>` when available. Otherwise, validate the `SKILL.md` YAML and check the naming, field limits, and folder match against the specification. Check that new Markdown references open with a heading and omit frontmatter. Resolve local links from the skill root, check that each resource has a reason to load, and test any commands or scripts you changed. Report which checks actually ran.
2. **Check activation and routing.** Use realistic prompts that should trigger the skill, including at least one indirect phrasing, and near misses that should go elsewhere. In a clean session, inspect the target client's trace for whether it loaded `SKILL.md` and whether it read the intended reference. Explicit invocation can verify the route, while a natural-language request tests discovery. If a live trace is unavailable, report the routing review as static. Refine descriptions using false positives and missed triggers. For repeated tuning, reserve some prompts to check that changes generalize.
3. **Check output quality.** Start with a representative task and an edge case. Turn the user's edge-case decisions into instructions, examples, or verification cases where they affect behavior. Use isolated inputs and outputs, and judge concrete results such as a valid file, a preserved behavior, or an actionable error. For a substantial change, run the same prompts in fresh contexts against the new skill and the prior version, or against no skill for a new capability. Inspect results and traces for the specific instruction that caused a failure, revise it, and rerun the affected case. Scale testing to the change.

Report the delivered paths, what was validated, and any unverified runtime behavior. Keep generated test outputs out of the skill package unless they are intended fixtures.

## Worked example

A maintainer repeatedly checks Zsh keybinding changes and provides a runbook with the config path, required editor mode, and inspection commands. The skill should capture that verified sequence and return a list of conflicting bindings with their source locations. A request to change the login shell is a near miss. If an existing shell configuration router covers keybindings, add a reference there. For a collection without that router, a standalone skill can start with `zsh-keybinding-review/SKILL.md`.

```markdown
---
name: zsh-keybinding-review
description: Review Zsh keybinding changes for conflicts. Use when checking proposed bindkey definitions or investigating duplicate shortcuts in a Zsh configuration.
---

# Review Zsh keybindings

1. Locate the repository's Zsh startup files and identify which files they source.
2. Inspect the affected `bindkey` definitions in source order. Compare bindings
   within each keymap and account for later definitions that override earlier ones.
3. Report the key sequence, keymap, and source location for each conflict. If
   loaded bindings cannot be verified in an isolated session, mark the findings
   as based on source inspection.
```

Test a fixture where two definitions share the same key sequence and keymap, and a fixture where the same sequence appears in two different keymaps. The first should report the overriding definition and both source locations. The second should yield no conflict. Revise the procedure if it misses the override or conflates the keymaps.

## Sources

- [Agent Skills specification](https://agentskills.io/specification)
- [Best practices for skill creators](https://agentskills.io/skill-creation/best-practices)
- [Optimizing skill descriptions](https://agentskills.io/skill-creation/optimizing-descriptions)
- [Evaluating skill output quality](https://agentskills.io/skill-creation/evaluating-skills)
- [Using scripts in skills](https://agentskills.io/skill-creation/using-scripts)
