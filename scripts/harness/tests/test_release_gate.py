"""Synthetic gate fixtures: never a device, APK validation or release approval."""
import copy
import contextlib
from datetime import datetime, timezone
import hashlib
import io
import json
from pathlib import Path
import stat
import subprocess
import tempfile
import unittest
from unittest.mock import patch
import urllib.error
import urllib.request
import zipfile

from scripts.release.core import (GateError, approval_phrase, load_spec, select_artifact,
                                 verify_approval, verify_issues, verify_main, verify_run,
                                 verify_test_times)
from scripts.release.artifacts import (apk_metadata, digest, extract, verify_attestation,
                                      verify_candidate)
from scripts.release.client import GitHub, trusted_blob
from scripts.release.cli import specifications, strict_json, context
from scripts.release import cli
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[3]
COMMIT = 'a' * 40
HASH = 'b' * 64
REPO = 'aloisiocosta-professor/unkernel-android-native'


class ReleaseGateTests(unittest.TestCase):
    def setUp(self):
        self.policy, self.spec = specifications('0.1.2')
        self.policy['certificate_sha256'] = HASH
        self.index = json.loads((ROOT / 'docs/planning/issue-index.json').read_text())
        names = self.policy['required_checks']
        self.branch = {'name': 'main', 'protected': True, 'commit': {'sha': COMMIT},
                       'protection': {'required_status_checks': {'enforcement_level': 'everyone', 'contexts': names}}}
        self.checks = [{'id': i + 1, 'name': name, 'head_sha': COMMIT, 'status': 'completed',
                        'conclusion': 'success', 'app': {'slug': 'github-actions'}} for i, name in enumerate(names)]
        self.root = {'number': self.spec['release_issue'], 'state': 'open', 'title': '[Release v0.1.2] fixture',
                     'body': '## Critérios para autorizar publicação\n' + '\n'.join('- [ ] ' + c for c in self.spec['release_criteria'])}
        self.children = [{'number': n, 'state': 'closed', 'state_reason': 'completed',
                          'body': '\n'.join('- [x] ' + r['criterion'] for r in self.spec['requirements'] if r['issue'] == n)}
                         for n in self.spec['mandatory_tasks']]
        self.run = {'id': 100, 'run_attempt': 1, 'repository': {'full_name': REPO},
                    'head_repository': {'full_name': REPO}, 'head_branch': 'main', 'head_sha': COMMIT,
                    'path': '.github/workflows/release.yml', 'event': 'workflow_dispatch',
                    'status': 'completed', 'conclusion': 'success', 'actor': {'login': self.policy['approvers'][0], 'type': 'User'}}
        self.artifact = {'id': 200, 'name': 'signed-apk-candidate-100-1', 'expired': False,
                         'digest': 'sha256:' + HASH, 'size_in_bytes': 10,
                         'workflow_run': {'id': 100, 'head_sha': COMMIT, 'head_branch': 'main'}}
        self.phrase = approval_phrase('0.1.2', COMMIT, HASH, HASH, 300, 1)
        self.reviews = [{'state': 'approved', 'comment': self.phrase,
                         'environments': [{'name': 'android-release'}],
                         'user': {'type': 'User', 'login': self.policy['approvers'][0]}}]

    def test_versioned_spec_covers_original_and_new_tasks(self):
        self.assertEqual(load_spec(self.spec, self.index, '0.1.2'), self.spec)
        self.assertEqual({r['issue'] for r in self.spec['requirements']}, set(self.spec['mandatory_tasks']))

    def test_omitted_or_changed_scope_is_rejected(self):
        for field, value in [('mandatory_tasks', self.spec['mandatory_tasks'][:-1]),
                             ('release_issue', 999), ('version', '0.1.3'),
                             ('previous_release_issues', [999]), ('version_code', True)]:
            spec = dict(self.spec, **{field: value})
            with self.subTest(field=field), self.assertRaises(GateError):
                load_spec(spec, self.index, '0.1.2')

    def test_removed_or_changed_planned_criterion_is_rejected(self):
        self.spec['requirements'][-1]['criterion'] = 'weaker criterion'
        with self.assertRaises(GateError):
            load_spec(self.spec, self.index, '0.1.2')

    def test_duplicate_or_empty_requirements_are_rejected(self):
        for requirements in ([], self.spec['requirements'] * 2):
            with self.subTest(requirements=len(requirements)), self.assertRaises(GateError):
                load_spec(dict(self.spec, requirements=requirements), self.index, '0.1.2')

    def test_wrong_schema_or_stable_experimental_is_rejected(self):
        for field, value in [('schema_version', True), ('channel', 'stable')]:
            with self.subTest(field=field), self.assertRaises(GateError):
                load_spec(dict(self.spec, **{field: value}), self.index, '0.1.2')

    def test_valid_protected_source_and_successful_checks(self):
        verify_main(self.branch, self.checks, COMMIT, self.policy)

    def test_weak_protection_or_moved_main_is_rejected(self):
        for branch in (dict(self.branch, protected=False), dict(self.branch, commit={'sha': 'c' * 40})):
            with self.subTest(branch=branch), self.assertRaises(GateError):
                verify_main(branch, self.checks, COMMIT, self.policy)
        self.branch['protection']['required_status_checks']['contexts'] = []
        with self.assertRaises(GateError):
            verify_main(self.branch, self.checks, COMMIT, self.policy)

    def test_checks_missing_skipped_stale_or_untrusted_are_rejected(self):
        for field, value in [('status', 'in_progress'), ('conclusion', 'skipped'),
                             ('conclusion', 'failure'), ('head_sha', 'c' * 40),
                             ('app', {'slug': 'untrusted'})]:
            checks = copy.deepcopy(self.checks)
            checks[0][field] = value
            with self.subTest(field=field, value=value), self.assertRaises(GateError):
                verify_main(self.branch, checks, COMMIT, self.policy)
        with self.assertRaises(GateError):
            verify_main(self.branch, self.checks[:-1], COMMIT, self.policy)

    def test_new_failed_rerun_cannot_use_older_green_check(self):
        newer = dict(self.checks[0], id=1000, conclusion='failure')
        with self.assertRaises(GateError):
            verify_main(self.branch, self.checks + [newer], COMMIT, self.policy)

    def test_complete_issues_are_required_with_native_relationships(self):
        verify_issues(self.spec, self.root, self.children, self.children)

    def test_open_or_not_planned_or_duplicate_child_is_rejected(self):
        for field, value in [('state', 'open'), ('state_reason', 'not_planned'), ('state_reason', 'duplicate')]:
            children = copy.deepcopy(self.children)
            children[0][field] = value
            with self.subTest(value=value), self.assertRaises(GateError):
                verify_issues(self.spec, self.root, children, children)

    def test_missing_relationship_or_wrong_release_issue_is_rejected(self):
        with self.assertRaises(GateError):
            verify_issues(self.spec, self.root, self.children, self.children[:-1])
        with self.assertRaises(GateError):
            verify_issues(self.spec, dict(self.root, number=999), self.children, self.children)

    def test_closed_version_before_publish_or_unchecked_child_is_rejected(self):
        with self.assertRaises(GateError):
            verify_issues(self.spec, dict(self.root, state='closed'), self.children, self.children)
        self.children[0]['body'] += '\n- [ ] incomplete criterion'
        with self.assertRaises(GateError):
            verify_issues(self.spec, self.root, self.children, self.children)

    def test_changed_live_criteria_require_manifest_review(self):
        self.children[0]['body'] += '\n- [x] new unchecked-by-policy requirement'
        with self.assertRaises(GateError):
            verify_issues(self.spec, self.root, self.children, self.children)

    def test_untracked_version_checklist_cannot_be_completed_automatically(self):
        self.root['body'] += '\n## Extra scope\n- [ ] untracked mandatory work'
        with self.assertRaises(GateError):
            verify_issues(self.spec, self.root, self.children, self.children)

    def test_admin_check_exemption_is_rejected(self):
        self.branch['protection']['required_status_checks']['enforcement_level'] = 'non_admins'
        with self.assertRaises(GateError):
            verify_main(self.branch, self.checks, COMMIT, self.policy)

    def test_valid_build_run_provenance(self):
        verify_run(self.run, REPO, COMMIT, '.github/workflows/release.yml')

    def test_fork_wrong_workflow_branch_event_or_status_is_rejected(self):
        for field, value in [('head_repository', {'full_name': 'fork/example'}), ('head_branch', 'feature'),
                             ('head_sha', 'c' * 40), ('event', 'pull_request'),
                             ('path', '.github/workflows/untrusted.yml'), ('conclusion', 'failure')]:
            with self.subTest(field=field), self.assertRaises(GateError):
                verify_run(dict(self.run, **{field: value}), REPO, COMMIT, '.github/workflows/release.yml')

    def test_unapproved_evidence_collector_is_rejected(self):
        self.run['actor']['login'] = 'outsider'
        with self.assertRaises(GateError):
            verify_run(self.run, REPO, COMMIT, '.github/workflows/release.yml', self.policy['approvers'])

    def test_artifact_from_exact_run_attempt_is_selected(self):
        self.assertEqual(select_artifact([self.artifact], self.run, 'signed-apk-candidate', COMMIT)['id'], 200)

    def test_missing_duplicate_expired_or_stale_artifact_is_rejected(self):
        for artifacts in ([], [self.artifact] * 2, [dict(self.artifact, expired=True)],
                          [dict(self.artifact, name='signed-apk-candidate-100-2')],
                          [dict(self.artifact, digest=None)]):
            with self.subTest(artifacts=artifacts), self.assertRaises(GateError):
                select_artifact(artifacts, self.run, 'signed-apk-candidate', COMMIT)

    def test_artifact_run_or_commit_mismatch_is_rejected(self):
        for field, value in [('id', 101), ('head_sha', 'c' * 40), ('head_branch', 'feature')]:
            artifact = copy.deepcopy(self.artifact)
            artifact['workflow_run'][field] = value
            with self.subTest(field=field), self.assertRaises(GateError):
                select_artifact([artifact], self.run, 'signed-apk-candidate', COMMIT)

    def test_exact_environment_review_is_required(self):
        self.assertEqual(verify_approval(self.reviews, self.phrase, self.policy), self.policy['approvers'][0])

    def test_approval_missing_wrong_bytes_actor_or_environment_is_rejected(self):
        with self.assertRaises(GateError):
            verify_approval([], self.phrase, self.policy)
        for key, value in [('comment', self.phrase.replace(HASH, 'c' * 64, 1)),
                           ('environments', [{'name': 'other'}]),
                           ('user', {'type': 'Bot', 'login': self.policy['approvers'][0]}),
                           ('user', {'type': 'User', 'login': 'outsider'})]:
            with self.subTest(key=key), self.assertRaises(GateError):
                verify_approval([dict(self.reviews[0], **{key: value})], self.phrase, self.policy)

    def test_prior_run_attempt_or_rejection_cannot_be_reused(self):
        for phrase in (self.phrase.replace('attempt=1', 'attempt=2'), self.phrase.replace('run=300', 'run=301')):
            with self.subTest(phrase=phrase), self.assertRaises(GateError):
                verify_approval(self.reviews, phrase, self.policy)
        with self.assertRaises(GateError):
            verify_approval(self.reviews + [dict(self.reviews[0], state='rejected')], self.phrase, self.policy)

    def test_test_times_must_follow_candidate_and_not_future(self):
        now = datetime(2026, 12, 25, 12, tzinfo=timezone.utc)
        record = {'tests': [{'tested_at': '2026-12-25T11:00:00Z', 'evidence_url': f'https://github.com/{REPO}/issues/38'}]}
        verify_test_times(record, '2026-12-25T10:00:00Z', REPO, now)
        for value in ('2026-12-25T09:00:00Z', '2026-12-26T11:00:00Z', 'not-a-date', '2026-12-25T11:00:00'):
            record['tests'][0]['tested_at'] = value
            with self.subTest(value=value), self.assertRaises(GateError):
                verify_test_times(record, '2026-12-25T10:00:00Z', REPO, now)

    def test_duplicate_json_and_nonfinite_values_are_rejected(self):
        for text in ('{"result": "failed", "result": "passed"}', '{"value": NaN}'):
            with self.subTest(text=text), self.assertRaises(GateError):
                strict_json(text)

    def test_unconfigured_certificate_cannot_start_production_gate(self):
        policy = dict(self.policy, certificate_sha256=None)
        env = {'GITHUB_REF': 'refs/heads/main', 'GITHUB_EVENT_NAME': 'workflow_dispatch',
               'GITHUB_SHA': COMMIT, 'GITHUB_REPOSITORY': REPO}
        with patch.dict('os.environ', env, clear=True), self.assertRaises(GateError):
            context(policy)


