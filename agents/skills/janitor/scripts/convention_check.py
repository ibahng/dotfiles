"""Check exact required headings and text and forbidden patterns in scoped files."""

import re
import sys

sys.dont_write_bytecode = True
from janitor_io import prose_lines, run


def configure(parser):
    parser.add_argument("--heading", action="append", default=[], help="required exact Markdown heading, including #")
    parser.add_argument("--require", action="append", default=[], help="required literal text")
    parser.add_argument("--forbid", action="append", default=[], help="forbidden literal text or regex")
    parser.add_argument("--regex", action="store_true", help="interpret --forbid values as regular expressions")


def audit(report, scope, args):
    if not (args.heading or args.require or args.forbid) or any(not value for value in args.heading + args.require + args.forbid):
        raise ValueError("Provide at least one nonempty convention check")
    forbidden = [re.compile(value if args.regex else re.escape(value)) for value in args.forbid]
    for path in report.files(scope, args.include or ["*.md"], args.exclude):
        text = report.text(path)
        if text is None:
            continue
        headings = [(index + 1, line.strip()) for index, line in prose_lines(text) if re.match(r"^#{1,6}\s", line)]
        for required in args.heading:
            occurrences = [number for number, line in headings if line == required]
            if len(occurrences) != 1:
                report.finding(path, "Required heading must occur exactly once", heading=required, lines=occurrences)
        for required in args.require:
            if required not in text:
                report.finding(path, "Missing required text", required=required)
        for pattern in forbidden:
            for index, line in enumerate(text.splitlines(), 1):
                if pattern.search(line):
                    report.finding(path, "Forbidden text", line=index, text=line, pattern=pattern.pattern)


if __name__ == "__main__":
    raise SystemExit(run(__doc__, configure, audit))
