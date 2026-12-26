#!/usr/bin/env python3
import argparse
from contextlib import contextmanager
import fcntl
import json
import os
from pathlib import Path
import stat
import sys
import tempfile

DESCRIPTION = "Check, preview, or apply the repository's registered home-directory symlinks."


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
    if entry.get("dead"):
        if is_dead_link_into(destination, source):
            return {**result, "status": "remove", "current_target": os.readlink(destination)}
        return {**result, "status": "conflict", "reason": "Dead link changed since it was found"}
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


def expand(entries, root, home):
    for entry in entries:
        marker = entry.get("each_with")
        source = relative_path(root, entry.get("source"))
        if marker is None or not source.is_dir():
            yield entry
            continue
        folders = sorted(path.name for path in source.iterdir()
                         if path.is_dir() and not path.is_symlink() and (path / marker).is_file())
        for name in folders:
            yield {"name": f"{entry['name']}/{name}", "source": f"{entry['source']}/{name}",
                   "destination": f"{entry['destination']}/{name}"}
        destination = relative_path(home, entry.get("destination"))
        if not destination.is_dir() or not within(destination.resolve(), home):
            continue
        for link in sorted(destination.iterdir()):
            if link.name not in folders and is_dead_link_into(link, source):
                yield {"name": f"{entry['name']}/{link.name}", "source": entry["source"],
                       "destination": f"{entry['destination']}/{link.name}", "dead": True}


def is_dead_link_into(link, source):
    return (link.is_symlink() and not link.exists()
            and within(Path(os.path.abspath(link.parent / os.readlink(link))), source))


def table_rows(entries):
    yield "| Tool | Repository source | Destination |"
    yield "| --- | --- | --- |"
    for entry in entries:
        suffix = "/*" if entry.get("each_with") else ""
        yield f"| {entry['name']} | `{entry['source']}{suffix}` | `~/{entry['destination']}{suffix}` |"


DEFAULT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_MANIFEST = None
EMBEDDED_REGISTRY = {'links': [{'name': 'kitty',
            'source': 'terminal/kitty',
            'destination': '.config/kitty'},
           {'name': 'nvim',
            'source': 'terminal/nvim',
            'destination': '.config/nvim'},
           {'name': 'tmux',
            'source': 'terminal/tmux/.tmux.conf',
            'destination': '.tmux.conf'},
           {'name': 'zsh',
            'source': 'shell/zsh/.zshrc',
            'destination': '.zshrc'},
           {'name': 'yabai',
            'source': 'wm/yabai',
            'destination': '.config/yabai'},
           {'name': 'skhd', 'source': 'wm/skhd', 'destination': '.config/skhd'},
           {'name': 'sketchybar',
            'source': 'wm/sketchybar',
            'destination': '.config/sketchybar'},
           {'name': 'hammerspoon',
            'source': 'wm/hammerspoon',
            'destination': '.hammerspoon'},
           {'name': 'yazi',
            'source': 'apps/yazi',
            'destination': '.config/yazi'},
           {'name': 'lazygit',
            'source': 'apps/lazygit/config.yml',
            'destination': 'Library/Application Support/lazygit/config.yml'},
           {'name': 'latex',
            'source': 'apps/latex/.latexmkrc',
            'destination': '.latexmkrc'},
           {'name': 'agents-skills',
            'source': 'agents/skills',
            'destination': '.agents/skills'},
           {'name': 'global-agents',
            'source': 'agents/GLOB_AGENTS.md',
            'destination': '.agents/AGENTS.md'},
           {'name': 'codex-global-agents',
            'source': 'agents/GLOB_AGENTS.md',
            'destination': '.codex/AGENTS.md'},
           {'name': 'claude-global-agents',
            'source': 'agents/GLOB_AGENTS.md',
            'destination': '.claude/CLAUDE.md'},
           {'name': 'claude-skills',
            'source': 'agents/skills',
            'destination': '.claude/skills',
            'each_with': 'SKILL.md'},
           {'name': 'opencode-global-agents',
            'source': 'agents/GLOB_AGENTS.md',
            'destination': '.config/opencode/AGENTS.md'},
           {'name': 'dsh-global-agents',
            'source': 'agents/GLOB_AGENTS.md',
            'destination': '.dsh/AGENTS.md'},
           {'name': 'antigravity-global-agents',
            'source': 'agents/GLOB_AGENTS.md',
            'destination': '.gemini/GEMINI.md'},
           {'name': 'bin', 'source': 'bin', 'destination': 'bin'},
           {'name': 'fastfetch',
            'source': 'apps/fastfetch/config.jsonc',
            'destination': '.config/fastfetch/config.jsonc'}],
 'app_managed': [{'name': 'obsidian',
                  'source': 'apps/obsidian',
                  'reason': 'Select the configuration location through the '
                            'application settings. No symlink is required.'},
                 {'name': 'ubersicht',
                  'source': 'wm/ubersicht',
                  'reason': 'Select this widget directory in Übersicht '
                            'preferences. No symlink is required.'}]}


