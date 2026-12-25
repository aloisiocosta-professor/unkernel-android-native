"""Candidate creation, evidence collection and read-only publication preflight."""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import sys

from scripts.harness.evidence import validate_evidence
from .artifacts import CANDIDATE_FILES, apk_metadata, digest, extract, json_file, verify_candidate, verify_attestation
from .client import GitHub
from .core import (GateError, approval_phrase, load_spec, positive, require, sha,
                   verify_approval, verify_issues, verify_main, verify_run,
                   verify_test_times)
from scripts.check_release_source import validate as validate_source
from .json_data import strict_json

ROOT = Path(__file__).resolve().parents[2]


def specifications(version):
    require(re.fullmatch(r'(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)', version), 'Invalid version')
    policy = strict_json((ROOT / 'release/policy.json').read_text())
    spec = strict_json((ROOT / f'release/versions/{version}.json').read_text())
    index = strict_json((ROOT / 'docs/planning/issue-index.json').read_text())
    return policy, load_spec(spec, index, version)


def context(policy):
    require(os.environ.get('GITHUB_REF') == 'refs/heads/main'
            and os.environ.get('GITHUB_EVENT_NAME') == 'workflow_dispatch', 'Only explicit dispatch on main is allowed')
    repository = os.environ.get('GITHUB_REPOSITORY')
    require(repository == policy['repository'], 'Unexpected repository')
    commit = sha(os.environ.get('GITHUB_SHA'), 40)
    # Unconfigured certificate fails closed; never create a replacement key here.
    sha(policy['certificate_sha256'])
    require(bool(policy['approvers']) and policy['environment'] == 'android-release', 'Approval policy absent')
    return GitHub(repository, os.environ.get('GH_TOKEN')), repository, commit


def tools_directory():
    home = os.environ.get('ANDROID_HOME')
    require(bool(home), 'Android verifier unavailable')
    return Path(home) / 'build-tools/35.0.0'


def not_published(client, version):
    require(client.get(f'/releases/tags/v{version}', missing=True) is None, 'Version already released')
    require(client.get(f'/git/ref/tags/v{version}', missing=True) is None, 'Version tag already exists')


def source_snapshot(client, commit, policy, spec, full):
    branch = client.get('/branches/main')
    validate_source(branch, commit)
    not_published(client, spec['version'])
    root = client.get(f"/issues/{positive(spec['release_issue'])}")
    require('pull_request' not in root and root['state'] == 'open'
            and f"[Release v{spec['version']}]" in root['title'], 'Release issue absent, closed or wrong version')
    if full:
        checks = client.pages(f'/commits/{commit}/check-runs?filter=all', 'check_runs')
        verify_main(branch, checks, commit, policy)
        children = [client.get(f'/issues/{positive(n)}') for n in spec['mandatory_tasks']]
        native = client.pages(f"/issues/{spec['release_issue']}/sub_issues")
        verify_issues(spec, root, children, native)
        for number in spec['previous_release_issues']:
            issue = client.get(f'/issues/{positive(number)}')
            require(issue['state'] == 'closed' and issue['state_reason'] == 'completed', 'Previous version not completed')


def obtain_candidate(client, repository, commit, spec, policy, run_id, workspace):
    run = client.get(f'/actions/runs/{positive(run_id)}')
    verify_run(run, repository, commit, '.github/workflows/release.yml')
    artifact = select_run_artifact(client, run, 'signed-apk-candidate', commit)
    archive = workspace / 'candidate.zip'
    client.download(artifact, archive)
    folder = workspace / 'candidate'
    extract(archive, folder, CANDIDATE_FILES)
    verify_attestation(folder / 'candidate.apk', repository, commit)
    metadata = apk_metadata(folder / 'candidate.apk', tools_directory())
    candidate = verify_candidate(folder, run, spec, policy, repository, commit, metadata)
    return candidate, artifact, folder