class ArchiveAndTransportTests(unittest.TestCase):
    def test_path_traversal_extra_files_duplicates_and_symlinks_are_rejected(self):
        for kind in ('traversal', 'extra', 'duplicate', 'symlink'):
            with self.subTest(kind=kind), tempfile.TemporaryDirectory() as temp:
                archive = Path(temp) / 'input.zip'
                with zipfile.ZipFile(archive, 'w') as bundle:
                    if kind == 'traversal':
                        bundle.writestr('../evidence.json', '{}')
                    elif kind == 'symlink':
                        info = zipfile.ZipInfo('evidence.json')
                        info.external_attr = (stat.S_IFLNK | 0o777) << 16
                        bundle.writestr(info, '/private/fixture')
                    else:
                        bundle.writestr('evidence.json', '{}')
                        if kind == 'extra':
                            bundle.writestr('run-me.sh', 'do not execute')
                        if kind == 'duplicate':
                            import warnings
                            with warnings.catch_warnings():
                                warnings.simplefilter('ignore', UserWarning)
                                bundle.writestr('evidence.json', '{}')
                with self.assertRaises(GateError):
                    extract(archive, Path(temp) / 'output', {'evidence.json'})
                self.assertFalse((Path(temp) / 'output').exists())

    def test_regular_archive_is_extracted_without_overwrite(self):
        with tempfile.TemporaryDirectory() as temp:
            archive = Path(temp) / 'input.zip'
            with zipfile.ZipFile(archive, 'w') as bundle:
                bundle.writestr('evidence.json', '{}')
            output = Path(temp) / 'output'
            extract(archive, output, {'evidence.json'})
            self.assertEqual((output / 'evidence.json').read_text(), '{}')
            with self.assertRaises(GateError):
                extract(archive, output, {'evidence.json'})

    def test_blob_redirect_must_be_https_on_expected_storage(self):
        trusted_blob('https://fixture.blob.core.windows.net/artifact?temporary=fixture')
        for url in ('http://fixture.blob.core.windows.net/a', 'https://evil.example/a',
                    'https://user:password@fixture.blob.core.windows.net/a',
                    'https://fixture.blob.core.windows.net.evil.example/a'):
            with self.subTest(url=url), self.assertRaises(GateError):
                trusted_blob(url)

    def test_artifact_token_never_follows_redirect(self):
        content = b'synthetic artifact bytes'
        artifact = {'id': 200, 'size_in_bytes': len(content), 'digest': 'sha256:' + hashlib.sha256(content).hexdigest()}
        client = GitHub(REPO, 'synthetic-token')
        redirect = urllib.error.HTTPError('https://api.github.com/fixture', 302, 'redirect',
                                         {'Location': 'https://fixture.blob.core.windows.net/artifact'}, None)
        with tempfile.TemporaryDirectory() as temp, \
                patch.object(client.opener, 'open', side_effect=redirect), \
                patch('scripts.release.client.urllib.request.build_opener') as make:
            make.return_value.open.return_value = io.BytesIO(content)
            target = Path(temp) / 'artifact.zip'
            client.download(artifact, target)
            request = make.return_value.open.call_args.args[0]
            self.assertFalse(request.has_header('Authorization'))
            self.assertEqual(target.read_bytes(), content)

    def test_digest_mismatch_deletes_partial_download(self):
        client = GitHub(REPO, 'synthetic-token')
        artifact = {'id': 200, 'size_in_bytes': 3, 'digest': 'sha256:' + '0' * 64}
        with tempfile.TemporaryDirectory() as temp, patch.object(client.opener, 'open', return_value=io.BytesIO(b'abc')):
            target = Path(temp) / 'artifact.zip'
            with self.assertRaises(GateError):
                client.download(artifact, target)
            self.assertFalse(target.exists())

    def test_api_failures_do_not_log_response_secrets(self):
        client = GitHub(REPO, 'synthetic-secret-token')
        failure = urllib.error.HTTPError('https://api.github.com/fixture?secret=fixture', 403,
                                        'SYNTHETIC_SECRET', {}, None)
        with patch.object(client.opener, 'open', side_effect=failure), self.assertRaises(GateError) as error:
            client.get('/branches/main')
        self.assertNotIn('SECRET', str(error.exception))
        self.assertIn('403', str(error.exception))

    def test_pagination_refuses_partial_state(self):
        client = GitHub(REPO, 'synthetic-token')
        with patch.object(client, 'get', return_value=[{}] * 100) as get, self.assertRaises(GateError):
            client.pages('/issues')
        self.assertEqual(get.call_count, 20)

    def test_apk_metadata_uses_verifiers_and_rejects_multiple_signers(self):
        outputs = [f'Signer #1 certificate SHA-256 digest: {HASH}', '',
                   "package: name='dev.unkernel.nativeapp' versionCode='3' versionName='0.1.2'\nnative-code: 'arm64-v8a'\n"]
        with patch('scripts.release.artifacts.subprocess.run', side_effect=[subprocess.CompletedProcess([], 0, stdout=x) for x in outputs]) as run:
            metadata = apk_metadata('synthetic.apk', '/fixture/tools')
        self.assertEqual(metadata['certificate_sha256'], HASH)
        self.assertEqual(run.call_count, 3)
        with patch('scripts.release.artifacts.subprocess.run', return_value=subprocess.CompletedProcess([], 0, stdout=outputs[0] * 2)), self.assertRaises(GateError):
            apk_metadata('synthetic.apk', '/fixture/tools')

    def test_attestation_failure_does_not_fall_back(self):
        with patch('scripts.release.artifacts.subprocess.run', side_effect=subprocess.CalledProcessError(1, 'gh')), self.assertRaises(GateError):
            verify_attestation('synthetic.apk', REPO, COMMIT)


