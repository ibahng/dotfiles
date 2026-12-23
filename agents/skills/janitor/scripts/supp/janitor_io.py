"""Read-only traversal and reports shared by Janitor commands."""

import argparse
import fnmatch
import json
import os
from pathlib import Path
import re
import sys

sys.dont_write_bytecode = True
BUILDER_SCRIPTS = Path(__file__).resolve().parents[3] / "builder/scripts"
sys.path[:0] = [str(BUILDER_SCRIPTS), str(BUILDER_SCRIPTS / "supp")]
from builder_io import BuildError, inside, markdown_targets, prose_lines

SKIP = {".git", ".venv", "venv", "node_modules", "__pycache__", ".cache", ".pytest_cache", "build", "dist", "target", "vendor"}


class Report:
    def __init__(self, root):
        self.root = root
        self.findings = []
        self.skipped = []
        self.scanned = 0
        self.chains = []
        self.directories = []
        self.details = {}

    def finding(self, path, message, **details):
        self.findings.append({"path": str(path.relative_to(self.root)), "message": message, **details})

    def files(self, scope, includes, excludes):
        def failed(error):
            self.skipped.append({"path": str(error.filename), "reason": str(error)})
        for directory, directories, files in os.walk(scope, followlinks=False, onerror=failed):
            parent = Path(directory)
            kept = []
            for name in sorted(directories):
                path = parent / name
                relative = path.relative_to(self.root).as_posix()
                reason = None
                if name in SKIP:
                    reason = "dependency, generated, or metadata directory"
                elif path.is_symlink():
                    reason = "symlink"
                elif path != scope and (path / ".git").exists():
                    reason = "nested repository"
                elif matches(relative, excludes):
                    reason = "excluded by pattern"
                if reason:
                    self.skipped.append({"path": relative, "reason": reason})
                else:
                    kept.append(name)
                    self.directories.append(path)
            directories[:] = kept
            for name in sorted(files):
                path = parent / name
                relative = path.relative_to(self.root).as_posix()
                if path.is_symlink():
                    self.skipped.append({"path": relative, "reason": "symlink"})
                elif matches(relative, excludes):
                    self.skipped.append({"path": relative, "reason": "excluded by pattern"})
                elif matches(relative, includes):
                    yield path

    def text(self, path):
        try:
            if path.stat().st_size > 2 * 1024 * 1024:
                self.skipped.append({"path": str(path.relative_to(self.root)), "reason": "file exceeds 2 MiB"})
                return None
            text = path.read_bytes().decode("utf-8")
            if "\0" in text:
                raise ValueError("binary content")
            self.scanned += 1
            return text
        except (OSError, UnicodeError, ValueError) as error:
            self.skipped.append({"path": str(path.relative_to(self.root)), "reason": str(error)})
            return None

    def output(self):
        print(json.dumps({"root": str(self.root), "files_scanned": self.scanned, "findings": self.findings, "guidance_chains": self.chains, "skipped": self.skipped, **self.details}, indent=2, ensure_ascii=True))


def matches(path, patterns):
    return any(fnmatch.fnmatchcase(path, pattern) for pattern in patterns)


def local_target(source, destination, root):
    if not destination or destination.startswith("//") or re.match(r"^[a-zA-Z][\w+.-]*:", destination):
        return None
    target = (source.parent / destination).resolve()
    if target != root and root not in target.parents:
        return None
    return target


def audit_command(audit, configure=None):
    """Return a parser setup function for a read-only scoped audit."""
    def setup(parser):
        parser.add_argument("--root", type=Path, required=True, help="repository root")
        parser.add_argument("--scope", default=".", help="directory relative to root")
        parser.add_argument("--include", action="append", help="root-relative glob; repeatable")
        parser.add_argument("--exclude", action="append", default=[], help="root-relative exclusion glob; repeatable")
        if configure:
            configure(parser)
        parser.set_defaults(handler=lambda args: execute_audit(parser, args, audit))
    return setup


def run(description, setup):
    parser = argparse.ArgumentParser(description=description)
    setup(parser)
    args = parser.parse_args()
    return args.handler(args)


def run_commands(description, commands):
    """Dispatch subcommands given as name: (help, parser setup function)."""
    parser = argparse.ArgumentParser(description=description)
    subparsers = parser.add_subparsers(dest="command", required=True)
    for name, (summary, setup) in commands.items():
        setup(subparsers.add_parser(name, help=summary, description=summary))
    args = parser.parse_args()
    return args.handler(args)


def execute_audit(parser, args, audit):
    try:
        root = args.root.expanduser().resolve(strict=True)
        scope = inside(root, args.scope)
        if not scope.is_dir():
            raise BuildError("Scope must be an existing directory")
        report = Report(root)
        audit(report, scope, args)
        report.output()
        incomplete = any(item["reason"] not in ("symlink", "excluded by pattern", "dependency, generated, or metadata directory", "nested repository") for item in report.skipped)
        return int(bool(report.findings) or incomplete)
    except (OSError, ValueError, RuntimeError, re.error) as error:
        parser.error(str(error))
