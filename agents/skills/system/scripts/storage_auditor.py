#!/usr/bin/env python3

import argparse
from bisect import bisect_left
from collections import Counter
from dataclasses import asdict, dataclass, field
import heapq
import html
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import time


MIB = 1024 ** 2
REPORT_LIMIT = 15
SYSTEM_DATA = Path("/System/Volumes/Data")
CACHES = {"__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache"}
BUILD_DIRS = {"build", "dist", "target", "node_modules", ".venv"}
ARCHIVES = (".zip", ".tar", ".tar.gz", ".tgz", ".7z", ".dmg", ".iso")


@dataclass(order=True)
class Item:
    size: int
    path: str
    evidence: str = field(default="", compare=False)


@dataclass
class Ranking:
    items: list = field(default_factory=list)
    count: int = 0
    limit: int = REPORT_LIMIT

    def add(self, item):
        self.count += 1
        if len(self.items) < self.limit:
            heapq.heappush(self.items, item)
        elif item > self.items[0]:
            heapq.heapreplace(self.items, item)


def git_root(directory):
    git = shutil.which("git")
    if git is None:
        raise RuntimeError("Git is unavailable")
    result = subprocess.run([git, "-C", str(directory), "rev-parse", "--show-toplevel"],
                            capture_output=True, timeout=20, env={**os.environ, "LC_ALL": "C"})
    if result.returncode:
        if b"not a git repository" in result.stderr:
            return None
        raise RuntimeError("Could not identify a Git working tree")
    return Path(os.fsdecode(result.stdout.removesuffix(b"\n"))).resolve()


def git_inventory(root):
    try:
        repo_root = git_root(root)
        if repo_root is None:
            return [], True, "The selected directory is outside a Git working tree."
        tracked = subprocess.run(["git", "-C", str(repo_root), "ls-files", "-z"],
                                 capture_output=True, check=True, timeout=60)
        paths = sorted(os.path.join(str(repo_root), os.fsdecode(p))
                       for p in tracked.stdout.split(b"\0") if p)
        return paths, True, f"Checked tracked files in {repo_root}. Nested repositories may have their own index."
    except (OSError, RuntimeError, subprocess.SubprocessError) as error:
        return [], False, f"Git inventory unavailable ({error}). Tracked status is unverified."


