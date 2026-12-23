"""Verify shared registry validation and standalone installer behavior."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS / "supp"))
from link_deployment import load_entries


class Deployment(unittest.TestCase):
    def fixture(self, root):
        skill = root / ".agents/skills/dotfiles"
        shutil.copytree(SCRIPTS, skill / "scripts", ignore=shutil.ignore_patterns("tests", "__pycache__"))
        (skill / "assets").mkdir()
        (root / "scripts").mkdir()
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
            generator = skill / "scripts/symlinks.py"
            self.run_command(generator, "generate")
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
                self.run_command(generator, "generate", code=2)
                self.assertEqual(before, (installer.read_bytes(), (root / "README.md").read_bytes()))
            with self.assertRaises(ValueError):
                load_entries({**data, "app_managed": []}, root, root / "home", ["unknown"])

    def test_generated_and_source_entrypoints(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            skill, data = self.fixture(root)
            generator = skill / "scripts/symlinks.py"
            self.run_command(generator, "generate")
            self.run_command(generator, "generate", "--check")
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
            self.run_command(generator, "generate", "--check", code=1)
            self.run_command(generator, "generate")
            self.run_command(generator, "generate", "--check")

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

    def test_installer_runs_without_skill_files(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            skill, _ = self.fixture(root)
            self.run_command(skill / "scripts/symlinks.py", "generate")
            shutil.rmtree(root / ".agents")
            installer = root / "scripts/install.py"
            self.run_command(installer, "check", "--home", root / "home", code=1)
            self.run_command(installer, "plan", "--home", root / "home")
            self.run_command(installer, "apply", "--home", root / "home")
            self.run_command(installer, "check", "--home", root / "home")
            self.assertEqual((root / "home/.config/tool").resolve(), root / "config")

    def test_both_procedure_commands_generate_the_same_outputs(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            skill, _ = self.fixture(root)
            onboarding = skill / "scripts/onboard_tool.py"
            self.run_command(onboarding, "generate", "--check", code=1)
            self.run_command(onboarding, "generate")
            self.run_command(skill / "scripts/symlinks.py", "generate", "--check")
            self.run_command(onboarding, code=2)

    def test_each_folder_links_adds_removes_and_preserves(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            skill, data = self.fixture(root)
            data["links"] = [{"name": "skills", "source": "library", "destination": ".claude/skills",
                              "each_with": "SKILL.md"}]
            (skill / "assets/links.json").write_text(json.dumps(data))

            def add_skill(name):
                (root / "library" / name).mkdir(parents=True)
                (root / "library" / name / "SKILL.md").write_text("# Skill\n")

            add_skill("one")
            add_skill("two")
            (root / "library/notes").mkdir()
            self.run_command(skill / "scripts/symlinks.py", "generate")
            self.assertIn("| skills | `library/*` | `~/.claude/skills/*` |", (root / "README.md").read_text())
            installed = root / "home/.claude/skills"
            (installed / "vendor").mkdir(parents=True)
            (installed / "elsewhere").symlink_to(root / "missing-elsewhere")
            (installed / "gone").symlink_to(root / "library/gone")
            for script in (skill / "scripts/symlinks.py", root / "scripts/install.py"):
                def run(operation, code=0):
                    output = self.run_command(script, operation, "--home", root / "home", code=code).stdout
                    return {link["name"]: link["status"] for link in json.loads(output)["links"]}

                self.assertEqual(run("plan").get("skills/gone"), "remove")
                self.assertTrue((installed / "gone").is_symlink())
                self.assertEqual(set(run("apply").values()), {"correct"})
                self.assertEqual({path.name for path in installed.iterdir()},
                                 {"one", "two", "vendor", "elsewhere"})
                add_skill("three")
                self.assertEqual(run("check", code=1)["skills/three"], "create")
                run("apply")
                self.assertEqual((installed / "three").resolve(), root / "library/three")
                shutil.rmtree(root / "library/three")
                self.assertEqual(run("check", code=1)["skills/three"], "remove")
                run("apply")
                self.assertFalse((installed / "three").is_symlink())
                (installed / "gone").symlink_to(root / "library/gone")
            add_skill("vendor")
            self.assertEqual(run("apply", code=1)["skills/vendor"], "conflict")
            self.assertTrue((installed / "gone").is_symlink())
            self.assertFalse((installed / "vendor").is_symlink())
            with self.assertRaises(ValueError):
                load_entries({"links": [{**data["links"][0], "each_with": "a/b"}]}, root, root / "home", [])


if __name__ == "__main__":
    unittest.main()
