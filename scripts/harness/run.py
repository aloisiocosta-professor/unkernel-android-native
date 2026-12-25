"""CLI harness: fixed checks, dependency graph and durable JSON/Markdown reports."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import platform
import re
import sys

from .graph import PlanError, build_graph
from .loop import Check, run_checks

ROOT = Path(__file__).resolve().parents[2]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--commit', help='Full source commit asserted by CI; omitted for local worktree')
    parser.add_argument('--attempts', type=int, choices=(1, 2, 3), default=1)
    parser.add_argument('--profile', choices=('harness',), default='harness')
    args = parser.parse_args(argv)
    if args.commit and not re.fullmatch(r'[0-9a-f]{40}', args.commit):
        parser.error('--commit must be a full lowercase SHA-1')
    args.output.mkdir(parents=True, exist_ok=True)
    # Never overwrite evidence from a previous invocation, even on failed runs.
    if any(args.output.iterdir()):
        parser.error('--output must be empty; preserve previous evidence')
    report = {'schema_version': 1, 'kind': 'engineering-harness',
              'started_at': datetime.now(timezone.utc).isoformat(),
              'source_commit': args.commit, 'source_identity': 'asserted' if args.commit else 'worktree',
              'profile': args.profile, 'environment': {'python': platform.python_version(),
                                                     'os': platform.system(), 'machine': platform.machine()},
              'issues': [36, 37, 38], 'physical_validation': 'not_executed',
              'release_authorized': False, 'input_sha256': {}}
    try:
        inputs = [ROOT / 'docs/planning/issue-index.json', ROOT / 'scripts/harness/dependencies.json']
        values = []
        for path in inputs:
            content = path.read_bytes()
            report['input_sha256'][str(path.relative_to(ROOT))] = hashlib.sha256(content).hexdigest()
            values.append(json.loads(content))
        graph = build_graph(*values)
        (args.output / 'graph.json').write_text(json.dumps(graph, ensure_ascii=False, indent=2) + '\n')
        checks = (Check('harness-unit-regression',
                        (sys.executable, '-m', 'scripts.harness.suite'), 90),)
        report.update(run_checks(checks, ROOT, args.attempts))
        report['plan'] = {'result': 'passed', 'tasks': graph['task_count'],
                          'releases': graph['release_count'], 'live_issue_states_verified': False}
    except (OSError, ValueError, PlanError) as exc:
        report.update(result='failed', checks=[], plan={'result': 'invalid_or_unavailable'},
                      failure_type=type(exc).__name__)
    report['finished_at'] = datetime.now(timezone.utc).isoformat()
    (args.output / 'report.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    lines = ['# Engineering harness', '', f"Resultado: {report['result']}.",
             f"Commit informado: {args.commit or 'worktree, sem commit de entrega'}.",
             '', 'Validação física: não executada. Publicação: não autorizada.',
             '', '| Verificação | Resultado | Tentativas |', '|---|---|---|']
    lines += [f"| {c['id']} | {c['result']} | {len(c['attempts'])} |" for c in report['checks']]
    lines += ['', 'Grafo offline: não comprova aceite das issues no GitHub.',
              'Relatório contém metadados; saída dos processos e variáveis de ambiente não são persistidas.',
              'Uma falha seguida de sucesso é flaky e mantém a execução reprovada.']
    (args.output / 'report.md').write_text('\n'.join(lines) + '\n')
    print(f"Harness: {report['result']}; physical=not_executed; release_authorized=false")
    return 0 if report['result'] == 'passed' else 1


if __name__ == '__main__':
    sys.exit(main())
