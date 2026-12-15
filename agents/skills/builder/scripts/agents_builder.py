"""Create and check AGENTS.md files and their parent navigation links."""

import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True

from builder_io import (
    BuildError, Changes, bullet_section, command, inside, lines, links_to,
    prose_lines, read_text, relative_link, require_text, single_line,
)


def preferences():
    return require_text(Path(__file__).resolve().parent.parent / "assets/preferences.md").strip()


def root_standards():
    asset = Path(__file__).resolve().parent.parent / "assets/root-standards.md"
    return [line[2:] for line in require_text(asset).splitlines() if line.startswith("- ")]


def render(spec, at_root=False):
    title = single_line(spec.get("title"), "title")
    navigation = lines(spec.get("navigation", []), "navigation")
    standards = lines(spec.get("standards", []), "standards")
    if at_root:
        baseline = root_standards()
        standards = baseline + [item for item in standards if item not in baseline]
    if not navigation and not standards:
        raise BuildError("Include navigation or standards guidance")
    sections = [f"# {title}"]
    if navigation:
        sections.append(bullet_section("Navigation", navigation))
    if standards:
        sections.append(bullet_section("Standards", standards))
    if at_root:
        sections.append(preferences())
    return "\n\n".join(sections) + "\n"


def ancestors(root, child):
    directory = child.parent.parent
    while directory == root or root in directory.parents:
        yield directory / "AGENTS.md"
        directory = directory.parent


def add_navigation_link(text, ancestor, child, summary):
    if links_to(text, ancestor, child):
        return text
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
    return before + addition.replace("\n", newline) + newline + after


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
        targets[path] = render(spec, at_root=directory == plan.root)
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


def check_agents(root, directory):
    path = inside(root, directory) / "AGENTS.md"
    text = require_text(path)
    if not text.startswith("# "):
        raise BuildError(f"Start with a Markdown H1: {path}")
    headings = [(index, line.strip()) for index, line in prose_lines(text) if re.match(r"^##\s", line)]
    sections = [heading for _, heading in headings]
    allowed = {"## Navigation", "## Standards"}
    at_root = path.parent == root
    if at_root:
        allowed.add("## Preferences")
    if not sections or any(section not in allowed for section in sections) or len(set(sections)) != len(sections):
        raise BuildError(f"Use Navigation and/or Standards; Preferences belongs only in root AGENTS.md: {path}")
    if at_root:
        if "## Standards" not in sections:
            raise BuildError(f"Missing root Standards section: {path}")
        index = sections.index("## Standards")
        start = headings[index][0]
        end = headings[index + 1][0] if index + 1 < len(headings) else len(text.splitlines())
        bullets = {line.strip()[2:] for _, line in prose_lines("\n".join(text.splitlines()[start:end])) if line.strip().startswith("- ")}
        missing = [item for item in root_standards() if item not in bullets]
        if missing:
            raise BuildError(f"Missing shared root standards in {path}: {'; '.join(missing)}")
        if "## Preferences" not in sections:
            raise BuildError(f"Missing root Preferences section: {path}")
        index = sections.index("## Preferences")
        start = headings[index][0]
        end = headings[index + 1][0] if index + 1 < len(headings) else len(text.splitlines())
        actual = "\n".join(text.splitlines()[start:end]).strip()
        if actual != preferences():
            raise BuildError(f"Root Preferences differ from the shared preferences asset; review the drift: {path}")
    if path.parent != root:
        require_text(root / "AGENTS.md")
        for ancestor in ancestors(root, path):
            parent_text = read_text(ancestor)
            if parent_text is None:
                continue
            if not links_to(parent_text, ancestor, path):
                raise BuildError(f"Missing navigation link to {path} in {ancestor}")
            break


def build(root, spec):
    plan = Changes(root)
    plan_agents(plan, [spec])
    return plan


def check(root, spec):
    check_agents(root, spec.get("directory", "."))


if __name__ == "__main__":
    raise SystemExit(command(__doc__, build, check))
