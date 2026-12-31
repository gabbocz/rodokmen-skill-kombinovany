// `npm test`: the one search above the tree (/strom/) finds ancestors' brothers and sisters and their children (tree.ts).
// The page is a stand-in with just the parts familyTree touches before anything is drawn.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { createFan, type FanData, type FanPerson } from '../lib/fan-core.ts';

Object.assign(globalThis, { matchMedia: () => ({ matches: false }), addEventListener() {} });   // read as soon as the module loads
const { familyTree } = await import('./tree.ts');

const el = (): any => ({ dataset: {}, style: {}, hidden: true, textContent: '', innerHTML: '', classList: { toggle() {}, add() {}, remove() {}, contains: () => false },
  setAttribute() {}, append() {}, addEventListener() {}, querySelector: () => el(), querySelectorAll: () => [] });

function tree(kin: FanData['kin']) {
  const person = (k: number): FanPerson => ({ k, slug: `p${k}`, given: `Jan${k}`, surname: 'Novák', sex: k % 2 ? 'F' : 'M', st: 'doc', line: k >= 8 ? k >> (28 - Math.clz32(k)) : null, yrs: '' });
  const people = [1, 2, 4, 8, 9, 18].map(person);
  const fan: FanData = { lang: 'cs', people, also: [], lines: [{ k: 8, name: 'Novákovi', root: null }, { k: 9, name: 'Dvořákovi', root: null }], kin,
    words: [], rel: { nobody: people.map(() => -1) }, urls: { person: '/osoba/', tree: '/strom/', card: '/' }, s: {}, sibN: [], genUp: [], more: [] };
  const s = { brother: 'bratr předka', sister: 'sestra předka', brother_1: 'bratr', sister_1: 'sestra', father: 'otec', mother: 'matka' };
  const data = { ...el(), textContent: JSON.stringify({ s, cards: {}, threads: [], ages: [], viewers: {}, causes: 0, born: {} }) };
  Object.assign(globalThis, { document: { ...el(), body: el(), getElementById: () => data, createElement: el } });
  return familyTree({ root: el(), fan, F: createFan(fan), st: { k: 1, mode: 'fan', auto: true }, go() {}, setMode() {}, params: new URLSearchParams(), markFan() {} });
}
const sib = (id: string, k: number, name: string, sex: 'M' | 'F') => ({ id, k, name, given: name.split(' ')[0], sex, born: 1850, yrs: '1850–1900' });

test('a brother or sister is found, with the line they belong to', () => {
  const t = tree({ sibs: [sib('petr', 8, 'Petr Novák', 'M'), sib('anna', 18, 'Anna Dvořáková', 'F'), sib('eva', 4, 'Eva Nováková', 'F'), sib('ota', 1, 'Ota Novák', 'M')], kids: [] });
  const found = (q: string) => t.search(q).map((h) => [h.name, h.meta]);
  assert.deepEqual(found('petr'), [['Petr Novák', '1850–1900 · bratr předka · Novákovi']]);
  assert.deepEqual(found('dvorakova'), [['Anna Dvořáková', '1850–1900 · sestra předka · Dvořákovi']]);
  assert.deepEqual(found('eva'), [['Eva Nováková', '1850–1900 · sestra předka']]);      // too near to belong to one line
  assert.deepEqual(found('ota'), [['Ota Novák', '1850–1900 · bratr']]);
  assert.equal(found('novak 1850').length, 3);
  assert.deepEqual(found('nikdo'), []);
});

test("a sibling's child is found by the parent, without a line", () => {
  const kid = { ...sib('jiri', 0, 'Jiří Novák', 'M'), p: ['petr'] };
  assert.deepEqual(tree({ sibs: [sib('petr', 8, 'Petr Novák', 'M')], kids: [kid] }).search('jiri').map((h) => h.meta), ['1850–1900 · otec Petr Novák']);
});