class PreflightIntegrationTests(unittest.TestCase):
    """Entire orchestration with a synthetic GitHub and synthetic APK verifier."""
    setUp = ReleaseGateTests.setUp
    def test_exact_candidate_flow_and_review_generate_same_bytes(self):
        with tempfile.TemporaryDirectory() as temp:
            workspace = Path(temp)
            source = workspace / 'fixture'
            source.mkdir()
            apk = b'synthetic fixture, not an APK or a physical test'
            (source / 'candidate.apk').write_bytes(apk)
            metadata = {'package': self.policy['application_id'], 'version_code': 3,
                        'version': '0.1.2', 'certificate_sha256': HASH, 'abi': 'arm64-v8a'}
            candidate = dict(metadata, schema_version=1, kind='signed-apk-candidate',
                             repository=REPO, commit=COMMIT, build_run=100, build_attempt=1,
                             apk_file='candidate.apk', apk_sha256=digest(source / 'candidate.apk'))
            (source / 'candidate.json').write_text(json.dumps(candidate))
            (source / 'build.json').write_text(json.dumps({'version': '0.1.2', 'commit': COMMIT, 'ref': 'refs/heads/main'}))
            (source / 'SHA256SUMS').write_text(''.join(digest(source / n) + '  ' + n + '\n'
                                                     for n in sorted(('candidate.apk', 'candidate.json', 'build.json'))))
            candidate_zip = workspace / 'candidate.zip'
            with zipfile.ZipFile(candidate_zip, 'w') as bundle:
                for path in source.iterdir():
                    bundle.write(path, path.name)
            self.artifact.update(digest='sha256:' + digest(candidate_zip), size_in_bytes=candidate_zip.stat().st_size,
                                 created_at='2020-01-01T00:00:00Z')
            records = []
            for requirement in self.spec['requirements']:
                records.append({'id': requirement['id'], 'issue': requirement['issue'], 'level': requirement['level'],
                                'result': 'passed', 'commit': COMMIT, 'apk_sha256': candidate['apk_sha256'],
                                'expected': 'synthetic fixture', 'observed': 'synthetic fixture',
                                'tested_at': '2020-01-02T00:00:00Z', 'execution': 'physical',
                                'evidence_url': f'https://github.com/{REPO}/issues/38',
                                'device': {'model': 'fixture', 'android_build': 'fixture', 'abi': 'fixture', 'gpu': 'fixture'}})
            record = {'schema_version': 1, 'kind': 'candidate-evidence', 'version': '0.1.2', 'commit': COMMIT,
                      'apk_sha256': candidate['apk_sha256'], 'candidate_artifact_id': 200,
                      'candidate_artifact_digest': self.artifact['digest'], 'tests': records}
            evidence_bytes = json.dumps(record).encode()
            evidence_zip = workspace / 'evidence.zip'
            with zipfile.ZipFile(evidence_zip, 'w') as bundle:
                bundle.writestr('evidence.json', evidence_bytes)
            evidence_artifact = {'id': 201, 'name': 'validation-record-101-1', 'expired': False,
                                 'digest': 'sha256:' + digest(evidence_zip), 'size_in_bytes': evidence_zip.stat().st_size,
                                 'workflow_run': {'id': 101, 'head_sha': COMMIT, 'head_branch': 'main'}}
            evidence_run = dict(self.run, id=101, path='.github/workflows/validation-record.yml')
            phrase = approval_phrase('0.1.2', COMMIT, candidate['apk_sha256'], hashlib.sha256(evidence_bytes).hexdigest(), 300, 1)
            reviews = [dict(self.reviews[0], comment=phrase)]
            calls = []
            test = self

            class FakeGitHub:
                def get(self, path, missing=False):
                    calls.append(path)
                    if path.startswith(('/releases/tags/', '/git/ref/tags/')):
                        return None
                    if path == '/branches/main':
                        return test.branch
                    if path == '/actions/runs/100':
                        return test.run
                    if path == '/actions/runs/101':
                        return evidence_run
                    if path == '/issues/23':
                        return test.root
                    if path.startswith('/issues/'):
                        return next(c for c in test.children if c['number'] == int(path.rsplit('/', 1)[1]))
                    raise AssertionError(path)

                def pages(self, path, field=None):
                    calls.append(path)
                    if '/check-runs' in path:
                        return test.checks
                    if '/sub_issues' in path:
                        return test.children
                    if path == '/actions/runs/100/artifacts':
                        return [test.artifact]
                    if path == '/actions/runs/101/artifacts':
                        return [evidence_artifact]
                    if path == '/actions/runs/300/approvals':
                        return reviews
                    raise AssertionError(path)

                def download(self, artifact, destination):
                    Path(destination).write_bytes((candidate_zip if artifact['id'] == 200 else evidence_zip).read_bytes())

            output = workspace / 'verified'
            output.mkdir()
            args = SimpleNamespace(output=output, candidate_run=100, evidence_run=101, require_approval=True)
            with patch.dict('os.environ', {'GITHUB_RUN_ID': '300', 'GITHUB_RUN_ATTEMPT': '1', 'ANDROID_HOME': '/fixture'}, clear=True), \
                    patch.object(cli, 'verify_attestation'), patch.object(cli, 'apk_metadata', return_value=metadata), \
                    contextlib.redirect_stdout(io.StringIO()):
                cli.preflight(args, self.policy, self.spec, FakeGitHub(), REPO, COMMIT)
            package = output / 'package'
            report = json.loads((package / 'gate.json').read_text())
            self.assertTrue(report['release_authorized'])  # Synthetic approval only.
            self.assertEqual((package / 'unkernel-native-0.1.2-arm64-v8a.apk').read_bytes(), apk)
            self.assertEqual(calls.count('/branches/main'), 2)
            self.assertEqual(report['approval_phrase'], phrase)
            # Reusing approval after replacing the record is rejected by exact hash.
            with self.assertRaises(GateError):
                verify_approval(reviews, phrase.replace('evidence=', 'evidence=0'), self.policy)
