import { test } from 'node:test';
import assert from 'node:assert/strict';
import { stacks } from './event-stacks.ts';

test('events of the same five years pile up, and a new five years starts from the bottom', () => {
  assert.deepEqual(stacks([1845, 1848, 1849, 1850]), [{ from: 1845, level: 0 }, { from: 1845, level: 1 }, { from: 1845, level: 2 }, { from: 1850, level: 0 }]);
  assert.deepEqual(stacks([1914, 1848, 1910]), [{ from: 1910, level: 0 }, { from: 1845, level: 0 }, { from: 1910, level: 1 }]);
  assert.deepEqual(stacks([]), []);
});
