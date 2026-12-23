"""Check AGENTS.md structure, navigation links, and parent connections."""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent / "supp"))
from janitor_io import audit_command, run
from agents_builder import SECTIONS, agents_issues
from path_audit import audit_paths


def audit(report, scope, args):
    documents = [path for path in report.files(scope, args.include or ["*"], args.exclude) if path.name == "AGENTS.md"]
    if not documents:
        report.finding(scope, "No AGENTS.md found in scope")
    for path in documents:
        text = report.text(path)
        if text is None:
            continue
        chain = []
        parent = path.parent
        while parent == report.root or report.root in parent.parents:
            guidance = parent / "AGENTS.md"
            if guidance.is_file() and not guidance.is_symlink():
                chain.append(str(guidance.relative_to(report.root)))
            parent = parent.parent
        # Chains are evidence for the agent even when no defect is found.
        report.chains.append({"path": str(path.relative_to(report.root)), "guidance": list(reversed(chain))})
        for issue in agents_issues(report.root, path, text):
            report.finding(path, **issue)
        audit_paths(report, path, path.parent, text, "agents")
    report.details["expected_sections"] = list(SECTIONS)


if __name__ == "__main__":
    raise SystemExit(run(__doc__, audit_command(audit)))
