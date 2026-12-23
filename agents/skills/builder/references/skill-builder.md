# Skill Builder

## Purpose

Create or revise an Agent Skill for a representative task, with consistent structure, appropriate activation and verification, and as much repeatable execution handled by code as practical. For a focused revision, start with the current skill and a concrete example of the problem.

## Inputs and prerequisites

Identify the target repository and skill collection, existing guidance, intended client when relevant, representative request and near miss, desired output, and available source material or verified commands. Reuse established user decisions and resolve material behavior changes before authoring. The Builder command requires Python 3.9 or later and the sibling Builder scripts.

## Procedure

### Define the job

1. Identify who will use the skill, what they ask for, what the agent receives, and what a successful result looks like. Capture a representative request and a nearby request that should be handled elsewhere. Use the current task and repository evidence to resolve details before asking for a missing decision.
2. Review the strongest available source material. Prefer a completed task with user corrections, existing runbooks, verified commands, schemas, or incident notes. Record the decisions agents tend to get wrong, the relevant constraints, and how to verify success. Check commands and paths against the current repository because older notes can reflect a previous layout.
3. Search the target skill collection for overlap. Extend an existing skill when its scope already covers the requested work. Create a new skill when the request has a distinct outcome and its own activation cues. For a revision, preserve established behavior and focus the change on the reported gap.
4. Before drafting a new skill or changing how an existing skill behaves, discuss edge cases with the user through the session's available interface. Use what you learned to describe a few concrete scenarios whose handling would change the instructions, such as a missing input, conflicting requirements, or a partial failure. Ask how the skill should handle them and invite the user to add cases from experience. Reuse decisions the user already gave. When the user delegates a decision, use a reasonable default and state it. Formatting-only edits can proceed directly.

### Assign repeatable work to scripts

Before drafting or revising instructions, examine each operation and verification step. Separate deterministic work that can be performed from known inputs and rules from decisions that require interpreting evidence, intent, or exceptions. **Implement or reuse executable helpers for deterministic work wherever practical.** This includes discovery, filtering, parsing, formatting, generation, transformations, file operations, validation, and repeatable verification. A single existing command may already cover an operation; use it directly rather than creating redundant code. Compose repeatable multi-step operations into a suitable helper when doing so removes repeated model work or improves consistency.

Preserve human decisions and authorization requirements. Give the script explicit inputs for those decisions and return concise results, actionable findings, and failures so the model can interpret the result and resolve remaining uncertainty. Use templates or stable data files for fixed content or layouts, and document only when to invoke them and what to do with their results. Avoid requiring the model to recreate an algorithm, manually enumerate files, or recheck objective conditions on every run. Keep scripts in the owning skill, following the script layout below, or reuse verified shared commands. If automating a step is impractical, explain the material limitation; a helper is unnecessary when there is no meaningful repeatable work.

### Choose the layout

Respect the requested destination and the target project's discovery conventions. In this dotfiles repository, edit the source under `agents/skills/`. The home-level `~/.agents` symlink exposes that source to compatible clients. Claude Code uses per-skill links, so run `python3 .agents/skills/dotfiles/scripts/symlinks.py apply --tool claude-skills` from the dotfiles checkout after adding, renaming, or deleting a global skill. Discovery paths and invocation controls vary by client. Check the intended client before promising that it will discover or invoke a skill.

| Situation | Structure |
| --- | --- |
| One coherent task with a short procedure | Use `<name>/SKILL.md`. |
| An existing domain skill covers the new task and its procedure is substantial | Add a focused file under its `references/`. Link it directly from the router and explain when to read it. Update the router description if its activation scope expands. |
| A domain skill has grown to cover distinct modes | Keep shared rules and mode selection in `SKILL.md`. Move mode-specific instructions into direct references. Preserve each existing mode and its activation cues. |
| A task needs repeatable execution or a reusable output artifact | Put tested commands in `scripts/`, their import-only helpers in `scripts/supp/`, and templates or data files consumed during the task in `assets/`. Follow the script layout below. Refer to them from the instructions that use them. |

Only a directory with `SKILL.md` has its own discoverable skill entrypoint. A Markdown file under `references/` relies on its parent skill for activation. Use paths relative to the skill root and keep the router's reference links one level deep. Add supporting files when they serve a demonstrated need.

