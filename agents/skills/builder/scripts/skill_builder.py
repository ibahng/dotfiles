"""Create or check a standalone Agent Skill or a reference in an existing skill."""

import ast
import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent / "supp"))

from builder_io import (
    BuildError, Changes, command, inside, lines, links_to, markdown_targets,
    require_text, single_line, slug, prose_lines,
)

from python_tests import check_script_tests, contains_tests
from script_layout import (
    SCRIPT_SUFFIXES, check_script_layout, describe, has_main_guard, is_import_only,
    layout_issues, package_contents, script_stem,
)


# These outlines are local authoring conventions, not Agent Skills format rules.
OUTLINES = {
    "flat": ("Purpose", "Inputs and prerequisites", "Procedure", "Verification", "Output"),
    "router": ("Purpose", "When to use", "Shared rules", "Routes", "Output"),
    "reference": ("Purpose", "Inputs and prerequisites", "Procedure", "Verification", "Output"),
}


def outline_kind(spec):
    if spec.get("kind", "skill") == "reference":
        if "layout" in spec:
            raise BuildError("References have their own outline; omit layout")
        return "reference"
    layout = spec.get("layout")
    if layout not in ("flat", "router"):
        raise BuildError("Skill entries require layout: flat or router")
    return layout


def outline_issues(text, layout):
    """Return all mechanically testable outline defects for Builder and Janitor."""
    headings = [(index, line.rstrip()) for index, line in prose_lines(text)
                if re.match(r"^#{1,2}\s", line)]
    expected = ["## " + title for title in OUTLINES[layout]]
    issues = []
    h1s = [heading for _, heading in headings if heading.startswith("# ")]
    actual = [heading for _, heading in headings if heading.startswith("## ")]
    if len(h1s) != 1 or not headings or not headings[0][1].startswith("# "):
        issues.append({"message": "Expected exactly one H1 before the required sections"})
    for heading in expected:
        count = actual.count(heading)
        if count == 0:
            issues.append({"message": "Missing required section", "section": heading[3:]})
        elif count > 1:
            issues.append({"message": "Duplicate required section", "section": heading[3:]})
    for heading in dict.fromkeys(actual):
        if heading not in expected:
            issues.append({"message": "Unexpected H2 section; move its content into the standard outline", "section": heading[3:]})
    if sorted(actual) == sorted(expected) and actual != expected:
        issues.append({"message": "Sections are out of order", "expected": list(OUTLINES[layout])})
    all_lines = text.splitlines()
    for position, (start, heading) in enumerate(headings):
        if not heading.startswith("## "):
            continue
        stop = headings[position + 1][0] if position + 1 < len(headings) else len(all_lines)
        content = "\n".join(all_lines[start + 1:stop]).strip()
        if not content:
            issues.append({"message": "Empty section; supply content or explicitly state None required.",
                           "section": heading[3:], "line": start + 1})
    routes = [link for link in markdown_targets(text) if link.startswith("references/")]
    if layout == "flat" and routes:
        issues.append({"message": "Flat skills cannot route to references; use layout: router"})
    if layout == "router":
        route_links = []
        for position, (start, heading) in enumerate(headings):
            if heading == "## Routes":
                stop = headings[position + 1][0] if position + 1 < len(headings) else len(all_lines)
                route_links.extend(link for link in markdown_targets("\n".join(all_lines[start + 1:stop]))
                                   if link.startswith("references/"))
        if not route_links:
            issues.append({"message": "Routes must contain a direct references/ link; review its loading condition"})
    return issues


def check_outline(text, layout):
    issues = outline_issues(text, layout)
    if issues:
        raise BuildError("; ".join(issue["message"] + (": " + issue["section"] if "section" in issue else "")
                                   for issue in issues))


def render_sections(spec, layout):
    if "body" in spec:
        raise BuildError("Use sections instead of body so the script owns the outline")
    sections = spec.get("sections")
    if not isinstance(sections, dict) or set(sections) != set(OUTLINES[layout]):
        raise BuildError(f"sections must contain exactly: {', '.join(OUTLINES[layout])}")
    rendered = []
    for title in OUTLINES[layout]:
        content = sections[title]
        if not isinstance(content, str) or not content.strip():
            raise BuildError(f"Section {title} needs content or an explicit None required")
        rendered.append(f"## {title}\n\n{content.strip()}")
    body = "\n\n".join(rendered)
    check_outline(render_reference(spec.get("title"), body), layout)
    return body


