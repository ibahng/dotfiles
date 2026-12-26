# Skill Janitor

## Purpose

Bring existing Agent Skills into the same structural and quality standards used to create them with [Skill Builder](../../builder/references/skill-builder.md). Check the whole selected package: its intended job, activation, architecture, instructions, resources, and evidence of successful execution. In repair mode, reorganize existing material and supply missing instructions whose intent is supported by repository evidence or established user decisions.

An audit is read-only. Repair or migration requests authorize edits within the selected scope. Preserve behavior, prerequisites, permissions, and expected results. Use Skill Builder to design new capabilities, Workflow Janitor for workflow phases and review gates, and [Cascade](../../cascade/SKILL.md) for a coordinated identity rename. Do not migrate other packages merely because a collection-wide scan reports their older outlines.

## Inputs and prerequisites

- Identify the canonical source, selected package or collection, target client when relevant, and whether the request is an audit or a repair. Inspect repository guidance and existing user changes first.
- Read Skill Builder's layout, writing, and validation standards before evaluating a package. The shared outline definitions live in `agents/skills/builder/scripts/skill_builder.py` and the script layout rules in `agents/skills/builder/scripts/supp/script_layout.py`; the sibling Builder scripts must be available to the audit command.
- Use the current skill, its callers, supporting scripts, verified commands, examples, and prior user decisions to establish intended behavior. Capture a representative request, a near miss, an edge case, and a successful result. Inspect available evidence before asking for a consequential missing decision.
- Commands require Python 3.9 or later. A full Agent Skills validator and a target-client trace are optional additional checks; report their absence rather than claiming they ran.

## Procedure

### 1. Inventory and classify before editing

Run the static audit on the actual package or collection directory:

```sh
python3 "/path/to/janitor/scripts/skill_janitor.py" --root "/path/to/repository" --scope "agents/skills/<skill>"
```

Use root-relative `--include` and `--exclude` globs to bound discovery. Select a directory containing `SKILL.md`, not just its references directory. Exclude workflow packages from this audit and use Workflow Janitor for their different phase outlines. Review skipped paths and the reported `skill_files` inventory before claiming coverage.

The script infers a router from reference Markdown files, direct `references/` links, or a Routes heading; otherwise it infers a flat skill. This is evidence, not a final architecture decision. A leftover reference can make a flat skill look like a router, and a damaged router may have lost its links. Inspect the intended job and override with `--layout flat` or `--layout router` for an ambiguous single-package audit.

Classify Markdown under `references/` as procedures or supporting documents. Procedures follow the reference outline; schemas, source material, and other supporting documents need not. Confirm that apparently unlinked files are obsolete or indirectly used before moving, linking, or deleting them. Distinguish duplicated skill identities from multiple discovery paths to the same canonical source. Preserve scripts and assets used by the procedure.

### 2. Apply the appropriate outline

Use exactly these H2 sections, in this order. Use H3 headings for subdivisions. Keep one H1; only `SKILL.md` has activation frontmatter.

| File type | Required sections |
| --- | --- |
| Flat `SKILL.md` | Purpose; Inputs and prerequisites; Procedure; Verification; Output |
| Router `SKILL.md` | Purpose; When to use; Shared rules; Routes; Output |
| Reference procedure | Purpose; Inputs and prerequisites; Procedure; Verification; Output |

These are local authoring standards shared with Builder, not universal Agent Skills requirements. The script imports Builder's outline definitions and reports missing, duplicated, unexpected, out-of-order, and empty sections. It also checks openings, names, direct router links, and filesystem references throughout the package Markdown. Review the path audit described below. Use the `scan` subcommand of the [Cascade](../../cascade/SKILL.md) skill for known obsolete names or paths when migration evidence calls for it.

### 3. Find and resolve obsolete filesystem references

The audit searches Markdown links and link definitions, images, inline code, prose, and fenced command examples for paths. It recognizes slash-delimited paths, common standalone filenames and extensions, quoted filenames with other extensions, quoted paths with spaces, and shell-escaped spaces. It tests concrete paths using filesystem metadata without running commands or reading their targets. Markdown links resolve relative to the document; other mentions are tested relative to the skill directory, the document directory, and the repository root, or at their absolute or home-relative location.

