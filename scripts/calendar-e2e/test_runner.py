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

    def test_move_and_retitle_are_independent_checks(self):
        checks = {name: (check, xfail) for name, check, xfail in runner.CHECKS}
        move, move_xfail = checks["03a_caldav_move_lands_on_action"]
        retitle, retitle_xfail = checks["03b_caldav_retitle_lands_on_action"]
        self.assertFalse(move_xfail)
        self.assertFalse(retitle_xfail)
        for check, edit, action in (
            (move, {"start": runner.START + runner.timedelta(days=1, hours=2)},
             {"id": "one", "name": "One-off rehearsal", "scheduledDateTime": runner.MOVED}),
            (retitle, {"title": "Phone title"},
             {"id": "one", "name": "Phone title", "scheduledDateTime": runner.BLOCK}),
        ):
            with self.subTest(check=check.__name__):
                scenario = Mock()
                scenario.add_action.return_value = "one"
                scenario.actions.return_value = [action]
                check(scenario)
                scenario.edit_event.assert_called_once_with(**edit)
                self.assertEqual(scenario.sync.call_count, 3)

    def test_schedule_failures_report_actual_values_without_accepting_floating_start(self):
        floating_move = "2037-01-06T11:00/2037-01-06T12:00:00Z"
        for check, actual, alias in (
            (runner.caldav_move_lands_on_action, floating_move, "=caldav-move-zone"),
            (runner.caldav_retitle_lands_on_action, runner.MOVED, None),
            (runner.same_field_conflict_exits_2, runner.BLOCK, None),
        ):
            with self.subTest(check=check.__name__):
                scenario = Mock()
                scenario.add_action.return_value = "one"
                scenario.actions.return_value = [{
                    "id": "one", "name": "Phone title", "scheduledDateTime": actual,
                }]
                scenario.cycle.return_value = ("clearhead", result(2))
                with self.assertRaises(AssertionError) as caught:
                    check(scenario)
                self.assertIn(repr(actual), str(caught.exception))
                if alias:
                    self.assertIn(alias, str(caught.exception))

    def safety_scenario(self, directory):
        scenario = Mock()
        scenario.root = Path(directory)
        scenario.data = Path(directory) / "data"
        scenario.collection_dir = scenario.data / "plans/rehearsal"
        scenario.collection_dir.mkdir(parents=True)
        scenario.add_action.return_value = "one"
        scenario.actions.return_value = [
            {"id": "one", "scheduledDateTime": runner.BLOCK},
        ]
        scenario.resources.return_value = {"/one.ics": ('"etag"', b"calendar")}
        scenario.cycle.return_value = ("pull", result(1))
        scenario.cli.side_effect = [result(1), result()]
        scheduled = scenario.actions.return_value
        scenario.actions.side_effect = [scheduled] * 3 + [[{"id": "one", "scheduledDateTime": None}]]
        return scenario

    def test_empty_vdir_probes_record_stop_and_test_clearhead_directly(self):
        with tempfile.TemporaryDirectory() as directory:
            scenario = self.safety_scenario(directory)
            def direct(*args, **kwargs):
                self.assertIn(args, (("sync", "calendar"), ("sync", "calendar", "--force-delete")))
                self.assertEqual(kwargs, {"checked": False})
                self.assertFalse(list((scenario.data / "plans").rglob("*.ics")))
                return result(0 if "--force-delete" in args else 1)
            scenario.cli.side_effect = direct
            runner.empty_or_moved_vdir_deletes_nothing(scenario)
            self.assertEqual(scenario.cli.call_count, 2)
            scenario.cli.assert_any_call("sync", "calendar", "--force-delete", checked=False)
            self.assertEqual(scenario.cycle.call_count, 2)
            records = [runner.json.loads(line) for line in
                       (scenario.root / "safety-probes.jsonl").read_text().splitlines()]
            self.assertEqual([(r["state"], r["step"], r["returncode"]) for r in records],
                             [("moved", "pull", 1), ("empty", "pull", 1),
                              ("direct-empty", "clearhead", 1),
                              ("force-empty", "clearhead", 0)])
            for record in records:
                self.assertEqual(record["before"], record["after"])
                self.assertIn("/one.ics", record["before"])
                self.assertIn("etag", record["before"]["/one.ics"])
                self.assertIn("content_hex", record["before"]["/one.ics"])
                if record["state"] == "direct-empty":
                    self.assertEqual(record["local_before"], record["local_after"])

    def test_direct_empty_refuses_and_changes_no_local_bytes(self):
        for path in ("charters/rehearsal.actions", "sync/plans.json", "plans/rehearsal/new.ics"):
            with self.subTest(path=path), tempfile.TemporaryDirectory() as directory:
                scenario = self.safety_scenario(directory)
                def mutate(*args, **kwargs):
                    target = scenario.data / path
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes(b"changed")
                    return result(1)
                scenario.cli.side_effect = mutate
                with self.assertRaisesRegex(AssertionError, "local"):
                    runner.empty_or_moved_vdir_deletes_nothing(scenario)
        with tempfile.TemporaryDirectory() as directory:
            scenario = self.safety_scenario(directory)
            scenario.cli.side_effect = [result(), result()]
            with self.assertRaisesRegex(AssertionError, "refus"):
                runner.empty_or_moved_vdir_deletes_nothing(scenario)

    def test_force_empty_requires_success_and_unschedules_original_action(self):
        for code, actions in ((1, [{"id": "one"}]),
                              (0, [{"id": "one", "scheduledDateTime": runner.BLOCK}]),
                              (0, [])):
            with self.subTest(code=code, actions=actions), tempfile.TemporaryDirectory() as directory:
                scenario = self.safety_scenario(directory)
                scenario.cli.side_effect = [result(1), result(code)]
                scenario.actions.side_effect = [scenario.actions.return_value] * 3 + [actions]
                with self.assertRaisesRegex(AssertionError, "force"):
                    runner.empty_or_moved_vdir_deletes_nothing(scenario)

    def test_vdir_safety_detects_href_etag_content_and_schedule_changes(self):
        for remote in ({"/other.ics": ('"etag"', b"calendar")},
                       {"/one.ics": ('"changed"', b"calendar")},
                       {"/one.ics": ('"etag"', b"changed")}):
            with self.subTest(remote=remote), tempfile.TemporaryDirectory() as directory:
                scenario = self.safety_scenario(directory)
                original = scenario.resources.return_value
                scenario.resources.side_effect = [original, original, remote]
                with self.assertRaisesRegex(AssertionError, "server resource"):
                    runner.empty_or_moved_vdir_deletes_nothing(scenario)
        for probe in (0, 1, 2):
            with self.subTest(probe=probe), tempfile.TemporaryDirectory() as directory:
                scenario = self.safety_scenario(directory)
                scheduled = scenario.actions.return_value
                scenario.actions.side_effect = [scheduled] * probe + [
                    [{"id": "one", "scheduledDateTime": None}],
                ]
                with self.assertRaisesRegex(AssertionError, "schedule"):
                    runner.empty_or_moved_vdir_deletes_nothing(scenario)

    def test_missing_or_changed_schedule_is_fail_with_probe_state_and_action(self):
        for probe, state in enumerate(("moved", "empty", "direct-empty")):
            for action in ({"id": "one"}, {"id": "one", "scheduledDateTime": None},
                           {"id": "one", "scheduledDateTime": runner.MOVED}):
                with self.subTest(state=state, action=action), \
                     tempfile.TemporaryDirectory() as directory:
                    scenario = self.safety_scenario(directory)
                    scenario.actions.side_effect = [scenario.actions.return_value] * probe + [[action]]
                    with self.assertRaises(AssertionError) as caught:
                        runner.empty_or_moved_vdir_deletes_nothing(scenario)
                    message = str(caught.exception)
                    self.assertIn(state + " vdir", message)
                    self.assertIn("=empty-vdir-unschedules", message)
                    self.assertIn(repr(action), message)
                    code, output = self.run_status(caught.exception)
                    self.assertEqual(code, 1)
                    self.assertIn("FAIL: habit_check", output)
                    self.assertNotIn("ERROR:", output)
                    self.assertNotIn("XFAIL:", output)

    def run_status(self, exception=None, *, default_artifacts=False):
        def check(_):
            if exception:
                raise exception
        with tempfile.TemporaryDirectory() as directory:
            fake = Mock()
            fake.root = Path(directory)
            output = io.StringIO()
            argv = ["run.py"] if default_artifacts else ["run.py", "--artifacts", directory]
            with patch.object(sys, "argv", argv), \
                 patch.object(runner, "CHECKS", [("habit_check", check, True)]), \
                 patch.object(runner, "Scenario", return_value=fake), \
                 patch.object(runner.shutil, "which", return_value=sys.executable), \
                 patch.dict(sys.modules, {"icalendar": SimpleNamespace(Calendar=object)}), \
                 contextlib.redirect_stdout(output):
                code = runner.main()
                parent = runner.Scenario.call_args.args[2]
            fake.close.assert_called_once()
            if default_artifacts:
                try:
                    self.assertEqual(parent.stat().st_uid, os.getuid())
                    self.assertEqual(parent.stat().st_mode & 0o777, 0o700)
                    self.assertTrue(parent.name.startswith("clearhead-calendar-e2e-"))
                finally:
                    parent.rmdir()
            return code, output.getvalue()

    def test_conflict_scenario_names_the_action_by_urn_reference(self):
        # A bare UUID is an alias to the CLI (Decision 65); `read actions`
        # gives one, so the scenario must address it as urn:uuid:<id>.
        action_id = "01951111-0000-7000-8000-000000000071"
        local_block = "2037-01-07T13:00:00Z/2037-01-07T14:00:00Z"
        s = Mock()
        s.add_action.return_value = action_id
        s.cycle.return_value = ("clearhead", result(2))
        s.actions.return_value = [{"id": action_id, "scheduledDateTime": local_block}]
        s.cli.return_value = result(2)  # the dry-run sync still reports the conflict
        runner.same_field_conflict_exits_2(s)
        s.cli.assert_any_call("update", "action", "urn:uuid:" + action_id,
                              "--scheduled-at", local_block)

    def test_default_artifacts_parent_is_fresh_and_private(self):
        self.run_status(default_artifacts=True)

    def test_expected_failure_executes_and_unexpected_pass_is_red(self):
        code, output = self.run_status(AssertionError("Decision 64: Habit adoption not landed"))
        self.assertEqual(code, 0)
        self.assertIn("XFAIL: habit_check", output)
        code, output = self.run_status()
        self.assertEqual(code, 1)
        self.assertIn("XPASS: habit_check", output)

    def test_unrelated_assertion_cannot_become_expected_failure(self):
        code, output = self.run_status(AssertionError("Habit rule changed"))
        self.assertEqual(code, 1)
        self.assertIn("FAIL: habit_check", output)
        self.assertNotIn("XFAIL: habit_check", output)

    def test_infrastructure_error_cannot_become_expected_failure(self):
        code, output = self.run_status(runner.InfrastructureError("server failed"))
        self.assertEqual(code, 1)
        self.assertIn("ERROR: habit_check", output)
        self.assertNotIn("XFAIL: habit_check", output)


if __name__ == "__main__":
    unittest.main()