def render_skill(name, description, title, body):
    description = single_line(description, "description")
    if len(description) > 1024:
        raise BuildError("description must be at most 1,024 characters")
    return f"---\nname: {name}\ndescription: {json.dumps(description, ensure_ascii=False)}\n---\n\n{render_reference(title, body)}"


def render_reference(title, body):
    if not isinstance(body, str) or not body.strip():
        raise BuildError("body must contain Markdown instructions")
    return f"# {single_line(title, 'title')}\n\n{body.strip()}\n"


def skill_dir(root, spec, name):
    directory = inside(root, spec.get("skills_dir", ".agents/skills"))
    return inside(root, str((directory / name).relative_to(root)))


def check_entry(path):
    text = require_text(path).replace("\r\n", "\n")
    match = re.match(r"\A---\n(.*?)\n---\n\n(# [^\n]+)\n", text, re.S)
    if not match:
        raise BuildError(f"Expected YAML frontmatter, a blank line, and an H1: {path}")
    fields = match[1]
    name = re.search(r"^name:[ \t]*([^\n]+)$", fields, re.M)
    if not name or name[1].strip().strip("\"'") != path.parent.name:
        raise BuildError(f"Skill name must match its directory: {path}")
    description = re.search(r"^description:[ \t]*(.*(?:\n[ \t]+[^\n]+)*)", fields, re.M)
    value = description[1].strip() if description else ""
    if value.startswith(("|", ">")) and value.splitlines()[0] in ("|", "|-", "|+", ">", ">-", ">+"):
        value = " ".join(line.strip() for line in value.splitlines()[1:])
    if value.startswith('"'):
        try:
            value = json.loads(value)
        except ValueError:
            # A YAML double-quoted scalar may use syntax beyond JSON.
            value = value.strip('"')
    if not isinstance(value, str) or not value.strip(" \t\r\n'\"") or len(value) > 1024:
        raise BuildError(f"Expected a description of 1–1,024 characters: {path}")
    return text


def check_reference(path):
    text = require_text(path)
    if not re.match(r"\A# [^\r\n]+\r?\n\r?\n\S", text):
        raise BuildError(f"Expected an H1, a blank line, and instructions in {path}")
    return text


def select(root, spec):
    package = skill_dir(root, spec, slug(spec.get("name"), "name"))
    kind = spec.get("kind", "skill")
    if kind not in ("skill", "reference"):
        raise BuildError("kind must be skill or reference")
    path = package / "SKILL.md"
    if kind == "reference":
        filename = slug(spec.get("reference"), "reference") + ".md"
        path = package / "references" / filename
    return kind, package, inside(root, str(path.relative_to(root)))


def plan_tests(plan, package, spec):
    tests = spec.get("tests", [])
    if not isinstance(tests, list) or not all(isinstance(test, dict) for test in tests):
        raise BuildError("tests must be a list of objects with filename and content")
    names = set()
    for test in tests:
        filename, content = test.get("filename"), test.get("content")
        if (not isinstance(filename, str) or not re.fullmatch(r"test_[a-z0-9_]+\.py", filename)
                or filename in names):
            raise BuildError("Test filenames must be unique test_<name>.py names without directories")
        if not isinstance(content, str) or not content.strip():
            raise BuildError(f"Test content must be nonempty: {filename}")
        try:
            tree = ast.parse(content, filename=filename)
        except SyntaxError as error:
            raise BuildError(f"Invalid Python test: {filename}: {error}") from error
        if not contains_tests(tree):
            raise BuildError(f"Test script must define tests: {filename}")
        names.add(filename)
        path = inside(plan.root, str((package / "scripts/tests" / filename).relative_to(plan.root)))
        plan.file(path, content.rstrip() + "\n")


def source_text(item, path):
    content = item.get("content")
    if not isinstance(content, str) or not content.strip():
        raise BuildError(f"Script content must be nonempty: {path.name}")
    if path.suffix != ".py":
        return content.rstrip() + "\n", None
    try:
        tree = ast.parse(content, filename=path.name)
    except SyntaxError as error:
        raise BuildError(f"Invalid Python script: {path.name}: {error}") from error
    if contains_tests(tree):
        raise BuildError(f"Supply test cases through tests, not {path.name}")
    return content.rstrip() + "\n", tree


