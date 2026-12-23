"""Create every commit in an approved plan, verifying each one before continuing."""

import json
import os
from pathlib import Path
import shutil
import stat
import sys
import tempfile

from inspect_changes import git, inspect
from plan_commits import read_spec, selected_group, stage_paths_needed, verify_staged


def configure(parser):
    parser.add_argument("--repo", default=".")
    parser.add_argument("--plan", required=True, help="approved plan file written by plan --output")
    parser.add_argument("--partials", type=Path,
                        help="directory holding staged content for partial paths as <commit number>/<path>")
    parser.set_defaults(handler=execute)


def partial_sources(plan, partials):
    """Map each commit's partial paths to supplied content, or None to use the working file.

    The working file completes a path only in the last of several commits that share it.
    """
    appearances = {}
    for number, commit in enumerate(plan["commits"], 1):
        for path in commit["partial"]:
            appearances.setdefault(path, []).append(number)
    sources = {}
    for path, numbers in appearances.items():
        for number in numbers:
            supplied = partials / str(number) / path if partials else None
            if supplied and supplied.is_file():
                sources[number, path] = supplied
            elif len(numbers) > 1 and number == numbers[-1]:
                sources[number, path] = None
            else:
                raise ValueError(f"Supply the partial content of {path} for commit {number} through --partials")
    return sources


def add_paths(root, paths):
    if paths:
        git(root, "--literal-pathspecs", "add", "--pathspec-from-file=-", "--pathspec-file-nul",
            data=b"".join(os.fsencode(path) + b"\0" for path in paths))


def add_partial(root, path, supplied):
    mode = (Path(root) / path).lstat().st_mode
    if not stat.S_ISREG(mode):
        raise ValueError(f"Partial paths must be regular files: {path}")
    blob = os.fsdecode(git(root, "hash-object", "-w", f"--path={path}", "--stdin", data=supplied.read_bytes())).strip()
    git(root, "update-index", "--add", "--cacheinfo", f"{'100755' if mode & stat.S_IXUSR else '100644'},{blob},{path}")


def clear_index(root, inventory):
    """Unstage everything while leaving working files alone, and return a copy of the old index."""
    index = Path(root) / os.fsdecode(git(root, "rev-parse", "--git-path", "index")).strip()
    backup = None
    if inventory["staged_paths"]:
        backup = Path(tempfile.mkdtemp(prefix="commit-organizer-")) / "index"
        shutil.copy2(index, backup)
    git(root, "read-tree", *(["--empty"] if inventory["head"] == "(initial)" else ["HEAD"]))
    return str(backup) if backup else None


def create_commit(root, plan, number, head, sources):
    inventory = inspect(root)
    commit = selected_group(inventory, plan, number, head)
    add_paths(root, stage_paths_needed(inventory, commit))
    for path in commit["partial"]:
        supplied = sources[number, path]
        if supplied is None:
            add_paths(root, [path])
        else:
            add_partial(root, path, supplied)
    issues = verify_staged(inspect(root), plan, number, head)["issues"]
    if issues:
        raise ValueError("Staged changes differ from the plan: " + json.dumps(issues))
    git(root, "commit", "--quiet", "--file=-", data=commit["message"].encode())
    created = os.fsdecode(git(root, "rev-parse", "HEAD")).strip()
    message = os.fsdecode(git(root, "log", "-1", "--format=%B")).strip()
    if message != commit["message"]:
        raise ValueError(f"Commit {created} was created, but its message differs from the approved one: {message!r}")
    changed = git(root, "diff-tree", "--root", "--no-commit-id", "--no-renames", "--name-only", "-r", "-z", "HEAD")
    if {os.fsdecode(path) for path in changed.split(b"\0") if path} != set(commit["stage_paths"]):
        raise ValueError(f"Commit {created} was created, but its files differ from the approved plan")
    return {"commit": created, "message": message, "files": len(commit["stage_paths"])}


def execute(args):
    created = []
    backup = None
    try:
        plan = read_spec(args.plan)
        inventory = inspect(args.repo)
        if inventory["fingerprint"] != plan.get("fingerprint"):
            raise ValueError("Files changed since the plan was approved; plan again and ask for approval")
        selected_group(inventory, plan, 1, None)
        sources = partial_sources(plan, args.partials)
        root = inventory["repository"]
        backup = clear_index(root, inventory)
        head = None
        for number in range(1, len(plan["commits"]) + 1):
            created.append(create_commit(root, plan, number, head, sources))
            head = created[-1]["commit"]
        remaining = inspect(root)
        print(json.dumps({"created": created, "index_backup": backup,
                          "remaining": sorted({*remaining["untracked"], *(entry["path"] for entry in remaining["changes"])})},
                         indent=2))
        return 0
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(json.dumps({"created": created, "index_backup": backup}, indent=2))
        print(f"Stopped creating commits: {error}", file=sys.stderr)
        return 2
