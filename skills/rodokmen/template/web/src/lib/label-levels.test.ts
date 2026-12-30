import { test } from 'node:test';
import assert from 'node:assert/strict';
import { labelRows } from './label-levels.ts';

test('names share a row while they fit, open another when they do not, and never run past the end', () => {
  assert.deepEqual(labelRows([0, 300], [100, 100], 500).map((x) => x.row), [0, 0]);
  assert.deepEqual(labelRows([0, 50, 120], [100, 100, 50], 500).map((x) => x.row), [0, 1, 0]);
  assert.deepEqual(labelRows([0, 450], [100, 100], 500), [{ row: 0, shift: 0 }, { row: 0, shift: 50 }]);
  assert.deepEqual(labelRows([], [], 500), []);
});
