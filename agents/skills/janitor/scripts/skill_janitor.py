"""Audit existing skill outlines, routed procedures, names, and local links."""

import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent / "supp"))
from janitor_io import audit_command, local_target, markdown_targets, prose_lines, run
from skill_builder import OUTLINES, check_entry, check_reference, outline_issues
from path_audit import audit_paths
from python_tests import script_test_issues
from script_layout import is_script_source, layout_issues


def configure(parser):
    parser.add_argument("--layout", choices=("auto", "flat", "router"), default="auto",
                        help="entrypoint layout; override auto for an ambiguous single-package audit")


def audit(report, scope, args):
    names = {}
    files = set(report.files(scope, args.include or ["*"], args.exclude))
    packages = sorted(path for path in files if path.name == "SKILL.md")
    inventory = []
    report.details["skill_files"] = inventory
    if not packages:
        report.finding(scope, "No SKILL.md packages found in scope; select a package or collection directory")
    for entry in packages:
        text = report.text(entry)
        if text is None:
            continue
        owned = {path for path in files if entry.parent in path.parents
                 and not any(parent / "SKILL.md" in files for parent in path.parents
                             if parent != entry.parent and entry.parent in parent.parents)}
        for issue in script_test_issues(entry.parent, owned):
            report.finding(**issue)
        # Inspect all Markdown owned by this package, including supporting docs.
        documents = sorted(path for path in files if path != entry and path.suffix.lower() == ".md"
                           and entry.parent in path.parents
                           and not any(parent / "SKILL.md" in files for parent in path.parents
                                       if parent != entry.parent and entry.parent in parent.parents))
        references = [path for path in documents if entry.parent / "references" in path.parents]
        links = list(markdown_targets(text))
        router_evidence = bool(references or any(link.startswith("references/") for link in links)
                               or any(line.strip() == "## Routes" for _, line in prose_lines(text)))
        layout = args.layout if args.layout != "auto" else ("router" if router_evidence else "flat")
        inventory.append({"path": str(entry.relative_to(report.root)), "type": layout,
                          "classification": "explicit override" if args.layout != "auto" else "inferred; verify intent",
                          "expected_sections": list(OUTLINES[layout])})
        check_document(report, entry, entry.parent, text, layout)
        declared = re.search(r"\A---\r?\n.*?^name:[ \t]*([^\r\n]+).*?^---", text, re.S | re.M)
        if declared:
            name = declared[1].strip().strip("\"'")
            if name in names:
                report.finding(entry, "Duplicate declared skill name", name=name,
                               other=str(names[name].relative_to(report.root)))
            else:
                names[name] = entry
        documents_by_path = {entry: text}
        if layout == "flat" and references:
            report.finding(entry, "Flat skill has reference Markdown files; review architecture before repairing")
        direct_targets = set()
        for destination in links:
            target = local_target(entry, destination, report.root)
            if target is not None:
                direct_targets.add(target)
        for path in references:
            reference = report.text(path)
            if reference is None:
                continue
            documents_by_path[path] = reference
            inventory.append({"path": str(path.relative_to(report.root)), "type": "reference",
                              "classification": "reference Markdown; confirm it is a procedure rather than supporting data",
                              "expected_sections": list(OUTLINES["reference"])})
            check_document(report, path, entry.parent, reference, "reference")
            if path.resolve() not in direct_targets:
                report.finding(path, "Reference has no direct entrypoint link; classify as a procedure or supporting document")

        sources = {path: source for path in sorted(owned) if is_script_source(entry.parent, path)
                   and (source := report.text(path)) is not None}
        for issue in layout_issues(entry.parent, sources, documents_by_path, layout):
            report.finding(**issue)

        for path in documents:
            if path in references:
                continue
            supporting = report.text(path)
            if supporting is not None:
                audit_paths(report, path, entry.parent, supporting, "supporting")


def check_document(report, path, package, text, layout):
    try:
        if layout == "reference":
            check_reference(path)
        else:
            check_entry(path)
            if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", path.parent.name) or len(path.parent.name) > 64:
                raise ValueError("Invalid skill directory name")
    except (OSError, ValueError) as error:
        report.finding(path, str(error), type=layout)
    for issue in outline_issues(text, layout):
        report.finding(path, type=layout, **issue)
    audit_paths(report, path, package, text, layout)


if __name__ == "__main__":
    raise SystemExit(run(__doc__, audit_command(audit, configure)))
