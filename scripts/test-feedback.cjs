'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const feedback = require('../.github/scripts/pipeline-feedback.cjs');

function fixture({ conclusion = 'failure', external = false, issues = [], comments = [] } = {}) {
  const writes = [];
  const listForRepo = () => {};
  const listComments = () => {};
  const github = {
    paginate: async method => method === listForRepo ? issues : comments,
    rest: { issues: {
      listForRepo, listComments,
      create: async input => { writes.push({ type: 'issue', ...input }); return input; },
      createComment: async input => { writes.push({ type: 'comment', ...input }); return input; },
    } },
  };
  const context = {
    repo: { owner: 'owner', repo: 'repo' },
    payload: { workflow_run: {
      id: 42, workflow_id: 7, name: 'CI', conclusion, head_branch: 'fix/example',
      head_sha: 'abc', head_repository: { full_name: external ? 'other/fork' : 'owner/repo' },
    } },
  };
  return { github, context, writes };
}

test('successful run produces no writes', async () => {
  const f = fixture({ conclusion: 'success' });
  await feedback(f);
  assert.equal(f.writes.length, 0);
});
test('external fork produces no writes', async () => {
  const f = fixture({ external: true });
  await feedback(f);
  assert.equal(f.writes.length, 0);
});
test('failure creates an evidence issue', async () => {
  const f = fixture();
  await feedback(f);
  assert.equal(f.writes[0].type, 'issue');
  assert.match(f.writes[0].body, /actions\/runs\/42/);
  assert.match(f.writes[0].body, /causa ainda não foi determinada/);
});
test('same failed run is not duplicated', async () => {
  const first = fixture();
  await feedback(first);
  const f = fixture({ issues: [{ number: 1, body: first.writes[0].body,
    user: { login: 'github-actions[bot]' } }] });
  await feedback(f);
  assert.equal(f.writes.length, 0);
});
test('new run updates the existing issue', async () => {
  const first = fixture();
  await feedback(first);
  const f = fixture({ issues: [{ number: 1, body: first.writes[0].body,
    user: { login: 'github-actions[bot]' } }] });
  f.context.payload.workflow_run.id = 43;
  await feedback(f);
  assert.equal(f.writes[0].type, 'comment');
  assert.equal(f.writes[0].issue_number, 1);
});
test('repeated comment is not duplicated', async () => {
  const first = fixture();
  await feedback(first);
  const f = fixture({
    issues: [{ number: 1, body: first.writes[0].body.replace('pipeline-run:42', 'pipeline-run:40'),
      user: { login: 'github-actions[bot]' } }],
    comments: [{ body: first.writes[0].body, user: { login: 'github-actions[bot]' } }],
  });
  await feedback(f);
  assert.equal(f.writes.length, 0);
});
