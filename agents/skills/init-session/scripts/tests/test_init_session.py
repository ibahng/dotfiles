"""Exercise bounded, read-only context collection in isolated repositories."""

import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / "init_session.py"
sys.path.insert(0, str(SCRIPT.parent))
import init_session


class InitSession(unittest.TestCase):
    def write(self, root, relative, text):
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
        return path

    def test_loads_guidance_aliases_layout_skills_and_samples(self):
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary).resolve()
            root = workspace / "repository"
            root.mkdir()
            global_target = self.write(workspace, "shared/GUIDANCE.md", "# Global\n\n- Shared instruction.\n")
            global_path = workspace / "global.md"
            global_path.symlink_to(global_target)
            self.write(root, "AGENTS.md", "# Repository\n\n- Repository rule.\n")
            guide = self.write(root, "guided/AGENTS.md", "# Guided\n\n- Local rule.\n")
            self.write(root, "guided/deep/AGENTS.md", "# Deep\n\n- Deep rule.\n")
            self.write(root, "guided/main.py", "UNNEEDED_GUIDED_SOURCE = True\n")
            (root / "alias").mkdir()
            (root / "alias/AGENTS.md").symlink_to(guide)
            self.write(root, "unguided/README.md", "# Subsystem\n\nThe subsystem handles reports.\n")
            self.write(root, "code_only/worker.py", "def run():\n    return 42\n")
            self.write(root, "code_only/credentials.py", "UNRELATED_PRIVATE_SENTINEL = True\n")
            self.write(root, "node_modules/AGENTS.md", "# Dependency\n\n- Skip me.\n")
            self.write(root, "nested/.git/HEAD", "nested\n")
            self.write(root, "nested/AGENTS.md", "# Nested\n\n- Skip me.\n")
            outside = self.write(workspace, "outside/AGENTS.md", "# Outside\n\n- Outside sentinel.\n")
            (root / "external").mkdir()
            (root / "external/AGENTS.md").symlink_to(outside)
            description = "Long description for a specific skill. " * 12
            self.write(root, "agents/skills/example/SKILL.md",
                       f"---\nname: example\ndescription: {description}\n---\n\n# Example\n\nHidden procedure body.\n")
            (root / ".agents").mkdir()
            (root / ".agents/skills").symlink_to(root / "agents/skills", target_is_directory=True)
            before = sorted(str(path.relative_to(root)) for path in root.rglob("*"))
            result = init_session.inventory(root, global_path=global_path)
            self.assertEqual(result["guidance_documents"][0]["path"], "AGENTS.md")
            self.assertEqual(result["guidance_documents"][1]["resolved_path"], str(global_target))
            guides = {record["path"]: record for record in result["guidance_documents"]}
            self.assertIn("Repository rule", guides["AGENTS.md"]["text"])
            self.assertIn("Deep rule", guides["guided/deep/AGENTS.md"]["text"])
            self.assertEqual(guides["external/AGENTS.md"]["status"], "unavailable")
            self.assertNotIn("node_modules/AGENTS.md", guides)
            self.assertNotIn("nested/AGENTS.md", guides)
            self.assertTrue(any(g["status"] == "alias" for g in guides.values()))
            self.assertEqual(len(result["skills"]), 1)
            skill = result["skills"][0]
            self.assertEqual(skill["description"], description.strip())
            self.assertTrue(skill["aliases"])
            samples = {record["path"]: record["text"] for record in result["sample_documents"]}
            self.assertIn("handles reports", samples["unguided/README.md"])
            self.assertIn("return 42", samples["code_only/worker.py"])
            self.assertNotIn("guided/main.py", samples)
            self.assertNotIn("code_only/credentials.py", samples)
            self.assertNotIn("Outside sentinel", json.dumps(result))
            self.assertNotIn("Hidden procedure body", json.dumps(result))
            self.assertTrue(any(subsystem["path"] == "guided" for subsystem in result["subsystems"]))
            self.assertEqual(before, sorted(str(path.relative_to(root)) for path in root.rglob("*")))

    def test_guidance_budget_and_utf8_truncation(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary).resolve()
            global_path = self.write(root, "global.md", "# Global\n\n- Shared.\n")
            self.write(root, "AGENTS.md", "# Root\n\n" + "한글" * 100)
            self.write(root, "a/AGENTS.md", "# A\n\n- Rule.\n")
            self.write(root, "b/AGENTS.md", "# B\n\n- Rule.\n")
            result = init_session.inventory(root, guidance_budget=20, guidance_file_budget=11,
                                            guidance_limit=2, sample_budget=0, global_path=global_path)
            self.assertEqual(result["guidance_documents"][0]["status"], "truncated")
            self.assertLessEqual(result["guidance_bytes_loaded"], 20)
            self.assertTrue(any("truncated" in reason for reason in result["limits"]))
            self.assertTrue(any("Showing 2 of 3" in reason for reason in result["limits"]))
            self.assertEqual(result["sample_documents"], [])

    def test_pointer_and_missing_guidance_use_samples(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary).resolve()
            self.write(root, "AGENTS.md", "# Root\n\nSee [Readme](README.md).\n")
            self.write(root, "README.md", "# Project\n\nPurpose of the project.\n")
            data = init_session.inventory(root, global_path=root / "missing.md")
            self.assertTrue(any("pointer" in gap for gap in data["gaps"]))
            self.assertTrue(any(item["path"] == "README.md" for item in data["sample_documents"]))
            self.assertEqual(data["guidance_documents"][1]["status"], "unavailable")
            with patch.object(init_session, "MAX_ENTRIES", 1):
                bounded = init_session.inventory(root, global_path=root / "missing.md")
            self.assertLessEqual(bounded["entries_inspected"], 1)
            self.assertTrue(any("Stopped after" in reason for reason in bounded["limits"]))

    @unittest.skipUnless(shutil.which("git"), "Git is required for automatic root resolution")
    def test_cli_automatically_resolves_git_root(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary).resolve()
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            self.write(root, "AGENTS.md", "# Root\n\n- Rule.\n")
            (root / "src").mkdir()
            result = subprocess.run([sys.executable, str(SCRIPT)], cwd=root / "src",
                                    text=True, capture_output=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout)["repository"], str(root))
            bad = subprocess.run([sys.executable, str(SCRIPT), "--root", str(root / "nonexistent")],
                                 text=True, capture_output=True)
            self.assertEqual(bad.returncode, 2)


if __name__ == "__main__":
    unittest.main()
