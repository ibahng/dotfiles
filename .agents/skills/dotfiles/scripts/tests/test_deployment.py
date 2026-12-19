"""Verify shared registry validation and standalone installer behavior."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))
from symlinks import load_entries


class Deployment(unittest.TestCase):
    def fixture(self, root):
        skill = root / ".agents/skills/dotfiles"
        (skill / "scripts").mkdir(parents=True)
        (skill / "assets").mkdir()
        (root / "scripts").mkdir()
        for name in ("symlinks.py", "generate_installer.py"):
            shutil.copy2(SCRIPTS / name, skill / "scripts" / name)
        (root / "config").mkdir()
        (root / "app").mkdir()
        (root / "home").mkdir()
        (root / "README.md").write_text("# Project\n\n<!-- links-table:start -->\n<!-- links-table:end -->\n")
        data = {"links": [{"name": "tool", "source": "config", "destination": ".config/tool"}],
                "app_managed": [{"name": "app", "source": "app", "reason": "Select through settings."}]}
        (skill / "assets/links.json").write_text(json.dumps(data))
        return skill, data

    def run_command(self, script, *args, code=0):
        result = subprocess.run([sys.executable, str(script), *map(str, args)], capture_output=True, text=True)
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        return result

    def test_invalid_registry_and_generator_preflight(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            skill, data = self.fixture(root)
            generator = skill / "scripts/generate_installer.py"
            self.run_command(generator)
            installer = root / "scripts/install.py"
            before = installer.read_bytes(), (root / "README.md").read_bytes()
            (root / "escaped").symlink_to(root.parent, target_is_directory=True)
            variants = [
                {**data, "app_managed": "invalid"},
                {**data, "app_managed": [{"name": "app", "source": "escaped", "reason": "Settings"}]},
                {**data, "app_managed": [{"name": "app", "source": "missing", "reason": "Settings"}]},
                {**data, "app_managed": [{"name": "tool", "source": "app", "reason": "Settings"}]},
                {**data, "app_managed": [{"name": "app", "source": "app"}]},
                {**data, "links": [{"name": "tool", "source": "missing", "destination": ".config/tool"}]},
                {**data, "links": data["links"] + [{"name": "other", "source": "app", "destination": ".CONFIG/TOOL/child"}]},
            ]
            for invalid in variants:
                (skill / "assets/links.json").write_text(json.dumps(invalid))
                self.run_command(generator, code=2)
                self.assertEqual(before, (installer.read_bytes(), (root / "README.md").read_bytes()))
            with self.assertRaises(ValueError):
                load_entries({**data, "app_managed": []}, root, root / "home", ["unknown"])

    def test_generated_and_source_entrypoints(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            skill, data = self.fixture(root)
            generator = skill / "scripts/generate_installer.py"
            self.run_command(generator)
            self.run_command(generator, "--check")
            for script in (skill / "scripts/symlinks.py", root / "scripts/install.py"):
                report = json.loads(self.run_command(script, "check", "--home", root / "home", "--tool", "app").stdout)
                self.assertEqual(report["links"], [])
                self.assertEqual(report["app_managed"][0]["name"], "app")
                self.run_command(script, "plan", "--home", root / "home")
                self.run_command(script, "apply", "--home", root / "home")
                self.run_command(script, "check", "--home", root / "home")
                before = (root / "home/.config/tool").lstat().st_ino
                self.run_command(script, "apply", "--home", root / "home")
                self.assertEqual((root / "home/.config/tool").lstat().st_ino, before)
            (root / "scripts/install.py").write_text("stale")
            self.run_command(generator, "--check", code=1)
            self.run_command(generator)
            self.run_command(generator, "--check")

    def test_conflict_blocks_all_writes(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            skill, data = self.fixture(root)
            (root / "home/conflict").write_text("User content")
            data["links"].append({"name": "blocked", "source": "app", "destination": "conflict"})
            (skill / "assets/links.json").write_text(json.dumps(data))
            self.run_command(skill / "scripts/symlinks.py", "apply", "--home", root / "home", code=1)
            self.assertFalse((root / "home/.config").exists())
            self.assertEqual((root / "home/conflict").read_text(), "User content")


if __name__ == "__main__":
    unittest.main()
