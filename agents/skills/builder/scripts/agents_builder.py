"""Create and check AGENTS.md files and their parent navigation links."""

import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent / "supp"))

from builder_io import (
    BuildError, Changes, command, inside, lines, links_to,
    prose_lines, read_text, relative_link, require_text, single_line, markdown_targets,
)


SECTIONS = ("Navigation", "Standards")
NONE_REQUIRED = "None required."


def section_content(items):
    if not items or items == [NONE_REQUIRED]:
        return NONE_REQUIRED
    if NONE_REQUIRED in items:
        raise BuildError("None required. must be the only content of an inapplicable section")
    return "\n".join(f"- {item}" for item in items)


def section_blocks(text):
    headings = [(index, line.rstrip()) for index, line in prose_lines(text)
                if re.match(r"^ {0,3}#{1,6}\s", line)]
    source = text.splitlines()
    for position, (start, heading) in enumerate(headings):
        stop = headings[position + 1][0] if position + 1 < len(headings) else len(source)
        yield heading, start, source[start + 1:stop]


def outline_issues(text):
    """Report every objective defect in the repository AGENTS.md outline."""
    blocks = list(section_blocks(text))
    issues = []
    titles = [heading for heading, _, _ in blocks if heading.startswith("# ")]
    if len(titles) != 1 or not re.match(r"^# \S", text):
        issues.append({"message": "Expected exactly one Markdown H1 on line one"})
    expected = ["## " + section for section in SECTIONS]
    actual = [heading for heading, _, _ in blocks if heading.startswith("## ")]
    for heading in expected:
        count = actual.count(heading)
        if count == 0:
            issues.append({"message": "Missing required section", "section": heading[3:]})
        elif count > 1:
            issues.append({"message": "Duplicate required section", "section": heading[3:]})
    for heading, start, body in blocks:
        if heading.startswith("# "):
            if any(line.strip() for line in body):
                issues.append({"message": "Place guidance under Navigation or Standards", "line": start + 1})
            continue
        if heading not in expected:
            issues.append({"message": "Unexpected heading", "heading": heading, "line": start + 1})
            continue
        content = [(start + offset + 2, line) for offset, line in enumerate(body) if line.strip()]
        if not content:
            issues.append({"message": "Empty section; use guidance bullets or None required.", "section": heading[3:]})
        elif [line for _, line in content] == [NONE_REQUIRED]:
            continue
        else:
            for number, line in content:
                if line.strip() in (NONE_REQUIRED, "- " + NONE_REQUIRED):
                    issues.append({"message": "None required. must stand alone as plain text", "section": heading[3:], "line": number})
                elif not re.fullmatch(r"- \S.*", line) or line != line.rstrip():
                    issues.append({"message": "Use one complete guidance bullet per source line", "section": heading[3:], "line": number})
    if sorted(actual) == sorted(expected) and actual != expected:
        issues.append({"message": "Sections are out of order", "expected": list(SECTIONS)})
    if len(blocks) == 3 and all([line for line in body if line.strip()] == [NONE_REQUIRED]
                                for _, _, body in blocks[1:]):
        issues.append({"message": "Include at least one navigation or standards instruction"})
    return issues


def render(spec):
    title = single_line(spec.get("title"), "title")
    sections = [f"# {title}"]
    for heading in SECTIONS:
        items = lines(spec.get(heading.lower(), []), heading.lower())
        sections.append(f"## {heading}\n\n{section_content(items)}")
    text = "\n\n".join(sections) + "\n"
    issues = outline_issues(text)
    if issues:
        raise BuildError("; ".join(issue["message"] for issue in issues))
    return text


def navigation_text(text):
    return "\n".join(line for heading, _, body in section_blocks(text)
                     if heading == "## Navigation" for line in body)


def ancestors(root, child):
    directory = child.parent.parent
    while directory == root or root in directory.parents:
        yield directory / "AGENTS.md"
        directory = directory.parent


