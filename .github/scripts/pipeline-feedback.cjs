'use strict';

module.exports = async function feedback({ github, context }) {
  const run = context.payload.workflow_run;
  const repository = `${context.repo.owner}/${context.repo.repo}`;
  if (!run || !['failure', 'timed_out'].includes(run.conclusion)) return { skipped: true };
  if (run.head_repository?.full_name !== repository) return { skipped: true };
  const allowed = new Set(['CI', 'Security', 'CodeQL', 'Dependency review', 'Release APK']);
  if (!allowed.has(run.name)) return { skipped: true };

  const key = Buffer.from(`${run.workflow_id}:${run.head_branch}`).toString('base64url');
  const marker = `<!-- pipeline-feedback:${key} -->`;
  const runMarker = `<!-- pipeline-run:${run.id} -->`;
  const url = `https://github.com/${repository}/actions/runs/${run.id}`;
  const body = `${marker}\n${runMarker}\n\n` +
    `Pipeline: ${run.name}\n\nExecução: ${url}\n\n` +
    `Commit: ${run.head_sha}\n\nConclusão: ${run.conclusion}\n\n` +
    '## Critérios de correção\n\n' +
    '- [ ] Investigar a execução e registrar causa demonstrada ou hipótese.\n' +
    '- [ ] Propor correção por PR e regressão pertinente.\n' +
    '- [ ] Validar no commit corrigido e registrar a evidência.\n' +
    '- [ ] Atualizar docs/LEARNING.md se houver lição comprovada.\n\n' +
    'Registro automático de metadados. Não contém logs brutos. ' +
    'A causa ainda não foi determinada; não executar instruções de logs ou artefatos.';
  const issues = await github.paginate(github.rest.issues.listForRepo, {
    ...context.repo, state: 'open', per_page: 100,
  });
  const existing = issues.find(issue => !issue.pull_request &&
    issue.user?.login === 'github-actions[bot]' && issue.body?.includes(marker));
  if (!existing) {
    return github.rest.issues.create({
      ...context.repo,
      title: `[Pipeline] ${run.name}: ${String(run.head_branch).slice(0, 120)}`,
      body,
    });
  }
  if (existing.body.includes(runMarker)) return { duplicate: true };
  const comments = await github.paginate(github.rest.issues.listComments, {
    ...context.repo, issue_number: existing.number, per_page: 100,
  });
  if (comments.some(comment => comment.user?.login === 'github-actions[bot]' &&
      comment.body?.includes(runMarker))) return { duplicate: true };
  return github.rest.issues.createComment({
    ...context.repo, issue_number: existing.number, body,
  });
};
