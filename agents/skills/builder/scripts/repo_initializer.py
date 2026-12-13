"""Create repository directories and their agreed AGENTS.md guidance."""

import sys

sys.dont_write_bytecode = True

from agents_builder import check_agents, plan_agents
from builder_io import BuildError, Changes, command, inside, lines


def agents_specs(root, spec):
    agents = spec.get("agents")
    if not isinstance(agents, list) or not all(isinstance(item, dict) for item in agents):
        raise BuildError("agents must be a list of AGENTS.md specifications")
    if not any(inside(root, item.get("directory", ".")) == root for item in agents):
        raise BuildError("Include an AGENTS.md specification for the root directory (.)")
    return agents


def directory_paths(root, spec):
    return [inside(root, directory) for directory in [".agents/skills", *lines(spec.get("directories", []), "directories")]]


def build(root, spec):
    plan = Changes(root)
    skills_dir = inside(root, ".agents/skills")
    if not skills_dir.exists() and (root / "agents/skills").exists():
        raise BuildError("The repository already has agents/skills. Resolve the canonical skill location before scaffolding.")
    for directory in directory_paths(root, spec):
        plan.directory(directory)
    plan_agents(plan, agents_specs(root, spec))
    keep = spec.get("keep_empty_skills", False)
    if not isinstance(keep, bool):
        raise BuildError("keep_empty_skills must be true or false")
    if keep:
        plan.file(skills_dir / ".gitkeep", "")
    return plan


def check(root, spec):
    for directory in directory_paths(root, spec):
        if not directory.is_dir():
            raise BuildError(f"Missing directory: {directory}")
    for agent in agents_specs(root, spec):
        check_agents(root, agent.get("directory", "."))
    if spec.get("keep_empty_skills", False) and not inside(root, ".agents/skills/.gitkeep").is_file():
        raise BuildError("Missing requested .agents/skills/.gitkeep")


if __name__ == "__main__":
    raise SystemExit(command(__doc__, build, check))
