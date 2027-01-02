import { test } from 'node:test';
import assert from 'node:assert/strict';
import { plan, type Plan } from './tree-plan.ts';
import { sortKin } from './tree-kin.ts';

const none = () => [];
const known = (...ks: number[]) => (k: number) => ks.includes(k);
const inside = (p: Plan) => [...p.nodes.values()].every((n) => n.x >= p.box.x0 && n.x <= p.box.x1 && n.y >= p.box.y0 && n.y <= p.box.y1);
const overlaps = (p: Plan) => {
  const a = [...p.nodes.values()];
  return a.filter((n, i) => a.slice(i + 1).some((m) => Math.abs(n.x - m.x) < (n.w * n.s + m.w * m.s) / 2 - 1 && n.y < m.y + m.h * m.s - 1 && m.y < n.y + n.h * n.s - 1)).map((n) => n.id);
};

test('a tree with nobody but the viewer', () => {
  const p = plan(known(1), none, none, 3, null);
  assert.deepEqual([...p.nodes.keys()], ['a1']);
  assert.ok(inside(p));
});

test('seven people with one parent missing draw an unknown half of the couple', () => {
  const p = plan(known(1, 2, 3, 4, 6, 7), none, none, 3, 1980);
  assert.deepEqual([...p.nodes.keys()].sort(), ['a1', 'a2', 'a3', 'a4', 'a6', 'a7', 'u5']);
  assert.deepEqual(overlaps(p), []);
  assert.ok(inside(p));
});

test('a lopsided tree with siblings and their children overlaps nowhere', () => {
  const ks = [1, 2, 3, 4, 8, 16, 17, 32];
  const sibOf = (k: number) => (k === 4 || k === 1 ? Array.from({ length: 9 }, (_, i) => ({ id: `s${k}-${i}`, b: 1900 + i })) : []);
  const kidsOf = (id: string) => (id.startsWith('s4') ? [{ id: `c-${id}` }] : []);
  const full = plan(known(...ks), sibOf, kidsOf, 3, 1980);
  assert.equal([...full.nodes.values()].filter((n) => n.t === 'c').length, 9);
  assert.deepEqual(overlaps(full), []);
  assert.ok(inside(full));
  assert.equal([...plan(known(...ks), sibOf, kidsOf, 1, 1980).nodes.values()].filter((n) => n.t === 's').length, 0);
});

test('relatives are sorted by their parents, never guessed from less', () => {
  const x = (id: string, parents: (number | string | null)[]) => ({ id, name: id, given: id, sex: 'F' as const, born: null, yrs: '', parents });
  const slots = new Map([1, 2, 3, 4, 5].map((k) => [k, k]));
  const kin = sortKin([x('full', [4, 5]), x('one', [null, 5]), { ...x('half', [4, null]), half: true }, x('child', ['full', null]), x('cousin', [4, 3]), x('orphan', ['gone', null])], slots);
  assert.deepEqual(kin.sibs.map((s) => [s.id, s.k, !!s.half]), [['full', 2, false], ['one', 2, false], ['half', 2, true]]);
  assert.deepEqual(kin.kids.map((c) => [c.id, c.p]), [['child', ['full']]]);
});
