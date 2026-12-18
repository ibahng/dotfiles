"""Print a bounded repository context inventory without writing files."""

import argparse
import codecs
from collections import deque
from itertools import islice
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
SAMPLES = {"README", "README.md", "README.rst", "README.txt", "package.json", "pyproject.toml",
           "Cargo.toml", "go.mod", "Makefile", "CMakeLists.txt", "Brewfile", "pom.xml",
           "build.gradle", "Gemfile", "requirements.txt", "main.py", "index.js", "index.ts", "__init__.py"}
CODE_SUFFIXES = {".py", ".js", ".jsx", ".ts", ".tsx", ".rs", ".go", ".sh", ".lua", ".rb",
                 ".java", ".c", ".cpp", ".h", ".swift"}
SOURCE_SUFFIXES = CODE_SUFFIXES | {".toml", ".yaml", ".yml"}
SENSITIVE_NAME = re.compile(r"secret|credential|password|token|private|(?:api|ssh)[_-]?key|(?:^|[_.-])(?:env|local|config|settings|auth)(?:$|[_.-])", re.I)
MAX_ENTRIES = 30000
MAX_DEPTH = 8
MAX_GUIDANCE = 60
MAX_SKILLS = 60
MAX_TOP_LEVEL = 80
MAX_CHILDREN = 24
MAX_GUIDANCE_FILE_BYTES = 16 * 1024
DEFAULT_GUIDANCE_BYTES = 64 * 1024
MAX_SAMPLE_FILE_BYTES = 4 * 1024
DEFAULT_SAMPLE_BYTES = 12 * 1024
MAX_SAMPLE_FILES = 12
MAX_SKILL_BYTES = 16 * 1024


def metadata_value(lines, key):
    """Read common scalar frontmatter forms, leaving complex YAML for the agent."""
    for index, line in enumerate(lines):
        if not line.startswith(key + ":"):
            continue
        value = line.split(":", 1)[1].strip()
        continuation = []
        for following in lines[index + 1:]:
            if following and not following[0].isspace():
                break
            continuation.append(following.strip())
        if value in ("|", "|-", "|+", ">", ">-", ">+"):
            separator = "\n" if value.startswith("|") else " "
            return separator.join(continuation).strip()
        if continuation:
            value = " ".join([value, *continuation]).strip()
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
        if source.readline(4096).strip() != "---":
            return None
        frontmatter = []
        for _ in range(80):
            line = source.readline(4096)
            if not line or (len(line) == 4096 and not line.endswith("\n")):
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


def read_excerpt(path, budget):
    """Read up to a byte budget without splitting a UTF-8 character."""
    with path.open("rb") as source:
        data = source.read(budget + 1)
    complete = len(data) <= budget
    decoder = codecs.getincrementaldecoder("utf-8")()
    text = decoder.decode(data[:budget], final=complete)
    if "\0" in text:
        raise ValueError("binary content")
    return text, complete, min(len(data), budget)


def within_source_tree(root, target):
    if root not in target.parents:
        return False
    if any(part in SKIP for part in target.relative_to(root).parts[:-1]):
        return False
    return not any((parent / ".git").exists() for parent in target.parents if root in parent.parents)


def usable_guidance(text):
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    if len(lines) < 2 or not lines[0].startswith("# "):
        return False
    return any(not (line.startswith("#") or re.fullmatch(
        r"(?:[-*] +)?(?:[Ss]ee +)?\[[^\]]+\]\([^)]*\)[.]?", line)) for line in lines[1:])


def has_navigation(text):
    match = re.search(r"^## Navigation\s*$([\s\S]*?)(?=^## |\Z)", text, re.M)
    return bool(match and match[1].strip() not in ("", "None required.", "- None required."))


def sample_eligible(path):
    return (path.name in SAMPLES or
            (path.suffix.lower() in CODE_SUFFIXES and not SENSITIVE_NAME.search(path.stem)))