def validate_registry(data, root, home, require_sources=False):
    if not isinstance(data, dict):
        raise ValueError("The registry must be a JSON object")
    entries = data.get("links")
    managed = data.get("app_managed", [])
    for label, records in (("links", entries), ("app_managed", managed)):
        if not isinstance(records, list) or not all(isinstance(entry, dict) for entry in records):
            raise ValueError(f"{label} must be a list of objects")
    identifiers = []
    for entry in entries + managed:
        name = entry.get("name")
        if not isinstance(name, str) or not name.strip() or name != name.strip():
            raise ValueError("Registry names must be nonempty strings without surrounding whitespace")
        identifiers.append(name.casefold())
        source = relative_path(root, entry.get("source"))
        if not within(source.resolve(), root):
            raise ValueError(f"Source resolves outside the repository: {source}")
        if require_sources and not source.exists():
            raise ValueError(f"Missing registered source: {source}")
    if len(set(identifiers)) != len(identifiers):
        raise ValueError("Registry names must be unique, including app_managed names")
    for entry in managed:
        reason = entry.get("reason")
        if not isinstance(reason, str) or not reason.strip():
            raise ValueError("Each app_managed entry needs a reason")
        source = relative_path(root, entry["source"])
        if not source.is_dir():
            raise ValueError(f"App-managed source must be an existing directory: {source}")
    for entry in entries:
        marker = entry.get("each_with")
        if marker is not None and (not isinstance(marker, str) or not marker or marker != Path(marker).name):
            raise ValueError("each_with must be the name of a file found in each linked folder")
    destinations = [relative_path(home, entry.get("destination")) for entry in entries]
    folded = [tuple(part.casefold() for part in path.relative_to(home).parts) for path in destinations]
    for index, destination in enumerate(folded):
        for other in folded[index + 1:]:
            common = min(len(destination), len(other))
            if destination[:common] == other[:common]:
                raise ValueError("Registered destinations must not overlap, including case variants")
    return entries, managed


def load_entries(data, root, home, names):
    entries, managed = validate_registry(data, root, home)
    identifiers = {entry["name"] for entry in entries + managed}
    unknown = set(names) - identifiers
    if unknown:
        raise ValueError(f"Unknown tools: {', '.join(sorted(unknown))}")
    return ([entry for entry in entries if not names or entry["name"] in names],
            [entry for entry in managed if not names or entry["name"] in names])


@contextmanager
def deployment_lock(home):
    descriptor = os.open(home, os.O_RDONLY)
    try:
        fcntl.flock(descriptor, fcntl.LOCK_EX)
        yield
    finally:
        os.close(descriptor)


def deploy(registered, root, home):
    entries = list(expand(registered, root, home))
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
        if report["status"] == "remove":
            destination.unlink()
            continue
        destination.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(prefix=".dotfiles-link-", dir=destination.parent) as temporary:
            pending = Path(temporary) / "link"
            pending.symlink_to(source, target_is_directory=source.is_dir())
            if signature(destination) != observed[report["name"]]:
                raise ValueError(f"Destination changed before replacement: {destination}")
            if report["status"] == "create":
                os.link(pending, destination, follow_symlinks=False)
            else:
                os.replace(pending, destination)
    verified = [inspect(entry, root, home) for entry in expand(registered, root, home)]
    return verified, all(report["status"] == "correct" for report in verified)


def main(extra_operations=None):
    parser = argparse.ArgumentParser(description=DESCRIPTION, epilog=extra_operations)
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
            print("\n".join(table_rows(entries)))
            return 0
        if args.operation == "apply":
            with deployment_lock(home):
                reports, success = deploy(entries, root, home)
        else:
            reports = [inspect(entry, root, home) for entry in expand(entries, root, home)]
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
