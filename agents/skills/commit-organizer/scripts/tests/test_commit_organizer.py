"""Exercise read-only planning and approved staging in disposable repositories."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))
from inspect_changes import inspect, ONE_HUNDRED_MIB, TWO_GIB
from plan_commits import make_plan, partition, verify_staged, TARGET_BYTES


class CommitOrganizer(unittest.TestCase):
    def git(self, root, *args, data=None, success=True):
        result = subprocess.run(
            ["git", "-C", str(root), *args], input=data, capture_output=True)
        self.assertEqual(result.returncode == 0, success, result.stderr.decode(errors="replace"))
        return result.stdout

    def repository(self, root):
        self.git(root, "init", "-q")
        self.git(root, "config", "user.name", "Test")
        self.git(root, "config", "user.email", "test@example.invalid")
        (root / "old name.txt").write_text("Move me.\n")
        (root / "mixed.txt").write_text("initial\n")
        self.git(root, "add", "--", "old name.txt", "mixed.txt")
        self.git(root, "commit", "-qm", "Initial")

    def planner(self, root, spec, *args, code=0, binary=False):
        result = subprocess.run([sys.executable, str(SCRIPTS / "plan_commits.py"),
                                 "--repo", str(root), "--spec", "-", *args],
                                input=json.dumps(spec).encode(), capture_output=True)
        self.assertEqual(result.returncode, code, result.stderr.decode(errors="replace") + result.stdout.decode(errors="replace"))
        return result.stdout if binary else (json.loads(result.stdout) if result.stdout else None)

    def test_plan_and_verify_two_commits(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            self.repository(root)
            (root / "old name.txt").rename(root / "new name.txt")
            (root / "mixed.txt").write_text("staged " * 100)
            self.git(root, "add", "--", "mixed.txt")
            (root / "mixed.txt").write_text("final\n")
            (root / ":extra file.txt").write_text("extra\n")
            before = inspect(str(root))
            self.assertEqual(before["exact_move_candidates"],
                             [{"from": ["old name.txt"], "to": ["new name.txt"], "ambiguous": False}])
            mixed = next(entry for entry in before["changes"] if entry["path"] == "mixed.txt")
            self.assertGreater(mixed["staged_bytes"], mixed["working_bytes"])
            self.assertEqual(mixed["bytes"], mixed["staged_bytes"])
            spec = {"fingerprint": before["fingerprint"], "groups": [
                {"message": "Move source", "paths": ["old name.txt", "new name.txt"],
                 "keep_together": [["old name.txt", "new name.txt"]]},
                {"message": "Update content", "paths": ["mixed.txt", ":extra file.txt"]},
            ]}
            plan = self.planner(root, spec)
            self.assertEqual(inspect(str(root))["fingerprint"], before["fingerprint"])
            self.assertEqual(len(plan["commits"]), 2)
            paths = self.planner(root, plan, "--stage-paths", "1", binary=True)
            self.assertEqual(set(paths.split(b"\0")[:-1]), {b"old name.txt", b"new name.txt"})
            # Rearrange existing staging in this disposable fixture only.
            self.git(root, "reset", "-q", "HEAD", "--", "mixed.txt")
            self.git(root, "--literal-pathspecs", "add", "--pathspec-from-file=-", "--pathspec-file-nul", data=paths)
            result = self.planner(root, plan, "--verify-staged", "1")
            self.assertEqual(result["issues"], [])
            self.assertEqual(self.planner(root, plan, "--stage-paths", "1", binary=True), b"")
            self.git(root, "commit", "-qm", "Move source")
            head = self.git(root, "rev-parse", "HEAD").decode().strip()
            paths = self.planner(root, plan, "--stage-paths", "2", "--expected-head", head, binary=True)
            self.assertIn(b":extra file.txt", paths.split(b"\0"))
            self.git(root, "--literal-pathspecs", "add", "--pathspec-from-file=-", "--pathspec-file-nul", data=paths)
            self.assertEqual(self.planner(root, plan, "--verify-staged", "2", "--expected-head", head)["issues"], [])
            # A failing normal hook leaves HEAD unchanged and staging available for review.
            hook = root / ".git/hooks/pre-commit"
            hook.write_text("#!/bin/sh\nexit 1\n")
            hook.chmod(0o755)
            self.git(root, "commit", "-qm", "Update content", success=False)
            self.assertEqual(self.git(root, "rev-parse", "HEAD").decode().strip(), head)
            self.assertEqual(self.planner(root, plan, "--verify-staged", "2", "--expected-head", head)["issues"], [])

    def test_stale_and_unapproved_staging(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            self.repository(root)
            (root / "mixed.txt").write_text("new\n")
            (root / "extra.txt").write_text("extra\n")
            data = inspect(str(root))
            spec = {"fingerprint": data["fingerprint"], "groups": [
                {"message": "Update", "paths": ["mixed.txt"]}
            ], "excluded": ["extra.txt"]}
            plan = self.planner(root, spec)
            self.git(root, "add", "--", "mixed.txt", "extra.txt")
            report = self.planner(root, plan, "--verify-staged", "1", code=1)
            self.assertEqual(report["issues"][0]["unexpected"], ["extra.txt"])
            (root / "mixed.txt").write_text("changed since approval\n")
            self.planner(root, plan, "--stage-paths", "1", code=2)
            self.planner(root, spec, code=2)
            result = subprocess.run([sys.executable, str(SCRIPTS / "inspect_changes.py"), "--repo", str(root),
                                     "--expect-fingerprint", data["fingerprint"]], capture_output=True)
            self.assertEqual(result.returncode, 1)

    def test_size_partition_and_coverage(self):
        sizes = {"a": 1_000_000_000, "b": 1_000_000_000, "c": 1}
        parts = partition([["a"], ["b", "c"]], sizes)
        self.assertEqual(parts, [["a"], ["b", "c"]])
        self.assertLessEqual(sum(sizes[path] for path in parts[1]), TARGET_BYTES)
        with self.assertRaises(ValueError):
            partition([["large"]], {"large": TWO_GIB})
        inventory = {"repository": "/example", "branch": "main", "head": "base", "fingerprint": "test",
                     "changes": [], "untracked_sizes": {"a": ONE_HUNDRED_MIB, "b": 1},
                     "working_fingerprints": {"a": "aa", "b": "bb"}, "operations": [], "conflicts": []}
        report = make_plan(inventory, {"fingerprint": "test", "groups": [{"message": "Add a", "paths": ["a"]}]})
        self.assertTrue(any("Unaccounted" in i["message"] for i in report["issues"]))
        self.assertTrue(any("Large files" in i["message"] for i in report["issues"]))
        report = make_plan(inventory, {"fingerprint": "test", "groups": [{"message": "Add a", "paths": ["a"]}],
                                       "excluded": ["b"], "allow_large": ["a"]})
        self.assertEqual(report["issues"], [])

    def test_partial_group_stage_list_excludes_partial_path(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            self.repository(root)
            (root / "mixed.txt").write_text("two partial changes\n")
            (root / "extra.txt").write_text("extra\n")
            data = inspect(str(root))
            spec = {"fingerprint": data["fingerprint"], "groups": [
                {"message": "First", "paths": ["mixed.txt", "extra.txt"], "partial": ["mixed.txt"]},
                {"message": "Second", "paths": ["mixed.txt"], "partial": ["mixed.txt"]},
            ]}
            plan = self.planner(root, spec)
            self.assertEqual(self.planner(root, plan, "--stage-paths", "1", binary=True), b"extra.txt\0")


if __name__ == "__main__":
    unittest.main()
