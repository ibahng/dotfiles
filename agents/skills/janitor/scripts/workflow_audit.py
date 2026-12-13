"""Check workflow phase order, sections, and domain procedure dependencies."""

import sys

sys.dont_write_bytecode = True
from janitor_io import prose_lines, run
from workflow_builder import PHASE_SECTIONS, check


def configure(parser):
    pass


def audit(report, scope, args):
    packages = [path for path in report.files(scope, args.include or ["*"], args.exclude) if path.name == "SKILL.md" and path.parent.name.startswith("wf-")]
    if not packages:
        report.finding(scope, "No wf- workflow packages found in scope")
    for entry in packages:
        if report.text(entry) is None:
            continue
        spec = {"name": entry.parent.name, "skills_dir": str(entry.parent.parent.relative_to(report.root))}
        try:
            check(report.root, spec)
        except (OSError, ValueError) as error:
            report.finding(entry, str(error))
        phases = entry.parent / "references"
        if phases.is_dir() and not phases.is_symlink():
            for phase in sorted(phases.glob("phase-*.md")):
                if phase.is_symlink():
                    report.skipped.append({"path": str(phase.relative_to(report.root)), "reason": "symlink"})
                    continue
                text = report.text(phase)
                if text is None:
                    continue
                headings = [(index, line.strip()[3:]) for index, line in prose_lines(text) if line.startswith("## ")]
                for position, (start, title) in enumerate(headings):
                    if title in PHASE_SECTIONS:
                        stop = headings[position + 1][0] if position + 1 < len(headings) else len(text.splitlines())
                        if not "\n".join(text.splitlines()[start + 1:stop]).strip():
                            report.finding(phase, "Empty phase section", section=title)


if __name__ == "__main__":
    raise SystemExit(run(__doc__, configure, audit))
