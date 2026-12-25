import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))
from storage_auditor import Scanner
from task_orchestrator import analyze


class StorageAudit(unittest.TestCase):
    def audit(self, *args):
        result = subprocess.run([sys.executable, str(SCRIPTS / "storage_auditor.py"), *map(str, args)],
                                text=True, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    @unittest.skipUnless(shutil.which("git"), "Git is required for tracked-file fixture")
    def test_repo_scope_candidates_and_read_only_report(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary).resolve()
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            for name in ("tracked/__pycache__", "untracked/__pycache__", "shared/__pycache__", "nested/.git"):
                (root / name).mkdir(parents=True)
            for name in ("tracked/__pycache__/keep", "untracked/__pycache__/cache",
                         "shared/__pycache__/cache", "nested/.git/index", "old.zip", "recent.zip"):
                (root / name).write_bytes(b"x" * 8192)
            subprocess.run(["git", "-C", str(root), "add", "-f", "tracked/__pycache__/keep"], check=True)
            os.link(root / "shared/__pycache__/cache", root / "alias")
            (root / "symlink").symlink_to(root / "untracked", target_is_directory=True)
            (root / "nested/__pycache__").mkdir()
            (root / "nested/__pycache__/cache").write_bytes(b"x" * 8192)
            old = time.time() - 200 * 86400
            os.utime(root / "old.zip", (old, old))
            before = sorted(str(p.relative_to(root)) for p in root.rglob("*"))
            data = json.loads(self.audit("--repo", root / "untracked", "--min-candidate-mib", 0,
                                         "--limit", 100, "--format", "json"))
            self.assertEqual(data["scope"], str(root))
            likely = {item["path"] for item in data["rankings"]["regenerable"]["items"]}
            review = {item["path"] for item in data["rankings"]["review"]["items"]}
            self.assertIn(str(root / "untracked/__pycache__"), likely)
            self.assertNotIn(str(root / "tracked/__pycache__"), likely | review)
            self.assertNotIn(str(root / "nested/__pycache__"), likely | review)
            self.assertNotIn(str(root / "shared/__pycache__"), likely)
            self.assertIn(str(root / "old.zip"), review)
            self.assertNotIn(str(root / "recent.zip"), review)
            self.assertEqual(data["counts"]["duplicate hard links skipped"], 1)
            self.assertEqual(data["counts"]["symlinks skipped"], 1)
            self.assertGreaterEqual(data["counts"]["tracked candidates excluded"], 1)
            self.assertEqual(data["counts"]["nested working trees"], 1)
            self.assertEqual(before, sorted(str(p.relative_to(root)) for p in root.rglob("*")))
            markdown = self.audit("--path", root, "--limit", 2)
            self.assertIn("# Storage audit", markdown)
            self.assertIn("## Coverage and limits", markdown)
            self.assertIn("## Cleanup shortlist", markdown)
            self.assertNotIn("## Largest files", markdown)
            details = self.audit("--path", root, "--details")
            self.assertIn("## Largest files", details)

    def test_startup_home_paths_and_small_files(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary).resolve()
            home = root / Path.home().relative_to("/")
            documents = home / "Documents"
            documents.mkdir(parents=True)
            (documents / "notes.pdf").write_bytes(b"notes")
            scanner = Scanner(root, root.stat(), [], system=True)
            scanner.scan(root.stat())
            self.assertIn("Documents", scanner.locations)
            self.assertEqual(scanner.type_counts[".pdf"], 1)
            self.assertEqual(scanner.small_count, 1)
            self.assertEqual(scanner.small_bytes, scanner.types[".pdf"])

    def test_unverified_git_inventory_downgrades_caches(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary).resolve()
            cache = root / "__pycache__"
            cache.mkdir()
            (cache / "data").write_bytes(b"x" * 8192)
            scanner = Scanner(root, root.stat(), [], tracked_verified=False)
            self.assertGreater(scanner.scan(root.stat()), 0)
            self.assertEqual(scanner.regenerable.count, 0)
            self.assertTrue(any("Tracked status could not be verified" in item.evidence
                                for item in scanner.review.items))


class TaskPlan(unittest.TestCase):
    def test_ready_and_failed_dependencies(self):
        root = Path.cwd()
        tasks = [{"id": "inspect", "status": "done"},
                 {"id": "change", "depends_on": ["inspect"], "writes": ["src/"]},
                 {"id": "verify", "depends_on": ["change"]}]
        report = analyze(root, {"tasks": tasks})
        self.assertEqual(report["issues"], [])
        self.assertEqual(report["ready"], ["change"])
        tasks[1]["status"] = "failed"
        report = analyze(root, {"tasks": tasks})
        self.assertEqual(report["ready"], [])
        self.assertEqual(report["blocked"]["verify"]["failed_dependencies"], ["change"])

    def test_overlap_and_cycles(self):
        root = Path.cwd()
        report = analyze(root, {"tasks": [{"id": "a", "writes": ["src"]},
                                          {"id": "b", "writes": ["src/file.py"]}]})
        self.assertTrue(any("overlapping" in issue["message"] for issue in report["issues"]))
        self.assertEqual(report["ready"], [])
        report = analyze(root, {"tasks": [{"id": "a", "depends_on": ["b"]},
                                          {"id": "b", "depends_on": ["a"]}]})
        self.assertTrue(any("Cycle" in issue["message"] for issue in report["issues"]))
        report = analyze(root, {"tasks": [{"id": "a", "depends_on": ["missing"]}]})
        self.assertTrue(report["issues"])
        with self.assertRaises(ValueError):
            analyze(root, {"tasks": [{"id": "a"}, {"id": "a"}]})


if __name__ == "__main__":
    unittest.main()