Review the grouped findings with source line and column, original destination, tested locations, and status. A broken Markdown link is a direct defect. A missing path in prose or code is a candidate because the file could be an input supplied later, a generated output, a fixture, or a path relative to another working directory. The separate path review lists ambiguous matches, placeholders, globs, shell variables, and other paths that cannot be resolved reliably. Path checks are summarized by status. A successful existence check does not establish that the target is the correct resource or that the intended working directory was used. The scanner cannot reliably identify arbitrary extensionless filenames, dynamically constructed paths, every Markdown syntax, or all examples. URLs and heading anchors require separate checks where relevant.

For a repair, investigate each missing path using the current repository layout, callers, and available migration history. If the resource moved, update the instruction to its verified replacement. If it was intentionally deleted and no longer serves the procedure, remove the obsolete dependency and rewrite or remove the corresponding action so the skill works independently of it. Update related route links, prerequisites, commands, verification steps, and expected outputs as needed. When the required behavior still needs that resource, find a supported way to accomplish it using the current system or report the missing prerequisite. Preserve intentional runtime inputs, outputs, examples, and historical references where applicable. Do not discard an operational requirement just because its old path is missing.

### 4. Review the content under each section

Check whether the skill being audited appropriately delegates self-contained investigations, independent reviews, or other substantial work. Flag missing or unnecessary delegation; in repair mode, add or simplify explicit delegation instructions while preserving the skill’s approval gates and conversation-dependent decisions. Use harness-neutral language with a direct-execution fallback.

For flat skills and reference procedures:

- **Purpose:** State the concrete job, intended result, and boundaries. A flat skill's description supplies activation; a reference relies on the parent router and should not invent independent invocation behavior.
- **Inputs and prerequisites:** Identify required information, environment, tools, permissions, and dependencies. Explain how to obtain missing inputs or when work must stop. Verify paths and commands against current evidence.
- **Procedure:** Give executable actions, decision criteria, and ordering where sequence matters. Put gotchas before the affected action. Cover meaningful branches, partial failures, and recovery where relevant. Separate routine steps from decisions that require judgment.
- **Verification:** Define concrete checks for the result, including a normal case and an applicable failure or edge case. Distinguish static inspection from execution. Keep generated verification artifacts outside the package unless they are intended fixtures.
- **Output:** State deliverables, their location or shape when important, and what findings, limitations, or unresolved work to report.

For router entrypoints:

- **Purpose:** Define the common domain and outcomes without duplicating every routed procedure.
- **When to use:** Explain activation, exclusions, and distinguishing cues relative to neighboring skills. Keep this consistent with the frontmatter description.
- **Shared rules:** Hold requirements that apply across routes, including common prerequisites, permissions, and failure handling where relevant. Move route-specific details to their procedures.
- **Routes:** Link each procedure directly and say exactly when to load it. Explain precedence or combined use when requests overlap. Check that each route leads to a complete procedure, and that procedures rely only on context supplied by the router or their own inputs.
- **Output:** Define common reporting expectations; leave route-specific artifacts in their procedures.

Check both kinds for contradictions, vague directions, duplicated instructions, unsupported claims, stale dependencies, and unnecessary context. Read relevant scripts to verify that their documented inputs, side effects, errors, and outputs match their behavior. A nonempty section is not proof of useful content. Do not treat placeholders such as TODO as completed instructions.

### 5. Audit automation coverage

Apply Skill Builder's repeatable-work requirement to every existing procedure and supporting command. Identify discovery, filtering, parsing, generation, formatting, transformations, file operations, validation, and objective verification that the model currently performs manually or reimplements on each invocation. Read existing helpers and shared commands to identify what is already automated, what can be extended or reused, and what still requires contextual judgment. Treat missing practical automation as a finding even when the skill's Markdown is structurally valid.

In repair mode, implement or extend the appropriate tested helper for deterministic work within the authorized scope. Replace repetitive instructions with the invocation, explicit inputs, expected output, and handling of errors or uncertain results. Reuse existing commands and templates when sufficient. Keep authorization decisions and interpretation of ambiguous evidence in the model. Verify the helper's normal and failure behavior and preserve the existing skill's purpose, prerequisites, permissions, and outputs. For an audit, report concrete automation opportunities and explain any meaningful repeatable work that cannot practically be scripted.

### 6. Check script placement, names, and tests

Apply Skill Builder's script layout. The audit reports, with a suggested path where one is clear:

