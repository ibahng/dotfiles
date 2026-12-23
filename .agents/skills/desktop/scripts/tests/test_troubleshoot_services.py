"""Exercise bounded diagnostic collection without restarting services."""
import json
from pathlib import Path
import plistlib
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import troubleshoot_services


class Diagnostics(unittest.TestCase):
    def test_run_timeout_missing_and_truncation(self):
        self.assertEqual(troubleshoot_services.run(["/nonexistent/diagnostic-command"], 1)["status"], "unavailable")
        self.assertEqual(troubleshoot_services.run([sys.executable, "-c", "import time; time.sleep(2)"], .02)["status"], "timeout")
        result = troubleshoot_services.run([sys.executable, "-c", "print('x'*20000)"], 2)
        self.assertTrue(result["stdout_truncated"])
        self.assertEqual(len(result["stdout"]), troubleshoot_services.OUTPUT_BYTES)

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
            with patch.object(troubleshoot_services, "run", return_value={"status": "completed", "returncode": 0}):
                records, gaps = troubleshoot_services.service_records("yabai", home, 1)
            matching = next(record for record in records if record["path"].startswith(temp))
            self.assertEqual(matching["settings"]["ProgramArguments"], ["/custom/yabai"])
            self.assertTrue(matching["logs"][0]["truncated"])

    def test_diagnostic_uses_read_only_commands_and_absent_cli(self):
        calls = []
        def fake_run(argv, timeout):
            calls.append(argv)
            return {"status": "completed", "returncode": 1, "stdout": "", "stderr": ""}
        with tempfile.TemporaryDirectory() as temp:
            with patch.object(troubleshoot_services, "run", side_effect=fake_run),                  patch.object(troubleshoot_services.shutil, "which", return_value=None),                  patch.object(troubleshoot_services, "service_records", return_value=([], [])):
                result = troubleshoot_services.diagnose("ubersicht", Path(temp), Path(temp), 1)
            self.assertEqual(result["query"]["status"], "not_collected")
            self.assertTrue(any("check" in argv and "ubersicht" in argv for argv in calls))
            self.assertFalse(any("apply" in argv or "--reload" in argv for argv in calls))


if __name__ == "__main__":
    unittest.main()
