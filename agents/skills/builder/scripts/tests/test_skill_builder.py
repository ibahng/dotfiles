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

    def test_generated_test_scripts_and_layout_checks(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            spec = self.spec("flat", "example")
            spec["resources"] = ["scripts/tests"]
            spec["tests"] = [{"filename": "test_example.py", "content":
                "import unittest\n\nclass Example(unittest.TestCase):\n"
                "    def test_case(self):\n        self.assertEqual(1, 1)\n"}]
            self.run_builder(root, spec)
            self.assertFalse((root / ".agents").exists())
            self.run_builder(root, spec, "--apply")
            package = root / ".agents/skills/example"
            self.assertTrue((package / "scripts/tests/test_example.py").is_file())
            self.run_builder(root, spec, "--check")
            (package / "scripts/helper.py").write_text("def test_embedded():\n    assert True\n")
            self.run_builder(root, spec, "--check", success=False)
            (package / "scripts/helper.py").unlink()
            (package / "scripts/tests/test_example.py").rename(package / "scripts/test_example.py")
            self.run_builder(root, spec, "--check", success=False)

    def test_invalid_test_generation_is_rejected_before_writes(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for filename, content in [("../test_bad.py", "def test_a(): pass"),
                                      ("test_bad.py", "invalid syntax!"),
                                      ("test_empty.py", "value = 1")]:
                spec = self.spec("flat", "example")
                spec["tests"] = [{"filename": filename, "content": content}]
                self.run_builder(root, spec, "--apply", success=False)
                self.assertFalse((root / ".agents").exists())

    def reference_with_code(self):
        spec = self.spec("reference", "domain")
        spec["reference"] = "sort-items"
        spec["sections"]["Procedure"] = "Run `python3 scripts/sort_items.py`."
        spec["script"] = {"content": (
            "import sys\nfrom pathlib import Path\n"
            "sys.path.insert(0, str(Path(__file__).resolve().parent / 'supp'))\n"
            "from shared import LABEL\n\nif __name__ == '__main__':\n    print(LABEL)\n")}
        spec["helpers"] = [{"filename": "shared.py", "content": "LABEL = 'sorted'"}]
        return spec

    def domain(self, root):
        router = self.spec("router", "domain")
        router["sections"]["Routes"] = "To sort, read [Sort](references/sort-items.md)."
        self.run_builder(root, router, "--apply")
        return root / ".agents/skills/domain/scripts"

    def test_script_is_named_after_procedure_with_helpers_in_supp(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            scripts = self.domain(root)
            self.assertFalse(scripts.exists())
            spec = self.reference_with_code()
            self.run_builder(root, spec)
            self.assertFalse(scripts.exists())
            self.run_builder(root, spec, "--apply")
            self.assertEqual({p.relative_to(scripts).as_posix() for p in scripts.rglob("*") if p.is_file()},
                             {"sort_items.py", "supp/shared.py"})
            result = subprocess.run([sys.executable, "-B", str(scripts / "sort_items.py")],
                                    text=True, capture_output=True)
            self.assertEqual(result.stdout, "sorted\n", result.stderr)
            self.run_builder(root, spec, "--check")

    def test_supp_is_created_only_for_helpers(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            spec = self.spec("flat", "count-items")
            spec["sections"]["Procedure"] = "Run `python3 scripts/count_items.py`."
            spec["script"] = {"content": "print(1)"}
            self.run_builder(root, spec, "--apply")
            scripts = root / ".agents/skills/count-items/scripts"
            self.assertEqual([p.name for p in scripts.iterdir()], ["count_items.py"])
            self.run_builder(root, spec, "--check")

    def test_invalid_scripts_are_rejected_before_writes(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            scripts = self.domain(root)
            command = "if __name__ == '__main__':\n    print(1)"
            for label, changes in {
                "not invoked": {"sections": self.spec("reference", "domain")["sections"]},
                "import only": {"script": {"content": "VALUE = 1"}},
                "chosen name": {"script": {"content": command, "filename": "other.py"}},
                "bad syntax": {"script": {"content": "if"}},
                "runnable helper": {"helpers": [{"filename": "shared.py", "content": command}]},
                "nested helper": {"helpers": [{"filename": "../shared.py", "content": "VALUE = 1"}]},
            }.items():
                with self.subTest(label):
                    self.run_builder(root, {**self.reference_with_code(), **changes}, "--apply", success=False)
                    self.assertFalse(scripts.exists())
            router = self.spec("router", "other")
            router["script"] = {"content": command}
            self.run_builder(root, router, "--apply", success=False)

    def test_check_rejects_misplaced_and_misnamed_scripts(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            scripts = self.domain(root)
            spec = self.reference_with_code()
            self.run_builder(root, spec, "--apply")
            guide = scripts.parent / "references/sort-items.md"
            original = guide.read_text()
            (scripts / "supp/shared.py").rename(scripts / "shared.py")
            self.assertIn("scripts/supp/shared.py", self.run_builder(root, spec, "--check", success=False).stderr)
            (scripts / "shared.py").rename(scripts / "supp/shared.py")
            (scripts / "sort_items.py").rename(scripts / "sorter.py")
            guide.write_text(original.replace("sort_items.py", "sorter.py"))
            self.assertIn("scripts/sort_items.py", self.run_builder(root, spec, "--check", success=False).stderr)


if __name__ == "__main__":
    unittest.main()