class Scanner:
    def __init__(self, root, root_stat, tracked, system=False, *, tracked_verified=True,
                 limit=REPORT_LIMIT, min_candidate_mib=100, archive_age_days=180):
        self.root = str(root)
        self.excluded_mount_root = str(root / "Volumes") if system else None
        self.device = root_stat.st_dev
        self.tracked = tracked
        self.tracked_set = set(tracked)
        self.tracked_verified = tracked_verified
        self.limit = limit
        self.min_candidate_mib = min_candidate_mib
        self.archive_age_days = archive_age_days
        self.hardlinks = set()
        self.counts = Counter()
        self.notes = []
        self.directories = Ranking(limit=limit)
        self.files = Ranking(limit=limit)
        self.regenerable = Ranking(limit=limit)
        self.review = Ranking(limit=limit)
        self.top_level = Ranking(limit=limit)
        home = Path.home()
        self.home = str(root / home.relative_to("/") if system else home)
        self.locations = {}
        self.trash = Ranking(limit=3)
        self.types = Counter()
        self.type_counts = Counter()
        self.small_bytes = 0
        self.small_count = 0
        self.archive_cutoff = time.time() - archive_age_days * 86400

    def note(self, path, message):
        if len(self.notes) < self.limit:
            self.notes.append((path, message))

    def is_tracked(self, path, directory):
        if path in self.tracked_set:
            return True
        prefix = path + os.sep
        index = bisect_left(self.tracked, prefix)
        return directory and index < len(self.tracked) and self.tracked[index].startswith(prefix)

    def scan(self, root_stat):
        return self.visit(self.root, root_stat, False)

    def visit(self, path, info, protected):
        self.counts["inspected"] += 1
        if stat.S_ISLNK(info.st_mode):
            self.counts["symlinks skipped"] += 1
            return 0
        if path == self.excluded_mount_root or info.st_dev != self.device:
            self.counts["other filesystems skipped"] += 1
            self.note(path, "external-volume mount root" if path == self.excluded_mount_root else "different filesystem")
            return 0

        directory = stat.S_ISDIR(info.st_mode)
        regular = stat.S_ISREG(info.st_mode)
        size = info.st_blocks * 512
        if regular and info.st_nlink > 1:
            self.counts["hardlinked entries"] += 1
            inode = (info.st_dev, info.st_ino)
            if inode in self.hardlinks:
                self.counts["duplicate hard links skipped"] += 1
                return 0
            self.hardlinks.add(inode)

        name = os.path.basename(path)
        protected = protected or name == ".git"
        if directory:
            before = self.candidate_boundary_count()
            links_before = self.counts["hardlinked entries"]
            size += self.scan_children(path, protected)
            if os.path.dirname(path) == os.path.join(self.home, ".Trash"):
                self.trash.add(Item(size, path))
            if os.path.dirname(path) == self.home:
                self.locations[name] = size
            if path != self.root:
                self.directories.add(Item(size, path))
                if not protected and self.candidate_boundary_count() == before and size:
                    self.classify(path, name, size, info, directory=True,
                                  shared=self.counts["hardlinked entries"] > links_before)
        elif regular and size:
            self.files.add(Item(size, path))
            if path.startswith(self.home + os.sep):
                extension = os.path.splitext(name)[1].lower() or "No extension"
                self.types[extension] += size
                self.type_counts[extension] += 1
                if size < MIB:
                    self.small_bytes += size
                    self.small_count += 1
            if not protected:
                self.classify(path, name, size, info, directory=False, shared=info.st_nlink > 1)
        return size

    def candidate_boundary_count(self):
        return self.counts["errors"] + self.counts["other filesystems skipped"] + self.counts["nested working trees"]

    def scan_children(self, path, protected):
        size = 0
        try:
            with os.scandir(path) as entries:
                children = sorted(entries, key=lambda entry: entry.name)
            if path != self.root and any(entry.name == ".git" for entry in children):
                self.counts["nested working trees"] += 1
                protected = True
            for entry in children:
                try:
                    child_stat = entry.stat(follow_symlinks=False)
                except OSError as error:
                    self.counts["errors"] += 1
                    self.note(entry.path, error.strerror or str(error))
                    continue
                child_size = self.visit(entry.path, child_stat, protected)
                size += child_size
                if path == self.root and child_size:
                    self.top_level.add(Item(child_size, entry.path))
        except (OSError, RecursionError) as error:
            self.counts["errors"] += 1
            self.note(path, str(error))
        return size

    def classify(self, path, name, size, info, directory, shared=False):
        likely = directory and name in CACHES
        if directory and path == os.path.join(self.home, ".Trash"):
            evidence = "Review the contents before emptying Trash. This removes the option to restore them."
        elif directory and path == os.path.join(self.home, ".cache", "uv", "environments-v2"):
            evidence = "Cached uv environments. Use uv cache prune to target unreachable entries."
        elif likely:
            evidence = "Known Python tool cache. Verify its owner and confirm the tool can rebuild it."
        elif size >= self.min_candidate_mib * MIB:
            parent = Path(path).parent
            if directory and name in BUILD_DIRS:
                evidence = "Name suggests build output or installed dependencies. Verify its contents and regeneration steps."
            elif parent.name == ".cache" or (parent.name == "Caches" and parent.parent.name == "Library"):
                evidence = "Large item in a conventional cache location. Identify the owning app and check its supported cleanup options."
            elif not directory and name.lower().endswith(ARCHIVES) and info.st_mtime < self.archive_cutoff:
                evidence = f"Archive, installer, or disk image last modified more than {self.archive_age_days} days ago. Verify that it is not the only copy or needed by a current task."
            else:
                return
        else:
            return
        if self.is_tracked(path, directory):
            self.counts["tracked candidates excluded"] += 1
            return
        if likely and self.tracked_verified and not shared:
            self.regenerable.add(Item(size, path, evidence))
            return
        if not self.tracked_verified:
            evidence += " Tracked status could not be verified."
        if shared:
            evidence += " Contains multiply linked content; measured size may not be recoverable."
        self.review.add(Item(size, path, evidence))


