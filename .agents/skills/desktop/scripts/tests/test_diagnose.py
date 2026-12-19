"""Exercise bounded diagnostic collection without restarting services."""
import json
from pathlib import Path
import plistlib
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import diagnose


class Diagnostics(unittest.TestCase):
    def test_run_timeout_missing_and_truncation(self):
        self.assertEqual(diagnose.run(["/nonexistent/diagnostic-command"], 1)["status"], "unavailable")
        self.assertEqual(diagnose.run([sys.executable, "-c", "import time; time.sleep(2)"], .02)["status"], "timeout")
        result = diagnose.run([sys.executable, "-c", "print('x'*20000)"], 2)
        self.assertTrue(result["stdout_truncated"])
        self.assertEqual(len(result["stdout"]), diagnose.OUTPUT_BYTES)

    def test_launch_registration_and_log_tail(self):
        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp)
            agents = home / "Library/LaunchAgents"
            agents.mkdir(parents=True)
            log = home / "errors.log"
            log.write_text("x" * 20000)
            with (agents / "test.yabai.plist").open("wb") as file:
                plistlib.dump({"Label": "test.yabai", "ProgramArguments": ["/custom/yabai"],
                              "StandardErrorPath": str(log)}, file)
            with patch.object(diagnose, "run", return_value={"status": "completed", "returncode": 0}):
                records, gaps = diagnose.service_records("yabai", home, 1)
            matching = next(record for record in records if record["path"].startswith(temp))
            self.assertEqual(matching["settings"]["ProgramArguments"], ["/custom/yabai"])
            self.assertTrue(matching["logs"][0]["truncated"])

    def test_diagnostic_uses_read_only_commands_and_absent_cli(self):
        calls = []
        def fake_run(argv, timeout):
            calls.append(argv)
            return {"status": "completed", "returncode": 1, "stdout": "", "stderr": ""}
        with tempfile.TemporaryDirectory() as temp:
            with patch.object(diagnose, "run", side_effect=fake_run),                  patch.object(diagnose.shutil, "which", return_value=None),                  patch.object(diagnose, "service_records", return_value=([], [])):
                result = diagnose.diagnose("ubersicht", Path(temp), Path(temp), 1)
            self.assertEqual(result["query"]["status"], "not_collected")
            self.assertTrue(any("check" in argv and "ubersicht" in argv for argv in calls))
            self.assertFalse(any("apply" in argv or "--reload" in argv for argv in calls))


if __name__ == "__main__":
    unittest.main()