def read_guidance(root, discovered, result, budget, file_budget, global_path):
    # Root guidance takes priority, followed by the expressly configured
    # global guide and then repository guidance in breadth-first order.
    paths = [(root / "AGENTS.md", ".", False), (global_path, "global", True)]
    paths.extend((root / name, str(Path(name).parent), False)
                 for name in discovered if name != "AGENTS.md")
    documents = []
    loaded = {}
    remaining = budget
    for path, scope, shared in paths:
        label = str(path) if shared else str(path.relative_to(root))
        record = {"path": label, "scope": scope}
        documents.append(record)
        try:
            # The global guide is an explicit discovery location and can be
            # deployed by symlink. Repository guidance must stay in scope.
            target = path.resolve(strict=True)
            if not shared and not within_source_tree(root, target):
                raise ValueError("guidance target is outside the repository source scope")
            if not target.is_file():
                raise ValueError("guidance is not a regular file")
            if path != target:
                record["resolved_path"] = str(target)
            if target in loaded:
                original = loaded[target]
                record.update(status="alias", same_as=original["path"], target_status=original["status"])
                continue
            if remaining <= 0:
                record["status"] = "omitted"
                record["reason"] = "guidance byte budget"
                continue
            text, complete, consumed = read_excerpt(target, min(remaining, file_budget))
            remaining -= consumed
            record.update(text=text, status="complete" if complete else "truncated")
            loaded[target] = record
            if not complete:
                result["limits"].append(f"Guidance excerpt truncated: {label}")
            if not text.strip():
                result["gaps"].append(f"Guidance is empty: {label}")
            elif complete and not usable_guidance(text):
                result["gaps"].append(f"Guidance needs review; may be a pointer or nonstandard file: {label}")
        except (OSError, UnicodeError, ValueError, RuntimeError) as error:
            record.update(status="unavailable", reason=str(error))
            result["gaps"].append(f"Cannot load guidance {label}: {error}")
    omitted = sum(document["status"] == "omitted" for document in documents)
    if omitted:
        result["limits"].append(f"Guidance budget or document count omitted {omitted} guide(s).")
    result["guidance_documents"] = documents
    result["guidance_bytes_loaded"] = budget - remaining


def read_samples(root, samples, result, budget):
    """Load bounded representative evidence for subsystems lacking local guidance."""
    documents = {document["path"]: document for document in result["guidance_documents"]}
    guides = set()
    for document in documents.values():
        source = documents.get(document.get("same_as"), document)
        if source["status"] == "complete" and source.get("text") and usable_guidance(source["text"]):
            # A root guide containing only rules may leave the project purpose
            # unexplained. Prefer a README or manifest in that case.
            if document["scope"] == "." and "## Standards" in source["text"] and not has_navigation(source["text"]):
                continue
            guides.add(document["scope"])
    remaining = budget
    excerpts = []
    if budget == 0:
        result.update(sample_documents=[], sample_bytes_loaded=0)
        return
    for subsystem, candidates in sorted(samples.items()):
        if subsystem in guides:
            continue
        for _, name in candidates:
            path = root / name
            # Prefer known manifests and overviews, then ordinary source.
            # Sensitive-looking names and arbitrary config stay as suggestions.
            if not sample_eligible(path):
                continue
            if remaining <= 0 or len(excerpts) >= MAX_SAMPLE_FILES:
                result["limits"].append("Representative sample budget reached.")
                result["sample_documents"] = excerpts
                result["sample_bytes_loaded"] = budget - remaining
                return
            try:
                target = path.resolve(strict=True)
                if target != path or not within_source_tree(root, target) or not target.is_file():
                    raise ValueError("sample is not an in-scope regular file")
                text, complete, consumed = read_excerpt(target, min(remaining, MAX_SAMPLE_FILE_BYTES))
                remaining -= consumed
                excerpts.append({"path": name, "subsystem": subsystem,
                                 "status": "complete" if complete else "truncated", "text": text})
            except (OSError, UnicodeError, ValueError, RuntimeError) as error:
                result["gaps"].append(f"Cannot read representative sample {name}: {error}")
    result["sample_documents"] = excerpts
    result["sample_bytes_loaded"] = budget - remaining