### Write the skill

#### File opening and activation

- **`SKILL.md`** starts on line one with `---`, followed by YAML frontmatter containing `name` and `description` and a closing `---`. After a blank line, begin the Markdown body with an H1 for the skill or router.
- **`references/*.md`** starts on line one with an H1 for the specific procedure, followed by a blank line and the Markdown instructions. Omit YAML frontmatter. The parent `SKILL.md` supplies the activation metadata and explains when to read the reference.

In `SKILL.md`, use lowercase ASCII letters, digits, and single hyphens between parts for portable names. Match the folder name exactly and stay within 64 characters. Keep the description non-empty and at most 1,024 characters. Describe what the user is trying to achieve and when to use the skill. Include a distinguishing cue if a neighboring skill could plausibly match the same request.

Add optional standard frontmatter fields to `SKILL.md` only when they serve the task. Use `compatibility` for real environment requirements and `metadata` for custom string key-value pairs. Keep client-specific invocation settings separate from the portable core and verify their support in the target client if requested.

#### Script layout and names

| Location | Contents |
| --- | --- |
| `scripts/` | Only commands that the skill's instructions tell the agent to run. |
| `scripts/supp/` | Supplementary code that those commands import, such as shared functions and constants. |
| `scripts/tests/` | Regression tests. |
| `assets/` | Templates and data files. |

Create each directory only when a file belongs in it. A command stays at the top of `scripts/` even if another command also imports it.

Name each command after the procedure that runs it, writing hyphens as underscores so Python can import the file:

- **Router skill:** use the reference procedure's name. `references/skill-builder.md` runs `scripts/skill_builder.py`.
- **Flat skill:** `SKILL.md` holds the procedure, so use the skill directory's name. `init-session/SKILL.md` runs `scripts/init_session.py`.

A procedure that needs several operations uses subcommands of its one script. When procedures share an operation, give each its own same-named command and keep the shared code in `scripts/supp/`. A procedure without repeatable work needs no script.

The Builder command applies this layout. In a flat or reference specification, supply `script` as an object with `content` and an optional `suffix` (default `.py`); the command derives the filename from the reference, or from the skill name for a flat skill. Supply `helpers` as a list of objects with `filename` and `content`; they go in `scripts/supp/`. Routers do not accept `script`; attach it to the reference that runs it. The instructions must invoke the resulting script path. For Python commands with helpers, add the directory to the import path before importing them:

```python
sys.path.insert(0, str(Path(__file__).resolve().parent / "supp"))
```

Creation rejects planned files that break these rules, and `--check` covers the whole package. Skill Janitor uses the same rules. They detect invocation from script paths in the instructions and import-only Python from its top-level statements, so review unusual cases by hand.

#### Python test layout

Put Python regression tests in the owning skill's scripts/tests directory, with filenames following test_<name>.py. Keep test cases, test-only fixtures, and test runners out of the runtime helpers. Reuse the project's established framework. For standard-library tests, run `python3 -m unittest discover -s <skill>/scripts/tests -p "test_*.py"` with the actual skill path. Tests should import the helpers and exercise public behavior with isolated inputs, including a normal and meaningful failure case. Set up import paths relative to the test file's location when needed, and keep generated results outside the package. Add `scripts/supp` to the import path when testing helpers directly. Check references and invocation paths whenever moving a test.

The Builder command can create scripts/tests through its resources list. Its optional tests list accepts objects with filename and content fields. The script owns placement, validates Python syntax and test definitions, previews changes, and protects existing differing files. For example, supply `{"tests": [{"filename": "test_example.py", "content": "<complete Python test source>"}]}` alongside the entrypoint or reference fields. The model supplies the actual test cases. This works for both entrypoint and routed-reference specifications. The shared Builder check and Skill Janitor audit flag misplaced or embedded Python tests without executing them. Verify behavior with the appropriate test runner after any move.

#### Instructions and resources

