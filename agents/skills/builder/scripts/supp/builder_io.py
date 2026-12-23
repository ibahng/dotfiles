"""Shared input, Markdown, and file-writing helpers for Builder commands."""

import argparse
from contextlib import contextmanager
from dataclasses import dataclass
import difflib
import fcntl
import json
import os
from pathlib import Path
import re
import stat
import sys
import tempfile
from urllib.parse import quote, unquote


class BuildError(ValueError):
    pass


def single_line(value, label):
    if not isinstance(value, str) or not value.strip() or len(value.splitlines()) != 1 or value != value.strip():
        raise BuildError(f"{label} must be a nonempty single line without surrounding whitespace")
    return value


def lines(value, label):
    if not isinstance(value, list):
        raise BuildError(f"{label} must be a list of strings")
    return [single_line(item, label) for item in value]


def slug(value, label):
    value = single_line(value, label)
    if len(value) > 64 or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", value):
        raise BuildError(f"{label} must be at most 64 lowercase letters, digits, and single separating hyphens")
    return value


def inside(root, value):
    relative = Path(single_line(value, "path"))
    if relative.is_absolute() or ".." in relative.parts:
        raise BuildError(f"Use a path relative to the repository root: {value}")
    path = root
    for part in relative.parts:
        path = path / part
        if path.is_symlink():
            raise BuildError(f"Symbolic link in target path: {path}")
    return path


def read_text(path):
    if path.is_symlink():
        raise BuildError(f"Expected a regular file, found a symbolic link: {path}")
    if not path.exists():
        return None
    if not path.is_file():
        raise BuildError(f"Expected a regular file: {path}")
    return path.read_bytes().decode("utf-8")


def require_text(path):
    text = read_text(path)
    if text is None:
        raise BuildError(f"Missing file: {path}")
    return text


def relative_link(source, target):
    return quote(os.path.relpath(target, source.parent))


def prose_lines(text):
    """Yield Markdown line positions outside backtick and tilde fences."""
    fence = None
    for index, line in enumerate(text.splitlines(keepends=True)):
        marker = re.match(r"^ {0,3}(`{3,}|~{3,})([^\r\n]*)", line)
        if fence:
            if marker and marker[1][0] == fence[0] and len(marker[1]) >= len(fence) and not marker[2].strip():
                fence = None
        elif marker:
            fence = marker[1]
        else:
            yield index, line


def markdown_targets(text):
    """Return destinations from inline Markdown links outside code fences."""
    for _, line in prose_lines(text):
        line = re.sub(r"`+[^`]*`+", "", line)
        for match in re.finditer(r"(?<!!)\]\(\s*(?:<([^>]+)>|([^\s()]+))(?:\s+[^)]*)?\)", line):
            yield unquote((match[1] or match[2]).split("#", 1)[0])


def links_to(text, source, target):
    for destination in markdown_targets(text):
        if destination and not destination.startswith("//") and not re.match(r"^[a-zA-Z][\w+.-]*:", destination):
            if (source.parent / destination).resolve() == target:
                return True
    return False


def bullet_section(title, items):
    return f"## {title}\n\n" + "\n".join(f"- {item}" for item in items)


def check_link(path, target, required=True):
    if path.is_symlink() and os.readlink(path) == target:
        return
    if required or path.is_symlink() or path.exists():
        raise BuildError(f"Expected a symbolic link to {target}: {path}")


@dataclass
class Write:
    previous: str
    text: str


