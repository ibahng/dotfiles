"""Detect literal filesystem references in skill Markdown and test their targets."""

import re
from itertools import chain
from pathlib import Path
from urllib.parse import unquote

from builder_io import prose_lines


SUFFIXES = set("""
md markdown txt rst json jsonc yaml yml toml ini cfg conf env xml csv tsv log
pdf docx xlsx pptx png jpg jpeg gif svg webp ico zip tar gz sql db sqlite html
css scss js jsx ts tsx py sh bash zsh fish rb go rs lua swift java c h cpp hpp
ipynb lock service
""".split())
FILENAMES = {"Makefile", "Dockerfile", "Brewfile", "LICENSE", "README", "Gemfile",
             "Procfile", "CMakeLists.txt", ".gitignore", ".env", ".zshrc", ".bashrc"}
LINK = re.compile(r'!?\[[^\]\n]*\]\(\s*(?:<([^>\n]+)>|([^\s()]+))(?:\s+[^)]*)?\)')
DEFINITION = re.compile(r'^\s*\[[^\]\n]+\]:\s*(?:<([^>\n]+)>|([^\s]+))')
INLINE = re.compile(r'`(?P<value>[^`\n]+)`')
QUOTED = re.compile(r'(?P<quote>["\'])(?P<value>[^\n]+?)(?P=quote)')
TOKEN = re.compile(r'(?:\\ |<[^<>\s]+>|\$\{[^{}\s]+\}|[^\s\x60"\'(),;|<>])+')
URL = re.compile(r'(?:[A-Za-z][\w+.-]*://|mailto:)[^\s\x60"\'<>\])]+')
COMMAND = re.compile(r'^(?:python[\d.]*|bash|sh|zsh|node|uv|git|make|npm|npx|cat|cd|ls|cp|mv|rm|mkdir|read|run|open|grep|rg|find|sed|awk|chmod|source)\s', re.I)
DYNAMIC = re.compile(r'[$*?{}\[\]<>]|^/path/to(?:/|$)|^path/to(?:/|$)')


def looks_like_path(value, quoted=False):
    if not value or "://" in value or value.startswith(("--", "#", "//")):
        return False
    if re.match(r'^[A-Za-z]:[\\/]', value):
        return True
    if "/" in value:
        return bool(re.search(r'[\w.*?{}$<>~-]/|/[\w.*?{}$<>~-]', value))
    suffix = Path(value).suffix.lower().lstrip(".")
    return (value in FILENAMES or suffix in SUFFIXES
            or (quoted and bool(re.fullmatch(r"[a-z][a-z0-9_-]{0,15}", suffix))))


def clean_token(value):
    value = value.strip(",:;!").rstrip(".")
    value = re.sub(r":\d+(?::\d+)?$", "", value)
    if value.startswith("[") and value.endswith("]"):
        value = value[1:-1]
    if re.match(r'^(?:--[\w-]+|[A-Za-z_][\w-]*)=', value):
        value = value.split("=", 1)[1]
    return value.replace("\\ ", " ")


def extract_paths(text):
    """Yield source line, column, path and syntax; code examples are candidates."""
    prose = {index for index, _ in prose_lines(text)}
    for index, line in enumerate(text.splitlines()):
        masked = list(line)

        def mask(start, end):
            masked[start:end] = " " * (end - start)

        for match in chain(LINK.finditer(line), DEFINITION.finditer(line)):
            group = 1 if match[1] is not None else 2
            value = match[group]
            mask(*match.span())
            if value.startswith(("#", "//")) or re.match(r'^[A-Za-z][\w+.-]*:', value):
                continue
            value = unquote(value.split("#", 1)[0].split("?", 1)[0])
            if value:
                yield index + 1, match.start(group) + 1, value, "link" if index in prose else "example"
        for match in URL.finditer("".join(masked)):
            mask(*match.span())
        for pattern in (INLINE, QUOTED):
            for match in pattern.finditer("".join(masked)):
                value = clean_token(match["value"].strip())
                # Leave compound commands available for token/inner-quote scanning.
                if (not looks_like_path(value, quoted=True) or re.search(r'["\']|\s--', value)
                        or COMMAND.match(value)):
                    continue
                mask(*match.span())
                yield index + 1, match.start("value") + 1, value, "text" if index in prose else "example"
        for match in TOKEN.finditer("".join(masked)):
            value = clean_token(match[0])
            if looks_like_path(value):
                yield index + 1, match.start() + 1, value, "text" if index in prose else "example"


def resolve_path(value, syntax, source, package, root):
    """Return status and tested locations without opening or executing a target."""
    if DYNAMIC.search(value) or re.match(r'^[A-Za-z]:[\\/]', value):
        return "deferred", [], []
    try:
        path = Path(value).expanduser()
    except RuntimeError:
        return "deferred", [], []
    if path.is_absolute():
        candidates = [path]
    elif syntax == "link":
        candidates = [source.parent / path]
    else:
        candidates = [base / path for base in (package, source.parent, root)]
    checked = []
    found = []
    inaccessible = False
    for candidate in candidates:
        location = str(candidate)
        if location in checked:
            continue
        checked.append(location)
        try:
            candidate.stat()
            if not any(candidate.resolve() == Path(other).resolve() for other in found):
                found.append(location)
        except (FileNotFoundError, NotADirectoryError):
            continue
        except (OSError, ValueError, RuntimeError):
            inaccessible = True
    if inaccessible:
        return "unverified", checked, found
    if len(found) > 1:
        return "ambiguous", checked, found
    if found:
        return "exists", checked, found
    return ("broken_link" if syntax == "link" else "missing_candidate"), checked, found


def audit_paths(report, source, package, text, layout):
    counts = report.details.setdefault("path_checks", {})
    groups = {}
    for line, column, value, syntax in extract_paths(text):
        groups.setdefault((value, syntax), []).append({"line": line, "column": column})
    for (value, syntax), locations in groups.items():
        status, checked, found = resolve_path(value, syntax, source, package, report.root)
        counts[status] = counts.get(status, 0) + len(locations)
        if status == "exists":
            if (layout == "router" and syntax == "link" and value.startswith("references/")
                    and not Path(found[0]).is_file()):
                report.finding(source, "Procedure link must target a file", destination=value,
                               type=layout, locations=locations)
            continue
        detail = {"destination": value, "syntax": syntax, "status": status,
                  "locations": locations, "checked": checked, "existing": found, "type": layout}
        if status == "broken_link":
            report.finding(source, "Broken resource link", **detail)
        elif status == "missing_candidate":
            report.finding(source, "Path does not exist at any tested location; review intent", **detail)
        else:
            report.details.setdefault("path_review", []).append(
                {"path": str(source.relative_to(report.root)), **detail})
            if status == "unverified":
                report.finding(source, "Path existence could not be verified", **detail)