- Keep the execution procedure agent-neutral. Assess whether the skill being authored should delegate self-contained work or independent reviews. Add a short instruction specifying the work to delegate and its expected result when useful; keep conversation-dependent decisions and approvals in the main session. Use the harness’s native delegation capabilities and allow direct execution when unavailable. Describe capabilities such as reading a file, running a command, or asking the user. Use the host's available interface for questions, with ordinary chat as a fallback. Document genuine runtime dependencies and keep provider-specific tools, invocation syntax, and configuration out of the shared procedure.
- Lead with the outcome and the decision or action the agent needs to take first. Give a short default path and describe alternatives where they change the outcome.
- Specify required inputs, prerequisites, and expected outputs where they matter. Use ordered steps when sequence matters. For fragile actions, give verified commands, checkpoints, and recovery steps. For flexible work, state the decision criteria and let the agent choose an approach.
- Put easy-to-miss gotchas before the affected step. Include an example or output template if the shape is easier to demonstrate than describe. Keep routine knowledge, repeated instructions, and lengthy documentation out of the active context.
- Tell the agent exactly when it needs a supporting file. For a larger skill, keep the core instructions in `SKILL.md` and move conditional details to references. Treat the specification's 500-line and roughly 5,000-token guidance as upper bounds to aim below.
- For every helper, document dependencies and invocation, accept explicit inputs without interactive prompts, and provide actionable errors and meaningful exit codes. Test a normal run and a failure case. Use preview or retry-safe behavior where appropriate for state-changing operations.

### Run the command

Run `python3 "/path/to/builder/scripts/skill_builder.py" --root "/path/to/repository" --spec skill.json`. Set `kind` to `skill` and explicitly choose `layout`: `flat` or `router`. Provide `name`, `description`, `title`, and a `sections` object. The script supplies the headings and their order; the model writes the content under them. Freeform `body` input is no longer accepted by this command.

| File type | Required sections, in order |
| --- | --- |
| Flat `SKILL.md` | Purpose; Inputs and prerequisites; Procedure; Verification; Output |
| Router `SKILL.md` | Purpose; When to use; Shared rules; Routes; Output |
| Routed reference | Purpose; Inputs and prerequisites; Procedure; Verification; Output |

For flat skills and references, Purpose defines the job and boundaries; Inputs and prerequisites describes required information, tools, and conditions; Procedure gives actions and decisions, including failure handling where relevant; Verification explains how to establish success; Output describes what to deliver and report. A reference relies on its parent for activation metadata.

For routers, Purpose defines the domain; When to use describes activation and exclusions; Shared rules holds requirements common to the routes; Routes contains direct Markdown links with specific loading conditions and selection rules; Output describes the common reporting contract, leaving route-specific deliverables to each procedure. Keep execution details in references.

Every section must contain meaningful content. Explicitly write `None required.` for an inapplicable section. Do not repeat the generated H2 headings in section content. Use H3 subheadings if needed. The script checks section names, order, nonempty content, and the presence of a direct reference link in Routes; the model still evaluates meaning, completeness, and loading conditions. These are local authoring conventions, not universal Agent Skills requirements.

```json
{
  "kind": "skill",
  "layout": "flat",
  "name": "review-evidence",
  "description": "Review an evidence brief when checking source coverage and unresolved claims.",
  "title": "Review evidence",
  "sections": {
    "Purpose": "Check whether a brief supports its claims.",
    "Inputs and prerequisites": "Obtain the brief and its cited sources.",
    "Procedure": "Read each claim and compare it with the cited evidence. Flag unsupported statements and inaccessible sources.",
    "Verification": "Account for every claim and distinguish unsupported claims from sources that could not be checked.",
    "Output": "Report unsupported claims and evidence gaps with source locations."
  }
}
```

Use `resources` to request optional `references`, `scripts`, `assets`, and `scripts/tests` directories. `scripts/supp` is created only through `helpers`. Flat skills cannot request `references` or route to them. Set `skills_dir` when the repository's skill root differs from `.agents/skills`.

For a routed guide, set `kind` to `reference`, supply the parent skill's `name`, and provide `reference` as the filename stem plus `title` and `sections`. Omit `layout`. The parent entrypoint must already exist. The script reminds you to add a missing router link; it does not author the loading condition or modify the parent. Add that link and adjust the parent description if its scope changed.

Preview first, then use `--apply` for authorized creation. Existing differing files are not overwritten. For an existing skill or reference, make a targeted edit, then run `--check` with its identifying fields (including `layout` for skill entrypoints). This enforces the selected outline and existing structure/link checks. A skill check checks the entrypoint outline and direct reference existence; check each reference separately to validate its outline. Use a full Agent Skills validator for YAML conformance.