def select_run_artifact(client, run, prefix, commit):
    from .core import select_artifact
    return select_artifact(client.pages(f"/actions/runs/{run['id']}/artifacts", 'artifacts'), run, prefix, commit)


def validate_record(record, spec, candidate_folder, candidate_artifact, repository, commit):
    require(record['candidate_artifact_id'] == candidate_artifact['id']
            and record['candidate_artifact_digest'] == candidate_artifact['digest'], 'Evidence belongs to another artifact')
    result = validate_evidence(record, spec['requirements'], candidate_folder / 'candidate.apk', commit, spec['version'])
    verify_test_times(record, candidate_artifact['created_at'], repository)
    return result


def create_candidate(args, policy, spec, client, repository, commit):
    folder = args.output
    require(folder.is_dir() and (folder / 'candidate.apk').is_file(), 'Signed candidate missing')
    metadata = apk_metadata(folder / 'candidate.apk', tools_directory())
    require(metadata == {'package': policy['application_id'], 'version_code': spec['version_code'],
                         'version': spec['version'], 'certificate_sha256': policy['certificate_sha256'],
                         'abi': 'arm64-v8a'}, 'Signed APK does not match reviewed identity')
    candidate = dict(metadata, schema_version=1, kind='signed-apk-candidate',
                     repository=repository, commit=commit, build_run=positive(int(os.environ['GITHUB_RUN_ID'])),
                     build_attempt=positive(int(os.environ['GITHUB_RUN_ATTEMPT'])), apk_file='candidate.apk',
                     apk_sha256=digest(folder / 'candidate.apk'))
    (folder / 'candidate.json').write_text(json.dumps(candidate, indent=2) + '\n')
    build = {'version': spec['version'], 'commit': commit, 'ref': 'refs/heads/main',
             'stage': spec['stage'], 'architecture': 'arm64-v8a'}
    (folder / 'build.json').write_text(json.dumps(build, indent=2) + '\n')
    sums = [digest(folder / name) + '  ' + name for name in sorted(('candidate.apk', 'candidate.json', 'build.json'))]
    (folder / 'SHA256SUMS').write_text('\n'.join(sums) + '\n')
    print('Signed candidate created. Not published or physically validated.')


def collect(args, policy, spec, client, repository, commit):
    require(os.environ.get('GITHUB_ACTOR') in policy['approvers'], 'Collector requires an approved account')
    candidate, artifact, folder = obtain_candidate(client, repository, commit, spec, policy, args.candidate_run, args.output)
    raw = os.environ.get('VALIDATION_RECORD', '')
    require(0 < len(raw.encode()) <= 60000, 'Evidence record missing or too large')
    record = strict_json(raw)
    record['candidate_artifact_id'] = artifact['id']
    record['candidate_artifact_digest'] = artifact['digest']
    validate_record(record, spec, folder, artifact, repository, commit)
    # Keep the public artifact small and explicit: only the reviewed record.
    target = args.output / 'record'
    target.mkdir()
    (target / 'evidence.json').write_text(json.dumps(record, ensure_ascii=False, indent=2) + '\n')
    print('Evidence consistency checked; physical observations remain human claims. No release authorized.')


