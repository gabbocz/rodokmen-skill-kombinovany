import { test } from 'node:test';
import assert from 'node:assert/strict';
import { depths, pace } from './tree-depth.ts';
const rows = [{ y: 0, s: 1 }, { y: -200, s: .7 }, { y: -340, s: .4 }, { y: -420, s: .15 }], d = depths(rows), about = (a: number, b: number, e = 1e-6) => assert.ok(Math.abs(a - b) < e, `${a} is not ${b}`);

test('people have their own size on their row and something between on the way', () => {
  rows.forEach((r) => about(d.at(r.y), r.s)); about(d.at(500), 1); about(d.at(-900), .15);
  assert.ok(d.at(-100) < 1 && d.at(-100) > .7); let last = -Infinity; for (let y = 300; y > -600; y -= 7) { assert.ok(d.way(y) > last); last = d.way(y); }
  about(d.way(-420 + 1e-7), d.way(-420 - 1e-7), 1e-4);
});
test('back where the walk began is the zoom it began with, however small or large', () => {
  for (const z of [.2, .9, 4, 12]) for (const y of [0, -250, -420]) { const f = pace(d, y, z); about(f(y), z, 1e-9); f(-400); about(f(y), z, 1e-9); }
});
test('a readable size stays as it is, a tiny one grows into a readable one', () => {
  const keep = pace(d, 0, 1); about(keep(-340) * d.at(-340), 1); const tiny = pace(d, 0, .2), u = [0, -60, -200, -420, -3000].map((y) => tiny(y) * d.at(y));
  u.slice(1).forEach((v, i) => assert.ok(v >= u[i])); about(u[4], .72, 1e-3); assert.ok(u[1] < .5);
});
test('a family of one or two people has a tree too', () => { about(depths([{ y: 0, s: 1 }]).at(-50), 1); about(pace(depths([{ y: 0, s: 1 }]), 0, 1)(-50), 1); about(depths([]).at(3), 1); });
