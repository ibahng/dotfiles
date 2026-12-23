#!/usr/bin/env python3
"""Validate an explicit task dependency graph and declared write scopes."""

import argparse
import json
import sys
from pathlib import Path


STATUSES = {"pending", "running", "done", "failed"}


def string_list(value, label):
    if not isinstance(value, list) or not all(isinstance(item, str) and item.strip() for item in value):
        raise ValueError(f"{label} must be a list of nonempty strings")
    if len(set(value)) != len(value):
        raise ValueError(f"{label} contains duplicates")
    return value


def write_scope(root, value):
    if value.startswith("resource:"):
        if not value.removeprefix("resource:").strip():
            raise ValueError("Resource scope requires a name")
        return value
    return (root / Path(value).expanduser()).resolve()


def overlapping(first, second):
    if isinstance(first, str) or isinstance(second, str):
        return first == second
    return first == second or first in second.parents or second in first.parents


def analyze(root, spec):
    tasks = spec.get("tasks") if isinstance(spec, dict) else None
    if not isinstance(tasks, list) or not tasks or not all(isinstance(task, dict) for task in tasks):
        raise ValueError("Provide a nonempty tasks list")
    by_id = {}
    for task in tasks:
        name = task.get("id")
        if not isinstance(name, str) or not name.strip() or name != name.strip() or name in by_id:
            raise ValueError(f"Task ids must be unique nonempty strings: {name!r}")
        status = task.get("status", "pending")
        if status not in STATUSES:
            raise ValueError(f"Invalid task status: {name}")
        by_id[name] = {
            "depends_on": string_list(task.get("depends_on", []), f"{name} dependencies"),
            "writes": [write_scope(root, value) for value in string_list(task.get("writes", []), f"{name} writes")],
            "status": status,
        }
    issues = []
    for name, task in by_id.items():
        unknown = sorted(set(task["depends_on"]) - set(by_id))
        if unknown:
            issues.append({"task": name, "message": "Unknown dependencies", "dependencies": unknown})
    if issues:
        return {"issues": issues, "waves": [], "ready": [], "blocked": {}}

    # Topological layers expose possible parallel work independently of the
    # harness. Transitive ancestors also identify concurrent writer conflicts.
    remaining = set(by_id)
    ancestors = {}
    waves = []
    while remaining:
        wave = sorted(name for name in remaining if set(by_id[name]["depends_on"]) <= set(ancestors))
        if not wave:
            issues.append({"message": "Cycle or dependency on a cycle", "tasks": sorted(remaining)})
            break
        waves.append(wave)
        for name in wave:
            deps = by_id[name]["depends_on"]
            ancestors[name] = set(deps).union(*(ancestors[dep] for dep in deps))
        remaining.difference_update(wave)

    names = list(by_id)
    for index, first in enumerate(names):
        for second in names[index + 1:]:
            if first not in ancestors or second not in ancestors:
                continue
            if first in ancestors[second] or second in ancestors[first]:
                continue
            conflicts = [(str(a), str(b)) for a in by_id[first]["writes"]
                         for b in by_id[second]["writes"] if overlapping(a, b)]
            if conflicts:
                issues.append({"message": "Independent tasks have overlapping write scopes",
                               "tasks": [first, second], "scopes": conflicts})
    ready = []
    blocked = {}
    for name, task in by_id.items():
        unmet = [dep for dep in task["depends_on"] if by_id[dep]["status"] != "done"]
        failed = sorted(dep for dep in ancestors.get(name, set()) if by_id[dep]["status"] == "failed")
        if task["status"] in ("done", "running") and (unmet or failed):
            issues.append({"task": name, "message": "Task status conflicts with unfinished prerequisites",
                           "dependencies": unmet, "failed": failed})
        if task["status"] == "pending":
            if unmet or failed or name in remaining:
                blocked[name] = {"waiting_for": unmet, "failed_dependencies": failed,
                                 "cycle": name in remaining}
            else:
                ready.append(name)
    return {"issues": issues, "waves": waves, "ready": sorted(ready) if not issues else [],
            "blocked": blocked}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--spec", required=True, help="JSON file, or - for stdin")
    args = parser.parse_args()
    try:
        text = sys.stdin.read() if args.spec == "-" else Path(args.spec).read_text(encoding="utf-8")
        result = analyze(args.root.expanduser().resolve(), json.loads(text))
        print(json.dumps(result, indent=2))
        return int(bool(result["issues"]))
    except (OSError, ValueError, RuntimeError, TypeError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    sys.exit(main())
