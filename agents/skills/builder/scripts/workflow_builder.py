"""Create and validate workflow routers and their ordered phase references."""

import os
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent / "supp"))

from builder_io import (
    BuildError, Changes, bullet_section, command, inside, lines, links_to, markdown_targets,
    prose_lines, relative_link, require_text, single_line, slug,
)
from script_layout import layout_issues, package_contents
from skill_builder import check_entry, check_reference, render_skill, skill_dir


ROUTING = """1. For a start or resume request, select the earliest incomplete phase. If the user names a phase, check its inputs and all required prior approvals before selecting it. Stop and report any missing prerequisite.
2. Load only the selected phase and its assigned procedure. Verify its output for the current run. If the output is already valid but awaits review, present it without rerunning the work.
3. Run one phase by default. Present its verified output and stop at any required review gate. A request to continue through several phases may change the pace; all required reviews still apply. When approval must survive the session, record the explicit decision against the phase, run, and verified output version. If the output changes or approval cannot be verified, request review again and recheck dependent work.
4. Stop dependent phases on failure and report the last verified checkpoint and what is needed to resume. Revalidate or rerun dependent work when its inputs change. Report completion after final verification and required review."""
ROUTER_SECTIONS = ("Phases", "Choose a phase")
PHASE_SECTIONS = ("Inputs", "Domain procedure", "Outputs", "Verification", "Review gate")
NONE_REQUIRED = "None required."
PHASE_FILENAME = re.compile(r"phase-([1-9]\d*)-([a-z0-9]+(?:-[a-z0-9]+)*)\.md")
PHASE_LINK = re.compile(r"([1-9]\d*)\. \[((?:\\.|[^\\\]])+)\]\(references/(phase-[^/()]+\.md)\)")


def workflow_dir(root, spec):
    name = slug(spec.get("name"), "name")
    name = slug(name if name.startswith("wf-") else f"wf-{name}", "workflow name")
    return skill_dir(root, spec, name)


def phase_title(title, index):
    return f"# Phase {index} — {title}"


def phase_link(title, filename, index):
    label = title.replace("\\", "\\\\").replace("[", r"\[").replace("]", r"\]")
    return f"{index}. [{label}](references/{filename})"


def procedure_instruction(path, procedure):
    return f"Read and use the [assigned domain procedure]({relative_link(path, procedure)})."


def bullet_values(content):
    if content == NONE_REQUIRED:
        return []
    values = []
    for line in content.splitlines():
        if not re.fullmatch(r"- \S.*", line) or line != line.rstrip():
            raise BuildError("Use one nonempty guidance bullet per source line")
        value = line[2:]
        if value in (NONE_REQUIRED, "No additional inputs."):
            raise BuildError("Use the plain-text None required. marker only for an inapplicable input section")
        values.append(value)
    if not values:
        raise BuildError("Expected at least one guidance bullet")
    return values


def render_phase(phase, path, procedure, title, index):
    inputs = lines(phase.get("inputs", []), "inputs")
    outputs = lines(phase.get("outputs"), "outputs")
    verification = lines(phase.get("verification"), "verification")
    if not outputs or not verification:
        raise BuildError(f"Phase {index} needs at least one output and verification check")
    if inputs in ([], [NONE_REQUIRED]):
        input_section = f"## Inputs\n\n{NONE_REQUIRED}"
    else:
        input_section = bullet_section("Inputs", inputs)
    sections = [
        phase_title(title, index),
        input_section,
        f"## Domain procedure\n\n{procedure_instruction(path, procedure)}",
        bullet_section("Outputs", outputs),
        bullet_section("Verification", verification),
        "## Review gate\n\n" + single_line(phase.get("review"), "review"),
    ]
    return "\n\n".join(sections) + "\n"


