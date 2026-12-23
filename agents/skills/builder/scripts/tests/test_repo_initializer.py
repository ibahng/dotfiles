"""Exercise scaffold preflight, repeated initialization, and specification checks."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "repo_initializer.py"


class RepositoryInitializer(unittest.TestCase):
    def run_initializer(self, root, spec, *flags, success=True):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "--root", str(root), "--spec", "-", *flags],
            input=json.dumps(spec), text=True, capture_output=True)
        self.assertEqual(result.returncode, 0 if success else 1, result.stdout + result.stderr)
        return result

    def spec(self):
        return {
            "directories": ["sources"],
            "agents": [
                {"title": "Project", "navigation": ["[Sources](sources/) owns source material."]},
                {"directory": "sources", "title": "Sources", "summary": "Owns sources.",
                 "standards": ["Preserve originals."]},
            ],
            "keep_empty_skills": True,
        }

    def test_preview_and_complete_scaffold(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "new repository"
            spec = self.spec()
            self.run_initializer(root, spec)
            self.assertFalse(root.exists())
            self.run_initializer(root, spec, "--apply")
            marker = root / ".agents/skills/.gitkeep"
            self.assertEqual(marker.read_text(), "")
            self.assertIn("[sources/AGENTS.md](sources/AGENTS.md)", (root / "AGENTS.md").read_text())
            self.run_initializer(root, spec, "--check")
            before = {p.relative_to(root): p.read_bytes() for p in root.rglob("*") if p.is_file()}
            self.run_initializer(root, spec, "--apply")
            self.assertEqual(before, {p.relative_to(root): p.read_bytes() for p in root.rglob("*") if p.is_file()})
            # A deliberate edit still passes structural verification but no longer matches the original spec.
            guide = root / "sources/AGENTS.md"
            guide.write_text(guide.read_text().replace("Preserve originals.", "Preserve and index originals."))
            self.run_initializer(root, spec, "--check", success=False)
            self.run_initializer(root, {"directories": ["sources"], "agents": [{"directory": "."},
                                                                              {"directory": "sources"}],
                                        "keep_empty_skills": True}, "--check")
            marker.write_text("Unexpected contents")
            self.run_initializer(root, spec, "--check", success=False)

    def test_skill_root_detection_and_explicit_selection(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            existing = root / "agents/skills"
            existing.mkdir(parents=True)
            spec = self.spec()
            self.run_initializer(root, spec, "--apply")
            self.assertTrue((existing / ".gitkeep").is_file())
            self.assertFalse((root / ".agents").exists())
            (root / ".agents/skills").mkdir(parents=True)
            self.run_initializer(root, spec, "--check", success=False)
            spec["skills_dir"] = "agents/skills"
            self.run_initializer(root, spec, "--check")
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            spec = self.spec()
            spec["skills_dir"] = "project skills"
            self.run_initializer(root, spec, "--apply")
            self.assertTrue((root / "project skills/.gitkeep").is_file())
            self.run_initializer(root, spec, "--check")

    def test_preflight_rejects_bad_links_and_conflicts_without_writes(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "new"
            spec = self.spec()
            spec["agents"][0]["navigation"].append("[Missing](missing.md) is unavailable.")
            self.run_initializer(root, spec, "--apply", success=False)
            self.assertFalse(root.exists())
            spec = self.spec()
            root.mkdir()
            (root / "sources").write_text("Existing file")
            self.run_initializer(root, spec, "--apply", success=False)
            self.assertEqual((root / "sources").read_text(), "Existing file")
            self.assertFalse((root / "AGENTS.md").exists())
            self.assertFalse((root / ".agents").exists())

    def test_invalid_input_rejected_in_creation_and_verification(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            spec = self.spec()
            self.run_initializer(root, spec, "--apply")
            spec["keep_empty_skills"] = "false"
            self.run_initializer(root, spec, "--check", success=False)
            self.run_initializer(root, spec, "--apply", success=False)
            spec["keep_empty_skills"] = True
            spec["agents"].append(dict(spec["agents"][0]))
            self.run_initializer(root, spec, "--check", success=False)
            self.run_initializer(root, spec, "--apply", success=False)

    def test_claude_folder_links_to_agents_skills(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            spec = self.spec()
            self.assertIn("../.agents/skills", self.run_initializer(root, spec).stdout)
            self.assertFalse((root / ".claude").exists())
            self.run_initializer(root, spec, "--apply")
            link = root / ".claude/skills"
            self.assertFalse((root / ".claude").is_symlink())
            self.assertEqual(link.readlink(), Path("../.agents/skills"))
            (root / ".agents/skills/example").mkdir()
            self.assertTrue((link / "example").is_dir())
            self.run_initializer(root, spec, "--apply")
            self.run_initializer(root, spec, "--check")
            link.unlink()
            self.run_initializer(root, spec, "--check", success=False)

    def test_existing_claude_skills_are_preserved(self):
        for kind in ("folder", "other link", "linked parent"):
            with self.subTest(kind), tempfile.TemporaryDirectory() as temporary:
                root = Path(temporary)
                (root / "other").mkdir()
                if kind == "linked parent":
                    (root / ".claude").symlink_to("other")
                else:
                    (root / ".claude").mkdir()
                    if kind == "folder":
                        (root / ".claude/skills").mkdir()
                    else:
                        (root / ".claude/skills").symlink_to("../other")
                self.run_initializer(root, self.spec(), "--apply", success=False)
                self.assertFalse((root / ".agents").exists())

    def test_custom_skill_root_gets_no_claude_link(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            spec = {**self.spec(), "skills_dir": "agents/skills"}
            self.run_initializer(root, spec, "--apply")
            self.assertFalse((root / ".claude").exists())
            self.run_initializer(root, spec, "--check")


if __name__ == "__main__":
    unittest.main()
