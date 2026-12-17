"""Print a bounded repository context inventory without writing files."""

import argparse
import json
from pathlib import Path
import re
import subprocess
import sys


SKIP = {
    ".git", ".venv", "venv", "node_modules", "__pycache__", ".cache",
    ".pytest_cache", ".mypy_cache", ".ruff_cache", "build", "dist", "target",
    "vendor", ".next", "coverage",
}
SAMPLES = {"package.json", "pyproject.toml", "Cargo.toml", "go.mod", "Makefile", "README.md", "main.py", "index.js", "index.ts", "__init__.py"}
SOURCE_SUFFIXES = {".py", ".js", ".ts", ".tsx", ".jsx", ".rs", ".go", ".sh", ".lua", ".toml", ".yaml", ".yml"}
MAX_ENTRIES = 30000
MAX_DEPTH = 8
MAX_GUIDANCE = 60
MAX_SKILLS = 60
MAX_TOP_LEVEL = 80


def metadata_value(lines, key):
    """Read common scalar frontmatter forms, leaving complex YAML for the agent."""
    for index, line in enumerate(lines):
        if not line.startswith(key + ":"):
            continue
        value = line.split(":", 1)[1].strip()
        if value in ("|", "|-", "|+", ">", ">-", ">+"):
            continuation = []
            for following in lines[index + 1:]:
                if following and not following[0].isspace():
                    break
                continuation.append(following.strip())
            return " ".join(continuation).strip()
        if value.startswith('"'):
            try:
                parsed = json.loads(value)
                return parsed if isinstance(parsed, str) else None
            except ValueError:
                return None
        if value.startswith("'") and value.endswith("'"):
            return value[1:-1].replace("''", "'")
        if not value or value.startswith(("[", "{", "&", "*", "!")):
            return None
        return re.split(r"\s+#", value, maxsplit=1)[0].strip()
    return None


def skill_metadata(path):
    # Read metadata only, with a fixed bound even for unfinished frontmatter.
    with path.open(encoding="utf-8") as source:
        if source.readline().strip() != "---":
            return None
        frontmatter = []
        for _ in range(80):
            line = source.readline(4096)
            if not line:
                return None
            if line.strip() == "---":
                break
            frontmatter.append(line.rstrip("\r\n"))
        else:
            return None
    name = metadata_value(frontmatter, "name")
    description = metadata_value(frontmatter, "description")
    if name != path.parent.name or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name or "") or len(name) > 64 or not description or len(description) > 1024:
        return None
    return {"name": name, "description": description}


