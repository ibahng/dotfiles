import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "harmonize.py"


class Harmonize(unittest.TestCase):
    def invoke(self, command, root, *args, spec=None):
        return subprocess.run([sys.executable, str(SCRIPT), command, "--root", str(root), *args],
                              input=json.dumps(spec) if spec is not None else None,
                              capture_output=True, text=True)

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
            result = self.invoke("check", root, *args)
            report = json.loads(result.stdout)
            self.assertEqual(report["convention_counts"]["convertible"], 2)
            self.assertEqual(report["convention_counts"]["ambiguous"], 1)
            preview = self.invoke("edit", root, "--spec", "-", spec=report)
            self.assertEqual(preview.returncode, 0, preview.stderr)
            self.assertEqual(first.read_bytes(), before)
            second.write_text("## Old\nChanged since scan\n")
            result = self.invoke("edit", root, "--spec", "-", "--apply", spec=report)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(first.read_bytes(), before)
            report = json.loads(self.invoke("check", root, *args).stdout)
            result = self.invoke("edit", root, "--spec", "-", "--apply", spec=report)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(first.read_bytes(), before.replace(b"## Old", b"## New", 1))
            self.assertIn("## Old", ambiguous.read_text())
            report = json.loads(self.invoke("check", root, *args).stdout)
            self.assertEqual(report["edit_plan"]["files"], [])
            self.assertEqual(report["convention_counts"]["conforming"], 2)

    def test_heading_order_contents_and_empty_scope(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "guide.md").write_text("## Second\n\n## First\nContent.\n")
            result = self.invoke("check", root, "--heading", "## First", "--heading",
                                 "## Second", "--exact-headings", "--nonempty-headings")
            report = json.loads(result.stdout)
            self.assertEqual(result.returncode, 1)
            self.assertTrue(any(f["message"] == "Heading outline differs" for f in report["findings"]))
            self.assertTrue(any(f["message"] == "Required heading has no content" for f in report["findings"]))
            self.assertEqual(self.invoke("check", root, "--include", "none/*.md",
                                         "--heading", "## First").returncode, 1)


if __name__ == "__main__":
    unittest.main()