def preflight(args, policy, spec, client, repository, commit):
    source_snapshot(client, commit, policy, spec, full=True)
    candidate, artifact, folder = obtain_candidate(client, repository, commit, spec, policy, args.candidate_run, args.output)
    evidence_run = client.get(f'/actions/runs/{positive(args.evidence_run)}')
    verify_run(evidence_run, repository, commit, '.github/workflows/validation-record.yml', policy['approvers'])
    evidence_artifact = select_run_artifact(client, evidence_run, 'validation-record', commit)
    client.download(evidence_artifact, args.output / 'evidence.zip')
    extract(args.output / 'evidence.zip', args.output / 'evidence', {'evidence.json'})
    record_path = args.output / 'evidence/evidence.json'
    record = json_file(record_path)
    validate_record(record, spec, folder, artifact, repository, commit)
    phrase = approval_phrase(spec['version'], commit, candidate['apk_sha256'], digest(record_path),
                             positive(int(os.environ['GITHUB_RUN_ID'])), positive(int(os.environ['GITHUB_RUN_ATTEMPT'])))
    reviewer = None
    if args.require_approval:
        reviews = client.pages(f"/actions/runs/{positive(int(os.environ['GITHUB_RUN_ID']))}/approvals")
        reviewer = verify_approval(reviews, phrase, policy)
        # Re-fetch mutable state after review, artifact and signature verification.
        source_snapshot(client, commit, policy, spec, full=True)
    package = args.output / 'package'
    package.mkdir()
    name = f"unkernel-native-{spec['version']}-arm64-v8a.apk"
    shutil.copyfile(folder / 'candidate.apk', package / name)
    require(digest(package / name) == candidate['apk_sha256'], 'Packaged APK changed')
    for member in ('candidate.json', 'build.json'):
        shutil.copyfile(folder / member, package / member)
    shutil.copyfile(record_path, package / 'evidence.json')
    (package / 'release-requirements.json').write_text(json.dumps(spec, ensure_ascii=False, indent=2) + '\n')
    shutil.copyfile(ROOT / 'LICENSE', package / 'LICENSE')
    report = {'schema_version': 1, 'kind': 'release-preflight', 'version': spec['version'],
              'commit': commit, 'apk_sha256': candidate['apk_sha256'],
              'candidate_artifact_id': artifact['id'], 'evidence_artifact_id': evidence_artifact['id'],
              'release_issue': spec['release_issue'], 'channel': spec['channel'],
              'reviewer': reviewer, 'approval_phrase': phrase,
              'release_authorized': bool(reviewer),
              'physical_observations': 'human supplied; authenticated approval required'}
    (package / 'gate.json').write_text(json.dumps(report, indent=2) + '\n')
    print('Preflight passed; publication authorized.' if reviewer else 'Preflight passed; waiting for explicit review.')
    summary = os.environ.get('GITHUB_STEP_SUMMARY')
    if summary:
        with Path(summary).open('a') as stream:
            stream.write(f"## APK v{spec['version']}\n\nCandidate run: {args.candidate_run}; evidence run: {args.evidence_run}.\n\n"
                         'Review the artifacts and physical evidence. To approve this exact candidate, use this comment in the environment review:\n\n'
                         f'```text\n{phrase}\n```\n')


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('prepare', 'create', 'collect', 'preflight'))
    parser.add_argument('--version', required=True)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--candidate-run', type=int)
    parser.add_argument('--evidence-run', type=int)
    parser.add_argument('--require-approval', action='store_true')
    args = parser.parse_args(argv)
    try:
        policy, spec = specifications(args.version)
        client, repository, commit = context(policy)
        if args.mode == 'prepare':
            source_snapshot(client, commit, policy, spec, full=False)
            print('Candidate source verified; tests and release approval still required.')
            return 0
        require(args.output is not None, 'Output directory required')
        if args.mode != 'create':
            require(not args.output.exists(), 'Output already exists; preserve previous evidence')
            args.output.mkdir(parents=True)
        if args.mode == 'create':
            create_candidate(args, policy, spec, client, repository, commit)
        elif args.mode == 'collect':
            positive(args.candidate_run)
            collect(args, policy, spec, client, repository, commit)
        else:
            positive(args.candidate_run)
            positive(args.evidence_run)
            preflight(args, policy, spec, client, repository, commit)
        return 0
    except (GateError, KeyError, TypeError, ValueError, OSError) as error:
        # No raw server response, user evidence text, token or URL query in logs.
        print('Release gate rejected: ' + (str(error) if isinstance(error, GateError)
                                          else 'incomplete configuration or evidence'), file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