Existing skills are not automatically migrated. Their old layouts can fail this command's outline and script layout checks until a separate migration is requested. Workflow Builder retains its separate phase format. Skill Janitor imports these same outline and script layout definitions to audit existing entrypoints and reference procedures; its audit is read-only and content repairs require model review.

## Verification

1. **Check the package.** Run `skills-ref validate <skill-directory>` when available. Otherwise, validate the `SKILL.md` YAML and check the naming, field limits, and folder match against the specification. Check that new Markdown references open with a heading and omit frontmatter. Resolve local links from the skill root, check that each resource has a reason to load, and test any commands or scripts you changed. Report which checks actually ran.
2. **Check activation and routing.** Use realistic prompts that should trigger the skill, including at least one indirect phrasing, and near misses that should go elsewhere. In a clean session, inspect the target client's trace for whether it loaded `SKILL.md` and whether it read the intended reference. Explicit invocation can verify the route, while a natural-language request tests discovery. If a live trace is unavailable, report the routing review as static. Refine descriptions using false positives and missed triggers. For repeated tuning, reserve some prompts to check that changes generalize.
3. **Check automation coverage.** Review every deterministic step against the implemented or reused command, confirm the command performs the repeated operation and objective checks, and verify its results in isolated normal and failure cases. Record any remaining manual operation and the practical reason it needs model judgment or cannot be scripted.
4. **Check output quality.** Start with a representative task and an edge case. Turn the user's edge-case decisions into instructions, examples, or verification cases where they affect behavior. Use isolated inputs and outputs, and judge concrete results such as a valid file, a preserved behavior, or an actionable error. For a substantial change, run the same prompts in fresh contexts against the new skill and the prior version, or against no skill for a new capability. Inspect results and traces for the specific instruction that caused a failure, revise it, and rerun the affected case. Scale testing to the change.

Keep generated test outputs out of the skill package unless they are intended fixtures.

### Worked example

A maintainer repeatedly checks Zsh keybinding changes and provides a runbook with the config path, required editor mode, and inspection commands. The skill should use a tested helper to perform repeatable source inspection and return conflicting bindings with their source locations. The model determines which files or modes apply and interprets any unresolved dynamic Zsh behavior. A request to change the login shell is a near miss. If an existing shell configuration router covers keybindings, add a reference there. For a collection without that router, a standalone skill can start with `zsh-keybinding-review/SKILL.md`.

```markdown
---
name: zsh-keybinding-review
description: Review Zsh keybinding changes for conflicts. Use when checking proposed bindkey definitions or investigating duplicate shortcuts in a Zsh configuration.
---

# Review Zsh keybindings

## Purpose

Find conflicting Zsh keybindings. Changes to the login shell belong elsewhere.

## Inputs and prerequisites

Obtain the repository and the keybinding changes to review.

## Procedure

1. Locate the repository's Zsh startup files and identify which files they source.
2. Run the tested binding inspection helper on the identified inputs. It compares bindings in source order within each keymap and reports later overrides.
3. Review unresolved dynamic bindings and classify the findings.

## Verification

Check that each reported conflict shares the same key sequence and keymap.
If loaded bindings cannot be verified in an isolated session, mark findings
as based on source inspection.

## Output

Report the key sequence, keymap, and source locations for each conflict.
```

Test a fixture where two definitions share the same key sequence and keymap, and a fixture where the same sequence appears in two different keymaps. The first should report the overriding definition and both source locations. The second should yield no conflict. Revise the procedure if it misses the override or conflates the keymaps.

### Sources

- [Agent Skills specification](https://agentskills.io/specification)
- [Best practices for skill creators](https://agentskills.io/skill-creation/best-practices)
- [Optimizing skill descriptions](https://agentskills.io/skill-creation/optimizing-descriptions)
- [Evaluating skill output quality](https://agentskills.io/skill-creation/evaluating-skills)
- [Using scripts in skills](https://agentskills.io/skill-creation/using-scripts)

## Output

Report delivered paths, repeatable work handled by scripts or existing commands, remaining decisions requiring model judgment, what was validated, and unverified runtime behavior.
