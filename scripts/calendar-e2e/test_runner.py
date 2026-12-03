"""Runner safety checks that need neither CalDAV services nor icalendar."""

import contextlib
import io
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

import run as runner


def result(code=0):
    return subprocess.CompletedProcess([], code, b"", b"")


class RunnerTests(unittest.TestCase):
    def test_cycle_uses_service_order(self):
        scenario = object.__new__(runner.Scenario)
        calls = Mock()
        scenario.transport = calls.transport
        scenario.cli = calls.cli
        calls.transport.return_value = result()
        calls.cli.return_value = result()
        step, completed = scenario.cycle()
        self.assertEqual((step, completed.returncode), ("push", 0))
        self.assertEqual([call[0] for call in calls.mock_calls],
                         ["transport", "cli", "transport"])
        calls.cli.assert_called_once_with("sync", "calendar", checked=False)

    def test_cycle_stops_on_pull_failure_or_clearhead_conflict(self):
        for pull_code, cli_code, expected in ((1, 0, "pull"), (0, 2, "clearhead")):
            with self.subTest(expected=expected):
                scenario = object.__new__(runner.Scenario)
                scenario.transport = Mock(return_value=result(pull_code))
                scenario.cli = Mock(return_value=result(cli_code))
                step, _ = scenario.cycle()
                self.assertEqual(step, expected)
                self.assertEqual(scenario.transport.call_count, 1)
                self.assertEqual(scenario.cli.call_count, int(pull_code == 0))

    def test_workspace_cannot_inherit_host_config_overrides(self):
        with tempfile.TemporaryDirectory() as directory, patch.dict(os.environ, {
            "CLEARHEAD_DATA_DIR": "/never-touch-this",
            "CLEARHEAD_WORKSPACE": "real-calendar",
        }):
            scenario = runner.Scenario(sys.executable, "isolation", directory)
            self.assertFalse(any(key.startswith("CLEARHEAD_") for key in scenario.env))
            self.assertTrue(Path(scenario.env["HOME"]).is_dir())
            self.assertTrue(scenario.data.is_relative_to(scenario.root))

    def test_curl_rejects_any_other_endpoint_before_running_it(self):
        scenario = object.__new__(runner.Scenario)
        scenario.port = 12345
        for url in ("https://example.org/calendar/", "http://localhost:12345/",
                    "http://127.0.0.1:12346/", "file:///etc/passwd"):
            with self.subTest(url=url), self.assertRaises(runner.InfrastructureError):
                scenario.curl("GET", url)

    def run_status(self, exception=None):
        def check(_):
            if exception:
                raise exception
        with tempfile.TemporaryDirectory() as directory:
            fake = Mock()
            fake.root = Path(directory)
            output = io.StringIO()
            with patch.object(sys, "argv", ["run.py", "--artifacts", directory]), \
                 patch.object(runner, "CHECKS", [("habit_check", check, True)]), \
                 patch.object(runner, "Scenario", return_value=fake), \
                 patch.object(runner.shutil, "which", return_value=sys.executable), \
                 patch.dict(sys.modules, {"icalendar": SimpleNamespace(Calendar=object)}), \
                 contextlib.redirect_stdout(output):
                code = runner.main()
            fake.close.assert_called_once()
            return code, output.getvalue()

    def test_expected_failure_executes_and_unexpected_pass_is_red(self):
        code, output = self.run_status(AssertionError("Habit adoption not landed"))
        self.assertEqual(code, 0)
        self.assertIn("XFAIL: habit_check", output)
        code, output = self.run_status()
        self.assertEqual(code, 1)
        self.assertIn("XPASS: habit_check", output)

    def test_infrastructure_error_cannot_become_expected_failure(self):
        code, output = self.run_status(runner.InfrastructureError("server failed"))
        self.assertEqual(code, 1)
        self.assertIn("ERROR: habit_check", output)
        self.assertNotIn("XFAIL: habit_check", output)


if __name__ == "__main__":
    unittest.main()