def human_size(size):
    amount = float(size)
    for unit in ("B", "KiB", "MiB", "GiB", "TiB"):
        if amount < 1024 or unit == "TiB":
            return f"{size} B" if unit == "B" else f"{amount:.1f} {unit}"
        amount /= 1024


def display_path(path):
    escaped = repr(os.fsdecode(path))[1:-1]
    return f"<code>{html.escape(escaped)}</code>"


def print_ranking(title, ranking):
    print(f"\n## {title}\n")
    for item in sorted(ranking.items, reverse=True):
        explanation = f" — {item.evidence}" if item.evidence else ""
        print(f"- {human_size(item.size)} · {display_path(item.path)}{explanation}")
    if not ranking.count:
        print("No entries found.")
    if ranking.count > len(ranking.items):
        print(f"\nShowing {len(ranking.items)} of {ranking.count} entries ranked by allocated size.")


def report_data(root, system, total, scanner, capacity, git_note):
    rankings = {}
    for name in ("top_level", "directories", "files", "regenerable", "review"):
        ranking = getattr(scanner, name)
        rankings[name] = {"count": ranking.count,
                          "items": [asdict(item) for item in sorted(ranking.items, reverse=True)]}
    counts = {key: scanner.counts[key] for key in ("inspected", "symlinks skipped", "other filesystems skipped",
              "duplicate hard links skipped", "hardlinked entries", "nested working trees", "tracked candidates excluded", "errors")}
    return {
        "scope": str(root), "system": system, "allocated_bytes": total,
        "status": "partial" if scanner.counts["errors"] else "complete within the scan scope",
        "capacity": [{"path": str(path), "capacity_bytes": stats.f_blocks * stats.f_frsize,
                      "used_bytes": (stats.f_blocks - stats.f_bfree) * stats.f_frsize,
                      "available_bytes": stats.f_bavail * stats.f_frsize} for path, stats in capacity],
        "parameters": {"limit": scanner.limit, "min_candidate_mib": scanner.min_candidate_mib,
                       "archive_age_days": scanner.archive_age_days},
        "home": {"locations": scanner.locations, "type_bytes": scanner.types,
                 "type_counts": scanner.type_counts, "small_bytes": scanner.small_bytes,
                 "small_count": scanner.small_count},
        "rankings": rankings, "counts": counts, "notes": scanner.notes,
        "omitted_notes": max(0, counts["errors"] + counts["other filesystems skipped"] - len(scanner.notes)),
        "git_coverage": git_note, "tracked_status_verified": scanner.tracked_verified,
        "remaining_top_level_bytes": total - sum(item.size for item in scanner.top_level.items),
        "limits": "Directory sizes overlap. Shared blocks, snapshots, and hard links can affect recoverable space.",
    }


def candidate_advice(item, home):
    relative = os.path.relpath(item.path, home)
    advice = {
        ".cache/uv/environments-v2": ("uv environments", "Use uv cache prune for unreachable entries. Future runs may rebuild environments."),
        ".cache/uv": ("uv cache", "Check the active cache path. Prune unused entries with uv cache prune."),
        ".cache/huggingface": ("Hugging Face models", "Check for unfinished downloads and models you no longer use."),
        ".cache/whisper": ("Whisper models", "Keep models used by transcription tools. Removed models need downloading again."),
        ".Trash": ("Trash", "Review items before emptying Trash. You lose the option to restore them."),
        "Library/Caches/BraveSoftware": ("Brave cache", "Use the browser’s cached files option. Sites may load more slowly at first."),
        "Library/Caches/Google": ("Google cache", "Identify the Google app before clearing its cache."),
    }
    if relative in advice:
        return advice[relative]
    label = os.path.basename(item.path)
    if label in BUILD_DIRS:
        label = os.path.basename(os.path.dirname(item.path)) + "/" + label
        return label, "Check which project uses this and how to rebuild it."
    if label.lower().endswith(ARCHIVES):
        return label, "Check for another copy and whether you still need this archive."
    return label, "Identify the app and check its supported cleanup options."


