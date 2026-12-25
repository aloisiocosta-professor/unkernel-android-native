"""Bounded diagnostic loop. A retry never erases a required check failure."""
from dataclasses import dataclass
import os
import signal
import subprocess
import time


@dataclass(frozen=True)
class Check:
    name: str
    argv: tuple[str, ...]
    timeout: int


def execute(check, root):
    """Execute reviewed argv without shell; retain metadata, never child output."""
    if os.name != 'posix':
        return {'result': 'blocked', 'reason': 'unsupported_process_isolation'}
    started = time.monotonic()
    try:
        with subprocess.Popen(check.argv, cwd=root, stdin=subprocess.DEVNULL,
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                              start_new_session=True) as child:
            try:
                code = child.wait(timeout=check.timeout)
                outcome = {'result': 'passed' if code == 0 else 'failed', 'exit_code': code}
            except subprocess.TimeoutExpired:
                outcome = {'result': 'timed_out', 'reason': 'deadline_exceeded'}
            finally:
                # Also stop descendants after a parent exits, including on error.
                try:
                    os.killpg(child.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                child.wait()
        return dict(outcome, duration_seconds=round(time.monotonic() - started, 3))
    except OSError:
        return {'result': 'blocked', 'reason': 'command_unavailable'}


def run_checks(checks, root, attempts=1, executor=execute):
    if type(attempts) is not int or attempts not in (1, 2, 3):
        raise ValueError('Use 1–3 diagnostic attempts')
    if not checks or len({c.name for c in checks}) != len(checks):
        raise ValueError('Checks must be nonempty and unique')
    rows = []
    for check in checks:
        history = []
        for _ in range(attempts):
            attempt = executor(check, root)
            if attempt.get('result') not in ('passed', 'failed', 'blocked', 'timed_out'):
                raise ValueError('Unknown check result')
            history.append(attempt)
            if attempt['result'] in ('passed', 'blocked'):
                break
        statuses = [h['result'] for h in history]
        status = 'flaky' if statuses[-1] == 'passed' and len(statuses) > 1 else statuses[0]
        rows.append({'id': check.name, 'result': status, 'attempts': history})
    return {'result': 'passed' if all(r['result'] == 'passed' for r in rows) else 'failed',
            'checks': rows, 'release_authorized': False}
