"""Preview or apply explicitly scoped, fingerprinted text edits."""

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
from janitor_io import BuildError, inside, prose_lines
from builder_io import Changes, read_text, writer_lock


def digest(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def heading_lines(text, heading):
    return [index for index, line in prose_lines(text)
            if re.match(r"^ {0,3}#{1,6}\s", line) and line.strip() == heading]


def transform(text, edit):
    old, new, count = edit.get("old"), edit.get("new"), edit.get("count")
    if not isinstance(old, str) or not old or not isinstance(new, str) or old == new:
        raise BuildError("An edit needs distinct old and new strings; old must be nonempty")
    if type(count) is not int or count < 1:
        raise BuildError("An edit needs a positive expected match count")
    kind = edit.get("kind", "literal")
    if kind == "literal":
        actual = text.count(old)
        if actual != count:
            raise BuildError(f"Expected {count} literal matches, found {actual}")
        return text.replace(old, new)
    if kind == "heading":
        if not all(value == value.strip() and re.fullmatch(r"#{1,6} \S[^\r\n]*", value) for value in (old, new)):
            raise BuildError("Heading edits require exact Markdown headings")
        indexes = heading_lines(text, old)
        if len(indexes) != count or heading_lines(text, new):
            raise BuildError("Heading count changed or the destination heading already exists")
        lines = text.splitlines(keepends=True)
        for index in indexes:
            lines[index] = lines[index].replace(old, new, 1)
        return "".join(lines)
    raise BuildError("Unknown edit kind: " + str(kind))


def plan_edits(root, spec):
    files = spec.get("files")
    if not isinstance(files, list) or not files:
        raise BuildError("Specify a nonempty files list")
    plan = Changes(root)
    seen = set()
    for item in files:
        if not isinstance(item, dict):
            raise BuildError("Each file specification must be an object")
        path = inside(root, item.get("path"))
        if path in seen:
            raise BuildError(f"Duplicate file specification: {path}")
        seen.add(path)
        text = read_text(path)
        if text is None:
            raise BuildError(f"Missing file: {path}")
        if "\0" in text:
            raise BuildError(f"Binary content is not editable: {path}")
        if digest(text) != item.get("sha256"):
            raise BuildError(f"File changed since inventory or fingerprint missing: {path}")
        edits = item.get("edits")
        if not isinstance(edits, list) or not edits or not all(isinstance(edit, dict) for edit in edits):
            raise BuildError(f"Expected a nonempty edits list: {path}")
        for edit in edits:
            text = transform(text, edit)
        plan.file(path, text, update=True)
    return plan


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, type=Path)
    parser.add_argument("--spec", required=True, help="JSON plan file, or - for stdin")
    parser.add_argument("--apply", action="store_true", help="apply the previewed edits")
    args = parser.parse_args()
    try:
        root = args.root.expanduser().resolve(strict=True)
        source = sys.stdin.read() if args.spec == "-" else Path(args.spec).read_text(encoding="utf-8")
        spec = json.loads(source)
        if not isinstance(spec, dict):
            raise BuildError("Specification must be an object")
        if "edit_plan" in spec and "root" in spec and Path(spec["root"]).resolve() != root:
            raise BuildError("Edit plan belongs to a different repository root")
        spec = spec.get("edit_plan", spec)
        if not isinstance(spec, dict):
            raise BuildError("edit_plan must be an object")
        if args.apply:
            with writer_lock(root):
                plan_edits(root, spec).run(apply=True)
        else:
            plan_edits(root, spec).run(apply=False)
    except (OSError, ValueError, RuntimeError) as error:
        parser.error(str(error))
    return 0


if __name__ == "__main__":
    sys.exit(main())
