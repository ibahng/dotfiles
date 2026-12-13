"""Check AGENTS.md structure, navigation links, and ancestor connections."""

import sys

sys.dont_write_bytecode = True
from janitor_io import local_target, markdown_targets, run
from agents_builder import check_agents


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
        try:
            check_agents(report.root, str(path.parent.relative_to(report.root)))
        except (OSError, ValueError) as error:
            report.finding(path, str(error))
        for destination in markdown_targets(text):
            target = local_target(path, destination, report.root)
            if target is not None and not target.exists():
                report.finding(path, "Broken local link", destination=destination)


def configure(parser):
    pass


if __name__ == "__main__":
    raise SystemExit(run(__doc__, configure, audit))
