import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "cascade.py"


class Cascade(unittest.TestCase):
    def invoke(self, command, root, *args, spec=None):
        return subprocess.run([sys.executable, str(SCRIPT), command, "--root", str(root), *args],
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
            result = self.invoke("scan", root, *args)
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
            report = json.loads(self.invoke("scan", root, *args).stdout)
            self.assertEqual(report["move"]["status"], "collision")

    def test_literal_repair_only_in_confirmed_file(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "live.md").write_text("Project Atlas\n")
            (root / "history.md").write_text("Project Atlas\n")
            report = json.loads(self.invoke("scan", root, "--term", "Project Atlas").stdout)
            spec = {"files": [{"path": "live.md", "sha256": report["fingerprints"]["live.md"],
                               "edits": [{"old": "Project Atlas", "new": "Atlas Initiative", "count": 1}]}]}
            result = self.invoke("edit", root, "--spec", "-", "--apply", spec=spec)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual((root / "live.md").read_text(), "Atlas Initiative\n")
            self.assertEqual((root / "history.md").read_text(), "Project Atlas\n")
            self.assertNotEqual(self.invoke("edit", root, "--spec", "-", "--apply", spec=spec).returncode, 0)


if __name__ == "__main__":
    unittest.main()
