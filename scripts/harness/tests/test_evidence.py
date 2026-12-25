"""Synthetic evidence only: these fixtures are never physical validation."""
import copy
import hashlib
from pathlib import Path
import tempfile
import unittest

from scripts.harness.evidence import EvidenceError, validate_evidence

COMMIT = 'a' * 40


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.apk = Path(self.temp.name) / 'synthetic-not-an-apk.bin'
        self.apk.write_bytes(b'synthetic test fixture, not an Android artifact')
        self.digest = hashlib.sha256(self.apk.read_bytes()).hexdigest()
        self.requirements = [{'id': 'physical-lifecycle', 'issue': 38, 'level': 'physical'}]
        self.record = {'schema_version': 1, 'kind': 'candidate-evidence', 'commit': COMMIT,
                       'version': '0.1.2', 'apk_sha256': self.digest, 'tests': [
                           {'id': 'physical-lifecycle', 'issue': 38, 'level': 'physical',
                            'result': 'passed', 'commit': COMMIT, 'apk_sha256': self.digest,
                            'expected': 'synthetic expected', 'observed': 'synthetic observed',
                            'evidence_url': 'https://github.com/example/fixture/actions/runs/1',
                            'execution': 'physical', 'device': {'model': 'fixture',
                               'android_build': 'fixture', 'abi': 'fixture', 'gpu': 'fixture'}}]}

    def validate(self):
        return validate_evidence(self.record, self.requirements, self.apk, COMMIT, '0.1.2')

    def test_consistent_fixture_never_authorizes_release(self):
        result = self.validate()
        self.assertEqual(result['consistency'], 'passed')
        self.assertFalse(result['release_authorized'])
        self.assertIn('device identity', result['unverified'])

    def test_changed_candidate_bytes_are_rejected(self):
        self.apk.write_bytes(b'rebuilt artifact')
        with self.assertRaises(EvidenceError):
            self.validate()

    def test_missing_or_duplicate_or_extra_result_is_rejected(self):
        for tests in ([], self.record['tests'] * 2,
                      [dict(self.record['tests'][0], id='other')]):
            with self.subTest(tests=tests), self.assertRaises(EvidenceError):
                validate_evidence(dict(self.record, tests=tests), self.requirements, self.apk, COMMIT, '0.1.2')

    def test_nonpassed_required_test_is_rejected(self):
        for value in ('skipped', 'failed', 'flaky', 'not_executed', 'unknown', True):
            self.record['tests'][0]['result'] = value
            with self.subTest(value=value), self.assertRaises(EvidenceError):
                self.validate()

    def test_mock_or_emulator_cannot_count_as_physical(self):
        for value in ('mock', 'emulator', 'simulation'):
            self.record['tests'][0]['execution'] = value
            with self.subTest(value=value), self.assertRaises(EvidenceError):
                self.validate()

    def test_record_and_test_commit_must_match(self):
        self.record['commit'] = 'b' * 40
        with self.assertRaises(EvidenceError):
            self.validate()
        self.record['commit'] = COMMIT
        self.record['tests'][0]['commit'] = 'b' * 40
        with self.assertRaises(EvidenceError):
            self.validate()

    def test_missing_device_or_observation_or_reference_is_rejected(self):
        for key in ('device', 'observed', 'expected', 'evidence_url'):
            record = copy.deepcopy(self.record)
            del record['tests'][0][key]
            with self.subTest(key=key), self.assertRaises(EvidenceError):
                validate_evidence(record, self.requirements, self.apk, COMMIT, '0.1.2')

    def test_wrong_issue_or_level_or_hash_is_rejected(self):
        for key, value in [('issue', 37), ('level', 'unit'), ('apk_sha256', '0' * 64)]:
            record = copy.deepcopy(self.record)
            record['tests'][0][key] = value
            with self.subTest(key=key), self.assertRaises(EvidenceError):
                validate_evidence(record, self.requirements, self.apk, COMMIT, '0.1.2')

    def test_empty_or_duplicate_requirement_set_is_rejected(self):
        for requirements in ([], self.requirements * 2):
            with self.subTest(requirements=requirements), self.assertRaises(EvidenceError):
                validate_evidence(self.record, requirements, self.apk, COMMIT, '0.1.2')

    def test_unknown_schema_and_wrong_version_are_rejected(self):
        for key, value in [('schema_version', True), ('schema_version', 2),
                           ('kind', 'engineering-harness'), ('version', '0.1.3')]:
            record = dict(self.record, **{key: value})
            with self.subTest(key=key, value=value), self.assertRaises(EvidenceError):
                validate_evidence(record, self.requirements, self.apk, COMMIT, '0.1.2')

    def test_no_device_build_or_untrusted_reference_is_rejected(self):
        self.record['tests'][0]['device']['android_build'] = ' '
        with self.assertRaises(EvidenceError):
            self.validate()
        self.record['tests'][0]['device']['android_build'] = 'fixture'
        self.record['tests'][0]['evidence_url'] = 'file:///private/log'
        with self.assertRaises(EvidenceError):
            self.validate()

    def test_missing_apk_is_rejected(self):
        self.apk.unlink()
        with self.assertRaises(EvidenceError):
            self.validate()