def discover_skills(root, result):
    seen = {}
    remaining = MAX_SKILL_BYTES
    for discovery in (root / ".agents/skills", root / "agents/skills"):
        if not discovery.exists() and not discovery.is_symlink():
            continue
        try:
            target_root = discovery.resolve(strict=True)
            if not within_source_tree(root, target_root) or not target_root.is_dir():
                raise ValueError("skill discovery root is outside source scope")
            entries = list(islice(discovery.iterdir(), MAX_ENTRIES + 1))
            if len(entries) > MAX_ENTRIES:
                result["limits"].append(f"Skill discovery listing capped: {discovery.relative_to(root)}")
            for child in sorted(entries[:MAX_ENTRIES]):
                entry = child / "SKILL.md"
                if not entry.exists() and not entry.is_symlink():
                    continue
                relative = str(entry.relative_to(root))
                try:
                    target = entry.resolve(strict=True)
                    if not within_source_tree(root, target) or not target.is_file():
                        raise ValueError("skill entrypoint target is outside source scope")
                    if target in seen:
                        if child.name != seen[target]["name"]:
                            raise ValueError("skill alias directory name does not match declared name")
                        seen[target].setdefault("aliases", []).append(relative)
                        continue
                    if len(result["skills"]) >= MAX_SKILLS:
                        result["limits"].append(f"Skill entrypoint count capped at {MAX_SKILLS}.")
                        return
                    data = skill_metadata(target)
                    if not data or data["name"] != child.name:
                        raise ValueError("invalid or unsupported skill metadata or discovery name")
                    description = data["description"].encode("utf-8")
                    if len(description) > remaining:
                        data["description"] = description[:remaining].decode("utf-8", errors="ignore")
                        data["description_truncated"] = True
                    remaining -= min(len(description), remaining)
                    record = {**data, "path": relative}
                    if entry != target:
                        record["resolved_path"] = str(target)
                    seen[target] = record
                    result["skills"].append(record)
                except (OSError, UnicodeError, ValueError, RuntimeError) as error:
                    result["gaps"].append(f"Cannot load skill metadata {relative}: {error}")
        except (OSError, ValueError, RuntimeError) as error:
            result["gaps"].append(f"Cannot inspect skill root {discovery.relative_to(root)}: {error}")
    if not remaining:
        result["limits"].append("Skill description byte budget reached.")