def section_blocks(text, expected):
    """Return section content and all objective heading/order defects."""
    source = text.splitlines()
    headings = [(index, line.rstrip("\r\n")) for index, line in prose_lines(text)
                if re.match(r"^ {0,3}#{1,6}\s", line)]
    issues = []
    h1s = [heading for _, heading in headings if heading.startswith("# ")]
    if len(h1s) != 1 or not headings or not headings[0][1].startswith("# "):
        issues.append({"message": "Expected exactly one H1 before the sections"})
    actual = [heading[3:] for _, heading in headings if heading.startswith("## ")]
    for name in expected:
        count = actual.count(name)
        if count == 0:
            issues.append({"message": "Missing required section", "section": name})
        elif count > 1:
            issues.append({"message": "Duplicate required section", "section": name})
    if sorted(actual) == sorted(expected) and actual != list(expected):
        issues.append({"message": "Sections are out of order", "expected": list(expected)})
    blocks = {}
    for position, (start, heading) in enumerate(headings):
        stop = headings[position + 1][0] if position + 1 < len(headings) else len(source)
        content = "\n".join(source[start + 1:stop]).strip("\n")
        if heading.startswith("# "):
            if content.strip():
                issues.append({"message": "Place instructions inside the standard sections", "line": start + 1})
            continue
        if not heading.startswith("## ") or heading[3:] not in expected:
            issues.append({"message": "Unexpected heading", "heading": heading, "line": start + 1})
            continue
        name = heading[3:]
        blocks.setdefault(name, content)
        if not content.strip():
            issues.append({"message": "Empty section", "section": name, "line": start + 1})
    return blocks, issues


def dependency_error(root, package, procedure):
    """A phase must delegate to a valid external skill entry or routed reference."""
    try:
        procedure = inside(root, str(procedure.relative_to(root)))
        if package == procedure or package in procedure.parents:
            raise BuildError("Procedure must be outside the workflow package")
        if procedure.suffix != ".md":
            raise BuildError("Procedure must be a Markdown skill entrypoint or reference")
        owner = next((parent for parent in procedure.parents if (parent / "SKILL.md").is_file()), None)
        if owner is None or owner == root or root not in owner.parents:
            raise BuildError("Procedure must belong to an external skill with SKILL.md")
        if owner.name.startswith("wf-"):
            raise BuildError("A domain procedure must belong to a non-workflow skill")
        slug(owner.name, "domain skill name")
        owner_text = check_entry(owner / "SKILL.md")
        if not re.search(r"^# [^\n]+\n+\s*\S", owner_text, re.M):
            raise BuildError("Domain skill entrypoint has no instructions")
        if procedure != owner / "SKILL.md":
            if procedure.parent != owner / "references":
                raise BuildError("Procedure must be SKILL.md or a direct references/*.md procedure")
            check_reference(procedure)
            if not links_to(owner_text, owner / "SKILL.md", procedure):
                raise BuildError("Domain skill does not directly route to this procedure")
        return None
    except (OSError, ValueError, RuntimeError) as error:
        return str(error)


def router_issues(text):
    blocks, issues = section_blocks(text, ROUTER_SECTIONS)
    entries = []
    names = set()
    for index, row in enumerate(blocks.get("Phases", "").splitlines(), 1):
        match = PHASE_LINK.fullmatch(row)
        if not match:
            issues.append({"message": "Expected one numbered direct phase link per line", "entry": row})
            continue
        number, label, filename = match.groups()
        parsed = PHASE_FILENAME.fullmatch(filename)
        if not parsed:
            issues.append({"message": "Invalid phase filename", "filename": filename})
            continue
        file_number, name = parsed.groups()
        if number != str(index) or file_number != str(index):
            issues.append({"message": "Phase numbering or order is incorrect", "filename": filename, "expected": index})
        if name in names:
            issues.append({"message": "Duplicate phase name", "name": name})
        if len(name) > 64:
            issues.append({"message": "Phase name exceeds 64 characters", "name": name})
        names.add(name)
        entries.append((filename, label, row, int(file_number)))
    if not entries:
        issues.append({"message": "Router must link to at least one phase"})
    if blocks.get("Choose a phase") != ROUTING:
        issues.append({"message": "Missing or modified standard phase selection, review, and recovery rules",
                       "section": "Choose a phase"})
    return entries, issues


