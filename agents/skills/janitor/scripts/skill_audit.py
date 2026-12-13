"""Check discoverable skill packages, routed procedures, and duplicate names."""

import re
import sys

sys.dont_write_bytecode = True
from janitor_io import local_target, markdown_targets, run
from skill_builder import check_entry, check_reference


def configure(parser):
    pass


def audit(report, scope, args):
    names = {}
    packages = [path for path in report.files(scope, args.include or ["*"], args.exclude) if path.name == "SKILL.md"]
    if not packages:
        report.finding(scope, "No SKILL.md packages found in scope")
    for path in packages:
        text = report.text(path)
        if text is None:
            continue
        try:
            check_entry(path)
            if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", path.parent.name) or len(path.parent.name) > 64:
                raise ValueError("Invalid skill directory name")
        except (OSError, ValueError) as error:
            report.finding(path, str(error))
        declared = re.search(r"\A---\r?\n.*?^name:[ \t]*([^\r\n]+).*?^---", text, re.S | re.M)
        if declared:
            name = declared[1].strip().strip("\"'")
            if name in names:
                report.finding(path, "Duplicate declared skill name", name=name, other=str(names[name].relative_to(report.root)))
            else:
                names[name] = path
        for destination in markdown_targets(text):
            target = local_target(path, destination, report.root)
            if target is None:
                continue
            if not target.exists():
                report.finding(path, "Broken resource link", destination=destination)
            elif destination.startswith("references/"):
                try:
                    check_reference(target)
                except (OSError, ValueError) as error:
                    report.finding(target, str(error))


if __name__ == "__main__":
    raise SystemExit(run(__doc__, configure, audit))
