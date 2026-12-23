"""Find references affected by a rename and apply reviewed text edits."""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent / "supp"))
from janitor_io import audit_command, run_commands
import reference_scan
import text_edits


if __name__ == "__main__":
    raise SystemExit(run_commands(__doc__, {
        "scan": ("find rename candidates and move impact", audit_command(reference_scan.audit, reference_scan.configure)),
        "edit": ("preview or apply a reviewed edit plan", text_edits.configure),
    }))
