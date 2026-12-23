"""Shared placement and naming rules for a skill's executable scripts and helpers."""

import ast
import re

from python_tests import contains_tests

SCRIPT_SUFFIXES = {".py", ".sh", ".bash", ".zsh", ".js", ".mjs", ".cjs", ".ts", ".rb", ".pl"}
IGNORED_DIRECTORIES = {"__pycache__", ".venv", "venv", "node_modules", ".git"}
MENTION = re.compile(r"""(?:(?P<owner>[^\s/"'`()\[\]]+)/)?(?<![\w-])scripts/(?P<file>[\w./-]*[\w-])""")
INTERPRETER = re.compile(r"""(?:^|[\s`])(?:python[\d.]*|uv\s+run|bash|sh|zsh|node|ruby|perl)\s[^\n`]*$""")
DECLARATIONS = (ast.Import, ast.ImportFrom, ast.FunctionDef, ast.AsyncFunctionDef,
                ast.ClassDef, ast.Assign, ast.AnnAssign)


def script_stem(reference_stem):
    return reference_stem.replace("-", "_")


def is_script_source(package, path):
    relative = path.relative_to(package)
    return (relative.parts[0] == "scripts" and path.suffix in SCRIPT_SUFFIXES
            and not IGNORED_DIRECTORIES.intersection(relative.parts))


def parse_python(path, text):
    if path.suffix != ".py":
        return None
    try:
        return ast.parse(text)
    except (SyntaxError, ValueError):
        return None


def has_main_guard(tree):
    return any(isinstance(node, ast.If) and any(isinstance(name, ast.Name) and name.id == "__name__"
                                                for name in ast.walk(node.test))
               for node in tree.body)


def is_import_only(tree):
    def configures_imports(node):
        return isinstance(node, ast.Expr) and (
            isinstance(node.value, ast.Constant)
            or (isinstance(node.value, ast.Call) and ast.unparse(node.value.func).startswith("sys.path.")))

    return all(isinstance(node, DECLARATIONS) or configures_imports(node) for node in tree.body)


def mentions(package, text):
    """Yield each path below this package's scripts directory and whether a command runs it."""
    for line in text.splitlines():
        for match in MENTION.finditer(line):
            owner = match["owner"]
            if owner in (None, ".", "..", package.name) or owner.startswith(("<", "$")):
                yield match["file"], bool(INTERPRETER.search(line[:match.start()]))


def layout_issues(package, sources, documents, layout):
    """Check script sources against instructions; both map absolute paths to text.

    layout is flat, router, or workflow. Router scripts are named after the reference procedure
    that runs them, and a flat skill's script after its directory. Workflow scripts have no name rule.
    """
    scripts = package / "scripts"
    references = package / "references"
    mentioned_by = {}
    commanded = set()
    for document, text in documents.items():
        for name, runs in mentions(package, text):
            mentioned_by.setdefault(scripts / name, set()).add(document)
            if runs:
                commanded.add(scripts / name)
    procedures = {}
    if layout == "router":
        procedures = {script_stem(path.stem): path for path in documents if references in path.parents}
    elif layout == "flat":
        procedures = {script_stem(package.name): package / "SKILL.md"}
    issues = []
    claimed = {}
    misnamed = []

    def issue(path, message, suggested=None):
        issues.append({"path": path, "message": message,
                       **({"suggested": suggested.relative_to(package).as_posix()} if suggested else {})})

    for path, text in sorted(sources.items()):
        if not is_script_source(package, path):
            continue
        parts = path.relative_to(scripts).parts
        tree = parse_python(path, text)
        if tree is not None and contains_tests(tree) or parts[0] == "tests":
            continue
        if parts[0] == "supp" and len(parts) > 1:
            if path in commanded or (tree is not None and has_main_guard(tree)):
                issue(path, "scripts/supp holds import-only helpers; keep the command a procedure runs at the top of scripts")
            continue
        helper = scripts / "supp" / path.name
        if len(parts) > 1:
            issue(path, "Place scripts at the top of scripts, helpers in scripts/supp, and tests in scripts/tests")
            continue
        callers = mentioned_by.get(path, set())
        if not callers or (tree is not None and is_import_only(tree)):
            issue(path, "Helper is not executed by the instructions; move it to scripts/supp", helper)
            continue
        if layout == "workflow":
            continue
        stem = script_stem(path.stem)
        if stem not in procedures and layout == "flat":
            misnamed.append(path)
        elif stem not in procedures:
            routed = sorted(caller for caller in callers if references in caller.parents)
            if len(routed) == 1:
                issue(path, "Script name must match the reference procedure that runs it",
                      scripts / (script_stem(routed[0].stem) + path.suffix))
            else:
                issue(path, "Script name must match one reference procedure; give each procedure its own "
                            "same-named command and move shared code to scripts/supp")
        elif procedures[stem] not in callers:
            issue(path, f"Same-named procedure {procedures[stem].relative_to(package).as_posix()} does not run this script")
        elif stem in claimed:
            issue(path, f"Procedure already has a script: {claimed[stem].name}; combine them as subcommands")
        else:
            claimed[stem] = path
    for path in misnamed:
        expected = scripts / (script_stem(package.name) + path.suffix)
        if claimed or len(misnamed) > 1:
            issue(path, f"Flat skill needs one script named after its directory; combine commands as subcommands of {expected.name}")
        else:
            issue(path, "Flat skill script name must match the skill directory", expected)
    return issues


def package_contents(package):
    """Load script sources and instructions, leaving nested skill packages to their own checks."""
    nested = [entry.parent for entry in package.rglob("SKILL.md") if entry.parent != package]

    def owned(path):
        return path.is_file() and not path.is_symlink() and not any(parent in path.parents for parent in nested)

    sources = {path: path.read_text(encoding="utf-8", errors="replace")
               for path in (package / "scripts").rglob("*") if owned(path) and is_script_source(package, path)}
    documents = {path: path.read_text(encoding="utf-8", errors="replace")
                 for path in [package / "SKILL.md", *(package / "references").rglob("*.md")] if owned(path)}
    return sources, documents


def describe(issue):
    suggestion = f" (suggested: {issue['suggested']})" if "suggested" in issue else ""
    return f"{issue['path']}: {issue['message']}{suggestion}"


def check_script_layout(package, layout):
    issues = layout_issues(package, *package_contents(package), layout)
    if issues:
        raise ValueError("\n".join(describe(issue) for issue in issues))