def phase_issues(root, package, path, text, index):
    blocks, issues = section_blocks(text, PHASE_SECTIONS)
    first = text.splitlines()[0] if text.splitlines() else ""
    match = re.fullmatch(rf"# Phase {index} — (\S.*)", first)
    title = match[1] if match else None
    if title is None:
        issues.append({"message": "Phase H1 must match the phase number and contain a title", "expected": index})
    for section in ("Inputs", "Outputs", "Verification"):
        if section not in blocks or not blocks[section].strip():
            continue
        try:
            values = bullet_values(blocks[section])
            if section != "Inputs" and not values:
                raise BuildError("At least one concrete item is required")
        except ValueError as error:
            issues.append({"message": str(error), "section": section})
    if "Review gate" in blocks and blocks["Review gate"].strip():
        try:
            single_line(blocks["Review gate"], "review gate")
            if blocks["Review gate"].startswith(("- ", "# ")):
                raise BuildError("Review gate must be a single rule or None required.")
        except ValueError as error:
            issues.append({"message": str(error), "section": "Review gate"})
    if "Domain procedure" in blocks:
        content = blocks["Domain procedure"]
        links = list(markdown_targets(content))
        if len(links) != 1:
            issues.append({"message": "Expected exactly one domain procedure link", "section": "Domain procedure"})
        else:
            try:
                target = (path.parent / links[0]).resolve()
                error = dependency_error(root, package, target)
            except (OSError, ValueError, RuntimeError) as exc:
                error = str(exc)
            if error:
                issues.append({"message": "Invalid domain procedure: " + error, "destination": links[0]})
            elif content != procedure_instruction(path, target):
                issues.append({"message": "Use the standard relative domain procedure instruction",
                               "destination": links[0]})
    return title, issues


def resource_directories(root, package, spec):
    for name in lines(spec.get("resources", []), "resources"):
        if name not in ("scripts", "assets"):
            raise BuildError("Workflow resources may be scripts or assets; references are generated")
        yield inside(root, str((package / name).relative_to(root)))


def reference_inventory(root, package, required=True):
    references = package / "references"
    files = set()
    findings = []

    def report_error(error):
        findings.append({"path": references, "message": str(error)})

    try:
        inside(root, str(references.relative_to(root)))
        if not references.exists() and not required:
            return files, findings
        if not references.is_dir():
            raise BuildError("Missing or invalid workflow references directory")
        for directory, dirs, names in os.walk(references, followlinks=False, onerror=report_error):
            parent = Path(directory)
            for name in dirs:
                if (parent / name).is_symlink():
                    findings.append({"path": parent / name, "message": "Symlinked reference directory is not supported"})
            for name in names:
                path = parent / name
                if path.suffix.lower() == ".md":
                    files.add(path)
    except (OSError, ValueError) as error:
        report_error(error)
    return files, findings


