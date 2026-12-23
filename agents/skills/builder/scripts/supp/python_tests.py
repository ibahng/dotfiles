"""Shared checks for Python tests stored under a skill's scripts/tests directory."""

import ast


def is_test_file(path):
    return path.name.startswith("test_") or path.name.endswith("_test.py")


def contains_tests(tree):
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test_"):
            return True
        if isinstance(node, ast.ClassDef) and any(
            (isinstance(base, ast.Attribute) and base.attr == "TestCase")
            or (isinstance(base, ast.Name) and base.id == "TestCase") for base in node.bases
        ):
            return True
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            if node.func.attr == "main" and isinstance(node.func.value, ast.Name) and node.func.value.id in ("unittest", "pytest"):
                return True
    return False


def script_test_issues(package, files):
    """Inspect selected Python sources without importing or executing them."""
    findings = []
    for path in sorted(files):
        if path.suffix != ".py":
            continue
        relative = path.relative_to(package)
        if any(part in ("__pycache__", ".venv", "node_modules", ".git") for part in relative.parts):
            continue
        try:
            tree = ast.parse(path.read_bytes(), filename=str(path))
        except (OSError, SyntaxError, ValueError) as error:
            findings.append({"path": path, "message": "Cannot inspect Python test layout", "error": str(error)})
            continue
        in_tests = len(relative.parts) >= 3 and relative.parts[:2] == ("scripts", "tests")
        test_content = contains_tests(tree)
        if in_tests and (is_test_file(path) or test_content) and not path.name.startswith("test_"):
            findings.append({"path": path, "message": "Python regression test filenames must start with test_"})
        if (is_test_file(path) or test_content) and not in_tests:
            findings.append({"path": path, "message": "Python tests belong under scripts/tests",
                             "suggested_directory": str(package / "scripts/tests"),
                             "embedded_tests": test_content and not is_test_file(path)})
    return findings


def check_script_tests(package):
    findings = script_test_issues(package, package.rglob("*.py"))
    if findings:
        raise ValueError("\n".join(f"{item['path']}: {item['message']}" for item in findings))
