#!/usr/bin/env python3
"""Check, preview, or apply the repository's registered home-directory symlinks."""

import argparse
from contextlib import contextmanager
import fcntl
import json
import os
from pathlib import Path
import stat
import sys
import tempfile


def within(path, root):
    return path == root or root in path.parents


def relative_path(root, value):
    if not isinstance(value, str) or not value or Path(value).is_absolute() or ".." in Path(value).parts:
        raise ValueError(f"Expected a nonempty relative path: {value!r}")
    path = root / value
    if path == root:
        raise ValueError("A link cannot replace the root directory")
    return path


def signature(path):
    try:
        info = path.lstat()
    except FileNotFoundError:
        return None
    target = os.readlink(path) if stat.S_ISLNK(info.st_mode) else None
    return (info.st_dev, info.st_ino, info.st_mode, info.st_mtime_ns, target)


def inspect(entry, root, home):
    name = entry.get("name")
    if not isinstance(name, str) or not name:
        raise ValueError("Each link needs a name")
    source = relative_path(root, entry.get("source"))
    destination = relative_path(home, entry.get("destination"))
    result = {"name": name, "source": str(source), "destination": str(destination)}
    if not within(source.resolve(), root) or not source.exists():
        return {**result, "status": "missing-source"}
    if not within(destination.parent.resolve(), home):
        return {**result, "status": "conflict", "reason": "Destination parent resolves outside the home directory"}
    parent = destination.parent
    while parent != home:
        if os.path.lexists(parent) and not parent.is_dir():
            return {**result, "status": "conflict", "reason": f"Parent is not a directory: {parent}"}
        parent = parent.parent
    if destination.is_symlink():
        target = os.readlink(destination)
        old_source = Path(os.path.abspath(destination.parent / target))
        if destination.resolve() == source.resolve():
            return {**result, "status": "correct", "current_target": target}
        if within(old_source, root):
            return {**result, "status": "replace", "current_target": target}
        return {**result, "status": "conflict", "current_target": target,
                "reason": "Existing symlink points outside this repository"}
    if os.path.lexists(destination):
        return {**result, "status": "conflict", "reason": "Existing regular file or directory"}
    return {**result, "status": "create"}


DEFAULT_ROOT = Path(__file__).resolve().parents[4]
DEFAULT_MANIFEST = Path(__file__).resolve().parent.parent / "assets/links.json"
EMBEDDED_REGISTRY = None


def load_entries(data, root, home, names):
    if not isinstance(data, dict):
        raise ValueError("The registry must be a JSON object")
    entries = data.get("links")
    if not isinstance(entries, list) or not all(isinstance(entry, dict) for entry in entries):
        raise ValueError("links must be a list of objects")
    identifiers = [entry.get("name") for entry in entries]
    if not all(isinstance(name, str) and name for name in identifiers) or len(set(identifiers)) != len(identifiers):
        raise ValueError("Link names must be unique nonempty strings")
    destinations = [relative_path(home, entry.get("destination")) for entry in entries]
    for index, destination in enumerate(destinations):
        if any(destination == other or destination in other.parents or other in destination.parents for other in destinations[index + 1:]):
            raise ValueError("Registered destinations must not overlap")
    unknown = set(names) - set(identifiers)
    if unknown:
        raise ValueError(f"Unknown tools: {', '.join(sorted(unknown))}")
    selected = [entry for entry in entries if not names or entry["name"] in names]
    return selected, data.get("app_managed", [])


@contextmanager
def deployment_lock(home):
    descriptor = os.open(home, os.O_RDONLY)
    try:
        fcntl.flock(descriptor, fcntl.LOCK_EX)
        yield
    finally:
        os.close(descriptor)


def deploy(entries, root, home):
    # Preflight every selected destination before making any changes.
    reports = [inspect(entry, root, home) for entry in entries]
    if any(report["status"] in ("conflict", "missing-source") for report in reports):
        return reports, False
    observed = {report["name"]: signature(Path(report["destination"])) for report in reports}
    for entry, report in zip(entries, reports):
        if report["status"] == "correct":
            continue
        source = Path(report["source"])
        destination = Path(report["destination"])
        if inspect(entry, root, home) != report or signature(destination) != observed[report["name"]]:
            raise ValueError(f"Destination changed since preflight: {destination}. Recheck the current state.")
        destination.parent.mkdir(parents=True, exist_ok=True)
        # A temporary directory reserves a unique name without replacing an
        # occupied file. os.replace swaps only an already verified owned link.
        with tempfile.TemporaryDirectory(prefix=".dotfiles-link-", dir=destination.parent) as temporary:
            pending = Path(temporary) / "link"
            pending.symlink_to(source, target_is_directory=source.is_dir())
            if signature(destination) != observed[report["name"]]:
                raise ValueError(f"Destination changed before replacement: {destination}")
            if report["status"] == "create":
                os.link(pending, destination, follow_symlinks=False)
            else:
                os.replace(pending, destination)
    verified = [inspect(entry, root, home) for entry in entries]
    return verified, all(report["status"] == "correct" for report in verified)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("check", "plan", "apply", "table"))
    parser.add_argument("--root", type=Path, default=DEFAULT_ROOT, help="repository root")
    parser.add_argument("--home", type=Path, default=Path.home(), help="destination home; use a temporary directory for tests")
    parser.add_argument("--manifest", type=Path, help="override the bundled registry")
    parser.add_argument("--tool", action="append", default=[], help="limit to a named tool; repeatable")
    args = parser.parse_args()
    try:
        root = args.root.expanduser().resolve(strict=True)
        home = args.home.expanduser().resolve(strict=True)
        if not root.is_dir() or not home.is_dir():
            raise ValueError("Root and home must be directories")
        manifest = args.manifest or DEFAULT_MANIFEST
        data = EMBEDDED_REGISTRY if args.manifest is None and EMBEDDED_REGISTRY is not None else json.loads(manifest.read_text(encoding="utf-8"))
        entries, app_managed = load_entries(data, root, home, args.tool)
        if args.operation == "table":
            print("| Tool | Repository source | Destination |\n| --- | --- | --- |")
            for entry in entries:
                print(f"| {entry['name']} | `{entry['source']}` | `~/{entry['destination']}` |")
            return 0
        if args.operation == "apply":
            with deployment_lock(home):
                reports, success = deploy(entries, root, home)
        else:
            reports = [inspect(entry, root, home) for entry in entries]
            success = not any(report["status"] in ("conflict", "missing-source") for report in reports)
            if args.operation == "check":
                success = all(report["status"] == "correct" for report in reports)
        print(json.dumps({"operation": args.operation, "root": str(root), "home": str(home), "links": reports, "app_managed": app_managed}, indent=2))
        return 0 if success else 1
    except (OSError, ValueError, RuntimeError) as error:
        print(f"Error: {error}. Inspect current state before retrying.", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