def print_summary(root, system, total, scanner, capacity, git_note):
    stats = capacity[-1][1]
    available = human_size(stats.f_bavail * stats.f_frsize)
    errors = scanner.counts["errors"]
    print("# Storage audit\n")
    print(f"**{available} available** of {human_size(stats.f_blocks * stats.f_frsize)}")
    print(f"\nScope · {'Mac startup storage' if system else display_path(root)}")
    print("\n## Cleanup shortlist\n")
    print("| Item | Measured | Next step |")
    print("|---|---:|---|")
    selected = []
    for item in sorted(scanner.review.items, reverse=True):
        if any(item.path.startswith(parent + os.sep) or parent.startswith(item.path + os.sep)
               for parent in selected):
            continue
        label, action = candidate_advice(item, scanner.home)
        if "unverified" in item.evidence or "could not be verified" in item.evidence:
            action = "Verify Git tracking before considering cleanup."
        if "multiply linked" in item.evidence:
            action += " Shared files may stay on disk."
        print(f"| {display_path(label)} | {human_size(item.size)} | {action} |")
        selected.append(item.path)
        if len(selected) == 6:
            break
    if not selected:
        print("| No large candidates found | — | — |")
    print(f"\nPython tool caches found · {scanner.regenerable.count:,}")
    print("\n## Where space goes\n")
    if scanner.locations:
        locations = sorted(scanner.locations.items(), key=lambda pair: pair[1], reverse=True)
        print("Largest home folders · " + ", ".join(
            f"{display_path(name)} {human_size(size)}" for name, size in locations[:5]))
        if "Documents" in scanner.locations:
            print(f"\nDocuments folder · {human_size(scanner.locations['Documents'])}")
    if scanner.trash.items:
        print("\nLargest folders in Trash · " + ", ".join(
            f"{display_path(os.path.basename(item.path))} {human_size(item.size)}"
            for item in sorted(scanner.trash.items, reverse=True)))
    if scanner.type_counts:
        if ".pdf" in scanner.types:
            print(f"\nPDFs · {scanner.type_counts['.pdf']:,} files, {human_size(scanner.types['.pdf'])}")
        print(f"\nHome files under 1 MiB · {scanner.small_count:,} files, {human_size(scanner.small_bytes)}")
        print("\nLargest file types by allocation in home · " + ", ".join(
            f"{display_path(ext)} {human_size(size)} ({scanner.type_counts[ext]:,})"
            for ext, size in scanner.types.most_common(5)))
    if not scanner.locations and not scanner.type_counts:
        print("Largest entries · " + ", ".join(
            f"{display_path(os.path.basename(item.path))} {human_size(item.size)}"
            for item in sorted(scanner.top_level.items, reverse=True)[:5]))
    print("\n## Coverage and limits\n")
    print(f"{'Partial scan' if errors else 'Scan complete'} · {errors:,} errors · {scanner.counts['inspected']:,} entries inspected")
    if total > stats.f_blocks * stats.f_frsize:
        print("\nVisible allocations exceed disk capacity. Shared blocks can inflate individual totals.")
    if not scanner.tracked_verified:
        print("\nGit tracking could not be verified.")
    print("\nMeasured sizes may exceed recoverable space. Use --details for paths and scan errors.")


