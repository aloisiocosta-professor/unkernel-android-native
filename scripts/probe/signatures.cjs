'use strict';
// Independent type-index reader plus V8 linking oracle. Never instantiates Linux.
const assert = require('node:assert/strict');
const header = Buffer.from([0, 97, 115, 109, 1, 0, 0, 0]);
const valueCodes = { i32: 0x7f, i64: 0x7e, f32: 0x7d, f64: 0x7c, v128: 0x7b, funcref: 0x70, externref: 0x6f };

function u32(value) {
  assert(Number.isInteger(value) && value >= 0 && value <= 0xffffffff);
  const bytes = [];
  do { const low = value & 0x7f; value >>>= 7; bytes.push(low | (value ? 0x80 : 0)); } while (value);
  return bytes;
}
function section(id, bytes) { return Buffer.from([id, ...u32(bytes.length), ...bytes]); }
function reader(bytes) {
  let position = 0;
  function take(count) {
    assert(Number.isInteger(count) && count >= 0 && position + count <= bytes.length, 'truncated oracle input');
    const out = bytes.subarray(position, position + count); position += count; return out;
  }
  function integer(bits = 32) {
    let value = 0n;
    for (let shift = 0; shift < bits; shift += 7) {
      const byte = take(1)[0]; const payload = BigInt(byte & 0x7f);
      assert(bits - shift >= 7 || payload < (1n << BigInt(bits - shift)), 'oracle LEB overflow');
      value |= payload << BigInt(shift);
      if (!(byte & 0x80)) return value;
    }
    throw new Error('oracle LEB overflow');
  }
  function name() {
    const length = Number(integer()); assert(length <= 4096);
    return new TextDecoder('utf-8', { fatal: true }).decode(take(length));
  }
  return { take, integer, name, done: () => position === bytes.length, position: () => position };
}
function referenceImports(bytes) {
  assert(bytes.length <= 64 * 1024 * 1024);
  const stream = reader(bytes); assert.deepEqual(stream.take(8), header);
  let typeSection = null, imports = null;
  while (!stream.done()) {
    const start = stream.position(), id = stream.take(1)[0], size = Number(stream.integer());
    const payload = stream.take(size);
    if (id === 1) { assert.equal(typeSection, null); typeSection = bytes.subarray(start, stream.position()); }
    if (id !== 2) continue;
    assert.equal(imports, null); imports = [];
    const input = reader(payload), count = Number(input.integer()); assert(count <= 4096);
    for (let i = 0; i < count; ++i) {
      const module = input.name(), name = input.name(), kind = input.take(1)[0];
      if (kind === 0) imports.push({ module, name, kind: 'function', index: Number(input.integer()) });
      else if (kind === 2) {
        const flags = Number(input.integer()); assert.equal(flags & ~7, 0);
        const bits = flags & 4 ? 64 : 32;
        const minimum = input.integer(bits).toString();
        const maximum = flags & 1 ? input.integer(bits).toString() : null;
        imports.push({ module, name, kind: 'memory', memory: { minimum_pages: minimum, maximum_pages: maximum,
          shared: Boolean(flags & 2), memory64: Boolean(flags & 4) } });
      } else throw new Error('unsupported oracle import kind');
    }
    assert(input.done());
  }
  return { typeSection, imports: imports || [] };
}
function typedFunction(signature) {
  assert(signature && Array.isArray(signature.parameters) && Array.isArray(signature.results));
  assert(signature.parameters.length <= 256 && signature.results.length <= 256);
  const codes = values => values.map(value => { assert(Object.hasOwn(valueCodes, value), 'unsupported signature value'); return valueCodes[value]; });
  const type = [1, 0x60, ...u32(signature.parameters.length), ...codes(signature.parameters),
    ...u32(signature.results.length), ...codes(signature.results)];
  const body = [0]; // No locals; synthesized results only. Never original kernel code.
  for (const value of signature.results) {
    if (value === 'i32') body.push(0x41, 0);
    else if (value === 'i64') body.push(0x42, 0);
    else if (value === 'f32') body.push(0x43, ...Array(4).fill(0));
    else if (value === 'f64') body.push(0x44, ...Array(8).fill(0));
    else if (value === 'v128') body.push(0xfd, 0x0c, ...Array(16).fill(0));
    else body.push(0xd0, valueCodes[value]);
  }
  body.push(0x0b);
  const bytes = Buffer.concat([header, section(1, type), section(3, [1, 0]),
    section(7, [1, 1, 102, 0, 0]), section(10, [1, ...u32(body.length), ...body])]);
  return new WebAssembly.Instance(new WebAssembly.Module(bytes)).exports.f;
}
function verifySignatures(bytes, nativeImports) {
  const reference = referenceImports(bytes);
  assert.equal(nativeImports.length, reference.imports.length);
  let functions = 0, memories = 0;
  reference.imports.forEach((expected, i) => {
    const actual = nativeImports[i];
    assert.equal(actual.module, expected.module); assert.equal(actual.name, expected.name); assert.equal(actual.kind, expected.kind);
    if (expected.kind === 'memory') { assert.deepEqual(actual.memory, expected.memory); ++memories; return; }
    assert(reference.typeSection, 'type section missing');
    assert.equal(actual.function_type_index, expected.index, 'native type index mismatch');
    // Adapter uses the ORIGINAL type section/index, so a wrong native signature
    // produces a V8 LinkError even when a type index looks plausible.
    const adapter = Buffer.concat([header, reference.typeSection,
      section(2, [1, 1, 109, 1, 102, 0, ...u32(expected.index)])]);
    new WebAssembly.Instance(new WebAssembly.Module(adapter), { m: { f: typedFunction(actual.function_signature) } });
    ++functions;
  });
  return { functionImportsChecked: functions, importedMemoriesChecked: memories,
    typeLinkingVerified: true, kernelInstantiated: false, guestMemoryAllocated: false };
}
module.exports = { verifySignatures };
