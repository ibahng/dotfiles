"""Find explicit rename or convention candidates in text and path names."""

import re
import sys

sys.dont_write_bytecode = True
from janitor_io import run


def configure(parser):
    parser.add_argument("--term", action="append", required=True, help="literal phrase or explicit variant; repeatable")
    parser.add_argument("--regex", action="store_true", help="interpret terms as regular expressions")
    parser.add_argument("--ignore-case", action="store_true")
    parser.add_argument("--context", type=int, default=1, choices=range(4), help="surrounding lines, 0–3")


def audit(report, scope, args):
    if any(not term for term in args.term):
        raise ValueError("Search terms must be nonempty")
    patterns = [re.compile(term if args.regex else re.escape(term), re.I if args.ignore_case else 0) for term in args.term]
    seen_paths = set()
    for path in report.files(scope, args.include or ["*"], args.exclude):
        for candidate in (path, *path.parents):
            if candidate != scope and scope not in candidate.parents:
                break
            if candidate not in seen_paths:
                seen_paths.add(candidate)
                if any(pattern.search(candidate.name) for pattern in patterns):
                    report.finding(candidate, "Matching path name", kind="path")
        text = report.text(path)
        if text is None:
            continue
        lines = text.splitlines()
        for index, line in enumerate(lines):
            if any(pattern.search(line) for pattern in patterns):
                report.finding(path, "Matching text", kind="text", line=index + 1, context_start=max(0, index - args.context) + 1,
                               context=lines[max(0, index - args.context):index + args.context + 1])
    for directory in report.directories:
        if directory not in seen_paths and any(pattern.search(directory.name) for pattern in patterns):
            report.finding(directory, "Matching directory name", kind="path")


if __name__ == "__main__":
    raise SystemExit(run(__doc__, configure, audit))
