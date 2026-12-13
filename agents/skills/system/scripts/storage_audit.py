#!/usr/bin/env python3
"""Report allocated storage and cleanup candidates without modifying the scan scope."""

import argparse
from bisect import bisect_left
from collections import Counter
from dataclasses import dataclass, field
import heapq
import html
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

    def add(self, item):
        self.count += 1
        if len(self.items) < REPORT_LIMIT:
            heapq.heappush(self.items, item)
        elif item > self.items[0]:
            heapq.heapreplace(self.items, item)


def git_inventory(root):
    """Return sorted absolute paths for indexed entries, or an explanation."""
    git = shutil.which("git")
    if git is None:
        return [], "Git unavailable. Tracked-file protection could not be checked."
    try:
        repo = subprocess.run([git, "-C", str(root), "rev-parse", "--show-toplevel"],
                              capture_output=True, timeout=20)
        if repo.returncode:
            if b"not a git repository" in repo.stderr:
                return [], "The selected directory is outside a Git working tree."
            return [], "Could not identify a Git working tree. Tracked status is unverified."
        repo_root = os.fsdecode(repo.stdout.removesuffix(b"\n"))
        tracked = subprocess.run([git, "-C", repo_root, "ls-files", "-z"],
                                 capture_output=True, check=True, timeout=60)
    except (OSError, subprocess.SubprocessError):
        return [], "Git inventory failed. Tracked status is unverified."
    paths = sorted(os.path.join(repo_root, os.fsdecode(p)) for p in tracked.stdout.split(b"\0") if p)
    return paths, f"Checked tracked files in {repo_root}. Nested repositories may have their own index."


class Scanner:
    def __init__(self, root, root_stat, tracked, system=False):
        self.root = str(root)
        self.excluded_mount_root = str(root / "Volumes") if system else None
        self.device = root_stat.st_dev
        self.tracked = tracked
        self.tracked_set = set(tracked)
        self.hardlinks = set()
        self.counts = Counter()
        self.notes = []
        self.directories = Ranking()
        self.files = Ranking()
        self.regenerable = Ranking()
        self.review = Ranking()
        self.top_level = Ranking()
        self.archive_cutoff = time.time() - 180 * 86400

    def note(self, path, message):
        if len(self.notes) < REPORT_LIMIT:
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
            inode = (info.st_dev, info.st_ino)
            if inode in self.hardlinks:
                self.counts["duplicate hard links skipped"] += 1
                return 0
            self.hardlinks.add(inode)

        name = os.path.basename(path)
        protected = protected or name == ".git"
        if directory:
            before = self.candidate_boundary_count()
            size += self.scan_children(path, protected)
            if path != self.root:
                self.directories.add(Item(size, path))
                if not protected and self.candidate_boundary_count() == before and size:
                    self.classify(path, name, size, info, directory=True)
        elif regular and size:
            self.files.add(Item(size, path))
            if not protected:
                self.classify(path, name, size, info, directory=False)
        return size

    def candidate_boundary_count(self):
        return self.counts["errors"] + self.counts["other filesystems skipped"] + self.counts["nested working trees"]

    def scan_children(self, path, protected):
        size = 0
        try:
            with os.scandir(path) as entries:
                children = sorted(entries, key=lambda entry: entry.name)
            # A nested working tree has its own index. Avoid proposing its contents.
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

    def classify(self, path, name, size, info, directory):
        if self.is_tracked(path, directory):
            return
        if directory and name in CACHES:
            self.regenerable.add(Item(size, path, "Known Python tool cache. Verify its owner and confirm the tool can rebuild it."))
        elif directory and size >= 100 * MIB:
            parent = Path(path).parent
            if name in BUILD_DIRS:
                self.review.add(Item(size, path, "Name suggests build output or installed dependencies. Verify its contents and regeneration steps."))
            elif parent.name == ".cache" or (parent.name == "Caches" and parent.parent.name == "Library"):
                self.review.add(Item(size, path, "Large item in a conventional cache location. Identify the owning app and check its supported cleanup options."))
        elif not directory and size >= 100 * MIB and name.lower().endswith(ARCHIVES) and info.st_mtime < self.archive_cutoff:
            self.review.add(Item(size, path, "Archive, installer, or disk image last modified more than 180 days ago. Verify that it is not the only copy or needed by a current task."))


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


def print_report(root, system, total, scanner, capacity, git_note):
    print("# Storage audit\n")
    print(f"- Scope · {'Mac startup data at ' if system else ''}{display_path(root)}")
    for path, stats in capacity:
        print(f"- Filesystem at {display_path(path)} · {human_size(stats.f_blocks * stats.f_frsize)} capacity, "
              f"{human_size(stats.f_bavail * stats.f_frsize)} available to the current user")
    status = "partial" if scanner.counts["errors"] else "complete within the scan scope"
    print(f"- Measured · {human_size(total)} ({total:,} bytes allocated), {status}")
    print(f"- Entries inspected · {scanner.counts['inspected']:,}")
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
    print("- Allocated sizes describe the visible scan. Directory sizes overlap, and shared blocks, snapshots, or remaining hard links can affect recoverable space.")
    for label in ("symlinks skipped", "other filesystems skipped", "duplicate hard links skipped", "errors"):
        print(f"- {label.capitalize()} · {scanner.counts[label]:,}")
    if scanner.counts["nested working trees"]:
        print(f"- Nested Git working trees measured and excluded from suggestions · {scanner.counts['nested working trees']:,}")
    for path, message in scanner.notes:
        print(f"  - {display_path(path)} · {html.escape(message)}")
    omitted = scanner.counts["errors"] + scanner.counts["other filesystems skipped"] - len(scanner.notes)
    if omitted > 0:
        print(f"- Additional skipped locations or errors · {omitted:,}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    selection = parser.add_mutually_exclusive_group(required=True)
    selection.add_argument("--path", type=Path, metavar="DIRECTORY", help="audit a directory or repository")
    selection.add_argument("--system", action="store_true", help="audit accessible macOS startup data")
    args = parser.parse_args()
    if args.system and sys.platform != "darwin":
        parser.error("--system requires macOS. Use --path for a directory audit.")
    try:
        root = (SYSTEM_DATA if args.system else args.path.expanduser()).resolve(strict=True)
        root_stat = root.stat()
        if not stat.S_ISDIR(root_stat.st_mode):
            parser.error(f"scope must be a directory: {root}")
        volumes = [Path("/"), root] if args.system else [root]
        capacity = [(path, os.statvfs(path)) for path in volumes]
    except (OSError, RuntimeError) as error:
        parser.error(str(error))
    tracked, git_note = ([], "") if args.system else git_inventory(root)
    scanner = Scanner(root, root_stat, tracked, system=args.system)
    total = scanner.scan(root_stat)
    print_report(root, args.system, total, scanner, capacity, git_note)
    return int(bool(scanner.counts["errors"]))


if __name__ == "__main__":
    sys.exit(main())