def build(root, spec):
    package = workflow_dir(root, spec)
    phases = spec.get("phases")
    if not isinstance(phases, list) or not phases or not all(isinstance(phase, dict) for phase in phases):
        raise BuildError("phases must be a nonempty list of phase objects")
    plan = Changes(root)
    for directory in resource_directories(root, package, spec):
        plan.directory(directory)
    links = []
    names = set()
    planned_phases = set()
    for index, phase in enumerate(phases, 1):
        name = slug(phase.get("name"), "phase name")
        if name in names:
            raise BuildError(f"Duplicate phase name: {name}")
        names.add(name)
        title = single_line(phase.get("title"), "phase title")
        path = inside(root, str((package / "references" / f"phase-{index}-{name}.md").relative_to(root)))
        procedure = inside(root, phase.get("procedure"))
        error = dependency_error(root, package, procedure)
        if error:
            raise BuildError(f"Phase {index}: {error}")
        text = render_phase(phase, path, procedure, title, index)
        _, issues = phase_issues(root, package, path, text, index)
        if issues:
            raise BuildError(f"Phase {index}: " + "; ".join(issue["message"] for issue in issues))
        links.append(phase_link(title, path.name, index))
        plan.file(path, text)
        planned_phases.add(path)
    existing, findings = reference_inventory(root, package, required=False)
    if findings:
        raise BuildError("; ".join(item["message"] for item in findings))
    unexpected = existing - planned_phases
    if unexpected:
        raise BuildError("Existing unlinked references require review: " + ", ".join(str(path) for path in sorted(unexpected)))
    instructions = "## Phases\n\n" + "\n".join(links) + "\n\n## Choose a phase\n\n" + ROUTING
    entry = inside(root, str((package / "SKILL.md").relative_to(root)))
    router = render_skill(package.name, spec.get("description"), spec.get("title"), instructions)
    _, issues = router_issues(router)
    if issues:
        raise BuildError("; ".join(issue["message"] for issue in issues))
    plan.file(entry, router)
    return plan


def workflow_issues(root, package):
    """Collect all structural and dependency findings, with their own source paths."""
    findings = []

    def add(path, issues):
        findings.extend({"path": path, **issue} for issue in issues)

    entry = package / "SKILL.md"
    try:
        slug(package.name, "workflow name")
        if not package.name.startswith("wf-"):
            raise BuildError("Workflow directory name must begin with wf-")
        entry = inside(root, str(entry.relative_to(root)))
        text = require_text(entry)
    except (OSError, ValueError) as error:
        add(entry, [{"message": str(error)}])
        text = None
    entries = []
    if text is not None:
        try:
            check_entry(entry)
        except (OSError, ValueError) as error:
            add(entry, [{"message": str(error)}])
        entries, issues = router_issues(text)
        add(entry, issues)
    linked = {}
    for filename, _, row, index in entries:
        linked.setdefault(filename, (row, index))
    references = package / "references"
    files, inventory_findings = reference_inventory(root, package)
    findings.extend(inventory_findings)
    for filename in linked:
        if references / filename not in files:
            add(entry, [{"message": "Missing linked phase file", "destination": "references/" + filename}])
    for path in sorted(files):
        parsed = PHASE_FILENAME.fullmatch(path.name)
        if path.parent != references or path.name not in linked:
            add(path, [{"message": "Unlinked reference; every workflow phase must be directly linked from the router"}])
        if not parsed:
            add(path, [{"message": "Invalid phase filename; expected phase-<number>-<name>.md"}])
            continue
        number, _ = parsed.groups()
        try:
            inside(root, str(path.relative_to(root)))
            text = require_text(path)
        except (OSError, ValueError) as error:
            add(path, [{"message": str(error)}])
            continue
        try:
            check_reference(path)
        except (OSError, ValueError) as error:
            add(path, [{"message": str(error)}])
        title, issues = phase_issues(root, package, path, text, int(number))
        add(path, issues)
        if path.parent == references and path.name in linked and title is not None:
            row, index = linked[path.name]
            if row != phase_link(title, path.name, index):
                add(entry, [{"message": "Router phase label must match the phase title", "destination": "references/" + path.name}])
    findings.extend(layout_issues(package, *package_contents(package), "workflow"))
    return findings


def check(root, spec):
    package = workflow_dir(root, spec)
    findings = workflow_issues(root, package)
    for directory in resource_directories(root, package, spec):
        if not directory.is_dir():
            findings.append({"path": directory, "message": "Missing requested resource directory"})
    if findings:
        raise BuildError("\n".join(f"{item['path']}: {item['message']}" +
                                   (f" ({item['section']})" if "section" in item else "")
                                   for item in findings))


if __name__ == "__main__":
    raise SystemExit(command(__doc__, build, check))
