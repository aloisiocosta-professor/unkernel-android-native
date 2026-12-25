import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from scripts.harness import run
from scripts.harness.suite import complete_success


class CliTests(unittest.TestCase):
    def test_invalid_plan_preserves_failure_report(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            output = root / 'reports'
            with patch.object(run, 'ROOT', root), contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(run.main(['--output', str(output)]), 1)
            report = json.loads((output / 'report.json').read_text())
            self.assertEqual(report['result'], 'failed')
            self.assertEqual(report['physical_validation'], 'not_executed')
            self.assertFalse(report['release_authorized'])
            self.assertTrue((output / 'report.md').is_file())

    def test_previous_evidence_cannot_be_overwritten(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            artifact = output / 'existing.json'
            artifact.write_text('preserve')
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                run.main(['--output', str(output)])
            self.assertEqual(artifact.read_text(), 'preserve')

    def test_invalid_commit_is_rejected_before_execution(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            run.main(['--output', 'unused', '--commit', 'not-a-commit'])

    def test_report_records_asserted_commit_without_claiming_validation(self):
        with tempfile.TemporaryDirectory() as directory:
            with patch.object(run, 'run_checks', return_value={'result': 'passed', 'checks': [],
                                                               'release_authorized': False}), \
                    contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(run.main(['--output', directory, '--commit', 'a' * 40]), 0)
            report = json.loads((Path(directory) / 'report.json').read_text())
            self.assertEqual(report['source_identity'], 'asserted')
            self.assertFalse(report['plan']['live_issue_states_verified'])
            self.assertFalse(report['release_authorized'])

    def test_empty_or_skipped_or_expected_failure_suite_is_not_complete(self):
        result = unittest.TestResult()
        self.assertFalse(complete_success(result))
        result.testsRun = 1
        self.assertTrue(complete_success(result))
        result.skipped.append(('synthetic fixture', 'fixture reason'))
        self.assertFalse(complete_success(result))
        result.skipped.clear()
        result.expectedFailures.append(('synthetic fixture', 'fixture failure'))
        self.assertFalse(complete_success(result))
