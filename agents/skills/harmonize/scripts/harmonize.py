import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "janitor/scripts/supp"))
from janitor_io import audit_command, prose_lines, run_commands
import reference_scan
import text_edits
from text_edits import digest, transform

DESCRIPTION = "Check a convention, find old patterns, and apply reviewed conversions."


def configure(parser):
    parser.add_argument("--heading", action="append", default=[], help="required exact Markdown heading, including #")
    parser.add_argument("--require", action="append", default=[], help="required literal text")
    parser.add_argument("--forbid", action="append", default=[], help="forbidden literal text or regex")
    parser.add_argument("--ordered-headings", action="store_true", help="require headings in the specified order")
    parser.add_argument("--exact-headings", action="store_true", help="require exactly the specified headings in order")
    parser.add_argument("--nonempty-headings", action="store_true", help="require content under specified headings")
    parser.add_argument("--rename-heading", nargs=2, metavar=("OLD", "NEW"), help="plan exact heading conversions outside code fences")
    parser.add_argument("--regex", action="store_true", help="interpret --forbid values as regular expressions")


def validate_heading_rename(old, new):
    transform(old + "\n", {"kind": "heading", "old": old, "new": new, "count": 1})


def audit(report, scope, args):
    if not (args.heading or args.require or args.forbid or args.rename_heading) or any(not value for value in args.heading + args.require + args.forbid):
        raise ValueError("Provide at least one nonempty convention check")
    if (args.ordered_headings or args.exact_headings or args.nonempty_headings) and not args.heading:
        raise ValueError("Heading options require at least one --heading")
    if len(set(args.heading)) != len(args.heading):
        raise ValueError("Required headings must be unique")
    if args.rename_heading:
        old, new = args.rename_heading
        validate_heading_rename(old, new)
    edit_plan = []
    counts = {"eligible": 0, "unreadable": 0, "conforming": 0, "nonconforming": 0}
    if args.rename_heading:
        counts.update(convertible=0, ambiguous=0)
    forbidden = [re.compile(value if args.regex else re.escape(value)) for value in args.forbid]
    for path in report.files(scope, args.include or ["*.md"], args.exclude):
        counts["eligible"] += 1
        text = report.text(path)
        if text is None:
            counts["unreadable"] += 1
            continue
        initial_findings = len(report.findings)
        headings = [(index + 1, line.strip()) for index, line in prose_lines(text) if re.match(r"^ {0,3}#{1,6}\s", line)]
        for required in args.heading:
            occurrences = [number for number, line in headings if line == required]
            if len(occurrences) != 1:
                report.finding(path, "Required heading must occur exactly once", heading=required, lines=occurrences)
        actual = [heading for _, heading in headings]
        if args.exact_headings and actual != args.heading:
            report.finding(path, "Heading outline differs", expected=args.heading, actual=actual)
        elif args.ordered_headings and [h for h in actual if h in args.heading] != args.heading:
            report.finding(path, "Required headings are out of order or incomplete", expected=args.heading)
        if args.nonempty_headings:
            source = text.splitlines()
            for position, (line, heading) in enumerate(headings):
                if heading in args.heading:
                    stop = headings[position + 1][0] - 1 if position + 1 < len(headings) else len(source)
                    if not "\n".join(source[line:stop]).strip():
                        report.finding(path, "Required heading has no content", heading=heading, line=line)
        if args.rename_heading:
            old_count, new_count = actual.count(old), actual.count(new)
            if old_count == 0 and new_count == 1:
                pass
            elif old_count == 1 and new_count == 0:
                counts["convertible"] += 1
                edit_plan.append({"path": str(path.relative_to(report.root)), "sha256": digest(text),
                                  "edits": [{"kind": "heading", "old": old, "new": new, "count": 1}]})
                report.finding(path, "Heading can be converted mechanically", old=old, new=new)
            else:
                counts["ambiguous"] += 1
                report.finding(path, "Heading conversion needs review", old_count=old_count, new_count=new_count)
        for required in args.require:
            if required not in text:
                report.finding(path, "Missing required text", required=required)
        for pattern in forbidden:
            for index, line in enumerate(text.splitlines(), 1):
                if pattern.search(line):
                    report.finding(path, "Forbidden text", line=index, text=line, pattern=pattern.pattern)
        counts["conforming" if len(report.findings) == initial_findings else "nonconforming"] += 1

    report.details["convention_counts"] = counts
    if not counts["eligible"]:
        report.finding(scope, "No eligible files found for convention check")
    if args.rename_heading:
        report.details["edit_plan"] = {"files": edit_plan}


if __name__ == "__main__":
    raise SystemExit(run_commands(DESCRIPTION, {
        "check": ("check exact headings, required text, and forbidden patterns", audit_command(audit, configure)),
        "scan": ("find known old patterns", audit_command(reference_scan.audit, reference_scan.configure)),
        "edit": ("preview or apply a reviewed edit plan", text_edits.configure),
    }))
