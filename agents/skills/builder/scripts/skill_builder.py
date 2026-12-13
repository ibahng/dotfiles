"""Create or check a standalone Agent Skill or a reference in an existing skill."""

import json
import re
import sys

sys.dont_write_bytecode = True

from builder_io import (
    BuildError, Changes, command, inside, lines, links_to, markdown_targets,
    require_text, single_line, slug,
)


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


def build(root, spec):
    kind, package, path = select(root, spec)
    plan = Changes(root)
    if kind == "reference":
        entrypoint = package / "SKILL.md"
        router = check_entry(entrypoint)
        plan.file(path, render_reference(spec.get("title"), spec.get("body")))
        if not links_to(router, entrypoint, path):
            print(f"Router action needed: link to references/{path.name} from {entrypoint} and state when to read it.")
    else:
        plan.file(path, render_skill(package.name, spec.get("description"), spec.get("title"), spec.get("body")))
        for directory in lines(spec.get("resources", []), "resources"):
            if directory not in ("references", "scripts", "assets"):
                raise BuildError(f"Unknown resource directory: {directory}")
            plan.directory(inside(root, str((package / directory).relative_to(root))))
    return plan


def check(root, spec):
    kind, package, path = select(root, spec)
    entrypoint = package / "SKILL.md"
    body = check_entry(entrypoint)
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
