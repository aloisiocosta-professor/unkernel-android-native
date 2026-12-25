'use strict';
const fs = require('node:fs');
const crypto = require('node:crypto');
const assert = require('node:assert/strict');
const { probe } = require('./jspi.cjs');
const { verifySignatures } = require('./signatures.cjs');
const source = require('../../probes/upstream.json');

const suspending = new Set([
  'unkernel.wasm_switch_to', 'unkernel.wasm_snapshot_point',
  'wasi_snapshot_preview1.poll_oneoff', 'wasi_snapshot_preview1.sched_yield',
  'wasi_snapshot_preview1.proc_exit',
]);
function classify(item) {
  const key = `${item.module}.${item.name}`;
  if (suspending.has(key)) return 'suspending';
  if (item.kind === 'memory') return 'imported-memory';
  if (item.module === 'wasi_snapshot_preview1') return 'synchronous-wasi';
  if (item.module === 'unkernel' && item.name.startsWith('kw_host_jit_')) return 'jit-host';
  if (item.module === 'unkernel' && item.name.startsWith('wasm_driver_')) return 'synchronous-device';
  if (key === 'unkernel.wasm_dump_stacktrace') return 'synchronous-diagnostic';
  return 'unknown';
}
async function inventory(path, rustPath) {
  const size = fs.statSync(path).size;
  assert.equal(size, source.size, 'unexpected module size');
  const bytes = fs.readFileSync(path);
  const digest = crypto.createHash('sha256').update(bytes).digest('hex');
  assert.equal(digest, source.sha256, 'module SHA256 mismatch');
  // Full binary compilation by this engine, without instance construction or boot.
  const module = new WebAssembly.Module(bytes);
  const imports = WebAssembly.Module.imports(module).map(item => ({ ...item, category: classify(item) }));
  assert.equal(imports.filter(item => item.category === 'unknown').length, 0, 'unclassified import');
  const requiredExports = ['_start', 'ret_from_fork', 'wasm_host_irqs', '_end'];
  const exports = WebAssembly.Module.exports(module);
  for (const name of requiredExports) assert(exports.some(item => item.name === name), `missing ${name}`);
  for (const key of suspending) assert(imports.some(item => `${item.module}.${item.name}` === key), `missing ${key}`);
  let rustManifest = null;
  let signatureVerification = null;
  if (rustPath) {
    rustManifest = JSON.parse(fs.readFileSync(rustPath, 'utf8'));
    assert.deepEqual(rustManifest.imports.map(({ module, name, kind }) => ({ module, name, kind })),
      imports.map(({ module, name, kind }) => ({ module, name, kind })));
    signatureVerification = verifySignatures(bytes, rustManifest.imports);
  }
  return {
    upstream: source, engine: { node: process.version, v8: process.versions.v8, architecture: process.arch, platform: process.platform },
    moduleCompiled: true, kernelInstantiated: false, kernelBooted: false, androidVerified: false,
    engineSelectedForAndroid: false, jspi: await probe(), imports,
    requiredExports: exports.filter(item => requiredExports.includes(item.name)),
    targetFeaturesRawHex: WebAssembly.Module.customSections(module, 'target_features').map(item => Buffer.from(item).toString('hex')),
    rustManifest, signatureVerification,
  };
}
module.exports = { classify, inventory };
if (require.main === module) {
  inventory(process.argv[2], process.argv[3]).then(report => console.log(JSON.stringify(report, null, 2)))
    .catch(error => { console.error(error.message); process.exitCode = 1; });
}
