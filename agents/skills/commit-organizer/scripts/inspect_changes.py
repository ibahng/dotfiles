#!/usr/bin/env python3
"""Report Git changes and a comparison fingerprint without staging files."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import subprocess
import sys


ONE_HUNDRED_MIB = 100 * 1024 * 1024
TWO_GIB = 2 * 1024 * 1024 * 1024

OPERATIONS = {
    "MERGE_HEAD": "merge",
    "rebase-merge": "rebase",
    "rebase-apply": "rebase or git am",
    "CHERRY_PICK_HEAD": "cherry-pick",
    "REVERT_HEAD": "revert",
    "sequencer": "sequencer",
    "BISECT_START": "bisect",
}


def git(directory, *arguments):
    result = subprocess.run(
        ["git", "--no-optional-locks", "-C", directory, *arguments],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    if result.returncode:
        raise ValueError(os.fsdecode(result.stderr).strip() or "Git command failed")
    return result.stdout


def inspect_status(status):
    headers, changes, untracked = {}, [], []
    records = iter(status.split(b"\0"))
    for record in records:
        if not record:
            continue
        kind = record[:1]
        if kind == b"#":
            key, value = os.fsdecode(record[2:]).split(" ", 1)
            headers[key] = value
        elif kind == b"?":
            untracked.append(os.fsdecode(record[2:]))
        else:
            field_count = {b"1": 8, b"2": 9, b"u": 10}[kind]
            fields = record.split(b" ", field_count)
            staged, unstaged = os.fsdecode(fields[1])
            entry = {"path": os.fsdecode(fields[-1]), "staged": staged, "unstaged": unstaged}
            if kind == b"u":
                entry["conflict"] = True
            if kind == b"2":
                entry["from"] = os.fsdecode(next(records))
                entry["similarity"] = os.fsdecode(fields[-2])
            if fields[2].startswith(b"S"):
                entry["submodule"] = os.fsdecode(fields[2])
            changes.append(entry)
    return headers, changes, untracked


def path_info(path):
    """Return (sha256_or_missing, byte_size) for a working-tree path."""
    digest = hashlib.sha256()
    try:
        info = path.lstat()
    except FileNotFoundError:
        return "missing", 0
    mode = info.st_mode
    size = info.st_size if stat.S_ISREG(mode) or stat.S_ISLNK(mode) else 0
    digest.update(str(mode).encode("ascii"))
    if stat.S_ISLNK(mode):
        digest.update(os.fsencode(os.readlink(path)))
    elif stat.S_ISREG(mode):
        with path.open("rb") as source:
            for block in iter(lambda: source.read(128 * 1024), b""):
                digest.update(block)
    return digest.hexdigest(), size


def inspect(directory):
    root = os.fsdecode(git(directory, "rev-parse", "--show-toplevel").removesuffix(b"\n"))
    status = git(
        root, "status", "--porcelain=v2", "-z", "--branch", "--no-ahead-behind",
        "--untracked-files=all", "--find-renames", "--ignore-submodules=none",
    )
    headers, changes, untracked = inspect_status(status)
    marker_arguments = [argument for marker in OPERATIONS for argument in ("--git-path", marker)]
    marker_paths = os.fsdecode(git(root, "rev-parse", *marker_arguments)).splitlines()
    if len(marker_paths) != len(OPERATIONS):
        marker_paths = [
            os.fsdecode(git(root, "rev-parse", "--git-path", marker).removesuffix(b"\n"))
            for marker in OPERATIONS
        ]
    operations = [
        name for name, path in zip(OPERATIONS.values(), marker_paths)
        if (Path(root) / path).exists()
    ]

    working_paths = sorted({*untracked, *(entry["path"] for entry in changes)})
    sizes = {}
    fingerprint = hashlib.sha256()
    fingerprint.update(status)
    fingerprint.update(b"\0".join(name.encode("ascii") for name in operations))
    for name in working_paths:
        digest, size = path_info(Path(root) / name)
        sizes[name] = size
        fingerprint.update(os.fsencode(name) + b"\0")
        fingerprint.update(digest.encode("ascii") + b"\0")

    for entry in changes:
        entry["bytes"] = sizes.get(entry["path"], 0)

    untracked_sizes = {name: sizes[name] for name in untracked}
    summary = {
        "total_files": len(working_paths),
        "total_bytes": sum(sizes.values()),
        "oversized_100mib": [name for name in working_paths if sizes[name] >= ONE_HUNDRED_MIB],
        "oversized_2gib": [name for name in working_paths if sizes[name] >= TWO_GIB],
    }

    return {
        "repository": root,
        "branch": headers.get("branch.head"),
        "head": headers.get("branch.oid"),
        "upstream": headers.get("branch.upstream"),
        "operations": operations,
        "summary": summary,
        "changes": changes,
        "untracked": untracked,
        "untracked_sizes": untracked_sizes,
        "mixed": [
            entry["path"] for entry in changes
            if entry["staged"] != "." and entry["unstaged"] != "." and not entry.get("conflict")
        ],
        "fingerprint": fingerprint.hexdigest(),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", default=".", help="Git checkout or directory inside it")
    args = parser.parse_args()
    try:
        print(json.dumps(inspect(args.repo), separators=(",", ":")))
    except (OSError, ValueError) as error:
        print(f"Cannot inspect Git changes: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