def inventory(root):
    result = {"repository": str(root), "top_level": [], "guidance": [], "skills": [], "sample_candidates": {}, "gaps": [], "limits": []}
    stack = [(root, 0)]
    seen = 0
    samples = {}
    while stack:
        directory, depth = stack.pop()
        try:
            entries = sorted(directory.iterdir(), key=lambda path: path.name)
        except OSError as error:
            result["gaps"].append(f"Cannot list {directory.relative_to(root)}: {error.strerror}")
            continue
        children = []
        for path in entries:
            seen += 1
            if seen > MAX_ENTRIES:
                result["limits"].append(f"Stopped after {MAX_ENTRIES} entries.")
                stack.clear()
                break
            relative = path.relative_to(root)
            try:
                symlink = path.is_symlink()
                is_directory = not symlink and path.is_dir()
                if depth == 0 and len(result["top_level"]) < MAX_TOP_LEVEL:
                    result["top_level"].append({"path": str(relative), "kind": "symlink" if symlink else "directory" if is_directory else "file"})
                elif depth == 0 and len(result["top_level"]) == MAX_TOP_LEVEL:
                    if "Top-level listing capped at 80 entries." not in result["limits"]:
                        result["limits"].append("Top-level listing capped at 80 entries.")
                if symlink:
                    continue
                if is_directory:
                    if path.name in SKIP:
                        continue
                    if (path / ".git").exists():
                        result["gaps"].append(f"Skipped nested repository: {relative}")
                    elif depth < MAX_DEPTH:
                        children.append((path, depth + 1))
                    else:
                        result["limits"].append(f"Depth limit reached at {relative}")
                    continue
                if not path.is_file():
                    continue
                if path.name == "AGENTS.md":
                    result["guidance"].append(str(relative))
                if path.name == "SKILL.md" and len(relative.parts) == 4 and relative.parts[:2] in ((".agents", "skills"), ("agents", "skills")):
                    data = skill_metadata(path)
                    if data:
                        result["skills"].append({**data, "path": str(relative)})
                    else:
                        result["gaps"].append(f"Missing, invalid, or unsupported skill metadata: {relative}")
                if not any(part.startswith(".") for part in relative.parts) and path.stat().st_size < 65536 and (path.name in SAMPLES or path.suffix in SOURCE_SUFFIXES):
                    subsystem = relative.parts[0] if len(relative.parts) > 1 else "."
                    rank = (path.name not in SAMPLES, len(relative.parts), str(relative))
                    choices = samples.setdefault(subsystem, [])
                    choices.append((rank, str(relative)))
                    choices.sort()
                    del choices[2:]
            except (OSError, UnicodeError) as error:
                result["gaps"].append(f"Cannot inspect {relative}: {error}")
        stack.extend(reversed(children))

    result["guidance"].sort(key=lambda path: (len(Path(path).parts), path))
    result["sample_candidates"] = {key: [path for _, path in value] for key, value in sorted(samples.items())[:MAX_TOP_LEVEL]}
    if len(samples) > MAX_TOP_LEVEL:
        result["limits"].append("Sample suggestions capped at 80 subsystems.")
    for skill in result["skills"]:
        if len(skill["description"]) > 240:
            skill["description"] = skill["description"][:237] + "..."
            skill["description_truncated"] = True
    root_guidance = root / "AGENTS.md"
    if not root_guidance.is_symlink():
        try:
            with root_guidance.open(encoding="utf-8") as source:
                opening = source.read(4096).strip()
            if not opening:
                result["gaps"].append("Root AGENTS.md is empty.")
            elif not opening.startswith("# "):
                result["gaps"].append("Root AGENTS.md needs review; it may contain only a pointer to another overview.")
        except (OSError, UnicodeError):
            result["gaps"].append("Root AGENTS.md is missing or unreadable.")
    else:
        result["gaps"].append("Root AGENTS.md is a symlink; review its intended target explicitly.")
    global_guidance = Path.home() / ".agents" / "AGENTS.md"
    if global_guidance.is_symlink():
        result["gaps"].append("Global AGENTS.md is a symlink; review its intended target explicitly.")
    else:
        try:
            with global_guidance.open(encoding="utf-8") as source:
                opening = source.read(4096).strip()
            if not opening:
                result["gaps"].append("Global AGENTS.md is empty.")
            elif not opening.startswith("# "):
                result["gaps"].append("Global AGENTS.md needs review; it may contain only a pointer to another overview.")
        except (OSError, UnicodeError):
            result["gaps"].append("Global AGENTS.md is missing or unreadable.")
    for key, limit in (("guidance", MAX_GUIDANCE), ("skills", MAX_SKILLS), ("gaps", 40), ("limits", 20)):
        if len(result[key]) > limit:
            result["limits"].append(f"Showing {limit} of {len(result[key])} {key} entries.")
            result[key] = result[key][:limit]
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, help="repository root; defaults to the current Git root")
    args = parser.parse_args()
    try:
        root = args.root
        if root is None:
            git = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True, timeout=10)
            if git.returncode:
                parser.error("Cannot identify the repository. Supply --root after resolving the scope.")
            root = Path(git.stdout.removesuffix("\n"))
        root = root.expanduser().resolve(strict=True)
        if not root.is_dir():
            parser.error("--root must be a directory")
        print(json.dumps(inventory(root), ensure_ascii=True, indent=2))
    except (OSError, RuntimeError, subprocess.SubprocessError) as error:
        parser.error(str(error))
    return 0


if __name__ == "__main__":
    sys.exit(main())
