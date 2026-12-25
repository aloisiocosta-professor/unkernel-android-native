from pathlib import Path
import sys
import unittest

from scripts.harness.loop import Check, execute, run_checks


class LoopTests(unittest.TestCase):
    def setUp(self):
        self.check = Check('fixture', (sys.executable, '-c', 'pass'), 1)

    def fake(self, statuses):
        values = iter(statuses)
        return lambda *_: {'result': next(values)}

    def test_failure_then_pass_remains_flaky_and_failed(self):
        result = run_checks([self.check], '.', 3, self.fake(['failed', 'passed']))
        self.assertEqual(result['result'], 'failed')
        self.assertEqual(result['checks'][0]['result'], 'flaky')
        self.assertEqual(len(result['checks'][0]['attempts']), 2)

    def test_success_is_not_repeated(self):
        result = run_checks([self.check], '.', 3, self.fake(['passed']))
        self.assertEqual(result['result'], 'passed')
        self.assertEqual(len(result['checks'][0]['attempts']), 1)
        self.assertFalse(result['release_authorized'])

    def test_failed_loop_is_bounded(self):
        result = run_checks([self.check], '.', 2, self.fake(['failed', 'failed']))
        self.assertEqual(len(result['checks'][0]['attempts']), 2)
        self.assertEqual(result['result'], 'failed')

    def test_missing_command_is_blocked_and_not_retried(self):
        result = run_checks([self.check], '.', 3, self.fake(['blocked']))
        self.assertEqual(result['result'], 'failed')
        self.assertEqual(len(result['checks'][0]['attempts']), 1)
        blocked = execute(Check('missing', ('/nonexistent/fixture-command',), 1), Path.cwd())
        self.assertEqual(blocked['result'], 'blocked')

    def test_timeout_then_pass_cannot_be_approved(self):
        result = run_checks([self.check], '.', 2, self.fake(['timed_out', 'passed']))
        self.assertEqual(result['checks'][0]['result'], 'flaky')
        self.assertEqual(result['result'], 'failed')

    def test_unknown_status_and_invalid_budget_fail(self):
        with self.assertRaises(ValueError):
            run_checks([self.check], '.', 1, self.fake(['skipped']))
        for attempts in (0, 4, True):
            with self.subTest(attempts=attempts), self.assertRaises(ValueError):
                run_checks([self.check], '.', attempts)
        with self.assertRaises(ValueError):
            run_checks([], '.')

    def test_actual_child_exit_is_recorded_without_output(self):
        child = Check('output', (sys.executable, '-c', 'print("SYNTHETIC_SENSITIVE_OUTPUT"); raise SystemExit(7)'), 2)
        result = execute(child, Path.cwd())
        self.assertEqual(result['exit_code'], 7)
        self.assertEqual(result['result'], 'failed')
        self.assertNotIn('SYNTHETIC_SENSITIVE_OUTPUT', str(result))

    def test_actual_child_timeout_is_reported(self):
        child = Check('timeout', (sys.executable, '-c', 'import time; time.sleep(10)'), 1)
        result = execute(child, Path.cwd())
        self.assertEqual(result['result'], 'timed_out')