- Code in `scripts/` that the instructions never run or that only defines code to import. It belongs in `scripts/supp/`.
- Commands inside `scripts/supp/`, and code in any other subdirectory of `scripts/`.
- A command whose name differs from the reference procedure that runs it in a router, or from the skill directory in a flat skill. Hyphens become underscores.
- A procedure that does not run its same-named script, and several scripts competing for one procedure.

Confirm each finding against the callers. A script that no instruction mentions may be a helper, an undocumented command, or obsolete. In repair mode, move helpers to `scripts/supp/`, creating the directory only when a helper needs it. Rename a mismatched command after its reference procedure or flat skill directory, combine several commands for one procedure as subcommands, and give procedures that share a command their own same-named commands over shared code in `scripts/supp/`. Update imports, tests, documented invocations, and callers in other skills, then rerun the tests of every skill that imports the moved code.

Use the script's shared Builder test-layout checks to identify Python test files or embedded test functions, unittest cases, and test runners outside the owning skill's scripts/tests directory. Keep regression tests in files named test_<name>.py. The inspection parses sources without importing or executing them. Naming and conventional AST patterns identify candidates; review unconventional or aliased test frameworks separately. Confirm that runtime validation remains in the helper and that extracted regression cases can import and exercise it.

For an authorized repair, move misplaced files or extract embedded cases into the test directory. Preserve test-only fixtures and setup, update path calculations and imports for the new location, and correct documented invocations or links. Avoid introducing a test suite for a procedure with no executable behavior. Run discovery for every affected skill in isolation so sibling helper module names cannot collide. Report any unresolved extraction decisions.

### 7. Repair against established intent

For an audit, report the proposed changes without writing. For an authorized repair, map existing material into the correct sections before adding prose; preserve useful examples as H3 subsections. For a flat-to-router or router-to-flat migration, account for every existing mode and every moved instruction, and update affected resource links.

Add missing section content from the verified behavior and established requirements. Use `None required.` only after determining that the section genuinely does not apply; do not use it to hide uncertainty, unfinished work, or a missing core procedure. Ask about consequential unresolved behavior through the session's available interface. Reuse decisions already supplied and continue independent repairs while awaiting missing information.

Use Builder's structured section renderer to generate the standard headings, then make a targeted edit to the existing file; the creation command intentionally refuses to overwrite differing files. Do not mechanically append empty headings or fabricate procedure content. If a repair requires a new capability or a contested activation boundary, use Skill Builder to establish that design, then resume the audit. Record unresolved findings rather than silently changing the job.

## Verification

Rerun the audit over the changed package and review every remaining finding and unresolved path candidate. Search for confirmed obsolete path variants and check that revised instructions work without the removed dependencies. Check the classified entrypoint and every procedure against the selected outline. Supporting documents can retain their own format when their role is confirmed; account for those findings or exclude their exact paths on the final scan, reporting the exclusion. Retain exclusions for deliberate supporting documents, not broken procedures.

Use Builder's `--check` for targeted verification with `kind`, `name`, `skills_dir`, and the explicit entrypoint `layout`; references instead use `kind: reference` and their filename stem. Run `skills-ref validate <skill-directory>` when available for full YAML conformance. Check syntax and exercise normal and failure cases for changed scripts with isolated inputs. Confirm that deterministic operations and objective checks identified during the automation review are handled by tested helpers or existing commands, and account for any remaining manual work. Review the diff to confirm preserved permissions, prerequisites, outputs, and unrelated user work.

Evaluate activation with a representative request, indirect phrasing, and a near miss. Check the actual result with a representative task and an applicable edge case. Use a clean target-client session and its loading trace when available to verify discovery and route selection. Otherwise label activation and routing review as static. Scale execution to the change; do not run side-effecting procedures merely to validate headings.

The audit command is always read-only and prints JSON. Exit `0` means its static checks found no defects, `1` means findings or an incomplete scan, and `2` means invalid input. A clean static report alone does not establish content quality or successful runtime behavior.

## Output

Report the selected scope, mode, and each file's confirmed role. Summarize structural findings, content-quality findings, automation opportunities or completed script improvements, and repairs by path. Explain how missing sections were filled, and account for meaningful instructions moved during restructuring.

State which static checks, script executions, activation checks, and output checks actually ran. List remaining ambiguities, skipped or excluded resources, supporting-document exceptions, and unverified runtime behavior. For an audit, provide actionable proposed repairs. For a repair, report the resulting behavior and remaining work without claiming that all existing skills were migrated.
