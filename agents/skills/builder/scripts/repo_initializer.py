"""Plan, create, and verify repository directories and AGENTS.md guidance."""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent / "supp"))

from agents_builder import check_agents, local_link_issues, plan_agents
from builder_io import BuildError, Changes, check_link, command, inside, lines, require_text


def agents_specs(root, spec):
    agents = spec.get("agents")
    if not isinstance(agents, list) or not all(isinstance(item, dict) for item in agents):
        raise BuildError("agents must be a list of AGENTS.md specifications")
    directories = [inside(root, item.get("directory", ".")) for item in agents]
    if root not in directories:
        raise BuildError("Include an AGENTS.md specification for the root directory (.)")
    if len(set(directories)) != len(directories):
        raise BuildError("Each AGENTS.md directory must appear exactly once")
    return agents


def skills_directory(root, spec):
    if "skills_dir" in spec:
        directory = inside(root, spec["skills_dir"])
        if directory == root:
            raise BuildError("skills_dir must name a directory below the repository root")
        return directory
    # Reuse an unambiguous existing conventional root; choose the usual
    # default for a new repository. Do not create competing roots implicitly.
    candidates = [root / ".agents/skills", root / "agents/skills"]
    existing = [path for path in candidates if path.exists() or path.is_symlink()]
    if len(existing) > 1:
        raise BuildError("Multiple conventional skills directories exist; specify skills_dir explicitly")
    directory = existing[0] if existing else candidates[0]
    return inside(root, str(directory.relative_to(root)))


def claude_skills_link(root, skills_dir):
    """Claude Code reads .claude/skills; keep .agents/skills as the only source."""
    if skills_dir == root / ".agents/skills":
        return root / ".claude/skills", "../.agents/skills"
    return None


def directory_paths(root, spec, skills_dir=None):
    skills_dir = skills_dir if skills_dir is not None else skills_directory(root, spec)
    return [skills_dir] + [inside(root, directory) for directory in lines(spec.get("directories", []), "directories")]


def keep_marker(spec):
    keep = spec.get("keep_empty_skills", False)
    if not isinstance(keep, bool):
        raise BuildError("keep_empty_skills must be true or false")
    return keep


def validate_planned_links(plan):
    planned = set(plan.directories) | set(plan.files)
    issues = []
    for path, item in plan.files.items():
        if path.name == "AGENTS.md":
            for issue in local_link_issues(path, item.text, planned):
                issues.append(f"{path.relative_to(plan.root)}: {issue['message']} ({issue['destination']})")
    if issues:
        raise BuildError("\n".join(issues))


def build(root, spec):
    plan = Changes(root)
    skills_dir = skills_directory(root, spec)
    keep = keep_marker(spec)
    for directory in directory_paths(root, spec, skills_dir):
        plan.directory(directory)
    link = claude_skills_link(root, skills_dir)
    if link:
        plan.symlink(*link)
    plan_agents(plan, agents_specs(root, spec))
    if keep:
        plan.file(skills_dir / ".gitkeep", "")
    validate_planned_links(plan)
    return plan


def check(root, spec):
    skills_dir = skills_directory(root, spec)
    agents = agents_specs(root, spec)
    keep = keep_marker(spec)
    for directory in directory_paths(root, spec, skills_dir):
        if not directory.is_dir():
            raise BuildError(f"Missing directory: {directory}")
    link = claude_skills_link(root, skills_dir)
    if link:
        inside(root, ".claude")
        check_link(*link)
    for agent in agents:
        check_agents(root, agent.get("directory", "."))
    if keep:
        marker = inside(root, str((skills_dir / ".gitkeep").relative_to(root)))
        if require_text(marker) != "":
            raise BuildError(f"Expected an empty marker: {marker}")
    # A full agreed specification also checks reproducibility. Path-only
    # checks remain useful after contributors deliberately revise guidance.
    full = ["title" in agent for agent in agents]
    if any(full):
        if not all(full):
            raise BuildError("For --check, supply complete guidance specifications or directory-only entries")
        plan = build(root, spec)
        for path, item in plan.files.items():
            if item.previous != item.text:
                raise BuildError(f"Scaffold differs from the agreed specification: {path}")
    elif any(set(agent) - {"directory"} for agent in agents):
        raise BuildError("Directory-only --check entries accept only directory")


if __name__ == "__main__":
    raise SystemExit(command(__doc__, build, check))
