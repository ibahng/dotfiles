import json
from pathlib import Path
import pprint
import sys

import link_deployment
from link_deployment import table_rows, validate_registry

DESCRIPTION = "Regenerate the standalone installer and README link table, or check for drift."


STANDALONE_ENTRYPOINT = '\n\nif __name__ == "__main__":\n    sys.exit(main())\n'


def configure(parser):
    parser.add_argument("--check", action="store_true", help="report stale generated content without writing")


def generate(check=False):
    skill = Path(__file__).resolve().parents[2]
    root = skill.parents[2]
    try:
        registry = json.loads((skill / "assets/links.json").read_text(encoding="utf-8"))
        validate_registry(registry, root, Path.home(), require_sources=True)
        engine = Path(link_deployment.__file__).read_text(encoding="utf-8")
        replacements = {
            'DEFAULT_ROOT = Path(__file__).resolve().parents[5]': 'DEFAULT_ROOT = Path(__file__).resolve().parents[1]',
            'DEFAULT_MANIFEST = Path(__file__).resolve().parents[2] / "assets/links.json"': 'DEFAULT_MANIFEST = None',
            'EMBEDDED_REGISTRY = None': 'EMBEDDED_REGISTRY = ' + pprint.pformat(registry, sort_dicts=False),
        }
        for original, replacement in replacements.items():
            if engine.count(original) != 1:
                raise ValueError(f"Expected one generator marker: {original}")
            engine = engine.replace(original, replacement)
        engine = (
            '#!/usr/bin/env python3\n'
            + engine + STANDALONE_ENTRYPOINT
        )
        compile(engine, "install.py", "exec")
        readme = root / "README.md"
        content = readme.read_text(encoding="utf-8")
        start, end = "<!-- links-table:start -->", "<!-- links-table:end -->"
        if content.count(start) != 1 or content.count(end) != 1 or content.index(start) > content.index(end):
            raise ValueError("README needs one ordered pair of link table markers")
        updated = content.split(start)[0] + start + "\n" + "\n".join(table_rows(registry["links"])) + "\n\n" + end + content.split(end)[1]
        outputs = {root / "scripts/install.py": engine, readme: updated}
        stale = [path for path, expected in outputs.items() if not path.exists() or path.read_text(encoding="utf-8") != expected]
        for path in stale:
            print(f"{'Stale' if check else 'Updated'}: {path.relative_to(root)}")
            if not check:
                path.write_text(outputs[path], encoding="utf-8")
        return 1 if check and stale else 0
    except (OSError, ValueError, KeyError, TypeError, SyntaxError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2

