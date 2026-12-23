"""Exercise generated workflows and shared validation through both commands."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
AUDIT = SCRIPTS.parent.parent / "janitor/scripts/workflow_janitor.py"
BUILDER = SCRIPTS / "workflow_builder.py"


class Workflows(unittest.TestCase):
    def run_builder(self, root, spec, *flags, success=True):
        result = subprocess.run(
            [sys.executable, str(BUILDER), "--root", str(root), "--spec", "-", *flags],
            input=json.dumps(spec), text=True, capture_output=True)
        self.assertEqual(result.returncode, 0 if success else 1, result.stdout + result.stderr)
        return result

    def audit(self, root, *flags):
        result = subprocess.run(
            [sys.executable, str(AUDIT), "--root", str(root), *flags],
            text=True, capture_output=True)
        self.assertIn(result.returncode, (0, 1), result.stderr)
        return result.returncode, json.loads(result.stdout)

    def fixture(self, root):
        domain = root / ".agents/skills/domain"
        (domain / "references").mkdir(parents=True)
        (domain / "SKILL.md").write_text(
            "---\nname: domain\ndescription: Gather evidence.\n---\n\n"
            "# Domain\n\nRead [Gather](references/gather.md) for gathering evidence.\n")
        (domain / "references/gather.md").write_text("# Gather\n\nGather evidence.\n")
        spec = {
            "name": "example", "title": "Example workflow", "description": "Start or resume the workflow.",
            "phases": [
                {"name": "gather", "title": "Gather [sources]", "procedure": ".agents/skills/domain/references/gather.md",
                 "outputs": ["Evidence."], "verification": ["Check evidence."], "review": "Wait for approval."},
                {"name": "review", "title": "Review", "procedure": ".agents/skills/domain/SKILL.md",
                 "inputs": ["Approved evidence."], "outputs": ["Review."], "verification": ["Check review."],
                 "review": "None required."},
            ],
        }
        return spec, root / ".agents/skills/wf-example", domain

    def test_create_and_check_both_commands(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary).resolve()
            spec, package, _ = self.fixture(root)
            spec["resources"] = ["scripts", "assets"]
            self.run_builder(root, spec)
            self.assertFalse(package.exists())
            self.run_builder(root, spec, "--apply")
            self.assertTrue((package / "scripts").is_dir())
            self.assertTrue((package / "assets").is_dir())
            self.assertIn("## Inputs\n\nNone required.", (package / "references/phase-1-gather.md").read_text())
            self.run_builder(root, spec, "--check")
            status, report = self.audit(root)
            self.assertEqual(status, 0, report["findings"])
            self.run_builder(root, spec, "--apply")
            (package / "references/unused.md").write_text("# Unused\n\nOld.\n")
            self.run_builder(root, spec, "--apply", success=False)

    def test_catches_all_previously_missed_structure_defects(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary).resolve()
            spec, package, _ = self.fixture(root)
            self.run_builder(root, spec, "--apply")
            entry = package / "SKILL.md"
            phase = package / "references/phase-1-gather.md"
            router = entry.read_text()
            handoff = phase.read_text()
            entry.write_text(router.split("## Choose a phase")[0].replace("2. [Review]", "3. [Review]"))
            phase.write_text(handoff.replace("Phase 1", "Phase 99").replace("- Evidence.", "- ")
                             .replace("Wait for approval.", ""))
            (package / "references/phase-3-unused.md").write_text(handoff)
            self.run_builder(root, spec, "--check", success=False)
            status, report = self.audit(root)
            self.assertEqual(status, 1)
            messages = [f["message"] for f in report["findings"]]
            for expected in ("Missing or modified standard", "Phase numbering", "Phase H1",
                             "Use one nonempty guidance bullet", "Empty section", "Unlinked reference"):
                self.assertTrue(any(message.startswith(expected) for message in messages), messages)

    def test_dependency_validation_at_creation_and_audit(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary).resolve()
            spec, package, domain = self.fixture(root)
            self.run_builder(root, spec, "--apply")
            (domain / "SKILL.md").write_text("Just arbitrary Markdown.")
            self.run_builder(root, spec, "--check", success=False)
            status, report = self.audit(root)
            self.assertEqual(status, 1)
            self.assertTrue(any("Invalid domain procedure" in f["message"] for f in report["findings"]))
            spec["name"] = "other"
            self.run_builder(root, spec, "--apply", success=False)
            self.assertFalse((package.parent / "wf-other").exists())

    def test_missing_or_unrouted_reference_and_missing_router(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary).resolve()
            spec, package, domain = self.fixture(root)
            self.run_builder(root, spec, "--apply")
            (domain / "SKILL.md").write_text(
                "---\nname: domain\ndescription: Gather evidence.\n---\n\n# Domain\n\nOther task.\n")
            (package / "references/phase-2-review.md").unlink()
            status, report = self.audit(root)
            self.assertEqual(status, 1)
            self.assertTrue(any("does not directly route" in f["message"] for f in report["findings"]))
            self.assertTrue(any("Missing linked phase file" in f["message"] for f in report["findings"]))
            (package / "SKILL.md").unlink()
            status, report = self.audit(root, "--scope", str(package.relative_to(root)))
            self.assertEqual(status, 1)
            self.assertTrue(any("Missing file" in f["message"] for f in report["findings"]))

    def test_rejects_invalid_spec(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary).resolve()
            spec, package, _ = self.fixture(root)
            spec["phases"][0]["outputs"] = ["None required."]
            self.run_builder(root, spec, "--apply", success=False)
            self.assertFalse(package.exists())
            spec["phases"][0]["outputs"] = ["Evidence."]
            spec["phases"][0]["review"] = ""
            self.run_builder(root, spec, "--apply", success=False)
            spec["phases"][0]["review"] = "Wait for approval."
            spec["phases"][1]["name"] = "gather"
            self.run_builder(root, spec, "--apply", success=False)

    def test_helper_placement(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary).resolve()
            spec, package, _ = self.fixture(root)
            self.run_builder(root, spec, "--apply")
            helper = package / "scripts/shared.py"
            helper.parent.mkdir()
            helper.write_text("VALUE = 1\n")
            self.run_builder(root, spec, "--check", success=False)
            _, report = self.audit(root)
            self.assertIn("scripts/supp/shared.py", [f.get("suggested") for f in report["findings"]])
            (package / "scripts/supp").mkdir()
            helper.rename(package / "scripts/supp/shared.py")
            self.run_builder(root, spec, "--check")
            self.assertEqual(self.audit(root)[0], 0)


if __name__ == "__main__":
    unittest.main()
