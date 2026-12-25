'use strict';
// Executed only from the immutable default-branch workflow commit.
// No PR checkout, reviews, admin override, force push, artifact execution or release.
const SHA = /^[a-f0-9]{40}$/;
const POLICY = Object.freeze({
  repository: 'aloisiocosta-professor/unkernel-android-native',
  author: 'aloisiocosta-professor',
  targets: ['main', 'develop'],
  queue: [19, 79, 80, 81, 21, 82],
  checks: ['CI Gate', 'Dependency audit', 'CodeQL analysis', 'Dependency review',
    'Harness and dependency graph', 'CodeQL Python release gate', 'CodeQL JavaScript automation',
    'Solo integration regression tests'],
});
async function pages(call, parameters, field) {
  const out = [];
  for (let page = 1; page <= 20; ++page) {
    const response = await call({ ...parameters, per_page: 100, page });
    const items = field ? response.data[field] : response.data;
    if (!Array.isArray(items)) throw new Error('invalid_collection');
    out.push(...items);
    if (items.length < 100) return out;
  }
  throw new Error('pagination_limit');
}
function allowed(pr) {
  if (pr.state !== 'open' || pr.draft || pr.user?.type !== 'User' || pr.user?.login !== POLICY.author) return false;
  if (pr.head?.repo?.full_name !== POLICY.repository || pr.base?.repo?.full_name !== POLICY.repository) return false;
  if (!POLICY.targets.includes(pr.base.ref) || !SHA.test(pr.head.sha || '')) return false;
  const branches = pr.base.ref === 'main' ? /^(fix|release)\/[A-Za-z0-9_./-]+$/ : /^(feature|fix|release|docs|chore)\/[A-Za-z0-9_./-]+$/;
  if (!branches.test(pr.head.ref)) return false;
  return !(pr.labels || []).some(label => ['do-not-merge', 'blocked', 'manual-review'].includes(label.name));
}
async function integrate({ github, context }) {
  const repo = context.repo;
  const result = { merged: [], skipped: [] };
  if (`${repo.owner}/${repo.repo}` !== POLICY.repository) return result;
  const event = context.payload?.workflow_run;
  if (event && (event.conclusion !== 'success' || event.head_repository?.full_name !== POLICY.repository)) return result;
  const open = await pages(github.rest.pulls.list, { ...repo, state: 'open', sort: 'created', direction: 'asc' });
  const bootstrap = new Map();
  for (const number of POLICY.queue) bootstrap.set(number, (await github.rest.pulls.get({ ...repo, pull_number: number })).data);
  for (const candidate of open) {
    const pr = (await github.rest.pulls.get({ ...repo, pull_number: candidate.number })).data;
    if (!allowed(pr)) continue;
    const skip = reason => result.skipped.push({ number: pr.number, reason });
    const index = POLICY.queue.indexOf(pr.number);
    const predecessors = index < 0 ? POLICY.queue : POLICY.queue.slice(0, index);
    if (predecessors.some(number => bootstrap.get(number)?.merged !== true)) { skip('predecessor_not_merged'); continue; }
    if (pr.mergeable !== true || pr.mergeable_state !== 'clean') { skip('not_clean_or_needs_update'); continue; }
    const branch = (await github.rest.repos.getBranch({ ...repo, branch: pr.base.ref })).data;
    const status = branch.protection?.required_status_checks;
    const enforced = new Set([...(status?.contexts || []), ...(status?.checks || []).map(c => c.context)]);
    if (branch.protected !== true || status?.enforcement_level !== 'everyone' || POLICY.checks.some(c => !enforced.has(c))) {
      skip('protection_or_required_checks_missing'); continue;
    }
    if (!SHA.test(branch.commit?.sha || '')) { skip('base_commit_missing'); continue; }
    const ancestry = (await github.request('GET /repos/{owner}/{repo}/compare/{basehead}', {
      ...repo, basehead: `${branch.commit.sha}...${pr.head.sha}`,
    })).data;
    if (ancestry.merge_base_commit?.sha !== branch.commit.sha || !['ahead', 'identical'].includes(ancestry.status)) {
      skip('base_update_required'); continue;
    }
    const files = await pages(github.rest.pulls.listFiles, { ...repo, pull_number: pr.number });
    const required = new Set(POLICY.checks);
    if (files.some(f => /^(native\/|scripts\/probe\/|probes\/|\.github\/workflows\/engine-probe\.yml$)/.test(f.filename))) {
      required.add('Pinned kernel inventory and JSPI reference');
    }
    const checks = await pages(github.rest.checks.listForRef, { ...repo, ref: pr.head.sha, filter: 'all' }, 'check_runs');
    const latest = new Map();
    for (const check of checks) {
      if (check.head_sha !== pr.head.sha || !required.has(check.name)) continue;
      if (!latest.has(check.name) || latest.get(check.name).id < check.id) latest.set(check.name, check);
    }
    if ([...required].some(name => {
      const check = latest.get(name);
      return !check || check.app?.slug !== 'github-actions' || check.status !== 'completed' || check.conclusion !== 'success';
    })) { skip('required_check_not_successful'); continue; }
    // Re-read immediately before mutation. GitHub's normal merge still enforces
    // protection and the expected SHA; no admin bypass is requested.
    const current = (await github.rest.pulls.get({ ...repo, pull_number: pr.number })).data;
    if (!allowed(current) || current.head.sha !== pr.head.sha || current.base.ref !== pr.base.ref
        || current.base.sha !== pr.base.sha || current.mergeable !== true || current.mergeable_state !== 'clean') {
      skip('pr_changed'); continue;
    }
    try {
      const merged = (await github.rest.pulls.merge({ ...repo, pull_number: pr.number,
        sha: pr.head.sha, merge_method: 'merge' })).data;
      if (!merged.merged || !SHA.test(merged.sha || '')) { skip('github_rejected_merge'); continue; }
      result.merged.push({ number: pr.number, sha: merged.sha, base: pr.base.ref });
      break; // One merge per run; re-evaluate mutable base on the next event.
    } catch (error) {
      if ([403, 405, 409].includes(error.status)) { skip('github_protection_rejected_merge'); continue; }
      throw new Error('merge_service_unavailable');
    }
  }
  return result;
}
async function dispatchVerification({ github, context, result }) {
  if (`${context.repo.owner}/${context.repo.repo}` !== POLICY.repository) throw new Error('wrong_repository');
  if (!result || !Array.isArray(result.merged) || result.merged.length > 1) throw new Error('invalid_dispatch_result');
  for (const item of result.merged) {
    if (!POLICY.targets.includes(item.base) || !SHA.test(item.sha || '')) throw new Error('invalid_verification_target');
    await github.rest.actions.createWorkflowDispatch({ ...context.repo, workflow_id: 'post-merge.yml',
      ref: item.base, inputs: { expected_sha: item.sha } });
  }
}
module.exports = { POLICY, integrate, dispatchVerification };