def plan_scripts(plan, package, spec, layout):
    """Place the procedure's command in scripts and its import-only helpers in scripts/supp."""
    script = spec.get("script")
    if script is not None:
        if layout == "router":
            raise BuildError("Attach a script to the reference procedure that runs it, not to the router")
        if not isinstance(script, dict) or set(script) - {"content", "suffix"}:
            raise BuildError("script accepts content and an optional suffix; its name comes from the procedure")
        suffix = script.get("suffix", ".py")
        if suffix not in SCRIPT_SUFFIXES:
            raise BuildError(f"Unsupported script suffix: {suffix}")
        owner = spec["reference"] if layout == "reference" else package.name
        path = inside(plan.root, str((package / "scripts" / (script_stem(owner) + suffix)).relative_to(plan.root)))
        text, tree = source_text(script, path)
        if tree is not None and is_import_only(tree):
            raise BuildError(f"{path.name} defines code without running it; supply it through helpers")
        plan.file(path, text)
    helpers = spec.get("helpers", [])
    if not isinstance(helpers, list) or not all(isinstance(helper, dict) for helper in helpers):
        raise BuildError("helpers must be a list of objects with filename and content")
    names = set()
    for helper in helpers:
        filename = helper.get("filename")
        if (not isinstance(filename, str) or not re.fullmatch(r"[a-z0-9_]+\.[a-z]+", filename)
                or Path(filename).suffix not in SCRIPT_SUFFIXES or filename in names):
            raise BuildError("Helper filenames must be unique lowercase script names without directories")
        names.add(filename)
        path = inside(plan.root, str((package / "scripts/supp" / filename).relative_to(plan.root)))
        text, tree = source_text(helper, path)
        if tree is not None and has_main_guard(tree):
            raise BuildError(f"Helpers are import-only; supply the command through script: {filename}")
        plan.file(path, text)


def check_planned_layout(plan, package, layout):
    """Reject layout defects in planned files without blocking on older files in the package."""
    sources, documents = package_contents(package)
    for path, item in plan.files.items():
        (documents if path.suffix == ".md" else sources)[path] = item.text
    issues = [issue for issue in layout_issues(package, sources, documents,
                                               "flat" if layout == "flat" else "router")
              if issue["path"] in plan.files]
    if issues:
        raise BuildError("\n".join(describe(issue) for issue in issues))


def build(root, spec):
    kind, package, path = select(root, spec)
    layout = outline_kind(spec)
    body = render_sections(spec, layout)
    plan = Changes(root)
    if kind == "reference":
        entrypoint = package / "SKILL.md"
        router = check_entry(entrypoint)
        plan.file(path, render_reference(spec.get("title"), body))
        if not links_to(router, entrypoint, path):
            print(f"Router action needed: link to references/{path.name} from {entrypoint} and state when to read it.")
    else:
        plan.file(path, render_skill(package.name, spec.get("description"), spec.get("title"), body))
    for directory in lines(spec.get("resources", []), "resources"):
        if directory not in ("references", "scripts", "assets", "scripts/tests"):
            raise BuildError(f"Unknown resource directory: {directory}")
        if layout == "flat" and directory == "references":
            raise BuildError("Flat skills cannot request a references directory")
        plan.directory(inside(root, str((package / directory).relative_to(root))))
    plan_scripts(plan, package, spec, layout)
    plan_tests(plan, package, spec)
    check_planned_layout(plan, package, layout)
    return plan


def check(root, spec):
    kind, package, path = select(root, spec)
    entrypoint = package / "SKILL.md"
    layout = outline_kind(spec)
    body = check_entry(entrypoint)
    check_outline(check_reference(path) if kind == "reference" else body, layout)
    check_script_tests(package)
    check_script_layout(package, "flat" if layout == "flat" else "router")
    if kind == "reference" and not links_to(body, entrypoint, path):
        raise BuildError(f"Missing router link to {path}")
    if kind == "reference":
        check_reference(path)
    for link in markdown_targets(body):
        if link.startswith("references/"):
            target = inside(root, str((package / link).relative_to(root)))
            if not target.is_file():
                raise BuildError(f"Missing router reference: {target}")


if __name__ == "__main__":
    raise SystemExit(command(__doc__, build, check))
