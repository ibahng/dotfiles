"""Exercise scoped move discovery and fingerprinted convention repairs."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPTS = Path(__file__).resolve().parents[1]


class JanitorAutomation(unittest.TestCase):
    def invoke(self, script, command, root, *args, spec=None):
        return subprocess.run([sys.executable, str(SCRIPTS / script), command, "--root", str(root), *args],
                              input=json.dumps(spec) if spec is not None else None,
                              capture_output=True, text=True)

    def test_move_impact_and_case_insensitive_collision(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            old = root / "docs/old"
            old.mkdir(parents=True)
            (root / "root.md").write_text("# Root\n")
            (root / "index.md").write_text("[Old](docs/old/page.md)\n")
            (old / "page.md").write_text("[Root](../../root.md)\n")
            (root / "archive/deep").mkdir(parents=True)
            args = ("--old-path", "docs/old", "--new-path", "archive/deep/new")
            result = self.invoke("cascade.py", "scan", root, *args)
            self.assertEqual(result.returncode, 1, result.stderr)
            report = json.loads(result.stdout)
            self.assertEqual(report["move"]["status"], "ready_for_review")
            suggestions = {f["path"]: f["suggested_destination"] for f in report["findings"]
                           if f.get("kind") == "move_link"}
            self.assertEqual(suggestions["index.md"], "archive/deep/new/page.md")
            self.assertEqual(suggestions["docs/old/page.md"], "../../../root.md")
            self.assertIn("docs/old/page.md", report["fingerprints"])
            self.assertTrue(old.is_dir())
            (root / "archive/deep/NEW").mkdir()
            report = json.loads(self.invoke("cascade.py", "scan", root, *args).stdout)
            self.assertEqual(report["move"]["status"], "collision")

    def test_heading_plan_preview_apply_and_conflicts(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            first = root / "first.md"
            second = root / "second.md"
            ambiguous = root / "both.md"
            before = b"# Title\r\n\r\n## Old\r\ntext\r\n\r\n```md\r\n## Old\r\n```\r\n"
            first.write_bytes(before)
            second.write_text("## Old\ntext\n")
            ambiguous.write_text("## Old\nA\n## New\nB\n")
            args = ("--rename-heading", "## Old", "## New")
            result = self.invoke("harmonize.py", "check", root, *args)
            report = json.loads(result.stdout)
            self.assertEqual(report["convention_counts"]["convertible"], 2)
            self.assertEqual(report["convention_counts"]["ambiguous"], 1)
            preview = self.invoke("harmonize.py", "edit", root, "--spec", "-", spec=report)
            self.assertEqual(preview.returncode, 0, preview.stderr)
            self.assertEqual(first.read_bytes(), before)
            second.write_text("## Old\nChanged since scan\n")
            result = self.invoke("harmonize.py", "edit", root, "--spec", "-", "--apply", spec=report)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(first.read_bytes(), before)
            report = json.loads(self.invoke("harmonize.py", "check", root, *args).stdout)
            result = self.invoke("harmonize.py", "edit", root, "--spec", "-", "--apply", spec=report)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(first.read_bytes(), before.replace(b"## Old", b"## New", 1))
            self.assertIn("## Old", ambiguous.read_text())
            report = json.loads(self.invoke("harmonize.py", "check", root, *args).stdout)
            self.assertEqual(report["edit_plan"]["files"], [])
            self.assertEqual(report["convention_counts"]["conforming"], 2)

    def test_literal_repair_only_in_confirmed_file(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "live.md").write_text("Project Atlas\n")
            (root / "history.md").write_text("Project Atlas\n")
            report = json.loads(self.invoke("cascade.py", "scan", root, "--term", "Project Atlas").stdout)
            spec = {"files": [{"path": "live.md", "sha256": report["fingerprints"]["live.md"],
                               "edits": [{"old": "Project Atlas", "new": "Atlas Initiative", "count": 1}]}]}
            result = self.invoke("cascade.py", "edit", root, "--spec", "-", "--apply", spec=spec)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual((root / "live.md").read_text(), "Atlas Initiative\n")
            self.assertEqual((root / "history.md").read_text(), "Project Atlas\n")
            self.assertNotEqual(self.invoke("cascade.py", "edit", root, "--spec", "-", "--apply", spec=spec).returncode, 0)

    def test_heading_order_contents_and_empty_scope(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "guide.md").write_text("## Second\n\n## First\nContent.\n")
            result = self.invoke("harmonize.py", "check", root, "--heading", "## First", "--heading",
                                 "## Second", "--exact-headings", "--nonempty-headings")
            report = json.loads(result.stdout)
            self.assertEqual(result.returncode, 1)
            self.assertTrue(any(f["message"] == "Heading outline differs" for f in report["findings"]))
            self.assertTrue(any(f["message"] == "Required heading has no content" for f in report["findings"]))
            self.assertEqual(self.invoke("harmonize.py", "check", root, "--include", "none/*.md",
                                         "--heading", "## First").returncode, 1)


if __name__ == "__main__":
    unittest.main()
