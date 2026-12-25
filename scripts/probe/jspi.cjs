'use strict';
const assert = require('node:assert/strict');

// Independent fixture: (param i32) -> i32, with a local preserved across park().
// This is not an implementation of the real kernel's ret_from_fork ABI.
function fixture() {
  const text = s => [...Buffer.from(s)];
  const name = s => [text(s).length, ...text(s)];
  const section = (id, payload) => [id, payload.length, ...payload];
  return Uint8Array.from([
    0, 97, 115, 109, 1, 0, 0, 0,
    ...section(1, [1, 0x60, 1, 0x7f, 1, 0x7f]),
    ...section(2, [1, ...name('env'), ...name('park'), 0, 0]),
    ...section(3, [1, 0]),
    ...section(7, [1, ...name('run'), 0, 1]),
    ...section(10, [1, 15, 1, 1, 0x7f, 0x20, 0, 0x21, 1, 0x20, 0, 0x10, 0, 0x20, 1, 0x6a, 0x0b]),
  ]);
}

function start(park) {
  assert.equal(typeof WebAssembly.Suspending, 'function', 'JSPI Suspending unavailable');
  assert.equal(typeof WebAssembly.promising, 'function', 'JSPI promising unavailable');
  const instance = new WebAssembly.Instance(new WebAssembly.Module(fixture()), {
    env: { park: new WebAssembly.Suspending(park) },
  });
  return WebAssembly.promising(instance.exports.run);
}

function timeout(promise) {
  let timer;
  return Promise.race([
    promise,
    new Promise((_, reject) => { timer = setTimeout(() => reject(Error('probe timeout')), 2000); }),
  ]).finally(() => clearTimeout(timer));
}

async function probe() {
  const parked = new Map();
  const order = [];
  const run = start(token => {
    order.push(`park:${token}`);
    return new Promise(resolve => parked.set(token, resolve));
  });
  // Two active Wasm stacks in the same instance, not two copies of the module.
  const a = run(10);
  const b = run(20);
  assert.equal(parked.size, 2);
  parked.get(10)(70);
  const first = await timeout(a);
  assert.equal(first, 80);
  order.push(`resume:10=${first}`);
  parked.get(20)(90);
  const second = await timeout(b);
  assert.equal(second, 110);
  order.push(`resume:20=${second}`);

  const timerRun = start(value => new Promise(resolve => setTimeout(() => resolve(value + 1), 1)));
  assert.equal(await timeout(timerRun(5)), 11);

  const controller = new AbortController();
  const cancelRun = start(() => new Promise((_, reject) => {
    controller.signal.addEventListener('abort', () => reject(Error('cancelled')), { once: true });
  }));
  const cancelled = cancelRun(1);
  const rejection = assert.rejects(timeout(cancelled), /cancelled/);
  controller.abort();
  await rejection;

  const syncRun = start(value => value + 2);
  assert.equal(await timeout(syncRun(4)), 10);
  return {
    sameInstanceTwoStacks: true, preservedLocals: true, timerResume: true,
    rejectionPropagation: true, synchronousImport: true, order,
    scope: 'reference engine only; no kernel boot; no Android validation',
  };
}

module.exports = { fixture, start, probe };
if (require.main === module) {
  probe().then(result => console.log(JSON.stringify({ node: process.version,
    v8: process.versions.v8, ...result }, null, 2)))
    .catch(error => { console.error(error.message); process.exitCode = 1; });
}
