"""Plan size-bounded commit groups and verify staged scope without mutating Git."""

import json
import os
import re
import sys
from pathlib import Path

from inspect_changes import ONE_HUNDRED_MIB, TWO_GIB, inspect
from plan_outline import render_outline

TARGET_BYTES = TWO_GIB * 9 // 10
ATTRIBUTION = re.compile(r"co-?authored[- ]by|generated (?:with|by)", re.I)


def path_list(value, label):
    if not isinstance(value, list) or not all(isinstance(path, str) and path for path in value):
        raise ValueError(f"{label} must be an array of nonempty paths")
    if len(value) != len(set(value)):
        raise ValueError(f"{label} contains duplicate paths")
    return value


def inventory_paths(inventory):
    changes = {entry["path"]: entry for entry in inventory["changes"]}
    for path, size in inventory["untracked_sizes"].items():
        changes.setdefault(path, {"path": path, "bytes": size})
    return changes


def units_for_group(paths, together):
    if not isinstance(together, list):
        raise ValueError("keep_together must be an array of path arrays")
    units = {}
    for unit in together:
        unit = path_list(unit, "keep_together entry")
        if len(unit) < 2 or not set(unit) <= set(paths) or any(path in units for path in unit):
            raise ValueError("keep_together needs distinct, nonoverlapping paths within the group")
        ordered = [path for path in paths if path in unit]
        for path in unit:
            units[path] = ordered
    seen = set()
    for path in paths:
        if path not in seen:
            unit = units.get(path, [path])
            seen.update(unit)
            yield unit


def partition(units, sizes):
    parts = []
    current = []
    total = 0
    for unit in units:
        size = sum(sizes[path] for path in unit)
        if size >= TWO_GIB:
            raise ValueError("Indivisible file or group reaches the 2 GiB limit: " + ", ".join(unit))
        if current and total + size > TARGET_BYTES:
            parts.append(current)
            current, total = [], 0
        current.extend(unit)
        total += size
    if current:
        parts.append(current)
    return parts


