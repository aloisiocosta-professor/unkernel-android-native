"""Pure release decisions. Inputs must come from authenticated GitHub GETs."""
from datetime import datetime, timezone
import re

from scripts.check_release_source import validate as validate_source


class GateError(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise GateError(message)


def positive(value):
    require(type(value) is int and value > 0, 'Invalid positive integer')
    return value


def sha(value, length=64):
    require(isinstance(value, str) and re.fullmatch('[0-9a-f]{' + str(length) + '}', value), 'Invalid digest/commit')
    return value


def load_spec(spec, index, version):
    try:
        require(re.fullmatch(r'(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)', version), 'Invalid version')
        require(type(spec['schema_version']) is int and spec['schema_version'] == 1, 'Unknown spec schema')
        require(spec['version'] == version, 'Spec version mismatch')
        require(bool(spec['release_criteria']) and all(isinstance(c, str) and c.strip() for c in spec['release_criteria']), 'Release criteria missing')
        phase = next(p for p in index['phases'] if p['version'] == version)
        require(spec['release_issue'] == phase['issue'], 'Release issue mismatch')
        positive(spec['version_code'])
        predecessors = [p['issue'] for p in index['phases'] if p['version'] in phase['depends']]
        require(spec['previous_release_issues'] == predecessors, 'Previous release scope mismatch')
        children = [c['number'] for c in phase['children']]
        require(set(spec['mandatory_tasks']) == set(children) and len(spec['mandatory_tasks']) == len(children), 'Task scope mismatch')
        for number in spec['mandatory_tasks']:
            positive(number)
        requirements = spec['requirements']
        ids = [r['id'] for r in requirements]
        require(bool(ids) and len(set(ids)) == len(ids), 'Empty or duplicate requirement IDs')
        require(all(re.fullmatch(r'issue-[1-9][0-9]*-criterion-[0-9]{2}', x) for x in ids), 'Invalid criterion ID')
        require({r['issue'] for r in requirements} == set(children), 'Missing task requirements')
        require(all(r['level'] in ('unit', 'integration', 'e2e', 'physical') and r['criterion'].strip() for r in requirements), 'Invalid requirement')
        require(all(r['id'].startswith(f"issue-{r['issue']}-criterion-") for r in requirements), 'Criterion issue mismatch')
        for task in index['tasks']:
            if task['version'] == version:
                observed = [r['criterion'] for r in requirements if r['issue'] == task['number']]
                require(observed == task['tests'], 'Planned criteria omitted or changed')
        require(spec['channel'] in ('prerelease', 'stable'), 'Invalid release channel')
        require(not version.startswith('0.') or spec['channel'] == 'prerelease', 'Experimental version must be prerelease')
        return spec
    except (KeyError, TypeError, AttributeError, StopIteration, ValueError) as exc:
        if isinstance(exc, GateError):
            raise
        raise GateError('Malformed release spec') from exc


def verify_main(branch, checks, commit, policy):
    try:
        sha(commit, 40)
        validate_source(branch, commit)
        enforced = branch['protection']['required_status_checks']
        names = set(enforced.get('contexts', [])) | {c['context'] for c in enforced.get('checks', [])}
        required = set(policy['required_checks'])
        require(required and required <= names, 'Mandatory harness/checks not enforced')
        latest = {}
        for check in checks:
            if check['head_sha'] == commit and check['name'] in required:
                positive(check['id'])
                if check['name'] not in latest or latest[check['name']]['id'] < check['id']:
                    latest[check['name']] = check
        require(set(latest) == required, 'Missing check execution')
        for check in latest.values():
            require(check['app']['slug'] == 'github-actions', 'Untrusted check provider')
            require(check['status'] == 'completed' and check['conclusion'] == 'success', 'Required check not successful')
    except (KeyError, TypeError, ValueError) as exc:
        if isinstance(exc, GateError):
            raise
        raise GateError('Main/check policy rejected') from exc


def verify_issues(spec, release_issue, children, native_children):
    try:
        require(release_issue['number'] == spec['release_issue'] and 'pull_request' not in release_issue, 'Wrong release issue')
        require(release_issue['state'] == 'open', 'Release issue must remain open before publication')
        require(f"[Release v{spec['version']}]" in release_issue['title'], 'Version issue title mismatch')
        release_body = release_issue['body'].split('## Critérios para autorizar publicação', 1)[1].split('## Estado', 1)[0]
        release_criteria = re.findall(r'^- \[[ xX]\] (.+)$', release_body, re.M)
        require(release_criteria == spec['release_criteria'], 'Live version criteria changed')
        expected = set(spec['mandatory_tasks'])
        for text in re.findall(r'^- \[[ xX]\] (.+)$', release_issue['body'], re.M):
            task = re.match(r'#([1-9][0-9]*)\b', text)
            require(text in spec['release_criteria'] or (task and int(task.group(1)) in expected), 'Untracked version checklist item')
        require({i['number'] for i in native_children} == expected and len(native_children) == len(expected), 'Native child scope mismatch')
        require({i['number'] for i in children} == expected and len(children) == len(expected), 'Missing issue state')
        for child in children:
            require('pull_request' not in child and child['state'] == 'closed' and child['state_reason'] == 'completed', 'Required child not completed')
            require(not re.search(r'^\s*[-*] \[ \]', child['body'] or '', re.M), 'Unchecked mandatory child criterion')
            body = child['body'] or ''
            if '## Testes e critérios específicos' in body:
                body = body.split('## Testes e critérios específicos', 1)[1].split('## Evidência necessária', 1)[0]
            else:
                body = body.split('<!-- master-plan-v1 -->', 1)[0]
            live = re.findall(r'^- \[[xX]\] (.+)$', body, re.M)
            expected_criteria = [r['criterion'] for r in spec['requirements'] if r['issue'] == child['number']]
            require(live == expected_criteria, 'Live criteria changed; review versioned requirements')
    except (KeyError, TypeError, IndexError, AttributeError) as exc:
        raise GateError('Incomplete issue snapshot') from exc


def verify_run(run, repository, commit, path, allowed_actors=None):
    try:
        positive(run['id'])
        positive(run['run_attempt'])
        require(run['repository']['full_name'] == repository and run['head_repository']['full_name'] == repository, 'Foreign/fork run')
        require(run['head_branch'] == 'main' and run['head_sha'] == commit, 'Run not from exact main')
        require(run['event'] == 'workflow_dispatch' and run['path'].split('@')[0] == path, 'Untrusted workflow or event')
        require(run['status'] == 'completed' and run['conclusion'] == 'success', 'Run not completed successfully')
        if allowed_actors is not None:
            require(run['actor']['type'] == 'User' and run['actor']['login'] in allowed_actors, 'Evidence collector not dispatched by approved account')
    except (KeyError, TypeError, AttributeError) as exc:
        raise GateError('Incomplete run provenance') from exc


def select_artifact(artifacts, run, prefix, commit):
    try:
        name = f"{prefix}-{run['id']}-{run['run_attempt']}"
        matches = [a for a in artifacts if a['name'] == name]
        require(len(matches) == 1, 'Artifact missing or ambiguous')
        artifact = matches[0]
        positive(artifact['id'])
        require(artifact['expired'] is False, 'Artifact expired')
        require(artifact['workflow_run']['id'] == run['id'] and artifact['workflow_run']['head_sha'] == commit
                and artifact['workflow_run']['head_branch'] == 'main', 'Artifact provenance mismatch')
        require(re.fullmatch(r'sha256:[0-9a-f]{64}', artifact['digest']), 'Artifact digest absent')
        return artifact
    except (KeyError, TypeError) as exc:
        raise GateError('Incomplete artifact metadata') from exc


def approval_phrase(version, commit, apk_hash, evidence_hash, run_id, attempt):
    sha(commit, 40)
    sha(apk_hash)
    sha(evidence_hash)
    positive(run_id)
    positive(attempt)
    return f'approve-apk v{version} commit={commit} sha256={apk_hash} evidence={evidence_hash} run={run_id} attempt={attempt}'


def verify_approval(reviews, phrase, policy):
    try:
        relevant = [r for r in reviews if any(e['name'] == policy['environment'] for e in r['environments'])]
        require(not any(r['state'] != 'approved' for r in relevant), 'Rejected/bypassed or unknown review state')
        approved = [r for r in relevant if r['state'] == 'approved' and r['comment'].strip() == phrase
                    and r['user']['type'] == 'User' and r['user']['login'] in policy['approvers']]
        require(len(approved) >= 1, 'Explicit exact-candidate approval missing')
        return approved[0]['user']['login']
    except (KeyError, TypeError, AttributeError) as exc:
        raise GateError('Incomplete review record') from exc


def verify_test_times(record, candidate_created_at, repository, now=None):
    try:
        start = datetime.fromisoformat(candidate_created_at.replace('Z', '+00:00'))
        current = now or datetime.now(timezone.utc)
        for test in record['tests']:
            observed = datetime.fromisoformat(test['tested_at'].replace('Z', '+00:00'))
            require(start <= observed <= current, 'Test predates candidate or is in the future')
            require(test['evidence_url'].startswith(f'https://github.com/{repository}/'), 'Foreign evidence reference')
    except (KeyError, TypeError, AttributeError, ValueError) as exc:
        if isinstance(exc, GateError):
            raise
        raise GateError('Missing or malformed test time') from exc
