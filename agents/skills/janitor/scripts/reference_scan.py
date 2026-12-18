"""Find explicit rename or convention candidates in text and path names."""

import re
import sys

sys.dont_write_bytecode = True
from janitor_io import inside, run
from text_edits import digest
from builder_io import relative_link
from pathlib import Path
from urllib.parse import quote, unquote
from path_audit import extract_paths


def configure(parser):
    parser.add_argument("--term", action="append", default=[], help="literal phrase or explicit variant; repeatable")
    parser.add_argument("--old-path", help="repository-relative source of a proposed move")
    parser.add_argument("--new-path", help="repository-relative destination of a proposed move")
    parser.add_argument("--regex", action="store_true", help="interpret terms as regular expressions")
    parser.add_argument("--ignore-case", action="store_true")
    parser.add_argument("--context", type=int, default=1, choices=range(4), help="surrounding lines, 0–3")


def move_inventory(report, args):
    if bool(args.old_path) != bool(args.new_path):
        raise ValueError("Supply both --old-path and --new-path")
    if not args.old_path:
        return None
    old, new = (inside(report.root, value) for value in (args.old_path, args.new_path))
    if old == new or report.root in (old, new) or old in new.parents:
        raise ValueError("Move requires distinct paths below root; destination cannot be inside source")
    collisions = []
    if new.parent.is_dir():
        for entry in sorted(new.parent.iterdir()):
            if entry.name.casefold() == new.name.casefold() and entry != old:
                collisions.append(str(entry.relative_to(report.root)))
    else:
        for parent in new.parents:
            if parent.exists() and not parent.is_dir():
                collisions.append(str(parent.relative_to(report.root)))
                break
    status = ("possible_completed_move" if not old.exists() and new.exists() else
              "source_missing" if not old.exists() else "collision" if collisions else "ready_for_review")
    report.details["move"] = {"old": args.old_path, "new": args.new_path, "status": status,
                              "collisions": collisions, "destination_parent_exists": new.parent.is_dir()}
    if status != "ready_for_review":
        report.finding(old, "Move requires review", status=status, collisions=collisions)
    return old, new


def relocated(path, old, new):
    return new / path.relative_to(old) if path == old or old in path.parents else path


def move_links(report, source, text, move):
    old, new = move
    new_source = relocated(source, old, new)
    for line, column, value, syntax in extract_paths(text):
        if syntax != "link":
            continue
        try:
            target = (source.parent / value).resolve()
        except (OSError, RuntimeError) as error:
            report.finding(source, "Could not resolve link for move analysis", destination=value, line=line, error=str(error))
            continue
        new_target = relocated(target, old, new)
        if (new_source, new_target) == (source, target):
            continue
        if Path(value).is_absolute():
            suggested = quote(str(new_target))
        else:
            suggested = relative_link(new_source, new_target)
        if unquote(suggested) != value:
            report.finding(source, "Relative link may need updating after move", kind="move_link",
                           line=line, column=column, destination=value, suggested_destination=suggested)


def audit(report, scope, args):
    move = move_inventory(report, args)
    if not args.term and not move:
        raise ValueError("Provide a search term or a proposed path move")
    if any(not term for term in args.term):
        raise ValueError("Search terms must be nonempty")
    patterns = [re.compile(term if args.regex else re.escape(term), re.I if args.ignore_case else 0) for term in args.term]
    if move:
        old, _ = move
        patterns.extend(re.compile(re.escape(value), re.I if args.ignore_case else 0)
                        for value in (str(old.relative_to(report.root)), old.name))
    seen_paths = set()
    fingerprints = report.details.setdefault("fingerprints", {})
    for path in report.files(scope, args.include or ["*"], args.exclude):
        for candidate in (path, *path.parents):
            if candidate != scope and scope not in candidate.parents:
                break
            if candidate not in seen_paths:
                seen_paths.add(candidate)
                relative = candidate.relative_to(report.root).as_posix()
                parent = candidate.parent.relative_to(report.root).as_posix() if candidate != report.root else ""
                if any(pattern.search(candidate.name) or (pattern.search(relative) and not pattern.search(parent))
                       for pattern in patterns):
                    report.finding(candidate, "Matching path name", kind="path")
        text = report.text(path)
        if text is None:
            continue
        start = len(report.findings)
        if move and path.suffix.lower() == ".md":
            move_links(report, path, text, move)
        lines = text.splitlines()
        for index, line in enumerate(lines):
            if any(pattern.search(line) for pattern in patterns):
                report.finding(path, "Matching text", kind="text", line=index + 1, context_start=max(0, index - args.context) + 1,
                               context=lines[max(0, index - args.context):index + args.context + 1])
        if len(report.findings) > start:
            fingerprints[str(path.relative_to(report.root))] = digest(text)
    for directory in report.directories:
        if directory not in seen_paths and any(pattern.search(directory.name) for pattern in patterns):
            report.finding(directory, "Matching directory name", kind="path")


if __name__ == "__main__":
    raise SystemExit(run(__doc__, configure, audit))
