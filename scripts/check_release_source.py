"""Reject a release unless protected main enforces every required check."""
import json
import os
import sys

REQUIRED = {'CI Gate', 'Dependency audit', 'CodeQL analysis', 'Dependency review'}


def validate(branch, expected_sha):
    if branch.get('name') != 'main' or branch.get('protected') is not True:
        raise ValueError('Release source must be protected main')
    if not expected_sha or branch.get('commit', {}).get('sha') != expected_sha:
        raise ValueError('Main changed or release commit is missing')
    status = branch.get('protection', {}).get('required_status_checks', {})
    if status.get('enforcement_level') != 'everyone':
        raise ValueError('Required checks must apply to administrators too')
    names = set(status.get('contexts', []))
    names.update(check.get('context') for check in status.get('checks', []))
    missing = REQUIRED - names
    if missing:
        raise ValueError('Main has missing required checks: ' + ', '.join(sorted(missing)))


if __name__ == '__main__':
    try:
        validate(json.load(sys.stdin), os.environ.get('GITHUB_SHA'))
    except (ValueError, KeyError, TypeError) as error:
        sys.exit(str(error))
    print('Release source verified: main and required checks')

