import { test } from 'node:test';
import assert from 'node:assert/strict';
import { dec, eraAt, eraSpans, lanes } from './era-spans.ts';

const E = (id: string, roky: string, x: { od?: string; do?: string } = {}) => ({ id, roky, ...x });

test('eras one after another meet at the next start, with the day of the turn when they share a year', () => {
  const s = eraSpans([E('a', '1890–1913'), E('b', '1914–1918', { od: '1914-07-28' }), E('c', '1918–1938', { od: '1918-10-28' })], 1970);
  assert.deepEqual(s.map((x) => x.b), [s[1].a, s[2].a, 1939]);
  assert.equal(s[2].a, dec({ y: 1918, m: 10, d: 28 }));
  assert.deepEqual(lanes(s), [0, 0, 0]);
});

test('overlapping eras keep their own years and get a second lane', () => {
  const s = eraSpans([E('sklo', '1820–1880'), E('robota', '1848–1867'), E('draha', '1881–1913'), E('valka', '1914–1918')], 1970);
  assert.deepEqual(s.map((x) => [x.a, x.b]), [[1820, 1881], [1848, 1868], [1881, 1914], [1914, 1919]]);
  assert.deepEqual(lanes(s), [0, 1, 0, 0]);
});

test('where eras overlap, the event says which one it belongs to, and without that it is the one that began last', () => {
  const s = eraSpans([E('sklo', '1820–1880'), E('robota', '1848–1867')], 1970);
  const at = (x: number, prefer?: string) => s[eraAt(s, x, prefer)].id;
  assert.equal(at(1830), 'sklo');
  assert.equal(at(1850), 'robota');
  assert.equal(at(1850, 'sklo'), 'sklo');
  assert.equal(at(1870), 'sklo');
  assert.equal(at(1870, 'robota'), 'sklo');
  assert.equal(at(1700), 'sklo');
  assert.equal(at(1950), 'robota');
});

test('eras out of order are sorted, a gap stays a gap, an exact or open end is kept', () => {
  const s = eraSpans([E('c', '1945–'), E('a', '1800–1810'), E('b', '1850–1860', { do: '1855-06-30' })], 1970);
  assert.deepEqual(s.map((x) => x.id), ['a', 'b', 'c']);
  assert.equal(s[0].b, 1811);
  assert.equal(s[1].b, dec({ y: 1855, m: 6, d: 30 }));
  assert.equal(s[2].b, 1970);
});
