import re
import subprocess

MAX_COMMITS = 40
MAX_FILES = 12
MAX_BRANCHES = 12
REVERTED = re.compile(r"This reverts commit ([0-9a-f]{7,40})")


def git(root, *arguments):
    result = subprocess.run(["git", "--no-optional-locks", "-c", "core.quotePath=false", "-C", str(root), *arguments],
                            capture_output=True, text=True, errors="replace")
    if result.returncode:
        raise ValueError(result.stderr.strip() or "Git command failed")
    return result.stdout


def repository_root(path):
    try:
        return git(path, "rev-parse", "--show-toplevel").rstrip("\n")
    except ValueError:
        return None


def commit_history(root):
    for entry in git(root, "log", "--branches", "HEAD", "--name-only",
                     "--format=%x1e%h%x1f%cI%x1f%s%x1f%b%x1f").split("\x1e")[1:]:
        commit, date, subject, body, files = entry.split("\x1f")
        yield {"commit": commit, "date": date, "subject": subject, "body": body,
               "files": [name for name in files.splitlines() if name]}


def summarize_commit(commit, pattern):
    files = [name for name in commit["files"] if pattern is None or pattern.search(name)] or commit["files"]
    summary = {"commit": commit["commit"], "date": commit["date"], "subject": commit["subject"],
               "files": files[:MAX_FILES], "file_count": len(commit["files"])}
    reverted = REVERTED.search(commit["body"])
    if reverted:
        summary["reverts"] = reverted[1][:12]
    return summary


def is_relevant(commit, pattern):
    return pattern is None or any(pattern.search(text) for text in (commit["subject"], commit["body"], *commit["files"]))


def uncommitted_files(root):
    entries = iter(git(root, "status", "--porcelain=v1", "-z", "--untracked-files=all").split("\0"))
    for entry in entries:
        if entry:
            yield {"status": entry[:2].strip(), "path": entry[3:]}
            if "R" in entry[:2] or "C" in entry[:2]:
                next(entries)


def collect(root, pattern, since, parse_time):
    has_commits = bool(git(root, "for-each-ref", "--count=1", "refs/heads").strip())
    relevant = [commit for commit in commit_history(root) if is_relevant(commit, pattern)] if has_commits else []
    recent = [commit for commit in relevant if since is None or parse_time(commit["date"]) >= since]
    older = [commit for commit in relevant if commit not in recent]
    changed = list(uncommitted_files(root))
    matching = [entry for entry in changed if pattern is None or pattern.search(entry["path"])]
    branches = git(root, "for-each-ref", "--sort=-committerdate", "refs/heads",
                   "--format=%(refname:short) | %(committerdate:short) | %(upstream:track)").splitlines()
    return {"branch": git(root, "branch", "--show-current").strip() or "(detached)",
            "branches": branches[:MAX_BRANCHES], "branch_count": len(branches),
            "commits": [summarize_commit(commit, pattern) for commit in recent[:MAX_COMMITS]],
            "commit_count": len(recent),
            "earlier_commit_count": len(older),
            "latest_earlier_commit": summarize_commit(older[0], pattern) if older else None,
            "uncommitted": matching[:MAX_COMMITS], "uncommitted_count": len(matching),
            "uncommitted_elsewhere_count": len(changed) - len(matching)}