def inventory(root, guidance_budget=DEFAULT_GUIDANCE_BYTES, guidance_limit=MAX_GUIDANCE,
              sample_budget=DEFAULT_SAMPLE_BYTES, global_path=None, guidance_file_budget=MAX_GUIDANCE_FILE_BYTES):
    root = root.resolve()
    global_path = global_path if global_path is not None else Path.home() / ".agents" / "AGENTS.md"
    result = {"repository": str(root), "top_level": [], "subsystems": [], "guidance": [],
              "skills": [], "sample_candidates": {}, "gaps": [], "limits": []}
    queue = deque([(root, 0)])
    seen = 0
    samples = {}
    while queue and seen < MAX_ENTRIES:
        directory, depth = queue.popleft()
        # Bound the number of entries actually processed across the tree.
        try:
            remaining = MAX_ENTRIES - seen
            with_entry_limit = list(islice(directory.iterdir(), remaining + 1))
            overflow = len(with_entry_limit) > remaining
            entries = sorted(with_entry_limit[:remaining], key=lambda path: path.name)
        except OSError as error:
            result["gaps"].append(f"Cannot list {directory.relative_to(root)}: {error}")
            continue
        seen += len(entries)
        if overflow:
            result["limits"].append(f"Stopped after {MAX_ENTRIES} entries.")
        guide = directory / "AGENTS.md"
        try:
            if guide.exists() or guide.is_symlink():
                result["guidance"].append(str(guide.relative_to(root)))
        except OSError as error:
            result["gaps"].append(f"Cannot inspect guidance {guide.relative_to(root)}: {error}")
        children = []
        for path in entries:
            relative = path.relative_to(root)
            try:
                symlink = path.is_symlink()
                is_directory = not symlink and path.is_dir()
                kind = "symlink" if symlink else "directory" if is_directory else "file"
                if depth == 0 and len(result["top_level"]) < MAX_TOP_LEVEL:
                    result["top_level"].append({"path": str(relative), "kind": kind})
                if depth == 1 and path.name not in SKIP:
                    children.append({"name": path.name, "kind": kind})
                if symlink:
                    continue
                if is_directory:
                    if path.name in SKIP:
                        continue
                    if (path / ".git").exists():
                        result["gaps"].append(f"Skipped nested repository: {relative}")
                    elif depth < MAX_DEPTH:
                        queue.append((path, depth + 1))
                    else:
                        result["limits"].append(f"Depth limit reached at {relative}")
                    continue
                if not path.is_file():
                    continue
                if (not any(part.startswith(".") for part in relative.parts)
                        and path.stat().st_size < 65536 and (path.name in SAMPLES or path.suffix in SOURCE_SUFFIXES)):
                    subsystem = relative.parts[0] if len(relative.parts) > 1 else "."
                    rank = (not sample_eligible(path), path.name not in SAMPLES, len(relative.parts),
                            not path.name.startswith("README"), str(relative))
                    choices = samples.setdefault(subsystem, [])
                    choices.append((rank, str(relative)))
                    choices.sort()
                    del choices[2:]
            except (OSError, UnicodeError) as error:
                result["gaps"].append(f"Cannot inspect {relative}: {error}")
        if depth == 0 and len(entries) > MAX_TOP_LEVEL:
            result["limits"].append(f"Top-level listing capped at {MAX_TOP_LEVEL} entries.")
        if depth == 1 and len(result["subsystems"]) == MAX_TOP_LEVEL:
            note = f"Subsystem maps capped at {MAX_TOP_LEVEL} entries."
            if note not in result["limits"]:
                result["limits"].append(note)
        if depth == 1 and len(result["subsystems"]) < MAX_TOP_LEVEL:
            result["subsystems"].append({"path": str(directory.relative_to(root)),
                                         "children": children[:MAX_CHILDREN], "child_count": len(children),
                                         "truncated": len(children) > MAX_CHILDREN or overflow})
        if overflow:
            queue.clear()
    if queue:
        result["limits"].append(f"Stopped after {MAX_ENTRIES} entries.")
    result["entries_inspected"] = seen
    result["budgets"] = {"guidance_bytes": guidance_budget, "guidance_file_bytes": guidance_file_budget,
                         "guidance_documents": guidance_limit, "sample_bytes": sample_budget}

    discovered = sorted(set(result["guidance"]), key=lambda path: (len(Path(path).parts), path))
    result["guidance"] = discovered[:guidance_limit]
    if len(discovered) > guidance_limit:
        result["limits"].append(f"Showing {guidance_limit} of {len(discovered)} repository guidance paths.")
    read_guidance(root, discovered[:guidance_limit], result, guidance_budget, guidance_file_budget, global_path)
    discover_skills(root, result)
    if len(samples) > MAX_TOP_LEVEL:
        result["limits"].append(f"Sample suggestions capped at {MAX_TOP_LEVEL} subsystems.")
    samples = dict(sorted(samples.items())[:MAX_TOP_LEVEL])
    result["sample_candidates"] = {key: [path for _, path in value] for key, value in samples.items()}
    read_samples(root, samples, result, sample_budget)
    for key, cap in (("gaps", 40), ("limits", 20)):
        if len(result[key]) > cap:
            count = len(result[key])
            result[key] = result[key][:cap - 1] + [f"Additional {key} omitted: {count - cap + 1}."]
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, help="repository root; defaults to the current Git root")
    parser.add_argument("--guidance-budget", type=int, default=DEFAULT_GUIDANCE_BYTES,
                        help="total UTF-8 bytes of guidance text to load")
    parser.add_argument("--guidance-file-budget", type=int, default=MAX_GUIDANCE_FILE_BYTES,
                        help="maximum UTF-8 bytes per guidance document")
    parser.add_argument("--guidance-limit", type=int, default=MAX_GUIDANCE,
                        help="maximum repository guidance documents to load")
    parser.add_argument("--pretty", action="store_true", help="format JSON with indentation for human review")
    parser.add_argument("--sample-budget", type=int, default=DEFAULT_SAMPLE_BYTES,
                        help="total UTF-8 bytes of representative excerpts (0 disables)")
    args = parser.parse_args()
    if min(args.guidance_budget, args.guidance_file_budget, args.guidance_limit) < 1 or args.sample_budget < 0:
        parser.error("Guidance budget and limit must be positive; sample budget must be nonnegative")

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
        print(json.dumps(inventory(root, args.guidance_budget, args.guidance_limit, args.sample_budget,
                                   guidance_file_budget=args.guidance_file_budget), ensure_ascii=True,
                         indent=2 if args.pretty else None, separators=None if args.pretty else (",", ":")))
    except (OSError, RuntimeError, subprocess.SubprocessError) as error:
        parser.error(str(error))
    return 0


if __name__ == "__main__":
    sys.exit(main())
