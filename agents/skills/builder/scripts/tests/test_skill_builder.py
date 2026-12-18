"""Exercise outline generation and validation without touching real skills."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from skill_builder import OUTLINES, check_outline, render_skill

SCRIPT = Path(__file__).resolve().parents[1] / "skill_builder.py"


class SkillOutlines(unittest.TestCase):
    def run_builder(self, root, spec, mode=None, success=True):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "--root", str(root), "--spec", "-"] + ([mode] if mode else []),
            input=json.dumps(spec), text=True, capture_output=True,
        )
        self.assertEqual(result.returncode, 0 if success else 1, result.stdout + result.stderr)
        return result

    def spec(self, layout, name):
        result = {"name": name, "title": "Example", "description": "An example skill.",
                  "sections": {heading: "None required." for heading in OUTLINES[layout]}}
        if layout == "reference":
            result.update(kind="reference", reference="task")
        else:
            result.update(kind="skill", layout=layout)
        if layout == "router":
            result["sections"]["Routes"] = "For the task, read [Task](references/task.md)."
        return result

    def test_create_preview_check_and_protect(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            flat = self.spec("flat", "example")
            self.run_builder(root, flat)
            self.assertFalse((root / ".agents").exists())
            self.run_builder(root, flat, "--apply")
            self.run_builder(root, flat, "--check")
            changed = self.spec("flat", "example")
            changed["sections"]["Purpose"] = "Different purpose."
            self.run_builder(root, changed, "--apply", success=False)
            router = self.spec("router", "domain")
            self.run_builder(root, router, "--apply")
            self.run_builder(root, router, "--check", success=False)
            reference = self.spec("reference", "domain")
            self.run_builder(root, reference, "--apply")
            self.run_builder(root, reference, "--check")
            self.run_builder(root, router, "--check")
            path = root / ".agents/skills/domain/references/task.md"
            path.write_text(path.read_text().replace("## Procedure", "## Unexpected"))
            self.run_builder(root, reference, "--check", success=False)

    def test_invalid_sections_and_layouts(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for mutation in ("missing", "empty", "extra", "injected", "body", "layout", "flat-reference"):
                with self.subTest(mutation=mutation):
                    spec = self.spec("flat", "example")
                    if mutation == "missing":
                        del spec["sections"]["Purpose"]
                    elif mutation == "empty":
                        spec["sections"]["Procedure"] = " "
                    elif mutation == "extra":
                        spec["sections"]["Other"] = "Extra."
                    elif mutation == "injected":
                        spec["sections"]["Purpose"] = "Text\n\n## Surprise\n\nText"
                    elif mutation == "body":
                        spec["body"] = "Old input."
                    elif mutation == "layout":
                        del spec["layout"]
                    else:
                        spec["sections"]["Procedure"] = "Read [Task](references/task.md)."
                    self.run_builder(root, spec, success=False)

    def test_order_fences_and_legacy_helpers(self):
        sections = {heading: "Content." for heading in OUTLINES["flat"]}
        sections["Procedure"] = "```markdown\n## Example heading\n```"
        body = "\n\n".join(f"## {h}\n\n{v}" for h, v in sections.items())
        text = render_skill("example", "Example.", "Example", body)
        check_outline(text, "flat")
        with self.assertRaises(ValueError):
            check_outline(text.replace("## Purpose", "## Output", 1), "flat")
        # Workflow Builder still uses the freeform rendering helper.
        self.assertIn("## Phases", render_skill("wf-example", "Example.", "Workflow", "## Phases\n\nOne."))


if __name__ == "__main__":
    unittest.main()