def make_plan(inventory, spec):
    if spec.get("fingerprint") != inventory["fingerprint"]:
        raise ValueError("Missing or stale inventory fingerprint; inspect the checkout again")
    known = inventory_paths(inventory)
    sizes = {path: entry["bytes"] for path, entry in known.items()}
    groups = spec.get("groups")
    if not isinstance(groups, list) or not all(isinstance(group, dict) for group in groups):
        raise ValueError("groups must be an array of group objects")
    excluded = path_list(spec.get("excluded", []), "excluded")
    review = path_list(spec.get("review", []), "review")
    allowed_large = set(path_list(spec.get("allow_large", []), "allow_large"))
    notes = spec.get("notes", [])
    if not isinstance(notes, list) or not all(isinstance(note, str) and note.strip() for note in notes):
        raise ValueError("notes must be an array of nonempty text")
    assignments = {}
    normalized = []
    for group in groups:
        message = group.get("message")
        if not isinstance(message, str) or not message.strip() or message != message.strip() or len(message.splitlines()) != 1:
            raise ValueError("Every group needs a nonempty single-line commit message")
        if ATTRIBUTION.search(message):
            raise ValueError(f"Commit messages must not credit a co-author or tool: {message}")
        summary = group.get("summary", "")
        if not isinstance(summary, str):
            raise ValueError("summary must be text")
        paths = path_list(group.get("paths"), "group paths")
        if not paths:
            raise ValueError("Every commit group needs paths")
        partial = set(path_list(group.get("partial", []), "partial"))
        if not partial <= set(paths):
            raise ValueError("partial paths must be included in the group paths")
        for path in paths:
            assignments.setdefault(path, []).append(path in partial)
        normalized.append((message, summary, paths, partial, group.get("keep_together", [])))
    issues = []
    if inventory["operations"]:
        issues.append({"message": "Unfinished Git operations require resolution", "operations": inventory["operations"]})
    if inventory["conflicts"]:
        issues.append({"message": "Unresolved Git conflicts", "paths": inventory["conflicts"]})
    allow_detached = spec.get("allow_detached", False)
    if not isinstance(allow_detached, bool):
        raise ValueError("allow_detached must be a Boolean")
    if inventory["branch"] in (None, "(detached)") and not allow_detached:
        issues.append({"message": "Detached HEAD requires an explicit checkout decision"})
    unknown = (set(assignments) | set(excluded) | set(review) | allowed_large) - set(known)
    missing = set(known) - (set(assignments) | set(excluded) | set(review))
    overlap = (set(excluded) & set(review)) | (set(assignments) & (set(excluded) | set(review)))
    duplicate = {path for path, parts in assignments.items() if len(parts) > 1 and not all(parts)}
    for message, paths in (("Unknown paths", unknown), ("Unaccounted paths", missing),
                           ("Paths assigned to conflicting dispositions", overlap),
                           ("Repeated whole-file assignments", duplicate)):
        if paths:
            issues.append({"message": message, "paths": sorted(paths)})
    large = {path for path in assignments if path in known and sizes[path] >= ONE_HUNDRED_MIB}
    if large - allowed_large:
        issues.append({"message": "Large files require explicit review or exclusion",
                       "paths": sorted(large - allowed_large)})
    if allowed_large - large:
        issues.append({"message": "allow_large contains paths outside included large files",
                       "paths": sorted(allowed_large - large)})
    submodules = [path for path in assignments if path in known and known[path].get("submodule")]
    if submodules:
        issues.append({"message": "Submodule changes require separate review and handling", "paths": submodules})
    commits = []
    if not unknown:
        for message, summary, paths, partial, together in normalized:
            try:
                parts = partition(list(units_for_group(paths, together)), sizes)
            except ValueError as error:
                issues.append({"message": str(error), "group": message})
                continue
            for number, part in enumerate(parts, 1):
                total = sum(sizes[path] for path in part)
                stage_paths = set()
                whole_stage_paths = set()
                partial_stage_paths = set()
                for path in part:
                    unit_paths = {path}
                    if known[path].get("from") and "R" in (known[path].get("staged"), known[path].get("unstaged")):
                        unit_paths.add(known[path]["from"])
                    stage_paths.update(unit_paths)
                    (partial_stage_paths if path in partial else whole_stage_paths).update(unit_paths)
                if whole_stage_paths & partial_stage_paths:
                    issues.append({"message": "Whole and partial staging scopes overlap within group",
                                   "paths": sorted(whole_stage_paths & partial_stage_paths)})
                commits.append({
                    "message": message if len(parts) == 1 else f"{message} (part {number} of {len(parts)})",
                    "summary": summary,
                    "paths": part, "partial": [path for path in part if path in partial],
                    "stage_paths": sorted(stage_paths), "whole_stage_paths": sorted(whole_stage_paths), "bytes": total,
                    "near_limit": total > TARGET_BYTES,
                    "working_fingerprints": {path: inventory["working_fingerprints"][path] for path in sorted(stage_paths)},
                })
    owners = {}
    for index, commit in enumerate(commits, 1):
        for path in commit["stage_paths"]:
            owners.setdefault(path, []).append((index, path in commit["partial"]))
    for path, occurrences in owners.items():
        if len(occurrences) > 1 and not all(partial for _, partial in occurrences):
            issues.append({"message": "Staging paths overlap between commits", "path": path,
                           "groups": [index for index, _ in occurrences]})
    return {
        "repository": inventory["repository"], "branch": inventory["branch"], "head": inventory["head"],
        "fingerprint": inventory["fingerprint"], "issues": issues, "commits": commits,
        "excluded": excluded, "review": review, "allow_large": sorted(allowed_large),
        "allow_detached": allow_detached, "notes": notes,
        "total_commit_bytes": sum(commit["bytes"] for commit in commits),
        "incremental_push": sum(commit["bytes"] for commit in commits) >= TWO_GIB,
    }


def selected_group(inventory, plan, group, expected_head):
    if plan.get("issues") or not isinstance(plan.get("commits"), list):
        raise ValueError("Use a validated plan with no unresolved findings")
    if plan.get("repository") != inventory["repository"] or plan.get("branch") != inventory["branch"]:
        raise ValueError("Approved plan belongs to another checkout or branch")
    if type(group) is not int or not 1 <= group <= len(plan["commits"]):
        raise ValueError("Commit group is out of range")
    head = plan.get("head") if group == 1 else expected_head
    if head is None or inventory["head"] != head:
        raise ValueError("HEAD differs from the expected commit; recheck the approved plan")
    if inventory["operations"] or inventory["conflicts"]:
        raise ValueError("Resolve unfinished Git operations and conflicts before proceeding")
    commit = plan["commits"][group - 1]
    actual = inventory_paths(inventory)
    remaining = plan["commits"][group - 1:]
    allowed = set(plan.get("excluded", [])) | set(plan.get("review", []))
    for item in remaining:
        allowed.update(item["paths"])
        allowed.update(item["stage_paths"])
    unexpected = set(actual) - allowed
    if unexpected:
        raise ValueError("Unplanned changes appeared: " + ", ".join(sorted(unexpected)))
    for item in remaining:
        for path, fingerprint in item["working_fingerprints"].items():
            if inventory["working_fingerprints"].get(path) != fingerprint:
                raise ValueError(f"Approved remaining working content changed: {path}")
    return commit


