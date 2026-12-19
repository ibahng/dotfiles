"""Verify shared standards, whole-package auditing, and read-only behavior."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'builder/scripts'))
from skill_builder import OUTLINES, render_reference, render_sections, render_skill

SCRIPT = Path(__file__).resolve().parents[1] / 'skill_audit.py'


def document(layout, name='example', overrides=None):
    sections = {heading: 'None required.' for heading in OUTLINES[layout]}
    if layout == 'router':
        sections['Routes'] = 'For the task read [Task](references/task.md).'
    sections.update(overrides or {})
    spec = {'title': 'Example', 'sections': sections}
    body = render_sections(spec, layout)
    return (render_reference('Example', body) if layout == 'reference'
            else render_skill(name, 'An example skill.', 'Example', body))


class SkillAudit(unittest.TestCase):
    def run_audit(self, root, *options):
        result = subprocess.run([sys.executable, str(SCRIPT), '--root', str(root), *options],
                                text=True, capture_output=True)
        self.assertIn(result.returncode, (0, 1), result.stderr)
        return result.returncode, json.loads(result.stdout)

    def write(self, root, relative, text):
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
        return path

    def test_all_three_types_and_no_writes(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.write(root, 'flat/SKILL.md', document('flat', 'flat'))
            self.write(root, 'domain/SKILL.md', document('router', 'domain'))
            self.write(root, 'domain/references/task.md', document('reference'))
            before = {p.relative_to(root): p.read_bytes() for p in root.rglob('*') if p.is_file()}
            status, report = self.run_audit(root)
            self.assertEqual(status, 0, report['findings'])
            self.assertEqual({item['type'] for item in report['skill_files']}, {'flat', 'router', 'reference'})
            self.assertEqual(before, {p.relative_to(root): p.read_bytes() for p in root.rglob('*') if p.is_file()})

    def test_missing_empty_duplicate_and_unexpected_sections(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            text = document('flat').replace('## Verification\n\nNone required.', '')
            text = text.replace('## Output\n\nNone required.', '## Output\n\n## Output\n\nContent.\n\n## Extra\n\nContent.')
            self.write(root, 'example/SKILL.md', text)
            status, report = self.run_audit(root)
            self.assertEqual(status, 1)
            messages = [f['message'] for f in report['findings']]
            for expected in ('Missing required section', 'Duplicate required section',
                             'Empty section', 'Unexpected H2'):
                self.assertTrue(any(m.startswith(expected) for m in messages), messages)

    def test_reference_contents_links_and_orphans_are_checked(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.write(root, 'domain/SKILL.md', document('router', 'domain'))
            self.write(root, 'domain/references/task.md', document('reference', overrides={
                'Procedure': 'Read [old](deleted.md).'}))
            self.write(root, 'domain/references/unlinked.md', '# Unfinished\n\nTODO\n')
            status, report = self.run_audit(root)
            self.assertEqual(status, 1)
            self.assertTrue(any(f.get('destination') == 'deleted.md' for f in report['findings']))
            self.assertTrue(any('no direct entrypoint link' in f['message'] for f in report['findings']))
            self.assertTrue(any(f['path'].endswith('unlinked.md') and f['message'] == 'Missing required section'
                                for f in report['findings']))

    def test_override_exclusion_and_nested_packages(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.write(root, 'example/SKILL.md', document('flat'))
            self.write(root, 'example/references/data.md', '# Data\n\nSupporting data.\n')
            _, report = self.run_audit(root, '--layout', 'flat')
            self.assertEqual(report['skill_files'][0]['type'], 'flat')
            self.assertTrue(any('Flat skill has reference' in f['message'] for f in report['findings']))
            status, report = self.run_audit(root, '--exclude', 'example/references/data.md')
            self.assertEqual(status, 0, report['findings'])
            self.write(root, 'example/references/nested/SKILL.md', document('flat', 'nested'))
            status, report = self.run_audit(root, '--exclude', 'example/references/data.md')
            self.assertEqual(status, 0, report['findings'])
            nested = [item for item in report['skill_files'] if item['path'].endswith('nested/SKILL.md')]
            self.assertEqual(len(nested), 1)

    def test_filesystem_mentions_after_migration(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            package = root / 'example'
            self.write(root, 'example/scripts/current.py', 'pass')
            self.write(root, 'example/assets/with spaces.txt', 'data')
            self.write(root, 'shared/config.yaml', 'config')
            (package / 'scripts' / 'dangling.py').symlink_to('deleted.py')
            self.write(root, 'example/SKILL.md', document('flat', overrides={
                'Procedure': (
                    'Read [current](scripts/current.py), shared/config.yaml, and old/removed.yaml.\n'
                    'Read `missing.md` and `missing.md`.\n'
                    'Run `python3 scripts/deleted.py --input "assets/with spaces.txt"`.\n'
                    'Run `python3 scripts/current.py --input assets/with\\ spaces.txt`.\n'
                    'Use `scripts/dangling.py` and `https://example.com/remote.py`.\n'
                    'See [old][target].\n\n[target]: scripts/deleted.py\n'
                    '![image](assets/missing.png)\n'
                    'Use `/path/to/input.json`, `assets/*.txt` and `$INPUT/file.md`.\n'
                    '```sh\npython3 old/run.py\n```'
                )}))
            self.write(root, 'example/assets/notes.md', 'See [obsolete](removed.md).')
            status, report = self.run_audit(root)
            self.assertEqual(status, 1)
            paths = {f.get('destination'): f for f in report['findings'] if 'status' in f}
            for missing in ('old/removed.yaml', 'missing.md', 'scripts/deleted.py',
                            'scripts/dangling.py', 'assets/missing.png', 'old/run.py', 'removed.md'):
                self.assertIn(missing, paths)
            for exists in ('scripts/current.py', 'assets/with spaces.txt', 'shared/config.yaml',
                           'https://example.com/remote.py'):
                self.assertNotIn(exists, paths)
            self.assertEqual(len(paths['missing.md']['locations']), 2)
            self.assertEqual(paths['assets/missing.png']['status'], 'broken_link')
            self.assertEqual(paths['scripts/dangling.py']['status'], 'missing_candidate')
            deferred = {p['destination'] for p in report['path_review'] if p['status'] == 'deferred'}
            self.assertTrue({'/path/to/input.json', 'assets/*.txt', '$INPUT/file.md'} <= deferred)
            self.assertGreaterEqual(report['path_checks']['exists'], 4)

    def test_misplaced_and_embedded_python_tests(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.write(root, "example/SKILL.md", document("flat"))
            self.write(root, "example/scripts/test_misplaced.py", "def test_a(): pass\n")
            self.write(root, "example/scripts/helper.py",
                       "import unittest\nclass Embedded(unittest.TestCase):\n    pass\n")
            self.write(root, "example/scripts/tests/test_correct.py", "def test_valid(): pass\n")
            status, report = self.run_audit(root)
            self.assertEqual(status, 1)
            findings = [item for item in report["findings"] if "Python tests belong" in item["message"]]
            self.assertEqual({item["path"] for item in findings},
                             {"example/scripts/test_misplaced.py", "example/scripts/helper.py"})
            self.assertTrue(any(item["embedded_tests"] for item in findings))


if __name__ == '__main__':
    unittest.main()
