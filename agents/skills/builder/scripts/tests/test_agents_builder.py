"""Verify that AGENTS.md creation and auditing share the approved format."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))
from agents_builder import outline_issues, render

AUDIT = SCRIPTS.parent.parent / "janitor/scripts/agents_janitor.py"


class AgentsFormat(unittest.TestCase):
    def command(self, root, script, spec, *flags, success=True):
        result = subprocess.run(
            [sys.executable, str(script), "--root", str(root), "--spec", "-", *flags],
            input=json.dumps(spec), text=True, capture_output=True)
        self.assertEqual(result.returncode, 0 if success else 1, result.stdout + result.stderr)
        return result

    def audit(self, root, *flags):
        result = subprocess.run(
            [sys.executable, str(AUDIT), "--root", str(root), *flags],
            text=True, capture_output=True)
        self.assertIn(result.returncode, (0, 1), result.stderr)
        return result.returncode, json.loads(result.stdout)

    def test_creation_placeholder_and_parent_link(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            script = SCRIPTS / "agents_builder.py"
            parent = {"title": "Project", "standards": ["Run checks."]}
            child = {"directory": "src/deep", "title": "Deep", "summary": "Owns deep code.",
                     "navigation": ["None required."], "standards": ["Use the interface."]}
            self.command(root, script, parent, "--apply")
            root_guide = root / "AGENTS.md"
            before = root_guide.read_text()
            self.assertIn("## Navigation\n\nNone required.", before)
            self.command(root, script, child)
            self.assertEqual(root_guide.read_text(), before)
            self.command(root, script, child, "--apply")
            self.assertIn("[src/deep/AGENTS.md](src/deep/AGENTS.md)", root_guide.read_text())
            self.assertNotIn("None required.", root_guide.read_text())
            self.command(root, script, child, "--check")
            status, report = self.audit(root)
            self.assertEqual(status, 0, report["findings"])
            self.command(root, script, child, "--apply")
            # AGENTS.md navigation can point to resource directories.
            (root / "references").mkdir()
            root_guide.write_text(root_guide.read_text().replace(
                "## Standards", "- [References](references/) holds supporting material.\n\n## Standards"))
            self.assertEqual(self.audit(root)[0], 0)

    def test_both_headings_and_strict_checks(self):
        good = render({"title": "Project", "navigation": ["Find files."], "standards": []})
        self.assertEqual(outline_issues(good), [])
        cases = {
            "missing": good.replace("## Standards\n\nNone required.\n", ""),
            "empty": good.replace("None required.", ""),
            "extra": good + "\n## Other\n\n- Extra.\n",
            "duplicate": good + "\n## Standards\n\n- Rule.\n",
            "wrong order": "# Project\n\n## Standards\n\nNone required.\n\n## Navigation\n\n- Find files.\n",
            "prose": good.replace("- Find files.", "Find files."),
            "marker mixed": good.replace("None required.", "None required.\n- Rule."),
            "extra title": good.replace("## Standards", "# Another\n\n## Standards"),
        }
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for name, invalid in cases.items():
                with self.subTest(name=name):
                    self.assertTrue(outline_issues(invalid))
                    (root / "AGENTS.md").write_text(invalid)
                    self.command(root, SCRIPTS / "agents_builder.py", {}, "--check", success=False)
                    status, report = self.audit(root)
                    self.assertEqual(status, 1, report)
                    self.assertTrue(report["findings"])

    def test_initializer_and_legacy_parent(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            initializer = SCRIPTS / "repo_initializer.py"
            spec = {"agents": [{"title": "Project", "standards": ["Run checks."]},
                               {"directory": "src", "title": "Source", "summary": "Owns code.",
                                "navigation": ["Find files."]}]}
            self.command(root, initializer, spec, "--apply")
            self.command(root, initializer, spec, "--check")
            self.command(root, initializer, spec, "--apply")
            self.assertEqual(self.audit(root)[0], 0)
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "AGENTS.md").write_text("# Project\n\n## Navigation\n\n- Find files.\n")
            spec = {"directory": "src", "title": "Source", "summary": "Owns code.",
                    "standards": ["Run checks."]}
            self.command(root, SCRIPTS / "agents_builder.py", spec, "--apply")
            self.assertIn("## Standards\n\nNone required.", (root / "AGENTS.md").read_text())
            self.assertEqual(self.audit(root)[0], 0)

    def test_path_and_parent_link_diagnostics(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "src").mkdir()
            (root / "AGENTS.md").write_text(render({"title": "Project",
                "navigation": ["Find files."],
                "standards": ["Read [child](src/AGENTS.md)."]}))
            (root / "src/AGENTS.md").write_text(render({"title": "Source",
                "navigation": ["Read [old](deleted.md)."],
                "standards": ["Run scripts/obsolete.py."]}))
            self.command(root, SCRIPTS / "agents_builder.py", {"directory": "src"},
                         "--check", success=False)
            status, report = self.audit(root)
            self.assertEqual(status, 1)
            self.assertTrue(any("nearest parent's Navigation" in item["message"] for item in report["findings"]))
            self.assertTrue(any(item.get("destination") == "deleted.md" for item in report["findings"]))
            self.assertTrue(any(item.get("destination") == "scripts/obsolete.py" for item in report["findings"]))


if __name__ == "__main__":
    unittest.main()
