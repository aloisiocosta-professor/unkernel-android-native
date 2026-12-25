'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const { POLICY, integrate, dispatchVerification } = require('../.github/scripts/solo-merge.cjs');
const head = 'a'.repeat(40), base = 'b'.repeat(40), merged = 'c'.repeat(40);
function fixture() {
  const writes = [], context = { repo: { owner: 'aloisiocosta-professor', repo: 'unkernel-android-native' }, payload: {} };
  const pr = { number: 90, state: 'open', draft: false, user: { type: 'User', login: POLICY.author }, labels: [],
    head: { sha: head, ref: 'feature/example', repo: { full_name: POLICY.repository } },
    base: { sha: base, ref: 'develop', repo: { full_name: POLICY.repository } }, mergeable: true, mergeable_state: 'clean' };
  const checks = POLICY.checks.map((name, index) => ({ id: index + 1, name, head_sha: head,
    app: { slug: 'github-actions' }, status: 'completed', conclusion: 'success' }));
  const state = { pr, checks, files: [], bootstrap: true, ancestry: base,
    branch: { protected: true, commit: { sha: base }, protection: { required_status_checks: {
      enforcement_level: 'everyone', contexts: [...POLICY.checks] } } }, reads: 0, changeOnReread: false, mergeStatus: null };
  const github = { request: async () => ({ data: { status: 'ahead', merge_base_commit: { sha: state.ancestry } } }), rest: {
    pulls: {
      list: async () => ({ data: [state.pr] }),
      get: async ({ pull_number }) => {
        if (POLICY.queue.includes(pull_number)) return { data: { merged: state.bootstrap } };
        state.reads++;
        return { data: state.changeOnReread && state.reads > 1 ? { ...state.pr, head: { ...state.pr.head, sha: merged } } : state.pr };
      },
      listFiles: async () => ({ data: state.files }),
      merge: async args => {
        if (state.mergeStatus) throw Object.assign(new Error('private server payload'), { status: state.mergeStatus });
        writes.push({ operation: 'merge', args }); return { data: { merged: true, sha: merged } };
      },
    },
    repos: { getBranch: async () => ({ data: state.branch }) },
    checks: { listForRef: async () => ({ data: { check_runs: state.checks } }) },
    actions: { createWorkflowDispatch: async args => { writes.push({ operation: 'dispatch', args }); } },
  } };
  return { github, context, state, writes };
}
test('merges eligible exact head normally without creating approval reviews', async () => {
  const f = fixture(), result = await integrate(f);
  assert.equal(result.merged.length, 1); assert.equal(f.writes.length, 1);
  assert.equal(f.writes[0].operation, 'merge'); assert.equal(f.writes[0].args.sha, head);
  assert.equal(f.writes[0].args.merge_method, 'merge');
});
test('fork, bot author, draft, blocked label and unsafe base produce no writes', async () => {
  for (const variant of ['fork', 'bot', 'draft', 'label', 'base']) {
    const f = fixture();
    if (variant === 'fork') f.state.pr.head.repo.full_name = 'fork/example';
    if (variant === 'bot') f.state.pr.user = { type: 'Bot', login: 'dependabot[bot]' };
    if (variant === 'draft') f.state.pr.draft = true;
    if (variant === 'label') f.state.pr.labels.push({ name: 'manual-review' });
    if (variant === 'base') f.state.pr.base.ref = 'feature/other';
    assert.equal((await integrate(f)).merged.length, 0); assert.equal(f.writes.length, 0);
  }
});
test('wrong repository and fork workflow event produce no writes', async () => {
  const a = fixture(); a.context.repo.repo = 'other'; await integrate(a); assert.equal(a.writes.length, 0);
  const b = fixture(); b.context.payload.workflow_run = { conclusion: 'success', head_repository: { full_name: 'fork/example' } };
  await integrate(b); assert.equal(b.writes.length, 0);
});
test('bootstrap order blocks later PRs until predecessors merged', async () => {
  const f = fixture(); f.state.bootstrap = false;
  const result = await integrate(f); assert.equal(f.writes.length, 0);
  assert.equal(result.skipped[0].reason, 'predecessor_not_merged');
});
test('failed, skipped, incomplete or missing mandatory checks never merge', async () => {
  for (const outcome of ['failure', 'skipped', 'cancelled', 'timed_out', 'in_progress', 'missing']) {
    const f = fixture();
    if (outcome === 'missing') f.state.checks.pop();
    else if (outcome === 'in_progress') f.state.checks[0].status = outcome;
    else f.state.checks[0].conclusion = outcome;
    await integrate(f); assert.equal(f.writes.length, 0);
  }
});
test('new failed rerun, wrong provider and stale head cannot reuse green checks', async () => {
  for (const kind of ['rerun', 'provider', 'head']) {
    const f = fixture();
    if (kind === 'rerun') f.state.checks.push({ ...f.state.checks[0], id: 1000, conclusion: 'failure' });
    if (kind === 'provider') f.state.checks[0].app.slug = 'untrusted';
    if (kind === 'head') f.state.checks[0].head_sha = merged;
    await integrate(f); assert.equal(f.writes.length, 0);
  }
});
test('unprotected branch, incomplete enforcement and administrator exemption are rejected', async () => {
  for (const kind of ['flag', 'missing', 'admin']) {
    const f = fixture();
    if (kind === 'flag') f.state.branch.protected = false;
    if (kind === 'missing') f.state.branch.protection.required_status_checks.contexts.pop();
    if (kind === 'admin') f.state.branch.protection.required_status_checks.enforcement_level = 'non_admins';
    await integrate(f); assert.equal(f.writes.length, 0);
  }
});
test('changed head or outdated base is refused before mutation', async () => {
  for (const kind of ['head', 'base', 'mergeable']) {
    const f = fixture();
    if (kind === 'head') f.state.changeOnReread = true;
    if (kind === 'base') f.state.ancestry = merged;
    if (kind === 'mergeable') f.state.pr.mergeable_state = 'behind';
    await integrate(f); assert.equal(f.writes.length, 0);
  }
});
test('native source changes require the ABI probe too', async () => {
  const f = fixture(); f.state.files = [{ filename: 'native/src/lib.rs' }];
  await integrate(f); assert.equal(f.writes.length, 0);
  f.state.checks.push({ ...f.state.checks[0], id: 99, name: 'Pinned kernel inventory and JSPI reference' });
  assert.equal((await integrate(f)).merged.length, 1);
});
test('main accepts only fix/release heads', async () => {
  const f = fixture(); f.state.pr.base.ref = 'main'; await integrate(f); assert.equal(f.writes.length, 0);
  f.state.pr.head.ref = 'release/0.1.2'; assert.equal((await integrate(f)).merged.length, 1);
});
test('normal GitHub protection rejection is preserved, never bypassed', async () => {
  const f = fixture(); f.state.mergeStatus = 405;
  const result = await integrate(f); assert.equal(f.writes.length, 0);
  assert.equal(result.skipped[0].reason, 'github_protection_rejected_merge');
});
test('dispatches only the fixed verification workflow on the exact approved base/hash', async () => {
  const f = fixture(); await dispatchVerification({ ...f, result: { merged: [{ base: 'develop', sha: merged }] } });
  assert.equal(f.writes[0].operation, 'dispatch');
  assert.deepEqual(f.writes[0].args.inputs, { expected_sha: merged });
  assert.equal(f.writes[0].args.workflow_id, 'post-merge.yml');
  const bad = fixture(); await assert.rejects(dispatchVerification({ ...bad, result: { merged: [{ base: 'feature/evil', sha: merged }] } }));
  assert.equal(bad.writes.length, 0);
});
