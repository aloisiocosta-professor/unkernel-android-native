'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const { verifySignatures } = require('./signatures.cjs');
const header = [0, 97, 115, 109, 1, 0, 0, 0];
function fixture() {
  return Buffer.from([...header, 1, 7, 1, 0x60, 2, 0x7e, 0x7f, 1, 0x7f,
    2, 7, 1, 1, 109, 1, 102, 0, 0]);
}
function imports() { return [{ module: 'm', name: 'f', kind: 'function', function_type_index: 0,
  function_signature: { parameters: ['i64', 'i32'], results: ['i32'] } }]; }
test('V8 links correct signature using original type section', () => {
  const result = verifySignatures(fixture(), imports());
  assert.equal(result.functionImportsChecked, 1);
  assert.equal(result.kernelInstantiated, false);
  assert.equal(result.guestMemoryAllocated, false);
});
test('V8 rejects wrong native parameter type despite matching index', () => {
  const actual = imports(); actual[0].function_signature.parameters[0] = 'i32';
  assert.throws(() => verifySignatures(fixture(), actual), WebAssembly.LinkError);
});
test('V8 rejects missing result type', () => {
  const actual = imports(); actual[0].function_signature.results = [];
  assert.throws(() => verifySignatures(fixture(), actual), WebAssembly.LinkError);
});
test('native wrong index, missing signature and unknown values are refused', () => {
  const actual = imports(); actual[0].function_type_index = 1;
  assert.throws(() => verifySignatures(fixture(), actual), /index mismatch/);
  delete actual[0].function_signature; actual[0].function_type_index = 0;
  assert.throws(() => verifySignatures(fixture(), actual));
  actual[0].function_signature = { parameters: ['unsupported'], results: [] };
  assert.throws(() => verifySignatures(fixture(), actual), /unsupported signature/);
});
test('truncated input does not produce partial success', () => {
  assert.throws(() => verifySignatures(fixture().subarray(0, 13), imports()));
});
test('memory64 bounds are compared without allocating guest memory', () => {
  const bytes = Buffer.from([...header, 2, 9, 1, 1, 109, 1, 120, 2, 5, 1, 2]);
  const actual = [{ module: 'm', name: 'x', kind: 'memory', memory: {
    minimum_pages: '1', maximum_pages: '2', shared: false, memory64: true,
  } }];
  assert.equal(verifySignatures(bytes, actual).importedMemoriesChecked, 1);
  actual[0].memory.maximum_pages = '3';
  assert.throws(() => verifySignatures(bytes, actual));
});