def add_navigation_link(text, ancestor, child, summary):
    if links_to(navigation_text(text), ancestor, child):
        return ensure_standards(text)
    relative_directory = child.parent.relative_to(ancestor.parent).as_posix()
    label = relative_directory.replace("\\", "\\\\").replace("[", r"\[").replace("]", r"\]").replace("`", r"\`")
    entry = f"- [{label}/AGENTS.md]({relative_link(ancestor, child)}) — {summary}"
    headings = [(index, line.strip()) for index, line in prose_lines(text) if re.match(r"^#{1,2}\s", line)]
    navigation = [index for index, heading in headings if heading == "## Navigation"]
    if len(navigation) > 1:
        raise BuildError(f"Multiple Navigation sections in {ancestor}")
    existing = text.splitlines(keepends=True)
    if navigation:
        start = navigation[0]
        end = next((index for index, _ in headings if index > start), len(existing))
        while end > start + 1 and not existing[end - 1].strip():
            end -= 1
        if [line.strip() for line in existing[start + 1:end] if line.strip()] == [NONE_REQUIRED]:
            existing[start + 1:end] = []
            end = start + 1
        addition = entry
    else:
        end = next((index for index, heading in headings if heading == "## Standards"), len(existing))
        addition = f"## Navigation\n\n{entry}"

    newline = "\r\n" if "\r\n" in text else "\n"
    before = "".join(existing[:end])
    after = "".join(existing[end:])
    if before:
        if not before.endswith(newline):
            before += newline
        if not before.endswith(newline * 2):
            before += newline
    if after and not after.startswith(("\n", "\r\n")):
        after = newline + after
    result = before + addition.replace("\n", newline) + newline + after
    return ensure_standards(result)


def ensure_standards(text):
    # A legacy Navigation-only parent has no recorded local standards.
    # Other structural defects require explicit repair before modifying it.
    if not any(heading == "## Standards" for heading, _, _ in section_blocks(text)):
        newline = "\r\n" if "\r\n" in text else "\n"
        text = text.rstrip() + newline * 2 + "## Standards" + newline * 2 + NONE_REQUIRED + newline
    issues = outline_issues(text)
    if issues:
        raise BuildError("Parent guidance needs structural repair: " +
                         "; ".join(issue["message"] for issue in issues))
    return text


def plan_agents(plan, specs):
    targets = {}
    summaries = {}
    for spec in specs:
        if not isinstance(spec, dict):
            raise BuildError("Each AGENTS.md specification must be an object")
        directory = inside(plan.root, spec.get("directory", "."))
        path = directory / "AGENTS.md"
        if path in targets:
            raise BuildError(f"Duplicate AGENTS.md target: {path}")
        targets[path] = render(spec)
        if directory != plan.root:
            summaries[path] = single_line(spec.get("summary"), "subsystem summary")

    root_agents = plan.root / "AGENTS.md"
    if summaries and root_agents not in targets and not require_text(root_agents).strip():
        raise BuildError(f"Write root guidance before adding subsystem files: {root_agents}")
    # Prepare the final text for every new document before checking existing
    # files. This keeps a second initialization from conflicting with its links.
    existing_updates = {}
    for child, summary in summaries.items():
        for ancestor in ancestors(plan.root, child):
            if ancestor in targets:
                targets[ancestor] = add_navigation_link(targets[ancestor], ancestor, child, summary)
                break
            current = existing_updates[ancestor] if ancestor in existing_updates else plan.current(ancestor)
            if current is not None:
                existing_updates[ancestor] = add_navigation_link(current, ancestor, child, summary)
                break
    for path, text in targets.items():
        plan.file(path, text)
    for path, text in existing_updates.items():
        plan.file(path, text, update=True)


def agents_issues(root, path, text):
    issues = outline_issues(text)
    if path.parent == root:
        return issues
    root_path = root / "AGENTS.md"
    try:
        require_text(root_path)
        for ancestor in ancestors(root, path):
            parent_text = read_text(ancestor)
            if parent_text is None:
                continue
            if not links_to(navigation_text(parent_text), ancestor, path):
                issues.append({"message": "Missing link in nearest parent's Navigation",
                               "parent": str(ancestor.relative_to(root))})
            break
    except (OSError, ValueError) as error:
        issues.append({"message": str(error)})
    return issues


def local_link_issues(path, text, planned=()):
    issues = []
    for destination in markdown_targets(text):
        if not destination or destination.startswith("//") or re.match(r"^[A-Za-z][\w+.-]*:", destination):
            continue
        target = path.parent / destination
        if not target.exists() and target.resolve() not in planned:
            issues.append({"message": "Broken local link", "destination": destination})
    return issues


def check_agents(root, directory):
    path = inside(root, directory) / "AGENTS.md"
    text = require_text(path)
    issues = agents_issues(root, path, text) + local_link_issues(path, text)
    if issues:
        details = [issue["message"] + (": " + issue["section"] if "section" in issue else "")
                   + (" (" + issue["destination"] + ")" if "destination" in issue else "")
                   for issue in issues]
        raise BuildError(f"{path}: " + "; ".join(details))


def build(root, spec):
    plan = Changes(root)
    plan_agents(plan, [spec])
    return plan


def check(root, spec):
    check_agents(root, spec.get("directory", "."))


if __name__ == "__main__":
    raise SystemExit(command(__doc__, build, check))
