"""Create and check a workflow router and its ordered phase references."""

import re
import sys

sys.dont_write_bytecode = True

from builder_io import (
    BuildError, Changes, bullet_section, command, inside, lines, markdown_targets,
    prose_lines, relative_link, single_line, slug,
)
from skill_builder import check_entry, check_reference, render_skill, skill_dir


ROUTING = """1. For a start or resume request, select the earliest incomplete phase. If the user names a phase, check its inputs and all required prior approvals before selecting it. Stop and report any missing prerequisite.
2. Load only the selected phase and its assigned procedure. Verify its output for the current run. If the output is already valid and awaits review, present it without rerunning the work.
3. Run one phase by default. Stop at that phase's review gate. When approval must survive the session, record the explicit decision against the phase, run, and verified output version. If the output changes, request review again and recheck dependent work.
4. Stop dependent phases on failure and report the last verified checkpoint. Report completion after final verification and required review."""
PHASE_SECTIONS = ["Inputs", "Domain procedure", "Outputs", "Verification", "Review gate"]


def workflow_dir(root, spec):
    name = slug(spec.get("name"), "name")
    name = slug(name if name.startswith("wf-") else f"wf-{name}", "workflow name")
    return skill_dir(root, spec, name)


def render_phase(phase, path, procedure, title, index):
    inputs = lines(phase.get("inputs", []), "inputs") or ["No additional inputs."]
    outputs = lines(phase.get("outputs"), "outputs")
    verification = lines(phase.get("verification"), "verification")
    if not outputs or not verification:
        raise BuildError(f"Phase {index} needs at least one output and verification check")
    sections = [
        f"# Phase {index} — {title}",
        bullet_section("Inputs", inputs),
        f"## Domain procedure\n\nRead and use the [assigned domain procedure]({relative_link(path, procedure)}).",
        bullet_section("Outputs", outputs),
        bullet_section("Verification", verification),
        "## Review gate\n\n" + single_line(phase.get("review"), "review"),
    ]
    return "\n\n".join(sections) + "\n"


def build(root, spec):
    package = workflow_dir(root, spec)
    phases = spec.get("phases")
    if not isinstance(phases, list) or not phases or not all(isinstance(phase, dict) for phase in phases):
        raise BuildError("phases must be a nonempty list of phase objects")
    plan = Changes(root)
    links = []
    names = set()
    for index, phase in enumerate(phases, 1):
        name = slug(phase.get("name"), "phase name")
        if name in names:
            raise BuildError(f"Duplicate phase name: {name}")
        names.add(name)
        title = single_line(phase.get("title"), "phase title")
        path = inside(root, str((package / "references" / f"phase-{index}-{name}.md").relative_to(root)))
        procedure = inside(root, phase.get("procedure"))
        if package == procedure or package in procedure.parents:
            raise BuildError(f"Phase {index} must point to a separate domain procedure")
        if not check_dependency(procedure):
            raise BuildError(f"Phase {index} needs an existing Markdown procedure: {procedure}")
        label = title.replace("\\", "\\\\").replace("[", r"\[").replace("]", r"\]")
        links.append(f"{index}. [{label}](references/{path.name})")
        plan.file(path, render_phase(phase, path, procedure, title, index))
    instructions = "## Phases\n\n" + "\n".join(links) + "\n\n## Choose a phase\n\n" + ROUTING
    entry = inside(root, str((package / "SKILL.md").relative_to(root)))
    plan.file(entry, render_skill(package.name, spec.get("description"), spec.get("title"), instructions))
    return plan


def check_dependency(procedure):
    return procedure.suffix == ".md" and procedure.is_file() and bool(procedure.read_text(encoding="utf-8").strip())


def check(root, spec):
    package = workflow_dir(root, spec)
    entry = inside(root, str((package / "SKILL.md").relative_to(root)))
    router = check_entry(entry)
    phase_links = [link for link in markdown_targets(router) if link.startswith("references/phase-")]
    if not phase_links:
        raise BuildError(f"No phase links in {entry}")
    for index, link in enumerate(phase_links, 1):
        if not re.fullmatch(rf"references/phase-{index}-[a-z0-9]+(?:-[a-z0-9]+)*\.md", link):
            raise BuildError(f"Invalid or out-of-order phase link: {link}")
        path = inside(root, str((package / link).relative_to(root)))
        phase = check_reference(path)
        headings = [(line_number, line.strip()[3:]) for line_number, line in prose_lines(phase) if line.startswith("## ")]
        if [heading for _, heading in headings] != PHASE_SECTIONS:
            raise BuildError(f"Expected sections in {path}: {', '.join(PHASE_SECTIONS)}")
        procedure_section = "\n".join(phase.splitlines()[headings[1][0] + 1:headings[2][0]])
        procedures = list(markdown_targets(procedure_section))
        if len(procedures) != 1:
            raise BuildError(f"Expected one domain procedure link in {path}")
        target = (path.parent / procedures[0]).resolve()
        if root not in target.parents or package in target.parents or not check_dependency(target):
            raise BuildError(f"Invalid domain procedure in {path}: {procedures[0]}")


if __name__ == "__main__":
    raise SystemExit(command(__doc__, build, check))
