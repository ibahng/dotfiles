"""Audit workflow packages with Builder's shared structural and dependency checks."""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent / "supp"))
from janitor_io import audit_command, run
from path_audit import audit_paths
from workflow_builder import PHASE_SECTIONS, ROUTER_SECTIONS, workflow_issues


def audit(report, scope, args):
    files = set(report.files(scope, args.include or ["*"], args.exclude))
    packages = {path.parent for path in files
                if path.name == "SKILL.md" and path.parent.name.startswith("wf-")}
    # Also identify a damaged package whose router was removed.
    for directory in (scope, *report.directories):
        if (directory.name.startswith("wf-") and not (directory / "SKILL.md").exists()
                and (directory / "references").is_dir()):
            packages.add(directory)
    report.details["workflow_sections"] = {"router": list(ROUTER_SECTIONS), "phase": list(PHASE_SECTIONS)}
    report.details["workflows"] = [str(path.relative_to(report.root)) for path in sorted(packages)]
    if not packages:
        report.finding(scope, "No wf- workflow packages found in scope")
    for package in sorted(packages):
        for issue in workflow_issues(report.root, package):
            report.finding(**issue)
        # Source selection controls package discovery; all owned phase files
        # are always checked by the shared validator.
        documents = sorted(path for path in files if path.suffix == ".md"
                           and package in path.parents
                           and not any(parent in packages for parent in path.parents
                                       if parent != package and package in parent.parents))
        for path in documents:
            text = report.text(path)
            if text is not None:
                audit_paths(report, path, package, text, "workflow")


if __name__ == "__main__":
    raise SystemExit(run(__doc__, audit_command(audit)))