def stage_paths_needed(inventory, commit):
    """Omit whole paths that are already fully staged, including rename sources."""
    changes = inventory_paths(inventory)
    removed = {entry["from"] for entry in inventory["changes"]
               if entry.get("from") and entry["staged"] == "R"
               and entry["from"] not in changes}
    needed = []
    for path in commit["whole_stage_paths"]:
        entry = changes.get(path, {})
        if path in removed and inventory["working_fingerprints"].get(path) == "missing":
            continue
        if entry.get("staged") not in (None, ".") and entry.get("unstaged") == "." and path not in inventory["untracked"]:
            continue
        needed.append(path)
    return needed



def verify_staged(inventory, plan, group, expected_head):
    commit = selected_group(inventory, plan, group, expected_head)
    expected = set(commit["stage_paths"])
    actual = set(inventory["staged_paths"])
    changes = inventory_paths(inventory)
    for entry in inventory["changes"]:
        if entry.get("from") and entry["staged"] == "R":
            changes.setdefault(entry["from"], {**entry, "unstaged": "."})
    issues = []
    if expected != actual:
        issues.append({"message": "Staged paths differ from approved group", "missing": sorted(expected - actual),
                       "unexpected": sorted(actual - expected)})
    partial = set(commit["partial"])
    for path in commit["paths"]:
        item = changes.get(path, {})
        if path not in partial and (item.get("unstaged") != "." or path in inventory["untracked"]):
            issues.append({"message": "Whole-file path is not fully staged", "path": path})
    total = sum(entry["staged_bytes"] for entry in inventory["changes"] if entry["staged"] != ".")
    if total >= TWO_GIB:
        issues.append({"message": "Staged blob estimate reaches 2 GiB", "bytes": total})
    unauthorized_large = [entry["path"] for entry in inventory["changes"]
                          if entry["staged"] != "." and entry["staged_bytes"] >= ONE_HUNDRED_MIB
                          and entry["path"] not in plan.get("allow_large", [])]
    if unauthorized_large:
        issues.append({"message": "Staged large files lack explicit review", "paths": unauthorized_large})
    return {"group": group, "staged_bytes": total, "issues": issues,
            "partial_patch_review_required": sorted(partial), "staged_paths": sorted(actual)}


def read_spec(source):
    text = sys.stdin.read() if source == "-" else Path(source).read_text(encoding="utf-8")
    spec = json.loads(text)
    if not isinstance(spec, dict):
        raise ValueError("Specification must be an object")
    return spec


def configure(parser):
    parser.add_argument("--repo", default=".")
    parser.add_argument("--spec", required=True, help="JSON group specification or validated plan; - for stdin")
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--output", type=Path, help="save the JSON plan here and print the outline for the user")
    modes.add_argument("--stage-paths", type=int, metavar="GROUP", help="emit NUL-delimited whole-file stage paths")
    modes.add_argument("--verify-staged", type=int, metavar="GROUP", help="verify the staged scope against the plan")
    parser.add_argument("--expected-head", help="verified previous commit ID for groups after the first")
    parser.set_defaults(handler=execute)


def execute(args):
    try:
        spec = read_spec(args.spec)
        inventory = inspect(args.repo)
        if args.stage_paths is not None:
            commit = selected_group(inventory, spec, args.stage_paths, args.expected_head)
            if not commit["whole_stage_paths"]:
                raise ValueError("This group contains only partial paths; stage the specifically reviewed patches")
            sys.stdout.buffer.write(b"".join(os.fsencode(path) + b"\0" for path in stage_paths_needed(inventory, commit)))
            return 0
        if args.verify_staged is not None:
            result = verify_staged(inventory, spec, args.verify_staged, args.expected_head)
        else:
            result = make_plan(inventory, spec)
        if args.output:
            args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
            print(render_outline(result))
            return int(bool(result["issues"]))
        print(json.dumps(result, indent=2))
        return int(bool(result["issues"]))
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"Cannot plan or verify commits: {error}", file=sys.stderr)
        return 2

