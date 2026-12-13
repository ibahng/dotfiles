# Skill Janitor

Audit existing Agent Skills for structural drift, broken references, and unclear activation. In repair mode, correct defects whose intended behavior is established.

## Inputs and scope

Identify the skill or collection, its canonical source, and its supported discovery roots. Audit the `SKILL.md` entrypoints and supporting resources described by Skill Builder. Default to read-only for an audit or review. Apply repairs when requested. For workflow sequencing and human review gates, use Workflow Janitor.

## Procedure

1. **Inventory packages and routes.** Identify discoverable `SKILL.md` entrypoints and the resources they load. Distinguish duplicate skill identities from multiple discovery paths to the same source. Flag any active route that points to an empty or unfinished procedure.
2. **Check format and behavior.** Use `skills-ref validate <skill-directory>` when available or check the entrypoint against the Agent Skills format locally. Verify that `SKILL.md` starts with YAML containing a directory-matching `name` and a meaningful `description`, followed by a blank line and an H1. Check that instruction files under `references/` start with an H1 and omit YAML frontmatter. Resolve direct reference links from the skill root and check that the router explains when to load each procedure. Compare neighboring descriptions for overlap, using representative requests and near misses.
3. **Repair established intent.** If requested, fix formatting or unambiguous links. Preserve activation scope, prerequisites, permissions, and outputs. Flag incomplete procedures, contested activation boundaries, or identity changes that require a coordinated rename. Use Skill Builder for substantive authoring and Cascade for a requested identity rename.

## Verification and result

Run `python3 "/path/to/janitor/scripts/skill_audit.py" --root "/path/to/repository" --scope ".agents/skills"` to check packages, duplicate names, router resource links, and referenced procedure openings. Select the repository's actual skill directory. The command reuses Builder structural checks. Run `skills-ref validate` when available for full YAML conformance, and review activation and procedural behavior separately.

Recheck affected entrypoints, router branches, and resource links. Test an ordinary request and a near miss when activation is affected. Check changed commands or scripts using isolated inputs where appropriate. Report findings and repairs by path, including which checks were static and which ran in the target client.

## Example

A support skill points to `references/triage.md`, but the procedure moved to `references/incident-triage.md`. Verify that the target is the same procedure, repair the link if requested, and check that triage requests still select it. If the new file performs a different job, report the routing gap for authoring.