class Changes:
    def __init__(self, root):
        self.root = root
        self.directories = set()
        self.files = {}
        self.links = {}

    def directory(self, path):
        while path == self.root or self.root in path.parents:
            if path in self.files or path.is_symlink() or (path.exists() and not path.is_dir()):
                raise BuildError(f"Directory conflicts with an existing or planned path: {path}")
            self.directories.add(path)
            path = path.parent

    def symlink(self, path, target):
        """Plan a relative link; an existing path must already be that exact link."""
        self.directory(path.parent)
        if path in self.directories or path in self.files:
            raise BuildError(f"Link conflicts with a planned path: {path}")
        check_link(path, target, required=False)
        self.links[path] = target

    def current(self, path):
        return self.files[path].text if path in self.files else read_text(path)

    def file(self, path, text, *, update=False):
        self.directory(path.parent)
        if path in self.directories:
            raise BuildError(f"The plan uses the same path as a file and directory: {path}")
        previous = self.current(path)
        if not update and previous is not None and previous != text:
            raise BuildError(f"Existing file differs: {path}")
        if path in self.files:
            previous = self.files[path].previous
        self.files[path] = Write(previous, text)

    def run(self, apply):
        for path in self.directories:
            inside(self.root, str(path.relative_to(self.root)))
            if path.exists() and not path.is_dir():
                raise BuildError(f"Expected a directory: {path}")
        for path, item in self.files.items():
            inside(self.root, str(path.relative_to(self.root)))
            if read_text(path) != item.previous:
                raise BuildError(f"File changed while planning: {path}. Run the command again.")
        for path, target in self.links.items():
            inside(self.root, str(path.parent.relative_to(self.root)))
            check_link(path, target, required=False)
        for path in sorted(self.directories, key=lambda path: (len(path.parts), path)):
            if not path.exists():
                if apply:
                    path.mkdir(parents=True, exist_ok=True)
                print(f"{'Created' if apply else 'Would create'} directory {path}")
        for path, item in self.files.items():
            self.write(path, item, apply)
        for path, target in self.links.items():
            if path.is_symlink():
                print(f"Unchanged {path}")
                continue
            if apply:
                path.symlink_to(target, target_is_directory=True)
            print(f"{'Created' if apply else 'Would create'} link {path} -> {target}")

    @staticmethod
    def write(path, item, apply):
        if item.previous == item.text:
            print(f"Unchanged {path}")
            return
        action = "update" if item.previous is not None else "create"
        if not apply:
            print(f"Would {action} {path}")
            if item.previous is not None:
                sys.stdout.writelines(difflib.unified_diff(
                    item.previous.splitlines(keepends=True), item.text.splitlines(keepends=True),
                    fromfile=str(path), tofile=str(path),
                ))
            return
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as pending:
            temporary = Path(pending.name)
            try:
                pending.write(item.text.encode("utf-8"))
                pending.close()
                if item.previous is None:
                    temporary.chmod(0o644)
                    os.link(temporary, path)
                else:
                    if read_text(path) != item.previous:
                        raise BuildError(f"File changed while applying: {path}. Run the command again.")
                    temporary.chmod(stat.S_IMODE(path.stat().st_mode))
                    os.replace(temporary, path)
            finally:
                temporary.unlink(missing_ok=True)
        print(f"{action.capitalize()}d {path}")


@contextmanager
def writer_lock(root):
    # Lock an existing ancestor without creating a lock file. An existing root's
    # parent is also used while first creating that root.
    anchor = root.parent
    while not anchor.is_dir() and anchor != anchor.parent:
        anchor = anchor.parent
    descriptor = os.open(anchor, os.O_RDONLY)
    try:
        fcntl.flock(descriptor, fcntl.LOCK_EX)
        yield
    finally:
        os.close(descriptor)


def command(description, build, check):
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("--root", required=True, type=Path, help="repository root")
    parser.add_argument("--spec", required=True, help="JSON input file, or - for stdin")
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--apply", action="store_true", help="write files instead of previewing")
    modes.add_argument("--check", action="store_true", help="check existing files without writing")
    args = parser.parse_args()
    try:
        root = args.root.expanduser().resolve()
        source = sys.stdin.read() if args.spec == "-" else Path(args.spec).read_text(encoding="utf-8")
        spec = json.loads(source)
        if not isinstance(spec, dict):
            raise BuildError("The JSON spec must be an object")
        if args.check:
            check(root, spec)
            print("Checks passed.")
        elif args.apply:
            with writer_lock(root):
                build(root, spec).run(apply=True)
        else:
            build(root, spec).run(apply=False)
    except (OSError, ValueError, RuntimeError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 0
