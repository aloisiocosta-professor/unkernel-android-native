"""Fail-closed local evidence consistency; NOT a release authorization gate."""
import hashlib
import re
from pathlib import Path


class EvidenceError(ValueError):
    pass


def validate_evidence(record, requirements, apk, expected_commit, expected_version):
    """Check all declared required tests against exact candidate bytes.

    The trusted caller must select requirements from reviewed versioned source.
    Self-reported results, device identity and approvals are not authenticated
    here. No return value from this function authorizes a release.
    """
    def require(condition, message):
        if not condition:
            raise EvidenceError(message)

    try:
        require(re.fullmatch(r'[0-9a-f]{40}', expected_commit) is not None, 'Invalid commit')
        require(re.fullmatch(r'(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)', expected_version) is not None, 'Invalid version')
        require(type(record['schema_version']) is int and record['schema_version'] == 1, 'Unknown schema')
        require(record['kind'] == 'candidate-evidence', 'Wrong evidence kind')
        require(record['commit'] == expected_commit and record['version'] == expected_version, 'Candidate mismatch')
        with Path(apk).open('rb') as stream:
            actual_hash = hashlib.file_digest(stream, 'sha256').hexdigest()
        require(record['apk_sha256'] == actual_hash, 'APK bytes mismatch')
        ids = [r['id'] for r in requirements]
        require(bool(ids) and len(set(ids)) == len(ids), 'Empty or duplicate requirements')
        require(all(type(r['issue']) is int and r['issue'] > 0 for r in requirements), 'Invalid requirement issue')
        require(all(r['level'] in ('unit', 'integration', 'e2e', 'physical') for r in requirements), 'Unknown test level')
        tests = record['tests']
        require(len(tests) == len(ids) and {t['id'] for t in tests} == set(ids), 'Missing, duplicate or unknown test')
        by_id = {t['id']: t for t in tests}
        for requirement in requirements:
            result = by_id[requirement['id']]
            require(result['issue'] == requirement['issue'] and result['level'] == requirement['level'], 'Requirement mismatch')
            require(result['result'] == 'passed', 'Required test did not pass')
            require(result['commit'] == expected_commit and result['apk_sha256'] == actual_hash, 'Test candidate mismatch')
            require(bool(result['expected'].strip()) and bool(result['observed'].strip()), 'Missing observation')
            require(re.fullmatch(r'https://github\.com/[^\s]+', result['evidence_url']) is not None, 'Missing evidence reference')
            if requirement['level'] == 'physical':
                require(result['execution'] == 'physical', 'Mock/emulator is not physical')
                device = result['device']
                require(all(isinstance(device[k], str) and device[k].strip()
                            for k in ('model', 'android_build', 'abi', 'gpu')), 'Missing device profile')
        return {'schema_version': 1, 'consistency': 'passed', 'apk_sha256': actual_hash,
                'required_tests': len(ids), 'release_authorized': False,
                'unverified': ['result authenticity', 'device identity', 'APK signature',
                               'human approval', 'branch protection', 'live issue state']}
    except (KeyError, TypeError, AttributeError, OSError, ValueError) as exc:
        if isinstance(exc, EvidenceError):
            raise
        raise EvidenceError('Malformed or unavailable evidence') from exc