def print_report(root, system, total, scanner, capacity, git_note):
    print("# Storage audit\n")
    print(f"- Scope · {'Mac startup data at ' if system else ''}{display_path(root)}")
    for path, stats in capacity:
        print(f"- Filesystem at {display_path(path)} · {human_size(stats.f_blocks * stats.f_frsize)} capacity, "
              f"{human_size(stats.f_bavail * stats.f_frsize)} available to the current user")
    status = "partial" if scanner.counts["errors"] else "complete within the scan scope"
    print(f"- Measured · {human_size(total)} ({total:,} bytes allocated), {status}")
    print(f"- Entries inspected · {scanner.counts['inspected']:,}")
    print(f"- Ranking limit · {scanner.limit}; large-item threshold · {scanner.min_candidate_mib} MiB; archive age · {scanner.archive_age_days} days")
    print_ranking("Largest entries at the scope root", scanner.top_level)
    displayed = sum(item.size for item in scanner.top_level.items)
    print(f"\nRemaining measured space, including the scope directory itself · {human_size(total - displayed)}")
    print_ranking("Largest directories", scanner.directories)
    print_ranking("Largest files", scanner.files)
    print_ranking("Likely regenerable candidates", scanner.regenerable)
    print_ranking("Candidates requiring review", scanner.review)
    print("\n## Coverage and limits\n")
    if git_note:
        print(f"- {html.escape(git_note)}")
    if system:
        print("- Scanned startup data only. The startup system volume is shown for capacity. External and network volumes are excluded.")
    print("- Allocated sizes describe the visible scan. Directory sizes overlap, and shared blocks, snapshots, or remaining hard links can affect recoverable space. Multiply linked blocks are attributed to the first encountered file.")
    for label in ("symlinks skipped", "other filesystems skipped", "duplicate hard links skipped", "tracked candidates excluded", "errors"):
        print(f"- {label.capitalize()} · {scanner.counts[label]:,}")
    if scanner.counts["nested working trees"]:
        print(f"- Nested Git working trees measured and excluded from suggestions · {scanner.counts['nested working trees']:,}")
    for path, message in scanner.notes:
        print(f"  - {display_path(path)} · {html.escape(message)}")
    omitted = scanner.counts["errors"] + scanner.counts["other filesystems skipped"] - len(scanner.notes)
    if omitted > 0:
        print(f"- Additional skipped locations or errors · {omitted:,}")


def main():
    parser = argparse.ArgumentParser(description="Measure storage and identify cleanup candidates without changing files.")
    selection = parser.add_mutually_exclusive_group(required=True)
    selection.add_argument("--path", type=Path, metavar="DIRECTORY", help="audit a directory or repository")
    selection.add_argument("--system", action="store_true", help="audit accessible macOS startup data")
    selection.add_argument("--repo", nargs="?", const=Path.cwd(), type=Path, metavar="DIRECTORY",
                           help="resolve and audit a Git repository from this directory (default current directory)")
    parser.add_argument("--limit", type=int, default=REPORT_LIMIT, help="maximum entries per ranking")
    parser.add_argument("--min-candidate-mib", type=int, default=100, help="large review candidate threshold")
    parser.add_argument("--archive-age-days", type=int, default=180, help="archive review age")
    parser.add_argument("--details", action="store_true", help="show full Markdown rankings and paths")
    parser.add_argument("--format", choices=("markdown", "json"), default="markdown")
    args = parser.parse_args()
    if args.limit < 1 or args.min_candidate_mib < 0 or args.archive_age_days < 0:
        parser.error("limit must be positive; candidate threshold and age must be nonnegative")
    if args.system and sys.platform != "darwin":
        parser.error("--system requires macOS. Use --path for a directory audit.")
    try:
        if args.repo is not None:
            root = git_root(args.repo.expanduser().resolve(strict=True))
            if root is None:
                parser.error("--repo requires a Git working tree")
        else:
            root = (SYSTEM_DATA if args.system else args.path.expanduser()).resolve(strict=True)
        root_stat = root.stat()
        if not stat.S_ISDIR(root_stat.st_mode):
            parser.error(f"scope must be a directory: {root}")
        volumes = [Path("/"), root] if args.system else [root]
        capacity = [(path, os.statvfs(path)) for path in volumes]
    except (OSError, RuntimeError, subprocess.SubprocessError) as error:
        parser.error(str(error))
    tracked, verified, git_note = ([], True, "Nested Git working trees are excluded from cleanup suggestions.") if args.system else git_inventory(root)
    scanner = Scanner(root, root_stat, tracked, system=args.system, tracked_verified=verified,
                      limit=args.limit, min_candidate_mib=args.min_candidate_mib, archive_age_days=args.archive_age_days)
    total = scanner.scan(root_stat)
    if args.format == "json":
        print(json.dumps(report_data(root, args.system, total, scanner, capacity, git_note), indent=2))
    elif args.details:
        print_report(root, args.system, total, scanner, capacity, git_note)
    else:
        print_summary(root, args.system, total, scanner, capacity, git_note)
    return int(bool(scanner.counts["errors"]))


if __name__ == "__main__":
    sys.exit(main())
